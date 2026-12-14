"""Rasmiy fayl eksportlarini (JSON/CSV) korpusga import qilish.

TÜRKSOY, Türk Akademisi (TWESCO) va Organization of Turkic States kabi
tashkilotlarda ommaviy API yoʻq. Ular bilan yozma kelishuv asosida olingan
JSON/CSV eksportlari shu modul orqali yuklanadi.
"""
import csv
import json
from pathlib import Path

from django.utils import timezone

from ..models import WordEntry

SUPPORTED_FORMATS = ('json', 'csv')
WORD_KEYS = ('word', 'lemma', 'term', 'headword', 'title', 'soz', 'soʻz')
MEANING_KEYS = ('meaning', 'meanings', 'definition', 'gloss', 'translation', 'senses', 'mano', 'maʼno')
EXAMPLE_KEYS = ('example', 'examples', 'misol', 'quote')
PRONUNCIATION_KEYS = ('pronunciation', 'ipa', 'talaffuz', 'transcription')


class ImportFormatError(ValueError):
    """Fayl formati yoki maydonlari notoʻgʻri."""


def _first(record, keys):
    for key in keys:
        value = record.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, (list, tuple)) and value:
            return value
    return ''


def _as_list(value):
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [part.strip() for part in value.split('|') if part.strip()]
    return []


def load_records(path, fmt=None):
    """JSON yoki CSV faylni yozuvlar roʻyxatiga aylantiradi."""
    path = Path(path)
    if not path.exists():
        raise ImportFormatError(f'Fayl topilmadi: {path}')
    fmt = (fmt or path.suffix.lstrip('.')).lower()
    if fmt not in SUPPORTED_FORMATS:
        raise ImportFormatError(f'Qoʻllanmaydigan format: {fmt}. JSON yoki CSV yuboring.')

    if fmt == 'json':
        try:
            data = json.loads(path.read_text(encoding='utf-8-sig'))
        except json.JSONDecodeError as exc:
            raise ImportFormatError(f'JSON xato: {exc}') from exc
        if isinstance(data, dict):
            data = data.get('entries') or data.get('items') or data.get('data') or []
        if not isinstance(data, list):
            raise ImportFormatError('JSON ildizi massiv yoki {entries: [...]} boʻlishi kerak.')
        return data

    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def normalize_record(record, default_language=''):
    """Turli eksport sxemalarini yagona lugʻat yozuviga keltiradi."""
    if not isinstance(record, dict):
        raise ImportFormatError('Har bir yozuv obyekt (kalit-qiymat) boʻlishi kerak.')

    word = str(_first(record, WORD_KEYS) or '').strip()
    raw_meaning = _first(record, MEANING_KEYS)
    meanings = _as_list(raw_meaning)
    if not word:
        raise ImportFormatError('Yozuvda "word" maydoni yoʻq.')
    if not meanings:
        raise ImportFormatError(f'"{word}" uchun maʼno ("meaning") yoʻq.')

    examples = _as_list(_first(record, EXAMPLE_KEYS))
    pronunciation = str(_first(record, PRONUNCIATION_KEYS) or '').strip()
    external_id = str(record.get('id') or record.get('external_id') or word).strip()
    language = str(record.get('language') or record.get('lang') or default_language).strip()

    return {
        'external_id': external_id,
        'word': word[:100],
        'meaning': '\n'.join(meanings),
        'example': '\n'.join(examples),
        'pronunciation': pronunciation[:200],
        'language': language,
    }


def upsert_record(record, source, publish=False):
    """Bitta tashqi yozuvni idempotent saqlaydi. ``(WordEntry, created)``."""
    provenance = {
        'provider': source.organization or source.name,
        'source_slug': source.slug,
        'external_id': record['external_id'],
        'url': source.url,
        'fetched_at': timezone.now().isoformat(),
        'license': source.license,
        'language': record.get('language', ''),
    }
    defaults = {
        'word': record['word'],
        'meaning': record['meaning'],
        'example': record['example'],
        'pronunciation': record['pronunciation'],
        'source': f'{source.name} — {source.url}'.strip(' —')[:500],
        'provenance': provenance,
        'status': 'external',
    }

    existing = WordEntry.objects.filter(
        provenance__source_slug=source.slug,
        provenance__external_id=record['external_id'],
    ).first()
    if existing is None:
        word = WordEntry(published=publish, **defaults)
        word.save()
        return word, True

    for field, value in defaults.items():
        setattr(existing, field, value)
    existing.published = existing.published or publish
    existing.save()
    return existing, False


def import_records(records, source, publish=False, default_language=''):
    """Yozuvlar roʻyxatini import qiladi va manba holatini yangilaydi."""
    stats = {'total': 0, 'created': 0, 'updated': 0, 'skipped': 0, 'errors': []}
    for index, raw in enumerate(records, start=1):
        stats['total'] += 1
        try:
            record = normalize_record(raw, default_language=default_language)
        except ImportFormatError as exc:
            stats['skipped'] += 1
            stats['errors'].append(f'{index}-yozuv: {exc}')
            continue
        _word, created = upsert_record(record, source, publish=publish)
        stats['created' if created else 'updated'] += 1

    source.entry_count = WordEntry.objects.filter(provenance__source_slug=source.slug).count()
    source.last_synced_at = timezone.now()
    source.status = 'error' if stats['errors'] else 'active'
    source.save(update_fields=['entry_count', 'last_synced_at', 'status', 'updated_at'])
    return stats
