"""Bulk publish/unpublish admin actions for monuments and dictionary words."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Monument, WordEntry


class BulkPublishActionTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin_user = User.objects.create_superuser('action-admin', 'a@example.test', 'pw-action-admin-1')
        self.client.force_login(self.admin_user)
        self.monument = Monument.objects.create(title='Bulk action record', year=701, location='Test',
            script='koktürk', category='bitiglar', status='Qoralama', description='Temporary record for bulk actions.')
        self.with_source = WordEntry.objects.create(word='bulkwithsource', meaning='Ma’nosi bor',
            source='Test manba', published=False)
        self.without_source = WordEntry.objects.create(word='bulknosource', meaning='Ma’nosi bor',
            source='', published=False)

    def tearDown(self):
        self.monument.delete()
        WordEntry.objects.filter(pk__in=[self.with_source.pk, self.without_source.pk]).delete()

    def _run(self, model, action, pks):
        url = reverse(f'admin:korpus_{model._meta.model_name}_changelist')
        return self.client.post(url, {'action': action, '_selected_action': [str(p) for p in pks]}, follow=True)

    def test_publish_monument_action_changes_status_and_unpublish_reverts(self):
        self._run(Monument, 'publish_monuments', [self.monument.pk])
        self.monument.refresh_from_db()
        self.assertEqual(self.monument.status, 'Chop etilgan')

        self._run(Monument, 'unpublish_monuments', [self.monument.pk])
        self.monument.refresh_from_db()
        self.assertEqual(self.monument.status, 'Qoralama')

    def test_publish_words_requires_source_and_meaning(self):
        response = self._run(WordEntry, 'publish_words', [self.with_source.pk, self.without_source.pk])
        self.with_source.refresh_from_db()
        self.without_source.refresh_from_db()
        self.assertTrue(self.with_source.published)
        self.assertFalse(self.without_source.published)
        self.assertContains(response, 'bulknosource')

    def test_unpublish_words_hides_published_entries(self):
        WordEntry.objects.filter(pk=self.with_source.pk).update(published=True)
        self._run(WordEntry, 'unpublish_words', [self.with_source.pk])
        self.with_source.refresh_from_db()
        self.assertFalse(self.with_source.published)

    def test_non_staff_cannot_run_bulk_publish(self):
        user = get_user_model().objects.create_user('plain-reader', 'r@example.test', 'pw-plain-reader-1')
        self.client.force_login(user)
        self._run(Monument, 'publish_monuments', [self.monument.pk])
        self.monument.refresh_from_db()
        self.assertEqual(self.monument.status, 'Qoralama')
