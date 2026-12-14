"""TDK Güncel Türkçe Sözlük dan lugʻat yozuvlarini sinxronlaydi.

Misol::

    python manage.py sync_tdk_lexicon merhaba kitap gök --publish
    python manage.py sync_tdk_lexicon --file sozlar.txt --limit 50 --delay 1.5
"""
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from korpus.integrations.http import RateLimiter
from korpus.integrations.tdk import sync_terms
from korpus.models import CorpusSource

DEFAULT_TERMS = [
    'merhaba', 'kitap', 'su', 'ateş', 'gök', 'yer', 'yurt', 'halk', 'tanrı',
    'yazıt', 'kağan', 'han', 'boy', 'ordu', 'devlet', 'töre', 'kurultay',
    'bitik', 'bengü', 'ög', 'alp', 'erdem', 'bilge', 'kut', 'şad', 'tarkan',
    'bozkurt', 'demir', 'dağ', 'ırmak', 'güneş', 'ay', 'yıldız', 'kış', 'yaz',
]


class Command(BaseCommand):
    help = 'TDK ommaviy endpointidan soʻzlarni olib, lugʻatga manba bilan yozadi.'

    def add_arguments(self, parser):
        parser.add_argument('terms', nargs='*', help='Sinxronlanadigan soʻzlar.')
        parser.add_argument('--file', help='Har satrda bitta soʻz boʻlgan fayl.')
        parser.add_argument('--limit', type=int, default=0, help='Maksimal soʻz soni.')
        parser.add_argument('--delay', type=float, default=1.0,
                            help='Soʻrovlar orasidagi pauza (sekund).')
        parser.add_argument('--timeout', type=int, default=15, help='HTTP timeout (sekund).')
        parser.add_argument('--source', default='tdk-gts', help='CorpusSource slug.')
        parser.add_argument('--publish', action='store_true',
                            help='Import qilingan yozuvlarni darhol nashr qilish.')
        parser.add_argument('--dry-run', action='store_true',
                            help='Tarmoqqa chiqmasdan soʻzlar roʻyxatini koʻrsatish.')

    def handle(self, *args, **options):
        terms = list(options['terms'])
        if options.get('file'):
            path = Path(options['file'])
            if not path.exists():
                raise CommandError(f'Fayl topilmadi: {path}')
            terms.extend(line.strip() for line in path.read_text(encoding='utf-8-sig').splitlines())
        if not terms:
            terms = list(DEFAULT_TERMS)

        terms = [term for term in dict.fromkeys(terms) if term]
        if options['limit'] and options['limit'] > 0:
            terms = terms[:options['limit']]
        if not terms:
            raise CommandError('Sinxronlash uchun soʻz berilmadi.')

        if options['dry_run']:
            self.stdout.write(f'Dry-run: {len(terms)} soʻz → ' + ', '.join(terms[:20]))
            return

        try:
            source = CorpusSource.objects.get(slug=options['source'])
        except CorpusSource.DoesNotExist as exc:
            raise CommandError(
                f'Manba topilmadi: {options["source"]}. '
                'Avval "manage.py seed_corpus_sources" ni ishga tushiring.') from exc

        stats = sync_terms(
            terms,
            source=source,
            publish=options['publish'],
            rate_limiter=RateLimiter(options['delay']),
            timeout=options['timeout'],
        )

        self.stdout.write(self.style.SUCCESS(
            f'TDK: {stats["requested"]} soʻrov, {stats["created"]} yangi, '
            f'{stats["updated"]} yangilangan, {stats["skipped"]} topilmadi, '
            f'{len(stats["errors"])} xatolik.'))
        for error in stats['errors'][:10]:
            self.stderr.write(f'  ! {error}')
        if stats['errors']:
            raise CommandError('Baʼzi soʻzlar olinmadi; yuqoridagi xatoliklarni tekshiring.')
