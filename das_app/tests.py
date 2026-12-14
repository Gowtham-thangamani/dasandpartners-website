from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from das_app.context_processors import analytics


class AnalyticsContextProcessorTests(SimpleTestCase):
    def ctx(self):
        return analytics(RequestFactory().get('/'))

    @override_settings(GA4_ID='G-ABC123XYZ9')
    def test_valid_id_is_exposed(self):
        self.assertEqual(self.ctx()['GA4_ID'], 'G-ABC123XYZ9')

    @override_settings(GA4_ID='')
    def test_empty_id_gives_no_tag(self):
        self.assertEqual(self.ctx()['GA4_ID'], '')

    @override_settings(GA4_ID="G-1');alert(1)//")
    def test_malformed_id_is_ignored(self):
        self.assertEqual(self.ctx()['GA4_ID'], '')


class Ga4TagOnPagesTests(TestCase):
    @override_settings(GA4_ID='G-ABC123XYZ9')
    def test_home_page_has_tag_when_set(self):
        html = self.client.get(reverse('home')).content.decode()
        self.assertIn('googletagmanager.com/gtag/js?id=G-ABC123XYZ9', html)
        self.assertIn("gtag('config','G-ABC123XYZ9')", html)

    @override_settings(GA4_ID='')
    def test_home_page_has_no_tag_when_empty(self):
        html = self.client.get(reverse('home')).content.decode()
        self.assertNotIn('googletagmanager.com/gtag', html)


@override_settings(SITE_URL='https://www.dasandpartners.com')
class SeoFilesTests(TestCase):
    def test_robots_txt(self):
        r = self.client.get('/robots.txt')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r['Content-Type'], 'text/plain')
        body = r.content.decode()
        self.assertIn('User-agent: *', body)
        self.assertIn('Disallow: /admin/', body)
        self.assertIn('Sitemap: https://www.dasandpartners.com/sitemap.xml', body)

    def test_sitemap_lists_pages_and_only_published_blogs(self):
        from django.utils import timezone
        from das_app.models import Blogs
        Blogs.objects.create(title='Live post', slug='live-post', image='blogs/x.jpg', is_published=True)
        Blogs.objects.create(title='Draft post', slug='draft-post', image='blogs/x.jpg', is_published=False)
        Blogs.objects.create(title='Future post', slug='future-post', image='blogs/x.jpg',
                             added_date=timezone.now() + timezone.timedelta(days=3))
        r = self.client.get('/sitemap.xml')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r['Content-Type'], 'application/xml')
        import xml.dom.minidom
        xml_doc = xml.dom.minidom.parseString(r.content.decode())  # well-formed
        locs = [n.firstChild.data for n in xml_doc.getElementsByTagName('loc')]
        self.assertIn('https://www.dasandpartners.com/', locs)
        self.assertIn('https://www.dasandpartners.com/contact-us', locs)
        self.assertIn('https://www.dasandpartners.com/blog/live-post', locs)
        self.assertNotIn('https://www.dasandpartners.com/blog/draft-post', locs)
        self.assertNotIn('https://www.dasandpartners.com/blog/future-post', locs)
        self.assertFalse(any('/login' in l or '/admin' in l or 'dashboard' in l for l in locs))
        self.assertEqual(len(locs), len(set(locs)))

    def test_every_static_sitemap_page_returns_200(self):
        from das_app.seo import sitemap_paths
        for path, _, _ in sitemap_paths():
            self.assertEqual(self.client.get(path).status_code, 200, path)


@override_settings(SITE_URL='https://www.dasandpartners.com')
class CanonicalAndHomeTests(TestCase):
    def test_canonical_drops_query_and_uses_site_url(self):
        html = self.client.get('/about-us?utm_source=x', HTTP_HOST='dasandpartners.com').content.decode()
        self.assertIn('<link rel="canonical" href="https://www.dasandpartners.com/about-us">', html)
        self.assertIn('<meta property="og:url" content="https://www.dasandpartners.com/about-us">', html)

    def test_home_has_one_h1_and_organization_schema(self):
        import json, re
        html = self.client.get('/').content.decode()
        self.assertEqual(len(re.findall(r'<h1[\s>]', html)), 1)
        self.assertIn('<link rel="canonical" href="https://www.dasandpartners.com/">', html)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        orgs = [json.loads(b) for b in blocks]
        self.assertTrue(any(o.get('@type') == 'Organization' and o.get('url') == 'https://www.dasandpartners.com/' for o in orgs))

    def test_schema_only_on_home(self):
        html = self.client.get('/about-us').content.decode()
        self.assertNotIn('"@type": "Organization"', html)
