import os
from urllib.parse import quote

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core import signing
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction, connection
from django.db.models import Count, Q, Case, When, IntegerField
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (Book, Monument, WordEntry, MediaLesson, WordPoll, PollOption,
                     PollVote, ResearchWork, SourceLink, AccountProfile, Notification,
                     Subscription, LearningProgress, CorpusSource)
from .throttling import ScopedRateThrottle
from .demo_audio import demo_audio_url


class WordSerializer(serializers.ModelSerializer):
    reviewed = serializers.SerializerMethodField()
    audio = serializers.SerializerMethodField()
    audio_kind = serializers.SerializerMethodField()
    audio_credit = serializers.SerializerMethodField()
    audio_demo = serializers.SerializerMethodField()

    def get_audio_demo(self, obj) -> bool:
        return not (obj.audio_approved and obj.audio) and bool(demo_audio_url(obj))

    def get_audio(self, obj) -> str | None:
        url = obj.audio.url if obj.audio_approved and obj.audio else demo_audio_url(obj)
        if not url:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(url) if request else url

    def get_audio_kind(self, obj) -> str | None:
        if self.get_audio_demo(obj):
            return 'ai'
        return obj.audio_kind if obj.audio_approved and obj.audio else None

    def get_audio_credit(self, obj) -> str:
        if self.get_audio_demo(obj):
            return 'Microsoft Edge TTS · uz-UZ-MadinaNeural'
        return obj.audio_credit if obj.audio_approved and obj.audio else ''

    def get_reviewed(self, obj) -> bool:
        return obj.reviewed_at is not None and obj.reviewed_by_id is not None

    class Meta:
        model = WordEntry
        fields = ['id', 'word', 'pronunciation', 'meaning', 'example', 'source', 'status',
                  'monument', 'campaign', 'equivalents', 'reviewed', 'audio', 'audio_kind', 'audio_credit', 'audio_demo', 'provenance']


class BookSerializer(serializers.ModelSerializer):
    page_count = serializers.SerializerMethodField()

    def get_page_count(self, obj) -> int:
        return len(obj.pages)

    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'description', 'language', 'period', 'cover_style',
                  'pages', 'page_count', 'source', 'is_sample']


def match_order(count, lesson_id):
    """Juftliklarning oʻng ustun tartibi: sodda, deterministik aylantirish (id boʻyicha)."""
    shift = (lesson_id or 0) % count
    return [(index + shift) % count for index in range(count)]


def served_index(count, lesson_id, pair_index):
    """Chap i-juftlik uchun oʻng ustundagi (koʻrsatilgan) variant tartib raqami."""
    return match_order(count, lesson_id).index(pair_index)


class LessonSerializer(serializers.ModelSerializer):
    words = serializers.SerializerMethodField()
    quiz = serializers.SerializerMethodField()

    def get_words(self, obj) -> list:
        return WordSerializer(obj.words.filter(published=True), many=True).data

    def get_quiz(self, obj) -> dict:
        quiz = obj.quiz or {}
        if not quiz:
            return {}
        data = {key: quiz[key] for key in ('question', 'type', 'audio') if key in quiz}
        if quiz.get('type') == 'match':
            # Juftliklar har bir dars uchun aralashtiriladi (oʻng ustun tartibi id boʻyicha siljiydi).
            pairs = quiz['pairs']
            data['lefts'] = [pair['left'] for pair in pairs]
            data['options'] = [pairs[index]['right'] for index in match_order(len(pairs), obj.id)]
        else:
            data['options'] = quiz['options']
        return data

    class Meta:
        model = MediaLesson
        fields = ['id', 'title', 'description', 'audience', 'series', 'episode',
                  'video', 'transcript', 'words', 'quiz', 'is_sample']


class PollSerializer(serializers.ModelSerializer):
    options = serializers.SerializerMethodField()
    total_votes = serializers.IntegerField(source='votes.count', read_only=True)
    my_vote = serializers.SerializerMethodField()
    is_open = serializers.BooleanField(read_only=True)
    published_word = serializers.SerializerMethodField()

    def get_options(self, obj) -> list:
        return list(obj.options.annotate(votes_count=Count('votes')).values(
            'id', 'word', 'explanation', 'source', 'votes_count'))

    def get_my_vote(self, obj) -> int | None:
        user = self.context['request'].user
        return obj.votes.filter(user=user).values_list('option_id', flat=True).first() if user.is_authenticated else None

    def get_published_word(self, obj) -> dict | None:
        entry = WordEntry.objects.filter(campaign=obj, published=True).first()
        return WordSerializer(entry).data if entry else None

    class Meta:
        model = WordPoll
        fields = ['id', 'title', 'context', 'starts_at', 'ends_at', 'is_open', 'is_sample',
                  'options', 'total_votes', 'my_vote', 'published_word']


class PublicReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    """Ommaviy, faqat nashr qilingan kontent — akkauntsiz o'qish uchun ochiq."""
    permission_classes = [permissions.AllowAny]
    search_fields = ['title', 'description']


class BookViewSet(PublicReadOnlyViewSet):
    queryset = Book.objects.filter(published=True)
    serializer_class = BookSerializer
    search_fields = ['title', 'author', 'description']

    def get_serializer(self, *args, **kwargs):
        serializer = super().get_serializer(*args, **kwargs)
        # Page content is only fetched when a reader opens a book.
        child = getattr(serializer, 'child', None)
        if self.action == 'list' and child is not None:
            child.fields.pop('pages', None)
        return serializer


class WordViewSet(PublicReadOnlyViewSet):
    queryset = WordEntry.objects.filter(published=True)
    serializer_class = WordSerializer
    search_fields = ['word', 'meaning', 'example', 'search_fold']
    filterset_fields = ['status', 'monument']
    throttle_scope = 'search'

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get('scope') == 'core':
            from django.db.models import Q
            from .models import Monument
            from .corpus_scope import core_monuments
            queryset = queryset.filter(Q(monument__isnull=True) | Q(monument__in=core_monuments(
                Monument.objects.filter(status='Chop etilgan'))))
        reviewed = self.request.query_params.get('reviewed')
        if reviewed == '1':
            queryset = queryset.filter(reviewed_at__isnull=False, reviewed_by__isnull=False)
        elif reviewed == '0':
            from django.db.models import Q
            queryset = queryset.filter(Q(reviewed_at__isnull=True) | Q(reviewed_by__isnull=True))
        return queryset

    def filter_queryset(self, queryset):
        filtered = super().filter_queryset(queryset)
        query = self.request.query_params.get('search', '').strip()
        if self.action == 'list' and query and len(query) <= 150:
            from .models import WordForm
            from .research import canonical
            from django.db.models import Q
            key = canonical(query)
            ids = [form.word_id for form in WordForm.objects.filter(published=True,
                reviewed=True, reviewed_by__isnull=False, word__published=True)
                if canonical(form.form) == key or canonical(form.lemma) == key]
            exact_ids = [entry.pk for entry in queryset.only('id', 'word') if canonical(entry.word) == key]
            return queryset.filter(Q(pk__in=filtered.values('pk')) | Q(pk__in=ids + exact_ids)).order_by('word', 'pk')
        return filtered

    @action(detail=True, methods=['get'])
    def occurrences(self, request, pk=None):
        from .models import Monument, WordForm
        from .reading import normalize_word
        from .research import corpus_rows, bibliography_text, result_target, WORD_RE
        entry = self.get_object()
        key = normalize_word(entry.word)
        forms = {key}
        if entry.provenance.get('verification') == 'source_prepared':
            for form in entry.provenance.get('attested_forms', []):
                if isinstance(form, str):
                    forms.add(normalize_word(form))
        for form in WordForm.objects.filter(published=True, reviewed=True, reviewed_by__isnull=False):
            if form.word_id == entry.pk or normalize_word(form.lemma) == key:
                forms.add(normalize_word(form.form))
        results = []
        from .corpus_scope import apply_scope
        monuments = apply_scope(Monument.objects.filter(status='Chop etilgan'), request.query_params).prefetch_related('reading_lines')
        for monument in monuments:
            for line in corpus_rows(monument):
                words = WORD_RE.findall(line.get('transliteration', ''))
                if forms.intersection(normalize_word(word) for word in words):
                    if len(results) == 100:
                        return Response({'results': results, 'truncated': True})
                    results.append({'monument': monument.pk, 'title': monument.title, **line,
                        'source': line.get('source') or bibliography_text(monument),
                        'target': result_target(monument.pk, line['position'] if line['alignment'] != 'unavailable' else None)})
        return Response({'results': results, 'truncated': False})

    @action(detail=False, methods=['get'], throttle_classes=[ScopedRateThrottle])
    def lookup(self, request):
        from .reading import normalize_word
        from .models import WordForm
        query = request.query_params.get('q', '').strip()
        if not query or len(query) > 100:
            raise ValidationError({'q': '1–100 belgili soʻz kiriting.'})
        key = normalize_word(query)
        form_ids = {form.word_id for form in WordForm.objects.filter(published=True, reviewed=True,
            reviewed_by__isnull=False, word__published=True) if normalize_word(form.form) == key}
        matches = []
        for entry in self.get_queryset().iterator():
            source_forms = entry.provenance.get('attested_forms', []) if entry.provenance.get('verification') == 'source_prepared' else []
            source_match = isinstance(source_forms, list) and any(isinstance(form, str) and normalize_word(form) == key for form in source_forms)
            if normalize_word(entry.word) == key or entry.pk in form_ids or source_match:
                matches.append(entry)
                if len(matches) == 20:
                    break
        return Response({'query': query, 'results': self.get_serializer(matches, many=True).data})


class LessonViewSet(PublicReadOnlyViewSet):
    queryset = MediaLesson.objects.filter(published=True).prefetch_related('words')
    serializer_class = LessonSerializer
    filterset_fields = ['audience']

    @action(detail=True, methods=['post'], permission_classes=[permissions.AllowAny])
    def answer(self, request, pk=None):
        lesson = self.get_object()
        quiz = lesson.quiz or {}
        value = request.data.get('answer')
        if quiz.get('type') == 'match':
            count = len(quiz['pairs'])
            if (not isinstance(value, list) or len(value) != count
                    or any(type(item) is not int or not 0 <= item < count for item in value)
                    or len(set(value)) != count):
                raise ValidationError({'answer': 'Har bir chap tomonga oʻng tomondan bittadan variant tanlang.'})
            # value[i] — chap i-juftlikka tanlangan oʻng variantning tartib raqami
            correct = all(value[i] == served_index(count, lesson.id, i) for i in range(count))
            return Response({'correct': correct, 'explanation': quiz.get('explanation', '')})
        if not quiz or type(value) is not int or not 0 <= value < len(quiz['options']):
            raise ValidationError({'answer': 'Javob variantini tanlang.'})
        return Response({'correct': value == quiz['answer'],
                         'answer': quiz['answer'], 'explanation': quiz.get('explanation', '')})


class PollViewSet(PublicReadOnlyViewSet):
    queryset = WordPoll.objects.filter(published=True)
    serializer_class = PollSerializer
    search_fields = ['title', 'context']

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def vote(self, request, pk=None):
        option_id = request.data.get('option')
        if type(option_id) is not int:
            raise ValidationError({'option': 'Variantni tanlang.'})
        with transaction.atomic():
            poll = get_object_or_404(self.get_queryset().select_for_update(), pk=pk)
            if not poll.is_open:
                raise ValidationError({'detail': 'Kampaniya hozir ovoz qabul qilmayapti.'})
            option = get_object_or_404(PollOption, pk=option_id, poll=poll)
            try:
                with transaction.atomic():
                    PollVote.objects.create(poll=poll, option=option, user=request.user)
            except IntegrityError:
                return Response({'detail': 'Siz ushbu kampaniyada ovoz bergansiz.'}, status=409)
        return Response(self.get_serializer(poll).data, status=status.HTTP_201_CREATED)


class ResearchSerializer(serializers.ModelSerializer):
    document_url = serializers.SerializerMethodField()
    document = serializers.FileField(write_only=True, required=False)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        user = self.context['request'].user
        if not user.is_authenticated or not (user.is_staff or user.id == instance.submitted_by_id):
            data.pop('reviewer_note', None)
        return data

    def get_document_url(self, obj) -> str | None:
        if obj.document:
            return self.context['request'].build_absolute_uri(f'/api/v2/research/{obj.pk}/document/')
        return None

    def validate_document(self, value):
        if (not settings.DEBUG and not settings.PRIVATE_AWS_STORAGE_BUCKET_NAME
                and not settings.PRIVATE_UPLOADS_PERSISTENT):
            raise serializers.ValidationError('PDF uchun yopiq doimiy xotira sozlanmagan. Hozircha manba havolasini yuboring.')
        if value.size > 20 * 1024 * 1024:
            raise serializers.ValidationError('PDF 20 MB dan katta boʻlmasin.')
        prefix = value.read(5)
        value.seek(0)
        if prefix != b'%PDF-':
            raise serializers.ValidationError('Haqiqiy PDF fayl yuklang.')
        return value

    class Meta:
        model = ResearchWork
        fields = ['id', 'title', 'kind', 'author', 'institution', 'abstract', 'source_url',
                  'document', 'document_url', 'status', 'reviewer_note', 'created_at']
        read_only_fields = ['status', 'reviewer_note', 'created_at']


class ResearchViewSet(viewsets.GenericViewSet):
    serializer_class = ResearchSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = ResearchWork.objects.all()
        if self.action == 'mine':
            return qs.filter(submitted_by=self.request.user)
        if self.action == 'document':
            return qs
        return qs.filter(status='approved')

    def list(self, request):
        qs = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)

    def get_permissions(self):
        if self.action in ['create', 'mine']:
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(submitted_by=request.user, status='pending')
        return Response(serializer.data, status=201)

    @action(detail=False)
    def mine(self, request):
        page = self.paginate_queryset(self.get_queryset())
        return self.get_paginated_response(self.get_serializer(page, many=True).data)

    @action(detail=True)
    def document(self, request, pk=None):
        obj = self.get_object()
        allowed = obj.status == 'approved' or (
            request.user.is_authenticated and (request.user.is_staff or obj.submitted_by_id == request.user.id))
        if not allowed or not obj.document:
            from django.http import Http404
            raise Http404
        response = FileResponse(obj.document.open('rb'), content_type='application/pdf', as_attachment=True,
                                filename=f'ilmiy-ish-{obj.pk}.pdf')
        response['Cache-Control'] = 'private, no-store'
        return response


class SourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SourceLink
        fields = ['id', 'title', 'url', 'description']


class SourceViewSet(PublicReadOnlyViewSet):
    queryset = SourceLink.objects.filter(published=True).order_by('title')
    serializer_class = SourceSerializer


class CorpusSourceSerializer(serializers.ModelSerializer):
    access_label = serializers.CharField(source='get_access_display', read_only=True)
    kind_label = serializers.CharField(source='get_kind_display', read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CorpusSource
        fields = [
            'id', 'slug', 'name', 'organization', 'url', 'api_url', 'kind', 'kind_label',
            'language', 'license', 'access', 'access_label', 'enabled', 'status',
            'status_label', 'entry_count', 'last_synced_at', 'updated_at',
        ]


class CorpusSourceViewSet(PublicReadOnlyViewSet):
    """Tashqi lugʻat/korpus manbalari (TDK, TÜRKSOY, Türk Akademisi va boshqalar)."""
    queryset = CorpusSource.objects.filter(enabled=True)
    serializer_class = CorpusSourceSerializer
    filterset_fields = ['access', 'kind', 'status']
    ordering_fields = ['name', 'entry_count', 'last_synced_at']
    search_fields = ['name', 'organization', 'language']


APOSTROPHES = ("ʻ", "ʼ", "‘", "’", "'", "`")


def query_variants(value):
    """O'zbek apostrofi variantlarini tenglashtiradi: o' / oʻ / o‘ bir xil qidiriladi."""
    value = ' '.join(value.split())[:150]
    variants = [value]
    for char in APOSTROPHES:
        if char in value:
            for alternate in APOSTROPHES:
                if alternate != char:
                    variants.append(value.replace(char, alternate))
    return list(dict.fromkeys(variants))


def search_q(variants, fields):
    clause = Q()
    for variant in variants:
        for field in fields:
            clause |= Q(**{f'{field}__icontains': variant})
    return clause


def snippet(text, variants, limit=190):
    text = ' '.join((text or '').split())
    if not text:
        return ''
    lowered = text.lower()
    for variant in variants:
        index = lowered.find(variant.lower())
        if index > 40:
            text = '…' + text[index - 30:]
            break
        if index >= 0:
            break
    return text[:limit] + ('…' if len(text) > limit else '')


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class UnifiedSearchView(APIView):
    """F01 — yodgorlik, lug'at, kitob, dars va ilmiy ishlar bo'yicha yagona qidiruv.

    Filtrlar URL orqali beriladi (type, year_min, year_max, language, script,
    topic, age, sort) va natijalar serverda sahifalanadi.
    """
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'search'

    SCAN_LIMIT = 300
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

    def get(self, request):
        raw = (request.query_params.get('q') or '').strip()
        params = request.query_params
        wanted = (params.get('type') or 'all').strip()
        year_min = self._int(params.get('year_min'))
        year_max = self._int(params.get('year_max'))
        language = (params.get('language') or '').strip()
        script = (params.get('script') or '').strip()
        topic = (params.get('topic') or '').strip()
        age = (params.get('age') or '').strip()
        sort = (params.get('sort') or 'relevance').strip()
        page = max(1, self._int(params.get('page')) or 1)
        page_size = min(self.MAX_PAGE_SIZE,
                        max(1, self._int(params.get('page_size')) or self.DEFAULT_PAGE_SIZE))

        empty_groups = {kind: 0 for kind in
                        ('monument', 'word', 'book', 'lesson', 'work')}
        if not raw:
            return Response({'query': '', 'count': 0, 'results': [], 'groups': empty_groups,
                             'page': 1, 'pages': 0, 'page_size': page_size,
                             'facets': self._facets()})

        variants = query_variants(raw)
        ordered = ('monument', 'word', 'book', 'lesson', 'work')
        found = {kind: [] for kind in ordered}
        totals = {kind: 0 for kind in ordered}

        def allowed(kind):
            return wanted in ('all', kind, f'{kind}s')

        if allowed('monument'):
            qs = Monument.objects.filter(status='Chop etilgan').filter(
                search_q(variants, ['title', 'title_original', 'description', 'full_text',
                                    'transliteration', 'translation', 'location']))
            if year_min is not None:
                qs = qs.filter(year__gte=year_min)
            if year_max is not None:
                qs = qs.filter(year__lte=year_max)
            if language:
                qs = qs.filter(language__icontains=language)
            if script:
                qs = qs.filter(script=script)
            if topic:
                qs = qs.filter(category=topic)
            totals['monument'] = qs.count()
            qs = self._order(qs, sort, {'title': 'title', 'newest': '-year',
                                        'oldest': 'year', 'relevance': 'year'})
            found['monument'] = [{
                'type': 'monument', 'id': obj.pk, 'title': obj.title,
                'snippet': snippet(obj.description or obj.translation or obj.transliteration
                                   or obj.full_text, variants),
                'url': f'/monuments?search={quote(obj.title)}',
                'meta': f'{obj.year} · {obj.location}'.strip(' ·'),
            } for obj in qs[:self.SCAN_LIMIT]]

        if allowed('word'):
            qs = WordEntry.objects.filter(published=True).filter(
                search_q(variants, ['word', 'meaning', 'example', 'pronunciation', 'search_fold']))
            if language:
                qs = qs.filter(Q(word__icontains=language) | Q(meaning__icontains=language))
            totals['word'] = qs.count()
            # To'g'ridan-to'g'ri so'z shakli mos kelgan yozuvlar birinchi turadi.
            head = Q()
            for variant in variants:
                head |= Q(word__icontains=variant)
            qs = self._order(qs, sort, {'title': 'word', 'newest': '-id',
                                        'oldest': 'id', 'relevance': 'word'})
            if sort == 'relevance':
                qs = qs.annotate(_head=Case(When(head, then=0), default=1,
                                            output_field=IntegerField())).order_by('_head', 'word', 'pk')
            found['word'] = [{
                'type': 'word', 'id': obj.pk, 'title': obj.word,
                'snippet': snippet(' — '.join(part for part in (obj.meaning, obj.example) if part), variants),
                'url': f'/words/{obj.pk}',
                'meta': obj.get_status_display() if hasattr(obj, 'get_status_display') else 'Lugʻat',
            } for obj in qs[:self.SCAN_LIMIT]]

        if allowed('book'):
            qs = Book.objects.filter(published=True).filter(
                search_q(variants, ['title', 'author', 'description', 'source']))
            if language:
                qs = qs.filter(language__icontains=language)
            totals['book'] = qs.count()
            qs = self._order(qs, sort, {'title': 'title', 'newest': '-created_at',
                                        'oldest': 'created_at', 'relevance': '-created_at'})
            found['book'] = [{
                'type': 'book', 'id': obj.pk, 'title': obj.title,
                'snippet': snippet(obj.description, variants),
                'url': f'/library/{obj.pk}',
                'meta': ' · '.join(part for part in (obj.author, obj.language) if part),
            } for obj in qs[:self.SCAN_LIMIT]]

        if allowed('lesson'):
            qs = MediaLesson.objects.filter(published=True).filter(
                search_q(variants, ['title', 'description', 'transcript', 'series']))
            if age:
                qs = qs.filter(audience=age)
            totals['lesson'] = qs.count()
            qs = self._order(qs, sort, {'title': 'title', 'newest': '-id',
                                        'oldest': 'id', 'relevance': 'series'})
            found['lesson'] = [{
                'type': 'lesson', 'id': obj.pk, 'title': obj.title,
                'snippet': snippet(obj.description or obj.transcript, variants),
                'url': f'/learn/{obj.pk}',
                'meta': ' · '.join(part for part in (
                    obj.get_audience_display() if hasattr(obj, 'get_audience_display') else '',
                    f'{obj.episode}-qism' if obj.episode else '') if part),
            } for obj in qs[:self.SCAN_LIMIT]]

        if allowed('work'):
            qs = ResearchWork.objects.filter(status='approved').filter(
                search_q(variants, ['title', 'abstract', 'author', 'institution']))
            if topic:
                qs = qs.filter(kind=topic)
            totals['work'] = qs.count()
            qs = self._order(qs, sort, {'title': 'title', 'newest': '-created_at',
                                        'oldest': 'created_at', 'relevance': '-created_at'})
            found['work'] = [{
                'type': 'work', 'id': obj.pk, 'title': obj.title,
                'snippet': snippet(obj.abstract, variants),
                'url': '/research',
                'meta': ' · '.join(part for part in (obj.author, obj.institution) if part),
            } for obj in qs[:self.SCAN_LIMIT]]

        merged = [item for kind in ordered for item in found[kind]]
        total = sum(totals.values())
        start = (page - 1) * page_size
        return Response({
            'query': raw,
            'count': total,
            'results': merged[start:start + page_size],
            'groups': totals,
            'page': page,
            'pages': (total + page_size - 1) // page_size,
            'page_size': page_size,
            'facets': self._facets(),
        })

    @staticmethod
    def _order(queryset, sort, fields):
        field = fields.get(sort, fields['relevance'])
        return queryset.order_by(field, 'pk')

    @staticmethod
    def _facets():
        return {
            'languages': sorted({value for value in
                                 Monument.objects.filter(status='Chop etilgan')
                                 .values_list('language', flat=True) if value}),
            'scripts': [{'value': key, 'label': label}
                        for key, label in Monument.SCRIPT_CHOICES],
            'topics': [{'value': key, 'label': label}
                       for key, label in Monument.CATEGORY_CHOICES],
            'ages': [{'value': 'children', 'label': '7–12 yosh'},
                     {'value': 'teens', 'label': '12–18 yosh'}],
        }

    @staticmethod
    def _int(value):
        try:
            return int(value)
        except (TypeError, ValueError):
            return None


def frontend_link(request, path):
    """Frontend sahifasiga mutlaq havola (email xatlari uchun)."""
    configured = (getattr(settings, 'PUBLIC_SITE_URL', '') or '').strip()
    base = configured.rstrip('/') if configured else request.build_absolute_uri('/app').rstrip('/')
    return f"{base}/{path.lstrip('/')}"


def send_verification_email(request, user):
    profile, _ = AccountProfile.objects.get_or_create(user=user)
    if not user.email or profile.email_verified:
        return False
    token = signing.dumps({'uid': user.pk}, salt='meros-email-verify')
    link = frontend_link(request, f'verify-email?token={quote(token)}')
    send_mail(
        'Turkiy Meros — pochtani tasdiqlang',
        'Assalomu alaykum!\n\n'
        'Turkiy Meros hisobingizni faollashtirish uchun quyidagi havolani oching:\n'
        f'{link}\n\n'
        'Havola 72 soat amal qiladi. Agar roʻyxatdan oʻtmagan boʻlsangiz, xatni eʼtiborsiz qoldiring.',
        getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@turkiy-koros.uz'),
        [user.email],
        fail_silently=True,
    )
    return True


def send_password_reset_email(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    link = frontend_link(request, f'reset-password?uid={uid}&token={token}')
    send_mail(
        'Turkiy Meros — parolni tiklash',
        'Assalomu alaykum!\n\n'
        'Parolni tiklash uchun quyidagi havolani oching:\n'
        f'{link}\n\n'
        'Havola bir marta ishlaydi. Agar soʻrov sizdan boʻlmasa, xatni eʼtiborsiz qoldiring.',
        getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@turkiy-koros.uz'),
        [user.email],
        fail_silently=True,
    )


class AccountProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountProfile
        fields = ['email_verified', 'age_group', 'interests', 'languages']


class NotificationSerializer(serializers.ModelSerializer):
    read = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ['id', 'kind', 'title', 'body', 'url', 'read', 'read_at', 'created_at']

    def get_read(self, obj) -> bool:
        return obj.read_at is not None


class SubscriptionSerializer(serializers.ModelSerializer):
    kind_label = serializers.CharField(source='get_kind_display', read_only=True)

    class Meta:
        model = Subscription
        fields = ['id', 'kind', 'kind_label', 'value', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProgressSerializer(serializers.ModelSerializer):
    kind_label = serializers.CharField(source='get_kind_display', read_only=True)

    class Meta:
        model = LearningProgress
        fields = ['id', 'kind', 'kind_label', 'target', 'position', 'completed', 'updated_at']
        read_only_fields = ['id', 'updated_at']


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class AccountView(APIView):
    """F08 — shaxsiy kabinet: profil, qiziqishlar va hisob holati."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile, _ = AccountProfile.objects.get_or_create(user=request.user)
        return Response({
            'username': request.user.get_username(),
            'email': request.user.email,
            'is_staff': request.user.is_staff,
            'date_joined': request.user.date_joined,
            'profile': AccountProfileSerializer(profile).data,
            'notifications_unread': Notification.objects.filter(
                user=request.user, read_at__isnull=True).count(),
            'saved_items': request.user.research_items.count() if hasattr(request.user, 'research_items') else 0,
            'progress_items': LearningProgress.objects.filter(user=request.user).count(),
            'subscriptions': Subscription.objects.filter(user=request.user).count(),
        })

    def patch(self, request):
        profile, _ = AccountProfile.objects.get_or_create(user=request.user)
        serializer = AccountProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'submit'

    def post(self, request):
        token = (request.data.get('token') or '').strip()
        if not token:
            raise ValidationError({'token': 'Tasdiqlash tokeni kerak.'})
        try:
            payload = signing.loads(token, salt='meros-email-verify', max_age=72 * 3600)
        except signing.BadSignature:
            raise ValidationError({'token': 'Havola yaroqsiz yoki muddati tugagan.'})
        user = get_user_model().objects.filter(pk=payload.get('uid')).first()
        if not user:
            raise ValidationError({'token': 'Foydalanuvchi topilmadi.'})
        profile, _ = AccountProfile.objects.get_or_create(user=user)
        profile.email_verified = True
        profile.save(update_fields=['email_verified', 'updated_at'])
        return Response({'verified': True, 'username': user.get_username()})


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class SendVerificationView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'submit'

    def post(self, request):
        sent = send_verification_email(request, request.user)
        return Response({'sent': sent})


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'submit'

    def post(self, request):
        email = (request.data.get('email') or '').strip()
        if not email:
            raise ValidationError({'email': 'Pochta manzili kerak.'})
        user = get_user_model().objects.filter(email__iexact=email).first()
        if user:
            send_password_reset_email(request, user)
        # Xavfsizlik: pochta mavjudligini oshkor qilmaymiz.
        return Response({'sent': True})


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'submit'

    def post(self, request):
        uid = request.data.get('uid') or ''
        token = request.data.get('token') or ''
        password = request.data.get('password') or ''
        try:
            user_id = urlsafe_base64_decode(uid).decode()
            user = get_user_model().objects.get(pk=user_id)
        except (ValueError, TypeError, OverflowError, get_user_model().DoesNotExist):
            raise ValidationError({'token': 'Havola yaroqsiz.'})
        if not default_token_generator.check_token(user, token):
            raise ValidationError({'token': 'Havola yaroqsiz yoki muddati tugagan.'})
        try:
            validate_password(password, user)
        except DjangoValidationError as exc:
            raise ValidationError({'password': list(exc.messages)})
        user.set_password(password)
        user.save(update_fields=['password'])
        return Response({'reset': True, 'username': user.get_username()})


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Notification.objects.none()
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.read_at = timezone.now()
        notification.save(update_fields=['read_at'])
        return Response(self.get_serializer(notification).data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        Notification.objects.filter(user=request.user, read_at__isnull=True).update(
            read_at=timezone.now())
        return Response({'read': True})


class SubscriptionViewSet(viewsets.ModelViewSet):
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Subscription.objects.none()
        return Subscription.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        try:
            # Savepoint: dublikat xatosi butun so'rov tranzaksiyasini buzmasin.
            with transaction.atomic():
                serializer.save(user=self.request.user)
        except IntegrityError:
            raise ValidationError({'detail': 'Bu obuna allaqachon mavjud.'})


class ProgressViewSet(viewsets.ModelViewSet):
    serializer_class = ProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return LearningProgress.objects.none()
        qs = LearningProgress.objects.filter(user=self.request.user)
        kind = self.request.query_params.get('kind')
        return qs.filter(kind=kind) if kind else qs

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        item, _ = LearningProgress.objects.update_or_create(
            user=request.user, kind=data['kind'], target=data['target'],
            defaults={'position': data.get('position') or {},
                      'completed': data.get('completed', False)},
        )
        return Response(self.get_serializer(item).data, status=200)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, max_length=128)

    class Meta:
        model = get_user_model()
        fields = ['username', 'password']

    def validate(self, data):
        user = get_user_model()(username=data['username'])
        try:
            validate_password(data['password'], user)
        except DjangoValidationError as exc:
            # Django's Uzbek catalogue lacks some password messages; map them by error code.
            uz_messages = {
                'password_too_similar': "Parol foydalanuvchi nomiga juda o'xshash.",
                'password_too_short': "Parol kamida 8 belgidan iborat bo'lishi kerak.",
                'password_too_common': "Bu parol juda oddiy. Boshqa parol tanlang.",
                'password_entirely_numeric': "Parol faqat raqamlardan iborat bo'lmasligi kerak.",
            }
            messages = [uz_messages.get(error.code, text) for error, text in zip(exc.error_list, exc.messages)]
            raise serializers.ValidationError({'password': messages})
        return data


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'submit'

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                user = get_user_model().objects.create_user(**serializer.validated_data)
        except IntegrityError:
            raise ValidationError({'username': 'Bu foydalanuvchi nomi band.'})
        token = RefreshToken.for_user(user)
        from .signals import record
        record(request, 'login', user=user)
        return Response({'username': user.username, 'is_staff': False,
                         'access': str(token.access_token), 'refresh': str(token)}, status=201)


@extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
class HealthView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
                cursor.fetchone()
        except Exception:
            return Response({'status': 'unavailable'}, status=503)
        return Response({'status': 'ok', 'mvp': True, 'release': (
            os.environ.get('VERCEL_GIT_COMMIT_SHA') or os.environ.get('RENDER_GIT_COMMIT', 'local'))})
