"""Check the generated author page, its structured data and its discovery links."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
LOCALES = json.loads((ROOT / 'data/i18n/locales.json').read_text())
AUTHOR = json.loads((ROOT / 'data/author/nicolas-loffredo.json').read_text(encoding='utf-8'))
SITE = 'https://nihonessentialshub.com'


def page(code):
    """Read a generated author page.

    Args:
        code: Site locale code.

    Returns:
        The page's HTML.
    """
    directory = ROOT if code == 'en' else ROOT / code
    return (directory / 'nicolas-loffredo' / 'index.html').read_text(encoding='utf-8')


def graph(html):
    """Extract the JSON-LD graph of a page.

    Args:
        html: Page HTML holding one ``application/ld+json`` script.

    Returns:
        The list of schema.org entities in its ``@graph``.
    """
    data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)[1])
    return data['@graph']


class AuthorPageTests(unittest.TestCase):
    """The author page exists in every locale and is described for search engines."""

    def test_every_locale_has_translated_copy_and_a_bio(self):
        keys = set(AUTHOR['text']['en'])
        for locale in LOCALES:
            with self.subTest(locale=locale['code']):
                text = AUTHOR['text'][locale['code']]
                self.assertEqual(set(text), keys)
                self.assertEqual(len(text['bio']), 5)
                self.assertIn('Nicolas Loffredo', text['title'])
                self.assertLessEqual(len(text['description']), 170)

    def test_pages_lead_with_the_author_name(self):
        for locale in LOCALES:
            code = locale['code']
            with self.subTest(locale=code):
                html = page(code)
                title = re.search(r'<title>(.*?)</title>', html)[1]
                self.assertIn('Nicolas Loffredo', title)
                self.assertIn('<h1>Nicolas Loffredo</h1>', html)
                self.assertIn(f'<link rel="canonical" href="{SITE}/{"" if code == "en" else code + "/"}nicolas-loffredo/">', html)
                self.assertIn('<meta property="og:type" content="profile">', html)
                self.assertEqual(html.count('hreflang='), len(LOCALES) + 1)

    def test_structured_data_describes_the_author_and_the_saga(self):
        for locale in LOCALES:
            with self.subTest(locale=locale['code']):
                items = graph(page(locale['code']))
                types = [item['@type'] for item in items]
                self.assertIn('ProfilePage', types)
                person = next(item for item in items if item['@type'] == 'Person')
                self.assertEqual(person['name'], 'Nicolas Loffredo')
                self.assertIn(AUTHOR['amazonAuthor'], person['sameAs'])
                series = next(item for item in items if item['@type'] == 'BookSeries')
                self.assertEqual(series['numberOfItems'], 1)
                books = [item for item in items if item['@type'] == 'Book']
                self.assertEqual(len(books), 7)
                for book in books:
                    self.assertTrue(book['url'].startswith('https://www.amazon.'))
                    self.assertTrue((ROOT / book['image'].removeprefix(SITE + '/')).is_file())

    def test_bio_language_is_marked_when_it_differs_from_the_page(self):
        self.assertIn('<div class="author-bio">', page('fr'))
        self.assertIn('<div class="author-bio" lang="pt-BR">', page('pt'))
        self.assertIn('<div class="author-bio" lang="en">', page('ko'))

    def test_sitemap_navigation_and_home_link_to_the_page(self):
        sitemap = (ROOT / 'sitemap.xml').read_text()
        home = (ROOT / 'fr' / 'index.html').read_text(encoding='utf-8')
        for locale in LOCALES:
            code = locale['code']
            with self.subTest(locale=code):
                self.assertIn(f'<loc>{SITE}/{"" if code == "en" else code + "/"}nicolas-loffredo/</loc>', sitemap)
        self.assertIn('<a href="../fr/nicolas-loffredo/">Nicolas Loffredo</a>', home)
        self.assertIn('aria-current="page">' + json.loads((ROOT / 'data/i18n/fr.json').read_text())['navAuthors'], page('fr'))


if __name__ == '__main__':
    unittest.main()
