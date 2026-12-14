from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from korpus.models import WordEntry


class MilitaryTermsSeedTests(TestCase):
    def test_seed_creates_thirty_terms_and_is_idempotent(self):
        call_command('seed_military_terms', verbosity=0)
        official = WordEntry.objects.filter(status='official')
        self.assertEqual(official.count(), 30)
        self.assertEqual(official.filter(published=True).count(), 30)

        call_command('seed_military_terms', verbosity=0)
        self.assertEqual(WordEntry.objects.filter(status='official').count(), 30)

        zarband = WordEntry.objects.get(word='Zarband')
        self.assertEqual(zarband.provenance['foreign_term'], 'Аксельбант')
        self.assertEqual(zarband.provenance['verification'], 'official_list')
        self.assertIn('yelkaga', zarband.meaning)

    def test_seeded_meanings_use_standard_uzbek_orthography(self):
        call_command('seed_military_terms', verbosity=0)
        self.assertFalse(WordEntry.objects.filter(meaning__regex='[öşçğü]').exists())
        self.assertFalse(WordEntry.objects.filter(word__regex='[öşçğü]').exists())

    def test_update_flag_refreshes_existing_entry(self):
        call_command('seed_military_terms', verbosity=0)
        entry = WordEntry.objects.get(word='Zarband')
        entry.meaning = 'eski matn'
        entry.save()
        call_command('seed_military_terms', '--update', verbosity=0)
        entry.refresh_from_db()
        self.assertIn('yelkaga', entry.meaning)

    def test_api_returns_only_official_terms_when_filtered(self):
        call_command('seed_military_terms', verbosity=0)
        user = get_user_model().objects.create_user('military_reader', password='test-parol-123')
        client = APIClient()
        client.force_authenticate(user)
        response = client.get('/api/v2/words/?status=official&page_size=100')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 30)
        self.assertTrue(all(item['status'] == 'official' for item in response.data['results']))

    def test_api_search_finds_term_case_insensitively(self):
        call_command('seed_military_terms', verbosity=0)
        user = get_user_model().objects.create_user('military_searcher', password='test-parol-123')
        client = APIClient()
        client.force_authenticate(user)
        response = client.get('/api/v2/words/?search=zarband')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['word'], 'Zarband')
