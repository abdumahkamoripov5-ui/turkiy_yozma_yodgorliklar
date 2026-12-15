"""Lessons for adults: the audience choice exists and the public filter separates it."""
from django.test import TestCase
from rest_framework.test import APIClient

from .mvp_models import MediaLesson


class AdultLessonAudienceTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.child = MediaLesson.objects.create(title='Bolalar darsi', description='x', audience='children',
                                                published=True)
        self.adult = MediaLesson.objects.create(title='Kattalar darsi', description='x', audience='adult',
                                                published=True)
        self.hidden = MediaLesson.objects.create(title='Qoralama kattalar', description='x', audience='adult',
                                                 published=False)

    def test_adult_is_a_valid_audience_choice(self):
        self.assertIn('adult', dict(MediaLesson._meta.get_field('audience').choices))

    def test_audience_filter_returns_only_published_adult_lessons(self):
        response = self.client.get('/api/v2/lessons/', {'audience': 'adult'})
        self.assertEqual(response.status_code, 200)
        titles = [row['title'] for row in response.data['results']]
        self.assertEqual(titles, ['Kattalar darsi'])

    def test_children_filter_excludes_adult_lessons(self):
        response = self.client.get('/api/v2/lessons/', {'audience': 'children'})
        titles = [row['title'] for row in response.data['results']]
        self.assertEqual(titles, ['Bolalar darsi'])
