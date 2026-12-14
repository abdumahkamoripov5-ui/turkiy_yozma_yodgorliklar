"""Tashqi lugʻat/korpus manbalarini roʻyxatga oladi.

Buyruq idempotent: qayta ishga tushirilganda tavsifiy maydonlar yangilanadi,
lekin sinxronlash holati (status, entry_count, last_synced_at) saqlanadi.
"""
from django.core.management.base import BaseCommand

from korpus.models import CorpusSource

SOURCES = [
    {
        'slug': 'tdk-gts',
        'name': 'TDK Güncel Türkçe Sözlük',
        'organization': 'Türk Dil Kurumu (TDK)',
        'url': 'https://sozluk.gov.tr/',
        'api_url': 'https://sozluk.gov.tr/gts?ara=',
        'kind': 'dictionary',
        'language': 'tr',
        'license': 'TDK foydalanish shartlari; ommaviy qayta nashr uchun ruxsat tekshiriladi.',
        'access': 'unofficial_endpoint',
        'notes': (
            'Rasmiy ochiq API eʼlon qilinmagan. sozluk.gov.tr/gts ommaviy JSON qaytaradi; '
            'sync_tdk_lexicon buyrugʻi soʻrovlar orasida pauza saqlaydi.'
        ),
    },
    {
        'slug': 'turksoy',
        'name': 'TÜRKSOY — Xalqaro turkiy madaniyat tashkiloti',
        'organization': 'TÜRKSOY',
        'url': 'https://www.turksoy.org/',
        'api_url': '',
        'kind': 'authority',
        'language': 'tr, az, kk, ky, uz, tk',
        'license': 'Tashkilot bilan yozma kelishuv asosida.',
        'access': 'permission_required',
        'notes': (
            'Ommaviy korpus API si yoʻq. Nashrlar va madaniy loyihalar roʻyxati '
            'qoʻlda kiritiladi; matnlarni import qilishdan oldin yozma ruxsat olinadi.'
        ),
    },
    {
        'slug': 'turk-akademisi',
        'name': 'Türk Akademisi (TWESCO)',
        'organization': 'Xalqaro Türk Akademisi',
        'url': 'https://twesco.org/',
        'api_url': '',
        'kind': 'mixed',
        'language': 'tr, az, kk, ky, uz, tk',
        'license': 'Tashkilot bilan yozma kelishuv asosida.',
        'access': 'permission_required',
        'notes': (
            'Akademiyaning lugʻat va korpus nashrlari rasmiy fayl eksporti sifatida '
            'olinadi. import_corpus_lexicon JSON/CSV importini qoʻllab-quvvatlaydi.'
        ),
    },
    {
        'slug': 'turkic-states',
        'name': 'Organization of Turkic States — hujjatlar va terminologiya',
        'organization': 'Organization of Turkic States (OTS)',
        'url': 'https://www.turkicstates.org/',
        'api_url': '',
        'kind': 'authority',
        'language': 'tr, az, kk, ky, uz, tk, hu',
        'license': 'Tashkilot bilan yozma kelishuv asosida.',
        'access': 'permission_required',
        'notes': (
            'Rasmiy hujjatlar, umumiy terminologiya va taʼlim materiallari. '
            'Ommaviy API yoʻq; ruxsat bilan olingan eksportlar import qilinadi.'
        ),
    },
    {
        'slug': 'wikidata',
        'name': 'Wikidata — turkiy tillar leksikasi',
        'organization': 'Wikimedia Foundation',
        'url': 'https://www.wikidata.org/',
        'api_url': 'https://www.wikidata.org/w/api.php',
        'kind': 'mixed',
        'language': 'mul',
        'license': 'CC0 1.0',
        'access': 'open_api',
        'notes': (
            'Ochiq API. Leksema va tarjima bogʻlanishlari uchun ishlatiladi; '
            'har bir daʼvo uchun manba koʻrsatilishi shart.'
        ),
    },
    {
        'slug': 'wiktionary-tr',
        'name': 'Vikilugʻat (turkcha) — ochiq lugʻat',
        'organization': 'Wikimedia jamoasi',
        'url': 'https://tr.wiktionary.org/',
        'api_url': 'https://tr.wiktionary.org/w/api.php',
        'kind': 'dictionary',
        'language': 'tr',
        'license': 'CC BY-SA 4.0',
        'access': 'open_api',
        'notes': (
            'MediaWiki API orqali sahifa va taʼriflar olinadi. Litsenziya talabi: '
            'manba va mualliflar koʻrsatilishi, hosilaviy matnlar CC BY-SA boʻlishi kerak.'
        ),
    },
    {
        'slug': 'tnc',
        'name': 'Turkish National Corpus (TNC)',
        'organization': 'Mersin universiteti / TNC loyihasi',
        'url': 'http://www.tnc.org.tr/',
        'api_url': '',
        'kind': 'corpus',
        'language': 'tr',
        'license': 'Loyiha shartlariga muvofiq yozma ruxsat.',
        'access': 'permission_required',
        'notes': (
            'Tadqiqot korpusi; toʻliq matnlar ochiq emas. Faqat kelishilgan '
            'statistika yoki namunalar import qilinadi.'
        ),
    },
]


class Command(BaseCommand):
    help = 'TDK, TÜRKSOY, Türk Akademisi va boshqa tashqi manbalarni roʻyxatga oladi.'

    def handle(self, *args, **options):
        created = updated = 0
        for payload in SOURCES:
            slug = payload['slug']
            obj, was_created = CorpusSource.objects.get_or_create(
                slug=slug, defaults={**payload, 'status': 'registered'})
            if was_created:
                created += 1
                continue
            for key, value in payload.items():
                if key in ('status', 'entry_count', 'last_synced_at'):
                    continue
                setattr(obj, key, value)
            obj.save()
            updated += 1
        self.stdout.write(self.style.SUCCESS(
            f'Manbalar: {created} yangi, {updated} yangilangan, jami {len(SOURCES)}.'))
