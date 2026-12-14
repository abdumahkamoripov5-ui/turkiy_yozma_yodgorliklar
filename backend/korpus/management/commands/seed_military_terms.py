"""Harbiy soha atamalarini lugʻatga qo'shadi (manba: 2026-yil roʻyxati)."""
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from korpus.models import WordEntry

DATA_FILE = Path(__file__).resolve().parents[2] / 'data' / 'military_terms_2026.json'

SOURCE = ('Harbiy sohadagi oʻzbek tili qoida va meʼyorlariga moslashtirilgan hamda '
          'rasmiy muomalaga kiritiladigan yangi atamalar roʻyxati (2026)')

REQUIRED_KEYS = ('official', 'foreign', 'foreign_latin', 'origin', 'meaning', 'note')


def load_terms():
    try:
        with DATA_FILE.open(encoding='utf-8') as handle:
            terms = json.load(handle)
    except FileNotFoundError as exc:
        raise CommandError(f'Malumot fayli topilmadi: {DATA_FILE}') from exc
    except json.JSONDecodeError as exc:
        raise CommandError(f'JSON xato: {exc}') from exc
    if not isinstance(terms, list) or not terms:
        raise CommandError('Atamalar royxati bosh.')
    for index, term in enumerate(terms, start=1):
        missing = [key for key in REQUIRED_KEYS if not str(term.get(key, '')).strip()]
        if missing:
            raise CommandError(f'{index}-yozuvda maydonlar yoq: {", ".join(missing)}')
    return terms


class Command(BaseCommand):
    help = 'Harbiy soha atamalarini lugatga qoshadi; mavjud yozuvlarni almashtirmaydi.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--update', action='store_true',
            help='Mavjud atama yozuvlarini manbadagi matn bilan yangilaydi.',
        )

    def handle(self, *args, **options):
        terms = load_terms()
        created = updated = skipped = 0
        for term in terms:
            defaults = {
                'meaning': term['meaning'],
                'example': '',
                'source': SOURCE,
                'status': 'official',
                'published': True,
                'provenance': {
                    'verification': 'official_list',
                    'source_document': 'Harbiy atamalar roʻyxati, 2026 (PDF)',
                    'foreign_term': term['foreign'],
                    'foreign_term_latin': term['foreign_latin'],
                    'origin_language': term['origin'],
                    'term_status': 'rasmiy muomalaga kiritilayotgan',
                    'category': 'Harbiy atama',
                    'note': term['note'],
                },
            }
            entry = WordEntry.objects.filter(word=term['official']).first()
            if entry is None:
                WordEntry.objects.create(word=term['official'], **defaults)
                created += 1
            elif options['update']:
                for field, value in defaults.items():
                    setattr(entry, field, value)
                entry.save()
                updated += 1
            else:
                skipped += 1

        summary = (f'Harbiy atamalar: {created} yangi, {updated} yangilangan, '
                   f'{skipped} o\'zgarmagan.')
        self.stdout.write(self.style.SUCCESS(summary))
