"""Lesson quiz types: choice, fill, context, listen and match."""
from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from .mvp_api import match_order, served_index
from .mvp_models import MediaLesson, validate_quiz


MATCH_QUIZ = {
    'type': 'match', 'question': 'So‘zlarni ma’nosiga moslang', 'explanation': 'Tushuntirish',
    'pairs': [{'left': 'täŋri', 'right': 'osmon'}, {'left': 'yer', 'right': 'zamin'}, {'left': 'kök', 'right': 'ko‘k'}],
}


class QuizValidationTests(TestCase):
    def test_all_types_are_accepted(self):
        validate_quiz({'question': 'Q', 'options': ['a', 'b'], 'answer': 0})
        validate_quiz({'type': 'fill', 'question': 'Q', 'options': ['a', 'b'], 'answer': 1})
        validate_quiz({'type': 'context', 'question': 'Q', 'options': ['a', 'b'], 'answer': 0})
        validate_quiz({'type': 'listen', 'question': 'Q', 'options': ['a', 'b'], 'answer': 0,
                       'audio': 'https://example.test/a.mp3'})
        validate_quiz(MATCH_QUIZ)

    def test_unknown_type_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_quiz({'type': 'essay', 'question': 'Q', 'options': ['a', 'b'], 'answer': 0})

    def test_match_needs_unique_right_side(self):
        bad = {**MATCH_QUIZ, 'pairs': [{'left': 'a', 'right': 'x'}, {'left': 'b', 'right': 'x'}]}
        with self.assertRaises(ValidationError):
            validate_quiz(bad)

    def test_audio_must_be_http_url(self):
        with self.assertRaises(ValidationError):
            validate_quiz({'type': 'listen', 'question': 'Q', 'options': ['a', 'b'], 'answer': 0,
                           'audio': 'javascript:alert(1)'})


class QuizAnswerTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.lesson = MediaLesson.objects.create(title='Match dars', description='x', audience='adult',
                                                 published=True, quiz=MATCH_QUIZ)
        self.url = f'/api/v2/lessons/{self.lesson.pk}/answer/'

    def test_served_options_hide_answer_and_are_shuffled(self):
        response = self.client.get(f'/api/v2/lessons/{self.lesson.pk}/')
        quiz = response.data['quiz']
        self.assertEqual(quiz['lefts'], ['täŋri', 'yer', 'kök'])
        self.assertEqual(sorted(quiz['options']), sorted(['osmon', 'zamin', 'ko‘k']))
        self.assertNotIn('pairs', quiz)

    def test_correct_match_is_accepted_and_wrong_is_rejected(self):
        count = 3
        correct = [served_index(count, self.lesson.pk, i) for i in range(count)]
        good = self.client.post(self.url, {'answer': correct}, format='json')
        self.assertTrue(good.data['correct'])

        wrong = list(correct)
        wrong[0], wrong[1] = wrong[1], wrong[0]
        bad = self.client.post(self.url, {'answer': wrong}, format='json')
        self.assertFalse(bad.data['correct'])

    def test_match_answer_must_be_a_full_permutation(self):
        response = self.client.post(self.url, {'answer': [0, 0, 1]}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_match_order_is_a_permutation(self):
        for lesson_id in (1, 2, 7):
            self.assertEqual(sorted(match_order(3, lesson_id)), [0, 1, 2])
