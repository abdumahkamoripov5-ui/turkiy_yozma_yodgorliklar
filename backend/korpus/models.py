import os
import uuid

from django.db import models
from django.conf import settings
from django.utils import timezone


def _random_name(folder, filename):
    # Tasodifiy nom — ochiq xotirada (S3/R2) fayl manzilini taxmin qilib boʻlmasin
    ext = os.path.splitext(filename)[1].lower()[:10]
    return f'{folder}/{uuid.uuid4().hex}{ext}'


def century_of(year):
    """Yil qaysi asrga tegishli: 1–100 → 1-asr, 701–800 → 8-asr, 700 → 7-asr.

    Miloddan avvalgi yillar (manfiy) uchun ham asr raqami musbat qaytadi.
    """
    if year is None:
        return None
    return max(1, (abs(year) - 1) // 100 + 1)


def submission_image_path(instance, filename):
    return _random_name('submissions/images', filename)


def submission_document_path(instance, filename):
    return _random_name('submissions/docs', filename)


class Monument(models.Model):
    SCRIPT_CHOICES = [
        ('koktürk', "Koʻktürk"),
        ('sogd', "Soʻgʻd"),
        ('uyg\'ur', "Uygʻur"),
        ('arab', "Arab"),
        ('boshqa', "Boshqa"),
    ]

    CATEGORY_CHOICES = [
        ('bitiglar', "Bitik toshlar"),
        ('qollanmalar', "Qoʻllanmalar"),
        ('diniy', "Diniy matnlar"),
        ('adabiy', "Adabiy asarlar"),
        ('boshqa', "Boshqa"),
    ]

    title = models.CharField(max_length=255, verbose_name="Nomi")
    title_original = models.CharField(max_length=255, blank=True, verbose_name="Asl nomi")
    year = models.IntegerField(verbose_name="Yil")
    year_end = models.IntegerField(null=True, blank=True, verbose_name="Tugash yili")
    location = models.CharField(max_length=255, verbose_name="Joy")
    script = models.CharField(max_length=50, choices=SCRIPT_CHOICES, verbose_name="Yozuv turi")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, verbose_name="Kategoriya")
    language = models.CharField(max_length=100, default="Koʻhna turkiy", verbose_name="Til")
    description = models.TextField(verbose_name="Tavsif")
    significance = models.TextField(blank=True, verbose_name="Ahamiyati")
    full_text = models.TextField(blank=True, verbose_name="Toʻliq matn (asl yozuv)")
    transliteration = models.TextField(blank=True, verbose_name="Transliteratsiya")
    translation = models.TextField(blank=True, verbose_name="Tarjima")
    image = models.URLField(blank=True, verbose_name="Rasm URL")
    image_credit = models.CharField(max_length=300, blank=True, verbose_name="Rasm muallifi va litsenziyasi")
    researchers = models.JSONField(default=list, verbose_name="Tadqiqotchilar")
    bibliography = models.JSONField(default=list, verbose_name="Bibliografiya")
    tags = models.JSONField(default=list, verbose_name="Teglar")
    word_count = models.IntegerField(default=0, verbose_name="Soʻzlar soni")
    line_count = models.IntegerField(default=0, verbose_name="Qatorlar soni")
    STATUS_CHOICES = [
        ('Chop etilgan', "Chop etilgan"),
        ('Qoralama', "Qoralama"),
    ]
    status = models.CharField(max_length=100, default="Chop etilgan", choices=STATUS_CHOICES,
                              verbose_name="Holat")
    importance = models.IntegerField(default=3, verbose_name="Ahamiyat (1-5)")
    views = models.IntegerField(default=0, verbose_name="Koʻrishlar soni")
    featured = models.BooleanField(default=False, verbose_name="Tanlangan")
    author_name = models.CharField(max_length=200, blank=True, verbose_name="Muallif ismi")
    author_email = models.EmailField(blank=True, verbose_name="Muallif email")
    author_institution = models.CharField(max_length=300, blank=True, verbose_name="Muallif tashkiloti")
    is_user_submission = models.BooleanField(default=False, verbose_name="Foydalanuvchi yuborgan")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Yodgorlik"
        verbose_name_plural = "Yodgorliklar"
        ordering = ['year']

    def __str__(self):
        return self.title

    @property
    def century(self):
        return century_of(self.year)

    @property
    def date_str(self):
        if self.year_end:
            return f"{self.year}–{self.year_end}"
        return str(self.year)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'titleOriginal': self.title_original,
            'subtitle': self.title_original or '',
            'year': self.year,
            'yearEnd': self.year_end,
            'date': self.date_str,
            'era': self.date_str,
            'century': self.century,
            'location': self.location,
            'script': self.script,
            'category': self.category,
            'language': self.language,
            'description': self.description,
            'significance': self.significance,
            'fullText': self.full_text,
            'transcription': self.full_text,
            'transliteration': self.transliteration,
            'translation': self.translation,
            'image': self.image,
            'researchers': self.researchers,
            'bibliography': self.bibliography,
            'tags': self.tags,
            'wordCount': self.word_count,
            'lineCount': self.line_count,
            'status': self.status,
            'importance': self.importance,
            'views': self.views,
            'featured': self.featured,
            'authorName': self.author_name,
            'authorInstitution': self.author_institution,
            'isUserSubmission': self.is_user_submission,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None,
        }


class MonumentLine(models.Model):
    monument = models.ForeignKey(Monument, on_delete=models.CASCADE, related_name='reading_lines')
    position = models.PositiveIntegerField('Tartib', default=1)
    label = models.CharField('Satr belgisi', max_length=80, blank=True)
    original = models.TextField('Asl yozuv', blank=True)
    transliteration = models.TextField('Transliteratsiya', blank=True)
    translation = models.TextField('Tarjima', blank=True)
    source = models.CharField('Nashr / manba va sahifa', max_length=1000, blank=True)
    published = models.BooleanField('Tekshirilgan va nashr qilingan', default=False)
    facsimile_url = models.URLField('Satr surati URL', blank=True, max_length=2000)
    image_region = models.JSONField('Suratdagi hudud: x, y, width, height (%)', default=dict, blank=True)
    certainty = models.CharField('Oʻqilish holati', max_length=20, choices=[('certain', 'Aniq'), ('uncertain', 'Noaniq'), ('restored', 'Tiklangan')], default='certain')
    editorial_note = models.TextField('Ilmiy izoh', blank=True)
    provenance = models.JSONField('Nashr, huquqlar va tekshiruv tarixi', default=dict, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_monument_lines')
    reviewed_at = models.DateTimeField('Mustaqil ilmiy tasdiq vaqti', null=True, blank=True)

    class Meta:
        ordering = ['position', 'id']
        verbose_name = 'Parallel satr'
        verbose_name_plural = 'Parallel satrlar'
        constraints = [models.UniqueConstraint(fields=['monument', 'position'], name='unique_monument_line_position')]
        permissions = [('review_monumentline', 'Parallel satrni ilmiy tasdiqlash')]

    def save(self, *args, **kwargs):
        if self.pk:
            previous = type(self).objects.filter(pk=self.pk).first()
            if previous and any(getattr(previous, field) != getattr(self, field) for field in
                ('original', 'transliteration', 'translation', 'source', 'provenance', 'certainty', 'editorial_note', 'label')):
                self.reviewed_by = None
                self.reviewed_at = None
                if kwargs.get('update_fields') is not None:
                    kwargs['update_fields'] = set(kwargs['update_fields']) | {'reviewed_by', 'reviewed_at'}
        super().save(*args, **kwargs)

    def clean(self):
        from django.core.exceptions import ValidationError
        if not any(value.strip() for value in [self.original, self.transliteration, self.translation]):
            raise ValidationError('Satrga kamida bitta matn kiriting.')
        if self.published and not self.source.strip():
            raise ValidationError({'source': 'Tekshirilgan satr uchun nashr va sahifani koʻrsating.'})
        region = self.image_region
        if region:
            keys = ('x', 'y', 'width', 'height')
            if (not isinstance(region, dict) or set(region) != set(keys)
                    or any(type(region.get(k)) not in (int, float) or not 0 <= region[k] <= 100 for k in keys)
                    or region['width'] <= 0 or region['height'] <= 0
                    or region['x'] + region['width'] > 100 or region['y'] + region['height'] > 100):
                raise ValidationError({'image_region': 'x, y, width, height foizlarda; hudud surat chegarasidan chiqmasin.'})
        if self.facsimile_url and not self.facsimile_url.startswith(('https://', 'http://')):
            raise ValidationError({'facsimile_url': 'HTTP yoki HTTPS surat manzilini kiriting.'})

    def __str__(self):
        return f'{self.monument}: {self.label or self.position}'


class MonumentSubmission(models.Model):
    STATUS_CHOICES = [
        ('pending',  'Kutilmoqda'),
        ('approved', 'Tasdiqlangan'),
        ('rejected', 'Rad etilgan'),
    ]

    # Yodgorlik ma'lumotlari
    title        = models.CharField(max_length=255, verbose_name="Nomi")
    year         = models.IntegerField(verbose_name="Yil (taxminiy)")
    location     = models.CharField(max_length=255, verbose_name="Joy")
    script       = models.CharField(max_length=50, choices=Monument.SCRIPT_CHOICES, verbose_name="Yozuv turi")
    category     = models.CharField(max_length=50, choices=Monument.CATEGORY_CHOICES, verbose_name="Kategoriya")
    language     = models.CharField(max_length=100, default="Koʻhna turkiy", verbose_name="Til")
    description  = models.TextField(verbose_name="Tavsif")
    image        = models.URLField(blank=True, verbose_name="Rasm URL (ixtiyoriy)")
    image_file   = models.ImageField(upload_to=submission_image_path, blank=True, null=True,
                                     verbose_name="Rasm fayli (yuklash)")
    document     = models.FileField(upload_to=submission_document_path, blank=True, null=True,
                                    verbose_name="Hujjat (PDF/Word/boshqa)")
    full_text    = models.TextField(blank=True, verbose_name="Toʻliq matn (ixtiyoriy)")
    transliteration = models.TextField(blank=True, verbose_name="Transliteratsiya (ixtiyoriy)")
    translation  = models.TextField(blank=True, verbose_name="Tarjima (ixtiyoriy)")
    source_info  = models.TextField(blank=True, verbose_name="Manba / adabiyot")

    # Muallif ma'lumotlari
    author_name        = models.CharField(max_length=200, verbose_name="Ismingiz")
    author_email       = models.EmailField(verbose_name="Elektron pochta")
    author_institution = models.CharField(max_length=300, blank=True, verbose_name="Tashkilot / universitet")
    author_bio         = models.TextField(blank=True, verbose_name="Oʻzingiz haqingizda")

    # Holat
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Holat")
    reviewer_note = models.TextField(blank=True, verbose_name="Admin izohi")
    submitted_at  = models.DateTimeField(auto_now_add=True, verbose_name="Yuborilgan vaqt")
    reviewed_at   = models.DateTimeField(null=True, blank=True, verbose_name="Koʻrib chiqilgan vaqt")

    # Tasdiqlangandan keyin yaratilgan yodgorlik
    monument = models.OneToOneField(
        Monument, null=True, blank=True,
        on_delete=models.SET_NULL,
        verbose_name="Yaratilgan yodgorlik"
    )

    class Meta:
        verbose_name = "Taklif etilgan yodgorlik"
        verbose_name_plural = "Taklif etilgan yodgorliklar"
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.title} — {self.author_name} ({self.get_status_display()})"


class LoginActivity(models.Model):
    EVENT_CHOICES = [
        ('login',  'Kirdi'),
        ('logout', 'Chiqdi'),
        ('failed', 'Muvaffaqiyatsiz urinish'),
    ]
    VIA_CHOICES = [
        ('admin', 'Admin panel'),
        ('api',   'Sayt (API)'),
    ]

    user = models.ForeignKey(
        'auth.User', null=True, blank=True, on_delete=models.SET_NULL,
        related_name='login_activities', verbose_name="Foydalanuvchi",
    )
    # Muvaffaqiyatsiz urinishlarda user boʻlmaydi — kiritilgan login shu yerda qoladi
    username = models.CharField("Kiritilgan login", max_length=150, blank=True)
    event = models.CharField("Hodisa", max_length=10, choices=EVENT_CHOICES)
    via = models.CharField("Qayerdan", max_length=10, choices=VIA_CHOICES, default='admin')
    ip = models.GenericIPAddressField("IP manzil", null=True, blank=True)
    user_agent = models.CharField("Qurilma (User-Agent)", max_length=300, blank=True)
    timestamp = models.DateTimeField("Vaqt", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Kirish tarixi"
        verbose_name_plural = "Kirish tarixi"
        ordering = ['-timestamp']

    def __str__(self):
        who = self.user.username if self.user else (self.username or 'noma`lum')
        return f"{who} — {self.get_event_display()} ({self.timestamp:%d.%m.%Y %H:%M})"


class UserActivity(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    method = models.CharField(max_length=10)
    path = models.CharField(max_length=250)
    status = models.PositiveSmallIntegerField()
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Foydalanuvchi faoliyati'
        verbose_name_plural = 'Foydalanuvchi faoliyati'


class SiteVisit(models.Model):
    visitor_key = models.UUIDField(db_index=True)
    session_key = models.UUIDField(default=uuid.uuid4, unique=True)
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    started_at = models.DateTimeField(auto_now_add=True, db_index=True)
    last_seen = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Sayt tashrifi'
        verbose_name_plural = 'Sayt tashriflari'


class PageView(models.Model):
    visit = models.ForeignKey(SiteVisit, on_delete=models.CASCADE, related_name='pageviews')
    event_key = models.UUIDField(unique=True)
    user = models.ForeignKey('auth.User', null=True, blank=True, on_delete=models.SET_NULL)
    page = models.CharField(max_length=32)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [models.Index(fields=['page', 'timestamp'], name='pageview_page_time')]
        verbose_name = 'Sahifa ochilishi'
        verbose_name_plural = 'Sahifa ochilishlari'


class SiteSettings(models.Model):
    site_title = models.CharField(max_length=255, default="Turkiy Yozma Yodgorliklar Korpusi")
    site_subtitle = models.CharField(max_length=500, default="VII–XI asrlardagi turkiy yozma merosning elektron toʻplami")
    about_text = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Sayt sozlamalari"
        verbose_name_plural = "Sayt sozlamalari"

    def __str__(self):
        return self.site_title


from .mvp_models import (  # noqa: E402,F401
    Book, WordEntry, MediaLesson, WordPoll, PollOption, PollVote, ResearchWork, SourceLink,
    AccountProfile, Notification, Subscription, LearningProgress, CorpusSource,
)
from .research_models import EditorialSuggestion, ResearchItem, WordForm, ReadingVariant  # noqa: E402,F401
from .translation_models import InterfaceTranslation  # noqa: E402,F401
