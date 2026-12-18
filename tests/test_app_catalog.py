"""Regression checks for release ordering and genuine app language support."""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import json
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from catalog import canonical_language, load_catalog, render_app_languages, render_carousels

LOCALES = json.loads((ROOT / 'data/i18n/locales.json').read_text())
LABELS = json.loads((ROOT / 'data/catalog/labels.json').read_text())


class CardText(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.cards = {}
        self.current = None
        self.text = ''
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag == 'article':
            self.current = dict(attrs).get('data-catalog-id')
            if self.current:
                self.cards[self.current] = ''

    def handle_endtag(self, tag):
        if tag == 'article':
            self.current = None

    def handle_data(self, data):
        self.text += data
        if self.current:
            self.cards[self.current] += data


class AppCatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.folder = self.root / 'data/catalog/applications'
        self.folder.mkdir(parents=True)

    def app(self, identifier, **fields):
        return {
            'id': identifier, 'order': 100, 'publishedAt': '2026-01-01',
            'url': 'https://example.com/app',
            'image': 'https://example.com/cover.webp',
            'locales': {'en': {'title': identifier, 'description': 'Fixture description.'}},
            **fields,
        }

    def write(self, item):
        path = self.folder / f'{item["id"]}.json'
        path.write_text(json.dumps(item), encoding='utf-8')
        return path

    def test_latest_release_wins_over_editorial_order(self):
        records = [
            self.app('older', order=1, publishedAt='2026-06-26'),
            self.app('newer-b', order=20, publishedAt='2026-09-28'),
            self.app('newer-a', order=10, publishedAt='2026-09-28'),
            self.app('newest', order=99, publishedAt='2026-12-18'),
        ]
        for item in records:
            self.write(item)
        actual = [item['id'] for item in load_catalog(self.root)['applications']]
        self.assertEqual(actual, ['newest', 'newer-a', 'newer-b', 'older'])

    def test_an_application_without_release_date_fails_instead_of_being_listed_last(self):
        undated = self.app('undated')
        del undated['publishedAt']
        self.write(undated)
        with self.assertRaisesRegex(ValueError, 'publishedAt is required'):
            load_catalog(self.root)

    def test_bad_release_dates_fail_instead_of_silently_changing_the_order(self):
        invalid = ['2026-02-30', '2026-13-01', '2026-9-8', '28/09/2026',
                   '2026-09-28T12:00:00Z', '', 20260928]
        for value in invalid:
            with self.subTest(publishedAt=value):
                self.write(self.app('invalid-date', publishedAt=value))
                with self.assertRaises(ValueError):
                    load_catalog(self.root)
        self.write(self.app('invalid-date', publishedAt='2024-02-29'))
        self.assertEqual(load_catalog(self.root)['applications'][0]['publishedAt'], '2024-02-29')

    def test_language_lists_reject_empty_malformed_and_equivalent_duplicates(self):
        invalid = [[], 'en', [''], ['fr_FR'], ['en', 7], ['en', 'en'],
                   ['en', 'EN'], ['zh-CN', 'zh-Hans'], ['zh-TW', 'zh-Hant'], ['in', 'id']]
        for value in invalid:
            with self.subTest(availableLanguages=value):
                self.write(self.app('invalid-languages', availableLanguages=value))
                with self.assertRaises(ValueError):
                    load_catalog(self.root)

    def test_language_aliases_match_the_same_language_without_merging_portuguese_regions(self):
        for left, right in [('zh-CN', 'zh-Hans'), ('zh-TW', 'zh-Hant'),
                            ('in', 'id'), ('pt-br', 'pt-BR')]:
            with self.subTest(alias=left):
                self.assertEqual(canonical_language(left), canonical_language(right))
        self.assertNotEqual(canonical_language('pt'), canonical_language('pt-BR'))

    def test_french_marketing_copy_does_not_imply_french_app_support(self):
        catalog = load_catalog(ROOT)
        apps = {app['id']: app for app in catalog['applications']}
        graph = CardText(render_app_languages(apps['pix-graph'], LABELS['fr'], 'fr', LOCALES)).text
        moments = CardText(render_app_languages(apps['pix-moments'], LABELS['fr'], 'fr', LOCALES)).text
        self.assertIn('Disponible en anglais', graph)
        self.assertNotIn('Français', graph)
        self.assertNotIn('19 langues', graph)
        self.assertIn('Disponible en 19 langues', moments)
        self.assertIn('Français', moments)
        self.assertIn('日本語', moments)
        # An old or incomplete fiche may omit support metadata; translated copy is no evidence.
        no_support_metadata = self.app('unverified', locales={
            'fr': {'title': 'Application', 'description': 'Présentation française.'}})
        self.assertEqual(render_app_languages(no_support_metadata, LABELS['fr'], 'fr', LOCALES), '')

    def test_all_site_languages_render_real_app_availability_and_the_language_list(self):
        catalog = load_catalog(ROOT)
        for locale in LOCALES:
            code = locale['code']
            labels = LABELS[code]
            with self.subTest(locale=code):
                markup = render_carousels(catalog, labels, code, locale_meta=LOCALES)
                cards = CardText(markup).cards
                self.assertIn(labels['appSingleLanguage'].format(language=labels['appEnglishLanguage']), cards['pix-graph'])
                self.assertIn(labels['appLanguages'].format(count=19), cards['pix-moments'])
                self.assertIn(labels['appLanguageList'], cards['pix-moments'])
                self.assertIn('Français', cards['pix-moments'])
                self.assertIn('日本語', cards['pix-moments'])


    def test_app_cards_show_the_feature_graphic_of_each_site_language(self):
        # The listings' graphics carry text, so a card shows the app's own translation of its
        # graphic wherever the app has one and English otherwise.
        every = {locale['code'] for locale in LOCALES} - {'en'}
        localized = {'pix-moments': every, 'scribosaurus': every, 'wakaru': {'fr', 'ja'}, 'pix-graph': set()}
        catalog = load_catalog(ROOT)
        self.assertEqual(set(localized), {app['id'] for app in catalog['applications']})
        for app, codes in localized.items():
            digests = set()
            for locale in LOCALES:
                code = locale['code']
                with self.subTest(app=app, locale=code):
                    markup = render_carousels(catalog, LABELS[code], code, base='', locale_meta=LOCALES)
                    image, digest = re.search(rf'data-catalog-id="{app}".*?<img src="([^"?]+)\?v=([0-9a-f]{{12}})"', markup).groups()
                    expected = f'{app}/{code}.webp' if code in codes else f'{app}.webp'
                    self.assertEqual(image, 'assets/catalog/applications/' + expected)
                    content = hashlib.sha256((ROOT / image).read_bytes()).hexdigest()
                    self.assertEqual(digest, content[:12], 'the address changes with the image')
                    digests.add(content)
            self.assertEqual(len(digests), len(codes) + 1, app)

    def test_wakaru_card_links_to_google_play_and_its_privacy_policy_in_each_site_language(self):
        catalog = load_catalog(ROOT)
        for locale in LOCALES:
            code = locale['code']
            labels = LABELS[code]
            with self.subTest(locale=code):
                markup = render_carousels(catalog, labels, code, base='', locale_meta=LOCALES)
                card = re.search(r'<article[^>]*data-catalog-id="wakaru".*?</article>', markup)[0]
                store = re.search(r'<a class="store-badge" href="([^"]+)"[^>]*><img src="([^"]+)" alt="([^"]+)"', card)
                self.assertEqual(store[1], 'https://play.google.com/store/apps/details?id=com.pixkit.wakaru')
                self.assertEqual(store[2], f'assets/catalog/badges/google-play/{code}.svg')
                self.assertEqual(unescape(store[3]), labels['googlePlay'])
                prefix = '' if code == 'en' else f'/{code}'
                self.assertIn(f'href="https://pix-kit.com{prefix}/privacy/wakaru.html"', card)
                self.assertIn(labels['privacyLink'], CardText(card).text)
                self.assertNotIn(labels['discover'] + '↗', CardText(card).text)
                # Parents' progress reports are the card's key message in every language,
                # with both storage services named.
                self.assertIn('Dropbox', CardText(card).text)
                self.assertIn('Google', CardText(card).text.split('Gemini Nano', 1)[1])

    def test_every_site_language_has_the_official_google_play_badge(self):
        badges = json.loads((ROOT / 'data/catalog/google-play-badges.json').read_text())['badges']
        self.assertEqual(set(badges), {locale['code'] for locale in LOCALES})
        for code, badge in badges.items():
            with self.subTest(locale=code):
                data = (ROOT / f'assets/catalog/badges/google-play/{code}.svg').read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), badge['sha256'])
                self.assertTrue(LABELS[code]['googlePlay'].strip())

    def test_store_cards_without_a_privacy_url_show_only_the_badge(self):
        self.write(self.app('listed', linkKind='store'))
        markup = render_carousels(load_catalog(self.root), LABELS['de'], 'de', base='', locale_meta=LOCALES)
        self.assertIn('assets/catalog/badges/google-play/de.svg', markup)
        self.assertNotIn(LABELS['de']['privacyLink'], CardText(markup).text)

    def test_invalid_privacy_urls_are_rejected(self):
        for value in ('', 'http://example.com/privacy', 'javascript:alert(1)', 7):
            with self.subTest(privacyUrl=value):
                self.write(self.app('bad-privacy', privacyUrl=value))
                with self.assertRaises(ValueError):
                    load_catalog(self.root)

    def test_unknown_link_kinds_are_rejected(self):
        self.write(self.app('bad-link', linkKind='download'))
        with self.assertRaises(ValueError):
            load_catalog(self.root)


if __name__ == '__main__':
    unittest.main()
