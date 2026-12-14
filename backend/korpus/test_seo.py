"""TZ 6-bo'lim: sitemap, robots va OpenAPI tavsifi."""
import json

from django.test import TestCase

from korpus.models import Monument


class SeoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.published = Monument.objects.create(
            title='Kultegin bitiktoshi', description='Sinov', year=732, location='Moʻgʻuliston',
            script='koktürk', category='bitiglar', status='Chop etilgan',
        )
        cls.draft = Monument.objects.create(
            title='Qoralama yodgorlik', description='Sinov', year=733, location='Test',
            script='koktürk', category='bitiglar', status='Qoralama',
        )

    def test_sitemap_lists_static_pages_and_published_records_only(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        self.assertIn('application/xml', response['Content-Type'])
        body = response.content.decode()
        self.assertIn('/app/', body)
        self.assertIn(f'/app/monuments/{self.published.pk}/', body)
        self.assertNotIn(f'/app/monuments/{self.draft.pk}/', body)
        self.assertIn('<urlset', body)

    def test_robots_points_to_sitemap_and_blocks_private_areas(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn('Sitemap: http://testserver/sitemap.xml', body)
        self.assertIn('Disallow: /django-admin/', body)
        self.assertIn('Disallow: /api/', body)

    def test_openapi_schema_is_valid_json(self):
        response = self.client.get('/api/schema/', HTTP_ACCEPT='application/json')
        self.assertEqual(response.status_code, 200)
        schema = json.loads(response.content)
        self.assertEqual(schema['openapi'][:3], '3.0')
        self.assertIn('/api/v2/search/', schema['paths'])
        self.assertIn('/api/v2/monuments/', schema['paths'])
