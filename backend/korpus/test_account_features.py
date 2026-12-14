"""F08 — shaxsiy kabinet, obunalar, bildirishnomalar va oʻqish jarayoni."""
import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core import signing
from django.test import TestCase
from rest_framework.test import APIClient

from korpus.models import AccountProfile, LearningProgress, Notification, Subscription


class AccountFeatureTests(TestCase):
    def setUp(self):
        cache.clear()
        self.api = APIClient()
        self.user = get_user_model().objects.create_user(
            'reader', password='a-strong-password-7842', email='reader@example.com')
        self.other = get_user_model().objects.create_user(
            'other', password='a-strong-password-7842', email='other@example.com')

    def authenticate(self, user=None):
        self.api.force_authenticate(user or self.user)

    def test_account_requires_authentication(self):
        for method in ('get', 'patch'):
            response = getattr(self.api, method)('/api/v2/account/', {}, format='json')
            self.assertEqual(response.status_code, 401, method)

    def test_account_returns_profile_and_counters(self):
        self.authenticate()
        Notification.objects.create(user=self.user, title='Yangilik')
        LearningProgress.objects.create(user=self.user, kind='book', target='kultegin')
        Subscription.objects.create(user=self.user, kind='series', value='bitiglar')
        response = self.api.get('/api/v2/account/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['username'], 'reader')
        self.assertEqual(response.data['profile']['age_group'], 'adult')
        self.assertEqual(response.data['notifications_unread'], 1)
        self.assertEqual(response.data['progress_items'], 1)
        self.assertEqual(response.data['subscriptions'], 1)

    def test_account_patch_updates_profile(self):
        self.authenticate()
        response = self.api.patch('/api/v2/account/', {
            'age_group': 'teen', 'interests': ['tarix', 'til'], 'languages': ['uz', 'tr'],
        }, format='json')
        self.assertEqual(response.status_code, 200)
        profile = AccountProfile.objects.get(user=self.user)
        self.assertEqual(profile.age_group, 'teen')
        self.assertEqual(profile.interests, ['tarix', 'til'])

    def test_send_verification_email_marks_profile(self):
        self.authenticate()
        response = self.api.post('/api/v2/auth/verify-email/send/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['sent'])
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('reader@example.com', mail.outbox[0].to)
        self.assertIn('verify-email', mail.outbox[0].body)

    def test_send_verification_without_email_returns_false(self):
        user = get_user_model().objects.create_user('no-mail', password='a-strong-password-7842')
        self.authenticate(user)
        response = self.api.post('/api/v2/auth/verify-email/send/')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['sent'])
        self.assertEqual(len(mail.outbox), 0)

    def test_verify_email_token_confirms_profile(self):
        token = signing.dumps({'uid': self.user.pk}, salt='meros-email-verify')
        response = self.api.post('/api/v2/auth/verify-email/', {'token': token}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['verified'])
        self.assertTrue(AccountProfile.objects.get(user=self.user).email_verified)

    def test_verify_email_rejects_invalid_or_missing_token(self):
        self.assertEqual(self.api.post('/api/v2/auth/verify-email/', {}, format='json').status_code, 400)
        response = self.api.post('/api/v2/auth/verify-email/', {'token': 'buzilgan'}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_password_reset_request_is_private_and_sends_link(self):
        response = self.api.post('/api/v2/auth/password-reset/',
                                 {'email': 'reader@example.com'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['sent'])
        self.assertEqual(len(mail.outbox), 1)
        match = re.search(r'reset-password\?uid=([^&]+)&token=([^\s]+)', mail.outbox[0].body)
        self.assertIsNotNone(match)
        # Mavjud boʻlmagan pochta ham xuddi shunday javob beradi (hisob oshkor boʻlmaydi).
        response = self.api.post('/api/v2/auth/password-reset/',
                                 {'email': 'yoq@example.com'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_confirm_changes_password(self):
        self.api.post('/api/v2/auth/password-reset/', {'email': 'reader@example.com'}, format='json')
        match = re.search(r'reset-password\?uid=([^&]+)&token=([^\s]+)', mail.outbox[0].body)
        response = self.api.post('/api/v2/auth/password-reset/confirm/', {
            'uid': match.group(1), 'token': match.group(2),
            'password': 'yangi-kuchli-parol-9137',
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('yangi-kuchli-parol-9137'))

    def test_password_reset_rejects_bad_token(self):
        response = self.api.post('/api/v2/auth/password-reset/confirm/', {
            'uid': 'xato', 'token': 'xato', 'password': 'yangi-kuchli-parol-9137',
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_notifications_are_private_and_can_be_marked_read(self):
        mine = Notification.objects.create(user=self.user, title='Mening xabarim')
        Notification.objects.create(user=self.other, title='Boshqa xabar')
        self.authenticate()
        response = self.api.get('/api/v2/notifications/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['title'], 'Mening xabarim')
        self.assertFalse(response.data['results'][0]['read'])

        response = self.api.post(f'/api/v2/notifications/{mine.pk}/mark_read/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['read'])
        mine.refresh_from_db()
        self.assertIsNotNone(mine.read_at)

        self.api.post(f'/api/v2/notifications/{mine.pk}/mark_read/')
        self.assertEqual(
            Notification.objects.filter(user=self.user, read_at__isnull=True).count(), 0)

    def test_notifications_mark_all_read(self):
        for title in ('Bir', 'Ikki'):
            Notification.objects.create(user=self.user, title=title)
        Notification.objects.create(user=self.other, title='Boshqa')
        self.authenticate()
        response = self.api.post('/api/v2/notifications/mark_all_read/')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Notification.objects.filter(user=self.user, read_at__isnull=True).exists())
        self.assertTrue(
            Notification.objects.filter(user=self.other, read_at__isnull=True).exists())

    def test_subscriptions_are_scoped_to_user_and_unique(self):
        self.authenticate()
        response = self.api.post('/api/v2/subscriptions/',
                                 {'kind': 'series', 'value': 'bitiglar'}, format='json')
        self.assertEqual(response.status_code, 201)
        duplicate = self.api.post('/api/v2/subscriptions/',
                                  {'kind': 'series', 'value': 'bitiglar'}, format='json')
        self.assertEqual(duplicate.status_code, 400)
        Subscription.objects.create(user=self.other, kind='topic', value='runik')

        listing = self.api.get('/api/v2/subscriptions/')
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.data['count'], 1)
        self.assertEqual(listing.data['results'][0]['kind_label'], 'Serial')

        # Delete ham faqat oʻz obunasiga tegishli.
        foreign = Subscription.objects.get(user=self.other)
        self.assertEqual(self.api.delete(f'/api/v2/subscriptions/{foreign.pk}/').status_code, 404)
        own = Subscription.objects.get(user=self.user)
        self.assertEqual(self.api.delete(f'/api/v2/subscriptions/{own.pk}/').status_code, 204)

    def test_progress_upserts_and_filters_by_kind(self):
        self.authenticate()
        payload = {'kind': 'book', 'target': 'kultegin', 'position': {'line': 3}, 'completed': False}
        response = self.api.post('/api/v2/progress/', payload, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['kind_label'], 'Kitob')

        payload.update(position={'line': 9}, completed=True)
        again = self.api.post('/api/v2/progress/', payload, format='json')
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.data['id'], response.data['id'])
        self.assertEqual(LearningProgress.objects.filter(user=self.user).count(), 1)
        self.assertEqual(LearningProgress.objects.get(user=self.user).position, {'line': 9})

        LearningProgress.objects.create(user=self.user, kind='lesson', target='dars-1')
        LearningProgress.objects.create(user=self.other, kind='book', target='boshqa')
        listing = self.api.get('/api/v2/progress/?kind=lesson')
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.data['count'], 1)
        self.assertEqual(listing.data['results'][0]['target'], 'dars-1')

    def test_progress_requires_authentication(self):
        self.assertEqual(self.api.get('/api/v2/progress/').status_code, 401)
        self.assertEqual(self.api.get('/api/v2/subscriptions/').status_code, 401)
        self.assertEqual(self.api.get('/api/v2/notifications/').status_code, 401)
