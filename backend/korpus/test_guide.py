from django.test import SimpleTestCase, Client


class GuideRouteTests(SimpleTestCase):
    """Ovozli qoʻllanma sahifasi va audio fayllari SPA'ga tushmasdan toʻgʻridan-toʻgʻri berilishi kerak."""

    def setUp(self):
        self.client = Client()

    def test_guide_page_is_served_as_static_html(self):
        response = self.client.get('/app/qollanma/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/html', response['Content-Type'])
        self.assertIn('Foydalanish qoʻllanmasi', b''.join(response.streaming_content).decode('utf-8'))

    def test_guide_audio_is_served_as_wav(self):
        response = self.client.get('/app/qollanma/audio/01-kirish.wav')
        self.assertEqual(response.status_code, 200)
        self.assertIn('audio/', response['Content-Type'])
        self.assertNotIn(b'<!doctype', b''.join(response.streaming_content)[:20].lower())
