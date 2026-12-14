"""Tashkilotlarning rasmiy JSON/CSV lugʻat eksportlarini import qiladi.

Misol::

    python manage.py seed_corpus_sources
    python manage.py import_corpus_lexicon --source turk-akademisi \
        --path eksport.json --publish

JSON: massiv yoki {"entries": [...]}; har bir yozuvda kamida ``word`` va
``meaning`` boʻlishi kerak. CSV ustunlari: word, meaning, example, pronunciation,
language, id.
"""
from django.core.management.base import BaseCommand, CommandError

from korpus.integrations.importer import (
    ImportFormatError, import_records, load_records, normalize_record,
)
from korpus.models import CorpusSource


class Command(BaseCommand):
    help = 'Rasmiy fayl eksportini (JSON/CSV) tashqi manba nomi bilan import qiladi.'

    def add_arguments(self, parser):
        parser.add_argument('--source', required=True, help='CorpusSource slug.')
        parser.add_argument('--path', required=True, help='JSON yoki CSV fayl.')
        parser.add_argument('--format', choices=['json', 'csv'], help='Fayl formati.')
        parser.add_argument('--language', default='', help='Til kodi (yozuvda boʻlmasa).')
        parser.add_argument('--publish', action='store_true',
                            help='Import qilingan yozuvlarni darhol nashr qilish.')
        parser.add_argument('--dry-run', action='store_true',
                            help='Faqat tekshirish: bazaga yozmaydi.')

    def handle(self, *args, **options):
        try:
            source = CorpusSource.objects.get(slug=options['source'])
        except CorpusSource.DoesNotExist as exc:
            raise CommandError(
                f'Manba topilmadi: {options["source"]}. '
                'Avval "manage.py seed_corpus_sources" ni ishga tushiring.') from exc

        try:
            records = load_records(options['path'], fmt=options.get('format'))
        except ImportFormatError as exc:
            raise CommandError(str(exc)) from exc

        if options['dry_run']:
            valid = invalid = 0
            for record in records:
                try:
                    normalize_record(record, default_language=options['language'])
                    valid += 1
                except ImportFormatError:
                    invalid += 1
            self.stdout.write(f'Dry-run: {valid} yaroqli, {invalid} xato yozuv; bazaga yozilmadi.')
            return

        stats = import_records(records, source, publish=options['publish'],
                               default_language=options['language'])
        self.stdout.write(self.style.SUCCESS(
            f'{source.name}: {stats["created"]} yangi, {stats["updated"]} yangilangan, '
            f'{stats["skipped"]} oʻtkazib yuborilgan, jami {stats["total"]}.'))
        for error in stats['errors'][:10]:
            self.stderr.write(f'  ! {error}')
