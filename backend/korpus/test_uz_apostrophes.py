from django.core.management import call_command
from django.test import TestCase

from korpus.management.commands.normalize_uz_apostrophes import normalize
from korpus.models import Monument


class NormalizeUzApostropheTests(TestCase):
    def test_converts_o_and_g_apostrophes_including_pairs(self):
        self.assertEqual(normalize("o'g'il"), "oʻgʻil")
        self.assertEqual(normalize("Qutadg‘u Bilig"), "Qutadgʻu Bilig")
        self.assertEqual(normalize("Mo`g`uliston"), "Moʻgʻuliston")
        self.assertEqual(normalize("Moʻg‘uliston"), "Moʻgʻuliston")
        self.assertEqual(normalize("Toʻg‘ri"), "Toʻgʻri")

    def test_leaves_other_letters_and_already_normalized_text(self):
        self.assertEqual(normalize("Bilge Xoqon"), "Bilge Xoqon")
        self.assertEqual(normalize("oʻgʻil"), "oʻgʻil")
        self.assertEqual(normalize(""), "")

    def test_command_updates_monument_and_is_idempotent(self):
        monument = Monument.objects.create(
            title="Qutadg'u test", description="Oʻzbek matni o'qiladi", year=1069,
            location="Qoraxoniy", script="uygʻur", category="diniy",
        )
        call_command('normalize_uz_apostrophes', '--apply', verbosity=0)
        monument.refresh_from_db()
        self.assertEqual(monument.title, "Qutadgʻu test")
        self.assertEqual(monument.description, "Oʻzbek matni oʻqiladi")
        call_command('normalize_uz_apostrophes', '--apply', verbosity=0)
        monument.refresh_from_db()
        self.assertEqual(monument.title, "Qutadgʻu test")
