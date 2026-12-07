import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from .models import MonumentSubmission
from .tests import _png_bytes, _submission_payload

MB = 1024 * 1024


@override_settings(ADMIN_EMAIL='', EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class SubmissionUploadLimitTests(TestCase):
    """Hajm chegaralari: juda katta fayl aniq 400 bilan rad etilishi, chegara ichidagisi qabul qilinishi."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        cache.clear()
        self.api = APIClient()
        self.api.force_authenticate(User.objects.create_user('uploader'))

    def _submit(self, **files):
        data = _submission_payload()
        data.update(files)
        return self.api.post('/api/v2/submit/', data, format='multipart')

    def test_image_over_limit_is_rejected_with_size_message(self):
        big = SimpleUploadedFile('big.png', _png_bytes() + bytes(21 * MB), 'image/png')
        r = self._submit(image_file=big)
        self.assertEqual(r.status_code, 400)
        self.assertIn('hajmi', r.data['error'])
        self.assertEqual(MonumentSubmission.objects.count(), 0)

    def test_document_over_limit_is_rejected_with_size_message(self):
        big = SimpleUploadedFile('big.pdf', b'%PDF-1.4\n' + bytes(101 * MB), 'application/pdf')
        r = self._submit(document=big)
        self.assertEqual(r.status_code, 400)
        self.assertIn('hajmi', r.data['error'])
        self.assertEqual(MonumentSubmission.objects.count(), 0)

    def test_document_within_limit_is_accepted(self):
        # 40 MB — chegara (100 MB) ichida; saqlanishi kerak
        ok = SimpleUploadedFile('ok.pdf', b'%PDF-1.4\n' + bytes(40 * MB) + b'\n%%EOF', 'application/pdf')
        r = self._submit(document=ok)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(MonumentSubmission.objects.count(), 1)
