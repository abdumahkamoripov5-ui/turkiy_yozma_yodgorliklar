"""Smoke checks: every public page and API route answers 200 (or the expected auth status)."""
from datetime import timedelta
from io import BytesIO
import xml.etree.ElementTree as ET
import zipfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .mvp_admin import PollAdmin
from .mvp_models import WordPoll, PollOption
from .social_card import render_poll_card

SPA_ROUTES = [
    '/app/', '/app/guide', '/app/quality', '/app/explore', '/app/monuments', '/app/words',
    '/app/saved', '/app/polls', '/app/sources', '/app/tools', '/app/timeline', '/app/map',
    '/app/scripts', '/app/stats', '/app/concordance', '/app/corpus', '/app/morphology',
    '/app/compare', '/app/bibliography', '/app/glossary', '/app/recommended-words',
    '/app/frequent-words', '/app/submit', '/app/about', '/app/login',
]

# (url, anonymous_status, authenticated_status)
# TZ: open reading without an account. Member-only tools still answer 401.
API_ROUTES = [
    ('/api/v2/health/', 200, 200),
    ('/api/v2/settings/', 200, 200),
    ('/api/v2/translations/uz/', 200, 200),
    ('/api/v2/search/?q=a', 200, 200),
    ('/api/v2/monuments/', 200, 200),
    ('/api/v2/monuments/featured/', 200, 200),
    ('/api/v2/monuments/stats/', 200, 200),
    ('/api/v2/words/', 200, 200),
    ('/api/v2/books/', 200, 200),
    ('/api/v2/lessons/', 200, 200),
    ('/api/v2/research/', 200, 200),
    ('/api/v2/polls/', 200, 200),
    ('/api/v2/sources/', 200, 200),
    ('/api/v2/export/?format=json', 401, 200),
    ('/api/v2/workspace/items/', 401, 200),
    ('/api/v2/research/options/', 401, 200),
    ('/api/v2/research/quality/', 401, 200),
    ('/api/v2/research/frequency/?q=a', 401, 200),
    ('/api/v2/research/search/?q=a', 401, 200),
    ('/api/v2/research/morphology/?q=a', 401, 200),
    ('/api/v2/research/collocations/?q=a', 401, 200),
    ('/api/v2/research/variants/?monument=1', 401, 404),  # no monument seeded in the test DB
    ('/api/v2/research/export/', 401, 200),
    ('/api/v2/workspace/export/', 401, 200),
]


class SiteSmokeTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client_api = APIClient()
        self.user = get_user_model().objects.create_user('smoke_reader', password='a-safe-test-pass-9462')
        self.poll = WordPoll.objects.create(title='Sinov tanlovi', context='Kontekst', published=True,
            starts_at=timezone.now() - timedelta(days=1), ends_at=timezone.now() + timedelta(days=2))
        PollOption.objects.create(poll=self.poll, word='Birinchi', explanation='Izoh ' * 30, source='Manba')

    def test_spa_routes_return_200(self):
        for route in SPA_ROUTES:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)

    def test_unknown_spa_route_falls_back_to_app_shell(self):
        self.assertEqual(self.client.get('/app/does-not-exist').status_code, 200)

    def test_api_routes_anonymous_and_authenticated(self):
        for url, anonymous_status, authenticated_status in API_ROUTES:
            # A fresh client per request, so one failing subtest cannot leak login state into the next.
            with self.subTest(url=url, auth='anonymous'):
                response = APIClient().get(url)
                self.assertEqual(response.status_code, anonymous_status)
            with self.subTest(url=url, auth='user'):
                client = APIClient()
                client.force_authenticate(self.user)
                response = client.get(url)
                self.assertEqual(response.status_code, authenticated_status, response.content[:300])


    def test_public_poll_and_word_detail_routes(self):
        self.client_api.force_authenticate(self.user)
        self.assertEqual(self.client_api.get(f'/api/v2/polls/{self.poll.pk}/').status_code, 200)
        self.assertEqual(self.client_api.get('/api/v2/words/999999/').status_code, 404)

    def test_social_card_is_valid_svg_with_escaped_text(self):
        self.poll.title = 'A & B <script>'
        self.poll.save()
        svg = render_poll_card(self.poll)
        root = ET.fromstring(svg)  # raises if malformed
        self.assertTrue(root.tag.endswith('svg'))
        self.assertNotIn('<script>', svg)
        self.assertIn('A &amp; B', svg)

    def test_social_card_admin_action_returns_svg_for_single_poll(self):
        admin_site = PollAdmin(WordPoll, None)
        response = admin_site.social_cards(_FakeRequest(), WordPoll.objects.filter(pk=self.poll.pk))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/svg+xml; charset=utf-8')
        ET.fromstring(response.content)

    def test_social_card_admin_action_returns_zip_for_many_polls(self):
        other = WordPoll.objects.create(title='Ikkinchi', context='K', published=True,
            starts_at=timezone.now(), ends_at=timezone.now() + timedelta(days=1))
        admin_site = PollAdmin(WordPoll, None)
        response = admin_site.social_cards(_FakeRequest(), WordPoll.objects.filter(pk__in=[self.poll.pk, other.pk]))
        self.assertEqual(response['Content-Type'], 'application/zip')
        with zipfile.ZipFile(BytesIO(response.content)) as archive:
            self.assertEqual(len(archive.namelist()), 2)


class _FakeRequest:
    """Minimal stand-in: the social_cards action does not read the request."""
    _messages = []
