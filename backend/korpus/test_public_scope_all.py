"""Published monuments outside VII–VIII centuries appear in the catalogue (scope=all),
while the core corpus filter (scope=core) keeps them out."""
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Monument


class PublicMonumentScopeTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.outside = Monument.objects.create(title='Admin qoshgan 1200-yil yodgorligi', year=1200,
            location='Test', script='koktürk', category='bitiglar', status='Chop etilgan',
            description='Yodgorlik VII–VIII asr doirasidan tashqarida.')

    def tearDown(self):
        self.outside.delete()

    def test_scope_all_lists_published_monument_outside_core_period(self):
        response = self.client.get('/api/v2/monuments/', {'scope': 'all', 'search': 'Admin qoshgan'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

    def test_default_request_without_scope_also_lists_it(self):
        response = self.client.get('/api/v2/monuments/', {'search': 'Admin qoshgan'})
        self.assertEqual(response.data['count'], 1)

    def test_core_scope_still_excludes_it(self):
        response = self.client.get('/api/v2/monuments/', {'scope': 'core', 'search': 'Admin qoshgan'})
        self.assertEqual(response.data['count'], 0)

    def test_detail_is_reachable_with_scope_all(self):
        response = self.client.get(f'/api/v2/monuments/{self.outside.pk}/', {'scope': 'all', 'noview': 1})
        self.assertEqual(response.status_code, 200)

    def test_draft_monument_stays_hidden_from_public(self):
        Monument.objects.filter(pk=self.outside.pk).update(status='Qoralama')
        response = self.client.get('/api/v2/monuments/', {'scope': 'all', 'search': 'Admin qoshgan'})
        self.assertEqual(response.data['count'], 0)
