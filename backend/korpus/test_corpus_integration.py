"""Tashqi korpus integratsiyasi: TDK, fayl importi va diakritik qidiruv."""
import json
import tempfile
from io import StringIO
from pathlib import Path

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from korpus.integrations.http import IntegrationError
from korpus.integrations.tdk import parse_tdk_payload, sync_terms, upsert_word
from korpus.models import CorpusSource, WordEntry
from korpus.normalization import fold_text, search_variants

TDK_PAYLOAD = [{
    'madde_id': '900001',
    'madde': 'kağan',
    'telaffuz': 'kağan',
    'lisan': 'Eski Türkçe',
    'anlamlarListe': [{
        'anlam': 'Eski Türk devletlerinde hükümdar.',
        'orneklerListe': [{'ornek': 'Kağan ordusunu topladı.'}],
    }],
    'ozelliklerListe': [{'tam_adi': 'isim'}],
}]


class NormalizationTests(TestCase):
    def test_fold_removes_diacritics_across_alphabets(self):
        self.assertEqual(fold_text('Gök'), 'gok')
        self.assertEqual(fold_text('қаған'), 'kagan')
        self.assertEqual(fold_text('täŋri'), 'tangri')
        self.assertEqual(fold_text('İSTANBUL'), 'istanbul')

    def test_search_variants_cover_apostrophes(self):
        variants = search_variants("oʻzbek")
        self.assertIn("oʻzbek", variants)
        self.assertIn("o'zbek", variants)


class CorpusSourceCommandTests(TestCase):
    def test_seed_creates_sources_and_preserves_sync_state(self):
        call_command('seed_corpus_sources', stdout=StringIO())
        self.assertEqual(CorpusSource.objects.count(), 7)
        source = CorpusSource.objects.get(slug='tdk-gts')
        source.status = 'active'
        source.entry_count = 42
        source.save()

        call_command('seed_corpus_sources', stdout=StringIO())
        source.refresh_from_db()
        self.assertEqual(CorpusSource.objects.count(), 7)
        self.assertEqual(source.status, 'active')
        self.assertEqual(source.entry_count, 42)

    def test_sources_api_lists_only_enabled_sources(self):
        call_command('seed_corpus_sources', stdout=StringIO())
        CorpusSource.objects.filter(slug='tnc').update(enabled=False)
        response = APIClient().get('/api/v2/corpus-sources/')
        self.assertEqual(response.status_code, 200)
        slugs = {item['slug'] for item in response.data['results']}
        self.assertIn('tdk-gts', slugs)
        self.assertNotIn('tnc', slugs)
        tdk = next(item for item in response.data['results'] if item['slug'] == 'tdk-gts')
        self.assertEqual(tdk['access'], 'unofficial_endpoint')
        self.assertTrue(tdk['access_label'])


class TdkConnectorTests(TestCase):
    def setUp(self):
        call_command('seed_corpus_sources', stdout=StringIO())
        self.source = CorpusSource.objects.get(slug='tdk-gts')

    def test_parse_payload_extracts_meanings_and_examples(self):
        entries = parse_tdk_payload(TDK_PAYLOAD, term='kağan')
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry['word'], 'kağan')
        self.assertEqual(entry['external_id'], '900001')
        self.assertEqual(entry['meanings'], ['Eski Türk devletlerinde hükümdar.'])
        self.assertEqual(entry['examples'], ['Kağan ordusunu topladı.'])
        self.assertIn('sozluk.gov.tr', entry['url'])

    def test_upsert_is_idempotent_and_folds_search_key(self):
        entry = parse_tdk_payload(TDK_PAYLOAD)[0]
        first, created = upsert_word(entry, source=self.source, publish=True)
        self.assertTrue(created)
        self.assertTrue(first.published)
        self.assertEqual(first.status, 'external')
        self.assertEqual(first.search_fold[:6], 'kagan ')
        self.assertEqual(first.provenance['external_id'], '900001')

        second, created = upsert_word(entry, source=self.source, publish=True)
        self.assertFalse(created)
        self.assertEqual(WordEntry.objects.count(), 1)
        self.assertEqual(second.pk, first.pk)

    def test_sync_terms_updates_source_state_and_skips_unknown(self):
        calls = []

        def fake_fetcher(url, params=None, **kwargs):
            calls.append(params['ara'])
            return TDK_PAYLOAD if params['ara'] == 'kağan' else []

        stats = sync_terms(['kağan', 'yoq-soz'], source=self.source, fetcher=fake_fetcher)
        self.assertEqual(stats['requested'], 2)
        self.assertEqual(stats['created'], 1)
        self.assertEqual(stats['skipped'], 1)
        self.assertEqual(calls, ['kağan', 'yoq-soz'])
        self.source.refresh_from_db()
        self.assertEqual(self.source.status, 'active')
        self.assertEqual(self.source.entry_count, 1)
        self.assertIsNotNone(self.source.last_synced_at)

    def test_sync_records_errors_and_marks_source(self):
        def broken_fetcher(*args, **kwargs):
            raise IntegrationError('tarmoq yoʻq')

        stats = sync_terms(['kağan'], source=self.source, fetcher=broken_fetcher)
        self.assertEqual(len(stats['errors']), 1)
        self.source.refresh_from_db()
        self.assertEqual(self.source.status, 'error')
        self.assertEqual(self.source.entry_count, 0)


class LexiconImportTests(TestCase):
    def setUp(self):
        call_command('seed_corpus_sources', stdout=StringIO())
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, content):
        path = Path(self.tmp.name) / name
        path.write_text(content, encoding='utf-8')
        return path

    def test_json_import_is_idempotent_and_publishes(self):
        path = self.write('lexicon.json', json.dumps({
            'entries': [
                {'id': 'a1', 'word': 'ordu', 'meaning': 'army', 'language': 'tr'},
                {'id': 'a2', 'word': 'yurt', 'meanings': ['homeland', 'camp']},
                {'word': '', 'meaning': 'invalid'},
            ],
        }, ensure_ascii=False))

        call_command('import_corpus_lexicon', '--source', 'turk-akademisi',
                     '--path', str(path), '--publish', stdout=StringIO())
        self.assertEqual(WordEntry.objects.filter(status='external').count(), 2)
        ordu = WordEntry.objects.get(provenance__external_id='a1')
        self.assertTrue(ordu.published)
        self.assertEqual(ordu.provenance['source_slug'], 'turk-akademisi')

        call_command('import_corpus_lexicon', '--source', 'turk-akademisi',
                     '--path', str(path), '--publish', stdout=StringIO())
        self.assertEqual(WordEntry.objects.filter(status='external').count(), 2)
        source = CorpusSource.objects.get(slug='turk-akademisi')
        self.assertEqual(source.entry_count, 2)
        self.assertIsNotNone(source.last_synced_at)

    def test_csv_import_and_dry_run_does_not_write(self):
        path = self.write('lexicon.csv',
                          'word,meaning,example,language\n'
                          'bitig,writing,bitig bitidi,tr\n')
        call_command('import_corpus_lexicon', '--source', 'turk-akademisi',
                     '--path', str(path), '--dry-run', stdout=StringIO())
        self.assertEqual(WordEntry.objects.filter(status='external').count(), 0)

        call_command('import_corpus_lexicon', '--source', 'turk-akademisi',
                     '--path', str(path), stdout=StringIO())
        word = WordEntry.objects.get(word='bitig')
        self.assertEqual(word.example, 'bitig bitidi')
        self.assertEqual(word.provenance['language'], 'tr')


class ResearchAccessPolicyTests(TestCase):
    def test_research_reads_require_membership(self):
        # Tadqiqot API'lari mahsulot qoidasiga koʻra faqat aʼzolarga ochiq.
        api = APIClient()
        for url in (
            '/api/v2/research/options/?scope=core',
            '/api/v2/research/quality/',
            '/api/v2/research/search/?q=bodun',
            '/api/v2/research/frequency/?field=transliteration',
            '/api/v2/research/collocations/?q=bodun&mode=word',
            '/api/v2/research/morphology/?q=bodun',
            '/api/v2/research/variants/?monument=1',
        ):
            with self.subTest(url=url):
                self.assertEqual(api.get(url).status_code, 401)


class FoldedSearchTests(TestCase):
    def setUp(self):
        cache.clear()
        self.api = APIClient()
        WordEntry.objects.create(word='қаған', meaning='hukmdor', source='test', published=True)
        WordEntry.objects.create(word='gök', meaning='osmon', source='test', published=True)

    def test_dictionary_filter_finds_folded_forms(self):
        response = self.api.get('/api/v2/words/?search=kagan')
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['word'] for item in response.data['results']], ['қаған'])

        response = self.api.get('/api/v2/words/?search=gok')
        self.assertEqual([item['word'] for item in response.data['results']], ['gök'])

    def test_unified_search_finds_folded_forms(self):
        response = self.api.get('/api/v2/search/', {'q': 'kagan', 'type': 'word'})
        self.assertEqual(response.status_code, 200)
        titles = [item['title'] for item in response.data['results']]
        self.assertIn('қаған', titles)

        response = self.api.get('/api/v2/search/', {'q': 'gok', 'type': 'word'})
        titles = [item['title'] for item in response.data['results']]
        self.assertIn('gök', titles)
