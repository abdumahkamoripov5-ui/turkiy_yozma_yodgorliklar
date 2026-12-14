"""TDK — Türk Dil Kurumu Güncel Türkçe Sözlük connector.

TDK rasmiy ochiq API eʼlon qilmagan, ammo ``https://sozluk.gov.tr/gts?ara=<soʻz>``
manzili ommaviy JSON qaytaradi. Bu modul shu javobni tahlil qiladi va lugʻat
yozuvlarini manba (provenance) bilan saqlaydi.

Muhim: manba matni va tarjimalar TDK ga tegishli. Ommaviy koʻchirishdan oldin
foydalanish shartlarini tekshiring; ``CorpusSource.license`` maydoni shu uchun.
"""
import re
from html import unescape
from urllib.parse import quote

from django.utils import timezone

from ..models import WordEntry
from .http import IntegrationError, fetch_json

BASE_URL = 'https://sozluk.gov.tr/gts'
SOURCE_SLUG = 'tdk-gts'
PROVIDER = 'Türk Dil Kurumu (TDK)'
LICENSE_NOTE = (
    'TDK Güncel Türkçe Sözlük ommaviy veb-endpointi. Qayta nashr qilishdan oldin '
    'TDK foydalanish shartlarini tekshiring.'
)

TAG_RE = re.compile(r'<[^>]+>')


def strip_html(value):
    """HTML teglari va ortiqcha boʻshliqlarni tozalaydi."""
    if not value:
        return ''
    return ' '.join(unescape(TAG_RE.sub(' ', str(value))).split())


def parse_tdk_payload(payload, term=''):
    """TDK JSON javobini yagona koʻrinishga keltiradi.

    Har bir element: ``external_id, word, pronunciation, origin, meanings,
    examples, features, url``.
    """
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list):
        raise IntegrationError('TDK javobi kutilgan JSON massiv emas.')

    entries = []
    for raw in payload:
        if not isinstance(raw, dict):
            continue
        word = strip_html(raw.get('madde') or raw.get('madde_duz') or term)
        if not word:
            continue

        meanings, examples = [], []
        for sense in raw.get('anlamlarListe') or []:
            if not isinstance(sense, dict):
                continue
            text = strip_html(sense.get('anlam') or sense.get('anlam_html'))
            if text:
                meanings.append(text)
            for sample in sense.get('orneklerListe') or []:
                sample_text = strip_html(sample.get('ornek'))
                if sample_text and sample_text not in examples:
                    examples.append(sample_text)

        features = []
        for prop in raw.get('ozelliklerListe') or []:
            name = strip_html(prop.get('tam_adi') or prop.get('ozellik'))
            if name and name not in features:
                features.append(name)

        entries.append({
            'external_id': str(raw.get('madde_id') or word),
            'word': word,
            'pronunciation': strip_html(raw.get('telaffuz')),
            'origin': strip_html(raw.get('lisan')),
            'meanings': meanings,
            'examples': examples,
            'features': features,
            'url': f'{BASE_URL}?ara={quote(word)}',
        })
    return entries


def format_meaning(meanings):
    if not meanings:
        return ''
    if len(meanings) == 1:
        return meanings[0]
    return '\n'.join(f'{index}. {text}' for index, text in enumerate(meanings, start=1))


def format_example(examples):
    return '\n'.join(examples)


def upsert_word(entry, source=None, publish=False):
    """TDK yozuvini idempotent tarzda yaratadi yoki yangilaydi.

    Qaytaradi: ``(WordEntry, created)``.
    """
    fetched_at = timezone.now().isoformat()
    source_slug = source.slug if source is not None else SOURCE_SLUG
    provenance = {
        'provider': PROVIDER,
        'source_slug': source_slug,
        'external_id': entry['external_id'],
        'url': entry['url'],
        'fetched_at': fetched_at,
        'license': source.license if source is not None and source.license else LICENSE_NOTE,
        'origin': entry.get('origin', ''),
        'features': entry.get('features', []),
    }
    meaning = format_meaning(entry.get('meanings') or []) or entry['word']
    defaults = {
        'word': entry['word'],
        'pronunciation': entry.get('pronunciation', '')[:200],
        'meaning': meaning,
        'example': format_example(entry.get('examples') or []),
        'source': f'TDK Güncel Türkçe Sözlük — {entry["url"]}'[:500],
        'provenance': provenance,
        'status': 'external',
    }

    existing = WordEntry.objects.filter(
        provenance__source_slug=source_slug,
        provenance__external_id=entry['external_id'],
    ).first()
    if existing is None:
        word = WordEntry(published=publish, **defaults)
        word.save()
        return word, True

    for field, value in defaults.items():
        setattr(existing, field, value)
    # Muharrir nashr qilgan yozuvni sinxronlash orqali yashirmaymiz.
    existing.published = existing.published or publish
    existing.save()
    return existing, False


def sync_terms(terms, source=None, publish=False, fetcher=None, rate_limiter=None, timeout=15):
    """Soʻzlar roʻyxatini TDK dan olib, lugʻatga yozadi.

    ``fetcher`` va ``rate_limiter`` sinovlarda almashtiriladi. Qaytaradi:
    statistik lugʻat (created, updated, skipped, errors).
    """
    fetcher = fetcher or fetch_json
    stats = {'requested': 0, 'created': 0, 'updated': 0, 'skipped': 0, 'errors': []}
    seen = set()

    for term in terms:
        term = (term or '').strip()
        if not term or term.casefold() in seen:
            continue
        seen.add(term.casefold())
        stats['requested'] += 1
        try:
            payload = fetcher(BASE_URL, {'ara': term}, timeout=timeout,
                              rate_limiter=rate_limiter)
            entries = parse_tdk_payload(payload, term=term)
        except (IntegrationError, ValueError) as exc:
            stats['errors'].append(f'{term}: {exc}')
            continue

        if not entries:
            stats['skipped'] += 1
            continue
        for entry in entries:
            _word, created = upsert_word(entry, source=source, publish=publish)
            stats['created' if created else 'updated'] += 1

    if source is not None:
        source.entry_count = WordEntry.objects.filter(
            provenance__source_slug=source.slug).count()
        source.last_synced_at = timezone.now()
        source.status = 'error' if stats['errors'] else 'active'
        source.save(update_fields=['entry_count', 'last_synced_at', 'status', 'updated_at'])

    return stats
