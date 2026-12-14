from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from korpus.models import Book, MediaLesson, Monument, ResearchWork, WordEntry


class PublicAccessTests(TestCase):
    def test_guest_can_read_published_dictionary(self):
        WordEntry.objects.create(word='Bodun', meaning='Xalq, el', published=True)
        response = APIClient().get('/api/v2/words/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)

    def test_guest_cannot_see_unpublished_words(self):
        WordEntry.objects.create(word='Yashirin', meaning='Qoralama', published=False)
        response = APIClient().get('/api/v2/words/')
        self.assertEqual(response.data['count'], 0)


class UnifiedSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user('search-author', password='test-parol-123')
        cls.monument = Monument.objects.create(
            title='Kultegin bitiktoshi', description='Bodun va qagʻan haqida bitik',
            year=732, location='Moʻgʻuliston', script='runik', category='tarixiy',
            status='Chop etilgan',
        )
        cls.draft_monument = Monument.objects.create(
            title='Kultegin qoralamasi', description='Bodun qoralamada',
            year=732, location='Moʻgʻuliston', script='runik', category='tarixiy',
            status='Qoralama',
        )
        cls.word = WordEntry.objects.create(word='Bodun', meaning='Xalq, el', published=True)
        cls.book = Book.objects.create(
            title='Bodun kitobi', author='Muallif', description='Bodun haqida kitob',
            published=True,
        )
        cls.lesson = MediaLesson.objects.create(
            title='Bodun darsi', description='Bolalar uchun bodun darsi',
            audience='children', published=True,
        )
        cls.work = ResearchWork.objects.create(
            title='Bodun tadqiqoti', author='Tadqiqotchi', abstract='Bodun atamasi tahlili',
            submitted_by=cls.user, status='approved',
        )
        cls.pending_work = ResearchWork.objects.create(
            title='Bodun qoralamasi', author='Tadqiqotchi', abstract='Nashrga chiqmagan',
            submitted_by=cls.user, status='pending',
        )

    def test_guest_searches_every_material_type(self):
        response = APIClient().get('/api/v2/search/', {'q': 'bodun'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 5)
        self.assertEqual(response.data['groups'], {
            'monument': 1, 'word': 1, 'book': 1, 'lesson': 1, 'work': 1,
        })
        types = {item['type'] for item in response.data['results']}
        self.assertEqual(types, {'monument', 'word', 'book', 'lesson', 'work'})

    def test_unpublished_material_is_never_returned(self):
        response = APIClient().get('/api/v2/search/', {'q': 'qoralama'})
        titles = [item['title'] for item in response.data['results']]
        self.assertNotIn('Kultegin qoralamasi', titles)
        self.assertNotIn('Bodun qoralamasi', titles)

    def test_apostrophe_variants_match(self):
        WordEntry.objects.create(word="Oʻgʻil", meaning='Farzand', published=True)
        for query in ("o'g'il", 'oʻgʻil', 'o‘g‘il'):
            response = APIClient().get('/api/v2/search/', {'q': query})
            self.assertEqual(response.status_code, 200, query)
            self.assertTrue(any(item['title'] == 'Oʻgʻil' for item in response.data['results']), query)

    def test_type_filter_limits_results(self):
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'type': 'book'})
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['type'], 'book')

    def test_empty_query_returns_empty_payload(self):
        response = APIClient().get('/api/v2/search/', {'q': '   '})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 0)
        self.assertEqual(response.data['results'], [])

    def test_year_filter_applies_to_monuments(self):
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'year_min': 800})
        self.assertEqual(response.data['groups']['monument'], 0)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'year_max': 800})
        self.assertEqual(response.data['groups']['monument'], 1)

    def test_results_are_paginated(self):
        for index in range(5):
            WordEntry.objects.create(word=f'bodun{index}', meaning='Sinov', published=True)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'page_size': 2})
        self.assertEqual(response.status_code, 200)
        total = response.data['count']
        self.assertGreaterEqual(total, 6)
        self.assertEqual(response.data['pages'], (total + 1) // 2)
        self.assertEqual(len(response.data['results']), 2)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'page_size': 2, 'page': 3})
        self.assertEqual(len(response.data['results']), 2)
        self.assertEqual(response.data['page'], 3)

    def test_language_script_and_topic_filters(self):
        Monument.objects.create(
            title='Bodun arab yozuvi', description='Bodun haqida', year=1000,
            location='Boshqa joy', script='arab', category='diniy', language='Arab tili',
            status='Chop etilgan',
        )
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'script': 'arab', 'type': 'monument'})
        self.assertEqual(response.data['groups']['monument'], 1)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'script': 'runik'})
        self.assertEqual(response.data['groups']['monument'], 1)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'topic': 'diniy'})
        self.assertEqual(response.data['groups']['monument'], 1)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'language': 'Arab tili'})
        self.assertEqual(response.data['groups']['monument'], 1)

    def test_sort_title_orders_each_group(self):
        Book.objects.create(title='Zebun kitobi', author='Muallif', description='Bodun',
                            published=True)
        response = APIClient().get('/api/v2/search/', {'q': 'bodun', 'type': 'book', 'sort': 'title'})
        titles = [item['title'] for item in response.data['results']]
        self.assertEqual(titles, ['Bodun kitobi', 'Zebun kitobi'])

    def test_facets_are_returned_for_filter_links(self):
        response = APIClient().get('/api/v2/search/', {'q': 'bodun'})
        self.assertIn('scripts', response.data['facets'])
        self.assertIn('topics', response.data['facets'])
