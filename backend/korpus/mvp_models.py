"""Durable MVP content. Imported by korpus.models for Django model discovery."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.core.validators import FileExtensionValidator
from django.db import models, transaction
from django.db.models import Count
from django.utils import timezone

from .models import _random_name
from .normalization import fold_text


def public_upload(instance, filename):
    return _random_name('library', filename)


def pronunciation_upload(instance, filename):
    return _random_name('pronunciations', filename)


def validate_audio_size(value):
    if value.size > 10 * 1024 * 1024:
        raise ValidationError('Audio fayl 10 MB dan oshmasin.')


def private_upload(instance, filename):
    return _random_name('research', filename)


def research_storage():
    # Pending research files must never be exposed by the public /media/ route.
    if settings.PRIVATE_AWS_STORAGE_BUCKET_NAME:
        from storages.backends.s3 import S3Storage
        return S3Storage(
            bucket_name=settings.PRIVATE_AWS_STORAGE_BUCKET_NAME,
            endpoint_url=getattr(settings, 'AWS_S3_ENDPOINT_URL', None),
            region_name=getattr(settings, 'AWS_S3_REGION_NAME', None),
            custom_domain=None, default_acl=None, querystring_auth=True,
            file_overwrite=False,
        )
    return FileSystemStorage(location=settings.PRIVATE_UPLOADS_ROOT)


def validate_pages(value):
    if not isinstance(value, list) or any(
        not isinstance(page, dict)
        or not isinstance(page.get('title'), str)
        or not isinstance(page.get('text'), str) for page in value
    ):
        raise ValidationError('Sahifalar [{"title": "...", "text": "..."}] shaklida boʻlsin.')


QUIZ_TYPES = ('choice', 'fill', 'context', 'listen', 'match')


def validate_quiz(value):
    """Topshiriq turlari: choice (variantli), fill (dialogni toʻldirish), context (kontekstdan ma’no),
    listen (eshitib topish, audio URL bilan), match (rasm–soʻz yoki juftliklarni moslashtirish)."""
    if not value:
        return
    message = ('Test: question, type (choice/fill/context/listen/match), explanation; '
               'choice-turlarda options (2–6 matn) va answer; match’da pairs (2–6 juftlik).')
    if not isinstance(value, dict) or not isinstance(value.get('question'), str):
        raise ValidationError(message)
    if value.get('type', 'choice') not in QUIZ_TYPES or not isinstance(value.get('explanation', ''), str):
        raise ValidationError(message)
    if value.get('type') == 'match':
        pairs = value.get('pairs')
        if (not isinstance(pairs, list) or not 2 <= len(pairs) <= 6
                or any(not isinstance(pair, dict) or not isinstance(pair.get('left'), str)
                       or not isinstance(pair.get('right'), str) or not pair['left'].strip() or not pair['right'].strip()
                       for pair in pairs)):
            raise ValidationError(message)
        rights = [pair['right'].strip() for pair in pairs]
        if len(set(rights)) != len(rights):
            raise ValidationError('Juftliklarning oʻng tomoni takrorlanmasin.')
        return
    if (not isinstance(value.get('options'), list)
            or not 2 <= len(value['options']) <= 6
            or any(not isinstance(option, str) for option in value['options'])
            or type(value.get('answer')) is not int
            or not 0 <= value['answer'] < len(value['options'])):
        raise ValidationError(message)
    audio = value.get('audio', '')
    if audio and (not isinstance(audio, str) or not audio.startswith(('https://', 'http://'))):
        raise ValidationError('Audio manzil http(s) bilan boshlanishi kerak.')


class Book(models.Model):
    title = models.CharField('Nomi', max_length=250)
    author = models.CharField('Muallif', max_length=250)
    description = models.TextField('Tavsif')
    language = models.CharField('Til', max_length=80, default='Oʻzbekcha')
    period = models.CharField('Davr', max_length=100, blank=True)
    cover_style = models.CharField('Muqova rangi', max_length=20,
                                  choices=[('forest', 'Yashil'), ('clay', 'Gʻisht'), ('ink', 'Siyoh')], default='forest')
    pages = models.JSONField('Sahifalar', default=list, validators=[validate_pages])
    source = models.CharField('Manba / foydalanish sharti', max_length=500, blank=True)
    is_sample = models.BooleanField('Namuna material', default=False)
    published = models.BooleanField('Nashr qilingan', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Elektron kitob'
        verbose_name_plural = 'Elektron kitoblar'

    def __str__(self):
        return self.title


class WordEntry(models.Model):
    word = models.CharField('Soʻz', max_length=100)
    pronunciation = models.CharField('Talaffuz', max_length=200, blank=True)
    audio = models.FileField('Talaffuz audiosi', upload_to=pronunciation_upload, blank=True,
                             validators=[FileExtensionValidator(['mp3', 'wav', 'ogg']), validate_audio_size])
    audio_kind = models.CharField('Ovoz turi', max_length=10, default='human',
                                  choices=[('human', 'Inson ovozi'), ('ai', 'Sun’iy intellekt')])
    audio_credit = models.CharField('Ovoz muallifi / xizmat va foydalanish huquqi', max_length=500, blank=True)
    audio_approved = models.BooleanField('Talaffuz audiosi tekshirildi', default=False,
                                         help_text='Audioni eshitib, talaffuz toʻgʻriligini tekshirgach belgilang.')
    equivalents = models.JSONField('Turkiy muqobillar (til: soʻz)', default=dict, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name='reviewed_words')
    reviewed_at = models.DateTimeField('Ekspert tekshirgan vaqt', null=True, blank=True)
    meaning = models.TextField('Ma’nosi')
    example = models.TextField('Misol', blank=True)
    source = models.CharField('Manba', max_length=500)
    provenance = models.JSONField('Nashr, huquqlar va tekshiruv tarixi', default=dict, blank=True)
    status = models.CharField('Maqom', max_length=20, choices=[
        ('historical', 'Tarixiy soʻz'), ('official', 'Rasmiy atama'),
        ('community', 'Jamoatchilik tanlagan'),
        ('external', 'Tashqi lugʻat manbasi')], default='historical')
    monument = models.ForeignKey('korpus.Monument', null=True, blank=True, on_delete=models.SET_NULL)
    campaign = models.OneToOneField('korpus.WordPoll', null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name='published_word')
    published = models.BooleanField('Nashr qilingan', default=False)
    # Diakritika va alifbo farqlarini yengish uchun qidiruv kaliti (gök ~ gok).
    search_fold = models.CharField('Qidiruv kaliti', max_length=500, blank=True, db_index=True)

    class Meta:
        ordering = ['word']
        verbose_name = 'Lugʻat soʻzi'
        verbose_name_plural = 'Lugʻat soʻzlari'
        permissions = [('review_wordentry', 'Lugʻat maqolasini ilmiy tasdiqlash')]

    def save(self, *args, **kwargs):
        self.search_fold = fold_text(f'{self.word} {self.meaning} {self.example}')[:500]
        if self.pk:
            previous = type(self).objects.filter(pk=self.pk).first()
            if previous and any(getattr(previous, field) != getattr(self, field) for field in
                ('word', 'meaning', 'example', 'source', 'equivalents', 'pronunciation', 'provenance', 'monument_id')):
                self.reviewed_by = None
                self.reviewed_at = None
                if kwargs.get('update_fields') is not None:
                    kwargs['update_fields'] = set(kwargs['update_fields']) | {'reviewed_by', 'reviewed_at'}
        if kwargs.get('update_fields') is not None:
            kwargs['update_fields'] = set(kwargs['update_fields']) | {'search_fold'}
        super().save(*args, **kwargs)

    def __str__(self):
        return self.word

    def clean(self):
        super().clean()
        if self.audio_approved and (not self.audio or not self.audio_credit.strip()):
            raise ValidationError({'audio_approved': 'Tasdiqlash uchun audio va uning manbasini kiriting.'})
        if (self.audio and not self.audio._committed and not settings.DEBUG
                and not settings.AWS_STORAGE_BUCKET_NAME and not settings.MEDIA_UPLOADS_PERSISTENT):
            raise ValidationError({'audio': 'Audio yuklashdan oldin doimiy media xotirasini sozlang.'})
        if not isinstance(self.equivalents, dict) or any(
                not isinstance(k, str) or not isinstance(v, str)
                for k, v in self.equivalents.items()):
            raise ValidationError({'equivalents': 'Til va soʻz juftliklarini kiriting: {"uz": "...", "tr": "..."}.'})


class MediaLesson(models.Model):
    title = models.CharField('Nomi', max_length=250)
    description = models.TextField('Tavsif')
    audience = models.CharField('Yosh guruhi', max_length=20,
                                choices=[('children', '7–12 yosh'), ('teens', '12–18 yosh'), ('adult', 'Kattalar')])
    series = models.CharField('Serial', max_length=150, blank=True)
    episode = models.PositiveIntegerField('Qism', default=1)
    video = models.FileField('Video (MP4/WebM)', upload_to=public_upload, blank=True,
                            validators=[FileExtensionValidator(['mp4', 'webm'])])
    transcript = models.TextField('Dars matni / video transkripti', blank=True)
    words = models.ManyToManyField(WordEntry, blank=True, verbose_name='Bogʻliq soʻzlar')
    quiz = models.JSONField('Topshiriq', default=dict, blank=True, validators=[validate_quiz])
    published = models.BooleanField('Nashr qilingan', default=False)
    is_sample = models.BooleanField('Namuna material', default=False)

    class Meta:
        ordering = ['series', 'episode', 'id']
        verbose_name = 'Video dars'
        verbose_name_plural = 'Video darslar'

    def __str__(self):
        return self.title

    def clean(self):
        if (self.video and not self.video._committed and not settings.DEBUG
                and not settings.AWS_STORAGE_BUCKET_NAME and not settings.MEDIA_UPLOADS_PERSISTENT):
            raise ValidationError({'video': 'Video yuklashdan oldin doimiy media xotirasini sozlang.'})


class WordPoll(models.Model):
    title = models.CharField('Nomi', max_length=250)
    context = models.TextField('Savol va tushuntirish')
    starts_at = models.DateTimeField('Boshlanish', default=timezone.now)
    ends_at = models.DateTimeField('Tugash')
    published = models.BooleanField('Ochiq', default=False)
    is_sample = models.BooleanField('Namuna kampaniya', default=False)
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name='+', editable=False)
    approved_at = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering = ['-starts_at']
        verbose_name = 'Soʻz kampaniyasi'
        verbose_name_plural = 'Soʻz kampaniyalari'

    def __str__(self):
        return self.title

    def clean(self):
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError('Tugash vaqti boshlanishdan keyin boʻlsin.')

    @property
    def is_open(self):
        return self.published and self.starts_at <= timezone.now() < self.ends_at

    def approve_winner(self, user):
        with transaction.atomic():
            poll = WordPoll.objects.select_for_update().get(pk=self.pk)
            if poll.ends_at > timezone.now():
                raise ValidationError('Avval kampaniya muddati tugashi kerak.')
            if WordEntry.objects.filter(campaign=poll).exists():
                raise ValidationError('Natija allaqachon lugʻatga qoʻshilgan.')
            ranked = list(poll.options.annotate(total=Count('votes')).order_by('-total', 'id'))
            if not ranked or ranked[0].total == 0:
                raise ValidationError('Hali ovoz yoʻq.')
            if len(ranked) > 1 and ranked[0].total == ranked[1].total:
                raise ValidationError('Ovozlar teng. Ikkinchi tur kerak.')
            winner = ranked[0]
            word = WordEntry.objects.create(
                word=winner.word, meaning=winner.explanation, source=f'Jamoatchilik tanlovi: {poll.title}',
                status='community', campaign=poll, published=True,
                reviewed_by=user, reviewed_at=timezone.now())
            poll.approved_by, poll.approved_at = user, timezone.now()
            poll.save(update_fields=['approved_by', 'approved_at'])
            return word


class PollOption(models.Model):
    poll = models.ForeignKey(WordPoll, on_delete=models.CASCADE, related_name='options')
    word = models.CharField('Variant', max_length=100)
    explanation = models.TextField('Izoh')
    source = models.CharField('Dalil / manba', max_length=500, blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Ovoz varianti'
        verbose_name_plural = 'Ovoz variantlari'

    def __str__(self):
        return self.word


class PollVote(models.Model):
    poll = models.ForeignKey(WordPoll, on_delete=models.CASCADE, related_name='votes')
    option = models.ForeignKey(PollOption, on_delete=models.PROTECT, related_name='votes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['poll', 'user'], name='one_vote_per_user_poll')]
        verbose_name = 'Ovoz'
        verbose_name_plural = 'Ovozlar'

    def clean(self):
        if self.option_id and self.poll_id and self.option.poll_id != self.poll_id:
            raise ValidationError('Variant ushbu kampaniyaga tegishli emas.')


class ResearchWork(models.Model):
    title = models.CharField('Nomi', max_length=250)
    kind = models.CharField('Turi', max_length=20, choices=[
        ('article', 'Maqola'), ('book', 'Kitob'), ('thesis', 'Dissertatsiya'),
        ('text', 'Yodgorlik matni'), ('lesson', 'Video dars')])
    author = models.CharField('Muallif', max_length=150)
    institution = models.CharField('Institut', max_length=250, blank=True)
    abstract = models.TextField('Annotatsiya')
    source_url = models.URLField('Manba havolasi', blank=True)
    document = models.FileField('PDF fayl', upload_to=private_upload, storage=research_storage,
                                blank=True, validators=[FileExtensionValidator(['pdf'])])
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField('Holat', max_length=20, choices=[
        ('pending', 'Kutilmoqda'), ('approved', 'Nashr qilingan'), ('rejected', 'Rad etilgan')], default='pending')
    reviewer_note = models.TextField('Muallifga izoh', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Ilmiy ish'
        verbose_name_plural = 'Ilmiy ishlar'

    def __str__(self):
        return self.title


class SourceLink(models.Model):
    title = models.CharField('Manba', max_length=150)
    url = models.URLField('Havola')
    description = models.TextField('Tavsif')
    published = models.BooleanField('Koʻrsatish', default=False)

    class Meta:
        verbose_name = 'Tashqi manba'
        verbose_name_plural = 'Tashqi manbalar'

    def __str__(self):
        return self.title


class AccountProfile(models.Model):
    """Foydalanuvchi profili: tasdiqlangan pochta va qiziqish sozlamalari."""
    AGE_CHOICES = [('child', '7–12 yosh'), ('teen', '12–18 yosh'), ('adult', 'Kattalar')]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='meros_profile')
    email_verified = models.BooleanField('Pochta tasdiqlangan', default=False)
    age_group = models.CharField('Yosh guruhi', max_length=10, choices=AGE_CHOICES, default='adult')
    interests = models.JSONField('Qiziqishlar', default=list, blank=True)
    languages = models.JSONField('Tillar', default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Foydalanuvchi profili'
        verbose_name_plural = 'Foydalanuvchi profillari'

    def __str__(self):
        return self.user.get_username()


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='meros_notifications')
    kind = models.CharField('Turi', max_length=20, default='system', choices=[
        ('system', 'Tizim'), ('series', 'Serial'), ('topic', 'Mavzu'),
        ('research', 'Ilmiy ish'), ('journey', 'Sayohat')])
    title = models.CharField('Sarlavha', max_length=250)
    body = models.TextField('Matn', blank=True)
    url = models.CharField('Havola', max_length=500, blank=True)
    read_at = models.DateTimeField('Oqilgan vaqt', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']
        indexes = [models.Index(fields=['user', 'read_at'], name='notification_user_read')]

    def __str__(self):
        return self.title


class Subscription(models.Model):
    KIND_CHOICES = [('series', 'Serial'), ('topic', 'Mavzu'), ('language', 'Til'),
                    ('author', 'Muallif'), ('institution', 'Institut')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='meros_subscriptions')
    kind = models.CharField('Turi', max_length=20, choices=KIND_CHOICES)
    value = models.CharField('Qiymat', max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['kind', 'value']
        constraints = [models.UniqueConstraint(fields=['user', 'kind', 'value'],
                                               name='unique_user_subscription')]

    def __str__(self):
        return f'{self.get_kind_display()}: {self.value}'


class LearningProgress(models.Model):
    """Kitob, video va 7 kunlik sayohat bo'yicha oxirgi joy."""
    KIND_CHOICES = [('book', 'Kitob'), ('lesson', 'Video dars'), ('journey', 'Sayohat')]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='meros_progress')
    kind = models.CharField('Turi', max_length=20, choices=KIND_CHOICES)
    target = models.CharField('Obyekt ID', max_length=80)
    position = models.JSONField('Joylashuv', default=dict, blank=True)
    completed = models.BooleanField('Yakunlangan', default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [models.UniqueConstraint(fields=['user', 'kind', 'target'],
                                               name='unique_user_progress')]
        indexes = [models.Index(fields=['user', 'kind'], name='progress_user_kind')]

    def __str__(self):
        return f'{self.get_kind_display()} {self.target}'


class CorpusSource(models.Model):
    """TDK, TÜRKSOY, Türk Akademisi kabi tashqi lugʻat/korpus manbalari.

    Har bir manba uchun ulanish turi, litsenziya va oxirgi sinxronlash holati
    saqlanadi. Bu yozuvlar `seed_corpus_sources` buyrugʻi bilan yaratiladi.
    """
    ACCESS_CHOICES = [
        ('open_api', 'Ochiq API'),
        ('unofficial_endpoint', 'Ommaviy veb-endpoint'),
        ('file_import', 'Rasmiy fayl eksporti'),
        ('permission_required', 'Yozma ruxsat talab qiladi'),
    ]
    KIND_CHOICES = [
        ('dictionary', 'Lugʻat'),
        ('corpus', 'Korpus'),
        ('mixed', 'Lugʻat va korpus'),
        ('authority', 'Tashkilot / katalog'),
    ]
    STATUS_CHOICES = [
        ('registered', 'Roʻyxatga olingan'),
        ('active', 'Faol'),
        ('paused', 'Toʻxtatilgan'),
        ('error', 'Xatolik'),
    ]

    slug = models.SlugField('Kalit', max_length=80, unique=True)
    name = models.CharField('Nomi', max_length=250)
    organization = models.CharField('Tashkilot', max_length=250)
    url = models.URLField('Rasmiy sayt', blank=True)
    api_url = models.URLField('API manzili', max_length=500, blank=True)
    kind = models.CharField('Turi', max_length=20, choices=KIND_CHOICES, default='dictionary')
    language = models.CharField('Til kodi', max_length=120, blank=True,
                                help_text='Masalan: tr, az, kk, ky, uz, tk.')
    license = models.CharField('Litsenziya / foydalanish sharti', max_length=400, blank=True)
    access = models.CharField('Ulanish turi', max_length=30, choices=ACCESS_CHOICES,
                              default='open_api')
    enabled = models.BooleanField('Yoqilgan', default=True)
    status = models.CharField('Holati', max_length=20, choices=STATUS_CHOICES, default='registered')
    entry_count = models.PositiveIntegerField('Import qilingan yozuvlar', default=0)
    last_synced_at = models.DateTimeField('Oxirgi sinxronlash', null=True, blank=True)
    notes = models.TextField('Izoh', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Tashqi korpus manbasi'
        verbose_name_plural = 'Tashqi korpus manbalari'

    def __str__(self):
        return self.name
