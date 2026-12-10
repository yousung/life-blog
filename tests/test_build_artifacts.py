import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

DIST = Path('dist')
SITE = 'https://health.lovizu.com'
NS = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}


class BuildArtifactsTest(unittest.TestCase):
    def test_sitemaps_and_category_navigation(self):
        sitemap = ET.parse(DIST / 'sitemap.xml').getroot()
        locations = [node.text for node in sitemap.findall('sm:url/sm:loc', NS)]
        self.assertEqual(len(locations), len(set(locations)))

        for path in ('privacy/', 'search/', '404'):
            self.assertNotIn(f'{SITE}/{path}', locations)
        for loc in locations:
            self.assertIsNotNone(loc)
            assert loc is not None
            path = urlparse(loc).path.strip('/')
            html = DIST / path / 'index.html'
            self.assertTrue(html.is_file(), loc)
            self.assertNotRegex(html.read_text(), r'<meta\s+name="robots"\s+content="noindex')
        post_categories = set()
        for post in (DIST / 'posts').glob('*/index.html'):
            post_categories.update(re.findall(r'href="(/categories/[^/"#]+/)"', post.read_text()))
        self.assertTrue(post_categories)
        sitemap_categories = {loc.removeprefix(SITE) for loc in locations if loc and '/categories/' in loc and loc != SITE + '/categories/'}
        self.assertEqual(post_categories, sitemap_categories)
        built_categories = {f'/categories/{path.parent.name}/' for path in (DIST / 'categories').glob('*/index.html')}
        self.assertEqual(post_categories, built_categories)
        for path in ('index.html', 'categories/index.html'):
            html = (DIST / path).read_text()
            categories = set(re.findall(r'href="(/categories/[^/"#]+/)"', html))
            self.assertEqual(categories, post_categories)
        for node in sitemap.findall('sm:url', NS):
            if '/posts/' not in (node.findtext('sm:loc', default='', namespaces=NS)):
                self.assertIsNone(node.find('sm:lastmod', NS))
        index = ET.parse(DIST / 'sitemap-index.xml').getroot()
        self.assertEqual([node.text for node in index.findall('sm:sitemap/sm:loc', NS)], [SITE + '/sitemap.xml'])
        robots = (DIST / 'robots.txt').read_text()
        self.assertEqual(re.findall(r'^Sitemap:\s*(.+)$', robots, re.M), [SITE + '/sitemap.xml'])
        self.assertFalse((DIST / 'sitemap-0.xml').exists())


if __name__ == '__main__':
    unittest.main()
