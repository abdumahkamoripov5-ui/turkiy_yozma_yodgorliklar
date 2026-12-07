"""Ma'lumotlar bazasidagi o'zbekcha matnlarda oʻ/gʻ apostrofini yangi alifbo belgisiga (ʻ, U+02BB) o'tkazadi.

Ishlatish:
  python manage.py normalize_uz_apostrophes            # faqat hisob (hech narsa yozilmaydi)
  python manage.py normalize_uz_apostrophes --apply    # o'zgarishlarni saqlaydi

Manba transkripsiyalari (asl yozuv, transliteratsiya, MonumentLine) va yodgorlik nomining asl shakli
tegilmaydi: ular ilmiy manba matni.
"""
import re

from django.core.management.base import BaseCommand
from django.db import transaction

from korpus.models import Monument, SiteSettings
from korpus.mvp_models import WordEntry
from korpus.translation_models import InterfaceTranslation

PAT = re.compile(r"(?<![A-Za-z])([A-Za-z]*?)([OoGg])['‘’`ʼʻ](?=[A-Za-z])")

TARGETS = [
    (Monument, ['title', 'location', 'language', 'description', 'significance', 'image_credit'], None),
    (WordEntry, ['word', 'pronunciation', 'meaning', 'example'], None),
    (SiteSettings, ['site_title', 'site_subtitle', 'about_text'], None),
    (InterfaceTranslation, ['source_text', 'translated_text'], {'language': 'uz'}),
]


def normalize(text):
    """Apostrofni ketma-ket o'tishlarda to'liq almashtiradi (o'g'il kabi juftliklar uchun)."""
    if not text:
        return text
    previous = None
    while previous != text:
        previous = text
        text = PAT.sub(lambda m: m.group(1) + m.group(2) + 'ʻ', text)
    return text


class Command(BaseCommand):
    help = "O'zbekcha matnlardagi oʻ/gʻ apostroflarini yangi alifbo belgisiga o'tkazadi"

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true', help="O'zgarishlarni bazaga yozish")

    def handle(self, *args, **options):
        apply = options['apply']
        total = 0
        with transaction.atomic():
            for model, fields, extra in TARGETS:
                queryset = model.objects.filter(**extra) if extra else model.objects.all()
                changed_rows = 0
                for obj in queryset.iterator():
                    update = []
                    for field in fields:
                        value = getattr(obj, field)
                        if isinstance(value, str):
                            new = normalize(value)
                            if new != value:
                                setattr(obj, field, new)
                                update.append(field)
                    if update:
                        changed_rows += 1
                        if apply:
                            obj.save(update_fields=update)
                total += changed_rows
                self.stdout.write(f"{model.__name__}: {changed_rows} ta yozuv {'yangilandi' if apply else 'oʻzgaradi (hisob)'}")
            if not apply:
                transaction.set_rollback(True)
        mode = 'saqlandi' if apply else "hisob (saqlanmadi — --apply bilan ishga tushiring)"
        self.stdout.write(self.style.SUCCESS(f"Jami {total} ta yozuv — {mode}"))
