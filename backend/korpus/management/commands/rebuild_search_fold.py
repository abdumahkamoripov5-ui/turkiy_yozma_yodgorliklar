"""Normalizatsiya qoidalari oʻzgarganda `WordEntry.search_fold` ni qayta quradi."""
from django.core.management.base import BaseCommand

from korpus.models import WordEntry
from korpus.normalization import fold_text


class Command(BaseCommand):
    help = 'Barcha lugʻat yozuvlarining qidiruv kalitini (search_fold) qayta hisoblaydi.'

    def handle(self, *args, **options):
        total = 0
        batch = []
        for entry in WordEntry.objects.all().only('id', 'word', 'meaning', 'example').iterator(chunk_size=500):
            entry.search_fold = fold_text(f'{entry.word} {entry.meaning} {entry.example}')[:500]
            batch.append(entry)
            if len(batch) >= 500:
                WordEntry.objects.bulk_update(batch, ['search_fold'])
                total += len(batch)
                batch = []
        if batch:
            WordEntry.objects.bulk_update(batch, ['search_fold'])
            total += len(batch)
        self.stdout.write(self.style.SUCCESS(f'{total} yozuvning qidiruv kaliti yangilandi.'))
