from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django import forms
from django.core import signing
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path
from django.utils.html import format_html

from .models import Book, WordEntry, MediaLesson, WordPoll, PollOption, PollVote, ResearchWork, SourceLink, CorpusSource
from .admin_forms import WordAdminForm
from .scientific_review import ScientificReviewMixin, approve_scientific_content


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'language', 'is_sample', 'published']
    list_filter = ['published', 'is_sample', 'language']
    search_fields = ['title', 'author']


@admin.action(description="📢 Tanlangan soʻzlarni nashr qilish (manba va maʼno talab qilinadi)")
def publish_words(modeladmin, request, queryset):
    if not modeladmin.has_change_permission(request):
        raise PermissionDenied
    ready, missing = [], []
    for word in queryset.exclude(published=True):
        if word.source.strip() and word.meaning.strip():
            ready.append(word.pk)
        else:
            missing.append(word.word)
    WordEntry.objects.filter(pk__in=ready).update(published=True)
    modeladmin.message_user(request, f"{len(ready)} ta soʻz nashr qilindi.")
    if missing:
        modeladmin.message_user(request, f"Manba yoki maʼno yoʻq, nashr qilinmadi: {', '.join(missing)}", level=messages.WARNING)


@admin.action(description="📝 Tanlangan soʻzlarni yashirish (qoralama)")
def unpublish_words(modeladmin, request, queryset):
    if not modeladmin.has_change_permission(request):
        raise PermissionDenied
    updated = queryset.filter(published=True).update(published=False)
    modeladmin.message_user(request, f"{updated} ta soʻz yashirildi.")


@admin.register(WordEntry)
class WordAdmin(ScientificReviewMixin, admin.ModelAdmin):
    form = WordAdminForm
    change_list_template = 'admin/korpus/wordentry/change_list.html'
    fieldsets = (
        ('Soʻz haqida', {'fields': ('word', 'pronunciation', 'meaning', 'example', 'source', 'monument')}),
        ('Boshqa turkiy tillarda', {'fields': ('equivalents',)}),
        ('Talaffuz audiosi', {'fields': ('audio', 'audio_preview', 'audio_kind', 'audio_credit', 'audio_approved'),
                             'description': 'MP3, WAV yoki OGG, 10 MB gacha. Yangi audio avval tasdiqsiz saqlanadi. Keyin uni tinglab, tekshirildi belgisini qoʻying va qayta saqlang.'}),
        ('Nashr qilish', {'fields': ('status', 'published', 'provenance')}),
        ('Tekshiruv tarixi', {'fields': ('campaign', 'reviewed_by', 'reviewed_at'), 'classes': ('collapse',)}),
    )
    list_display = ['word', 'status', 'published', 'reviewed_by', 'reviewed_at']
    list_filter = ['status', 'published']
    search_fields = ['word', 'meaning']
    readonly_fields = ['campaign', 'reviewed_by', 'reviewed_at', 'audio_preview']
    actions = [approve_scientific_content, publish_words, unpublish_words]

    @admin.display(description='Audioni tinglash')
    def audio_preview(self, obj):
        if obj and obj.audio:
            return format_html('<audio controls preload="none" src="{}"></audio>', obj.audio.url)
        return 'Audio yuklanmagan'

    def get_urls(self):
        return [
            path('import-excel/', self.admin_site.admin_view(self.import_excel), name='korpus_wordentry_import'),
            path('excel-template/', self.admin_site.admin_view(self.excel_template), name='korpus_wordentry_template'),
        ] + super().get_urls()

    def excel_template(self, request):
        if not self.has_add_permission(request):
            raise PermissionDenied
        from .word_import import template_bytes
        response = HttpResponse(template_bytes(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="turkiy-meros-sozlar.xlsx"'
        return response

    def import_excel(self, request):
        if not self.has_add_permission(request):
            raise PermissionDenied
        from .word_import import parse_workbook, partition_entries

        class UploadForm(forms.Form):
            file = forms.FileField(label='Excel fayl', widget=forms.ClearableFileInput(attrs={'accept': '.xlsx'}))

        context = {**self.admin_site.each_context(request), 'title': 'Excel orqali soʻz yuklash',
                   'opts': self.model._meta, 'form': UploadForm()}
        if request.method == 'POST':
            try:
                if request.POST.get('token'):
                    try:
                        payload = signing.loads(request.POST['token'], salt='word-import', max_age=1800)
                    except signing.BadSignature as exc:
                        raise ValidationError('Tasdiqlash muddati tugagan yoki ma’lumot buzilgan. Faylni qayta yuklang.') from exc
                    if payload['user'] != request.user.pk:
                        raise PermissionDenied
                    with transaction.atomic():
                        entries, skipped = partition_entries(payload['entries'])
                        for data in entries:
                            obj = WordEntry(**data, published=False)
                            obj.full_clean()
                            obj.save()
                            self.log_addition(request, obj, 'Excel orqali qoralama import qilindi.')
                    self.message_user(request, f'{len(entries)} ta soʻz qoralama saqlandi. {skipped} ta takror oʻtkazildi.', messages.SUCCESS)
                    return redirect('admin:korpus_wordentry_changelist')
                form = UploadForm(request.POST, request.FILES)
                context['form'] = form
                if form.is_valid():
                    entries, skipped = partition_entries(parse_workbook(form.cleaned_data['file']))
                    context.update(entries=entries, skipped=skipped)
                    if entries:
                        context['token'] = signing.dumps({'user': request.user.pk, 'entries': entries}, salt='word-import', compress=True)
            except ValidationError as exc:
                context['errors'] = exc.messages
        return TemplateResponse(request, 'admin/korpus/wordentry/import.html', context)

    def save_model(self, request, obj, form, change):
        if not obj.published:
            obj.reviewed_by = None
            obj.reviewed_at = None
        super().save_model(request, obj, form, change)


@admin.register(MediaLesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'audience', 'episode', 'published']
    list_filter = ['audience', 'published']
    filter_horizontal = ['words']


class OptionInline(admin.TabularInline):
    model = PollOption
    extra = 2

    def has_change_permission(self, request, obj=None):
        return not obj or not obj.votes.exists()

    def has_delete_permission(self, request, obj=None):
        return not obj or not obj.votes.exists()

    def has_add_permission(self, request, obj=None):
        return not obj or not obj.votes.exists()


@admin.register(WordPoll)
class PollAdmin(admin.ModelAdmin):
    list_display = ['title', 'starts_at', 'ends_at', 'published', 'approved_at']
    inlines = [OptionInline]
    readonly_fields = ['approved_by', 'approved_at']

    @admin.action(description='Yakunlangan kampaniya gʻolibini lugʻatga qoʻshish')
    def approve(self, request, queryset):
        for poll in queryset:
            try:
                entry = poll.approve_winner(request.user)
                self.log_change(request, poll, f'Gʻolib lugʻatga qoʻshildi: {entry.word}')
                self.message_user(request, f'{entry.word} lugʻatga qoʻshildi.')
            except ValidationError as exc:
                self.message_user(request, f'{poll.title}: {"; ".join(exc.messages)}', messages.ERROR)

    @admin.action(description='Ijtimoiy tarmoq uchun post matnlarini yuklab olish')
    def social_drafts(self, request, queryset):
        from django.http import HttpResponse
        from django.conf import settings
        blocks = []
        for poll in queryset.prefetch_related('options').order_by('starts_at', 'pk'):
            options = '\n'.join(f'{index}. {option.word} — {option.explanation}\nManba: {option.source}'
                                for index, option in enumerate(poll.options.all(), 1))
            blocks.append(f'TURKIY MEROS · SOʻZNING ERTASI SIZ BILAN\n\n{poll.title}\n{poll.context}\n\n'
                          f'{options}\n\nOvoz bering: {settings.FRONTEND_URL.rstrip("/")}/polls\n'
                          f'Muddat: {poll.ends_at:%d.%m.%Y}\n'
                          'Jamoatchilik tanlovi. Lugʻatga kiritishdan oldin ekspert tekshiradi.\n'
                          '#TurkiyMeros #SozningErtasi')
        response = HttpResponse('\n\n──────────\n\n'.join(blocks), content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="turkiy-meros-postlar.txt"'
        return response

    @admin.action(description='Ijtimoiy tarmoq uchun SVG kartochka yuklab olish')
    def social_cards(self, request, queryset):
        import io
        import zipfile
        from .social_card import render_poll_card
        polls = list(queryset.prefetch_related('options').order_by('starts_at', 'pk'))
        if not polls:
            self.message_user(request, 'Kampaniya tanlanmadi.', messages.WARNING)
            return None
        if len(polls) == 1:
            response = HttpResponse(render_poll_card(polls[0]), content_type='image/svg+xml; charset=utf-8')
            response['Content-Disposition'] = f'attachment; filename="turkiy-meros-kartochka-{polls[0].pk}.svg"'
            return response
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            for poll in polls:
                archive.writestr(f'turkiy-meros-kartochka-{poll.pk}.svg', render_poll_card(poll))
        response = HttpResponse(buffer.getvalue(), content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename="turkiy-meros-kartochkalar.zip"'
        return response

    actions = [approve, social_drafts, social_cards]


@admin.register(PollVote)
class VoteAdmin(admin.ModelAdmin):
    list_select_related = ['poll', 'option', 'user']
    list_display = ['poll', 'option', 'user', 'created_at']
    readonly_fields = ['poll', 'option', 'user', 'created_at']

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ResearchWork)
class ResearchAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'institution', 'kind', 'status', 'created_at']
    list_filter = ['status', 'kind']
    search_fields = ['title', 'author', 'institution']
    readonly_fields = ['submitted_by', 'created_at', 'protected_document']
    exclude = ['document']

    def save_model(self, request, obj, form, change):
        if not obj.submitted_by_id:
            obj.submitted_by = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description='Yuklangan PDF')
    def protected_document(self, obj):
        from django.utils.html import format_html
        if obj.document:
            return format_html('<a href="/api/v2/research/{}/document/">PDF faylni ochish</a>', obj.pk)
        return 'Fayl yuklanmagan'


@admin.register(SourceLink)
class SourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'url', 'published']


@admin.register(CorpusSource)
class CorpusSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'kind', 'access', 'status', 'enabled', 'entry_count', 'last_synced_at']
    list_filter = ['kind', 'access', 'status', 'enabled']
    search_fields = ['name', 'organization', 'slug', 'language']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['entry_count', 'last_synced_at', 'created_at', 'updated_at']
    fieldsets = (
        ('Manba', {'fields': ('name', 'slug', 'organization', 'url', 'api_url')}),
        ('Ulanish', {'fields': ('kind', 'language', 'access', 'license', 'enabled', 'status', 'notes')}),
        ('Sinxronlash holati', {'fields': ('entry_count', 'last_synced_at', 'created_at', 'updated_at')}),
    )
