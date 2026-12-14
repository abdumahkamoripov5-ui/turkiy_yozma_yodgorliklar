"""Initialize the external database once without overwriting existing content."""
import os

from django.conf import settings
from django.core.management import BaseCommand, call_command
from django.db import transaction


class Command(BaseCommand):
    help = 'Migrate, create the shared cache table, and import local content into an empty corpus.'

    def handle(self, *args, **options):
        call_command('migrate', interactive=False)
        call_command('createcachetable')
        from korpus.models import Monument, Book, WordEntry, MediaLesson, WordPoll, SiteSettings
        fixture = settings.BASE_DIR.parent / 'deploy-data' / 'corpus.json'
        if any(model.objects.exists() for model in (Monument, Book, WordEntry, MediaLesson, WordPoll, SiteSettings)):
            self.stdout.write('Existing content detected; import skipped without overwriting records.')
        elif fixture.exists():
            with transaction.atomic():
                call_command('loaddata', str(fixture))
            self.stdout.write('Local corpus content imported successfully.')
        else:
            self.stdout.write('No transfer fixture; schema and cache are ready.')
        call_command('seed_scholarly_corpus', archive_samples=True, quarantine_unsourced=True)
        call_command('seed_military_terms')
        # Tashqi manbalar registri va diakritikaga sezgir bo'lmagan qidiruv kalitlari
        call_command('seed_corpus_sources')
        call_command('rebuild_search_fold')
        # Ixtiyoriy: bir martalik TDK sinxronizatsiyasi (probelli so'zlar ro'yxati)
        tdk_terms = os.environ.get('VERCEL_SYNC_TDK_WORDS', '').split()
        if tdk_terms:
            try:
                call_command('sync_tdk_lexicon', *tdk_terms, publish=True, delay=1.0)
            except Exception as exc:  # tarmoq xatosi deploy'ni to'xtatmasin
                self.stderr.write(f'TDK sinxronizatsiyasi bajarilmadi: {exc}')
        from django.contrib.auth import get_user_model
        User = get_user_model()
        password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
        if password and not User.objects.filter(is_superuser=True, is_active=True).exists():
            username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'meros_admin')
            if User.objects.filter(username=username).exists():
                self.stdout.write('Admin username already exists; credentials unchanged.')
            else:
                User.objects.create_superuser(username=username, password=password)
                self.stdout.write('Initial administrator created; password is not logged.')
