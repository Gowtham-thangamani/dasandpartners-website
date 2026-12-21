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
    def test_indexnow_key_file(self):
        from das_app.seo import INDEXNOW_KEY
        r = self.client.get('/%s.txt' % INDEXNOW_KEY, HTTP_HOST='www.dasandpartners.com', secure=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.content.decode(), INDEXNOW_KEY)
        self.assertTrue(r['Content-Type'].startswith('text/plain'))

    def test_llms_txt_lists_pages_and_published_blogs_only(self):
        from das_app.models import Blogs
        Blogs.objects.create(title='Live post', slug='live-post', image='blogs/x.jpg', is_published=True)
        Blogs.objects.create(title='Draft post', slug='draft-post', image='blogs/x.jpg', is_published=False)
        r = self.client.get('/llms.txt')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r['Content-Type'].startswith('text/plain'))
        body = r.content.decode()
        self.assertTrue(body.startswith('# DAS & Partners Engineering Consultancy'))
        self.assertIn('https://www.dasandpartners.com/', body)
        self.assertIn('/blog/live-post', body)
        self.assertNotIn('draft-post', body)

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
        # 127.0.0.1: a host the www redirect leaves alone; the canonical still names SITE_URL.
        html = self.client.get('/about-us?utm_source=x', HTTP_HOST='127.0.0.1').content.decode()
        self.assertIn('<link rel="canonical" href="https://www.dasandpartners.com/about-us">', html)
        self.assertIn('<meta property="og:url" content="https://www.dasandpartners.com/about-us">', html)

    def test_home_has_one_h1_and_organization_schema(self):
        import json, re
        html = self.client.get('/').content.decode()
        self.assertEqual(len(re.findall(r'<h1[\s>]', html)), 1)
        self.assertIn('<link rel="canonical" href="https://www.dasandpartners.com/">', html)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        orgs = [json.loads(b) for b in blocks]
        def types(o):
            t = o.get('@type')
            return t if isinstance(t, list) else [t]
        self.assertTrue(any('Organization' in types(o) and o.get('url') == 'https://www.dasandpartners.com/' for o in orgs))

    def test_schema_only_on_home(self):
        html = self.client.get('/about-us').content.decode()
        self.assertNotIn('"@type": "Organization"', html)


@override_settings(SITE_URL='https://www.dasandpartners.com', CANONICAL_REDIRECT=True, FORCE_HTTPS=True)
class CanonicalHostRedirectTests(TestCase):
    WWW = 'https://www.dasandpartners.com'

    def assert_redirects_to(self, response, url, status=301):
        self.assertEqual(response.status_code, status)
        self.assertEqual(response['Location'], url)

    def test_bare_https_redirects_to_www_keeping_path_and_query(self):
        r = self.client.get('/about-us?utm_source=x&a=1', HTTP_HOST='dasandpartners.com', secure=True)
        self.assert_redirects_to(r, self.WWW + '/about-us?utm_source=x&a=1')

    def test_bare_http_redirects_to_https_www(self):
        r = self.client.get('/blogs', HTTP_HOST='dasandpartners.com')
        self.assert_redirects_to(r, self.WWW + '/blogs')

    def test_bare_host_with_port_redirects(self):
        r = self.client.get('/', HTTP_HOST='dasandpartners.com:80')
        self.assert_redirects_to(r, self.WWW + '/')

    def test_http_www_redirects_to_https_www(self):
        r = self.client.get('/contact-us?x=1', HTTP_HOST='www.dasandpartners.com')
        self.assert_redirects_to(r, self.WWW + '/contact-us?x=1')

    def test_https_www_is_served_not_redirected(self):
        r = self.client.get('/about-us', HTTP_HOST='www.dasandpartners.com', secure=True)
        self.assertEqual(r.status_code, 200)

    def test_redirect_target_is_not_redirected_again(self):
        r = self.client.get('/about-us', HTTP_HOST='dasandpartners.com')
        self.assertEqual(r.status_code, 301)
        r2 = self.client.get('/about-us', HTTP_HOST='www.dasandpartners.com', secure=True)
        self.assertEqual(r2.status_code, 200)

    def test_https_reported_by_proxy_header_does_not_loop(self):
        # TLS terminated in front of the app: the app sees http, the proxy says https.
        r = self.client.get('/about-us', HTTP_HOST='www.dasandpartners.com', HTTP_X_FORWARDED_PROTO='https')
        self.assertEqual(r.status_code, 200)
        r = self.client.get('/about-us', HTTP_HOST='www.dasandpartners.com', HTTPS='on')
        self.assertEqual(r.status_code, 200)

    def test_well_known_is_never_redirected(self):
        for host in ('dasandpartners.com', 'www.dasandpartners.com'):
            r = self.client.get('/.well-known/acme-challenge/token123', HTTP_HOST=host)
            self.assertNotIn(r.status_code, (301, 302, 307, 308), host)

    def test_post_uses_308_so_the_body_is_kept(self):
        r = self.client.post('/subscribe/', {'email': 'a@b.co'}, HTTP_HOST='dasandpartners.com')
        self.assert_redirects_to(r, self.WWW + '/subscribe/', status=308)

    def test_other_hosts_untouched(self):
        for host in ('localhost', '127.0.0.1', 'testserver'):
            self.assertEqual(self.client.get('/about-us', HTTP_HOST=host).status_code, 200, host)

    @override_settings(CANONICAL_REDIRECT=False)
    def test_switch_off(self):
        self.assertEqual(self.client.get('/about-us', HTTP_HOST='dasandpartners.com').status_code, 200)

    @override_settings(FORCE_HTTPS=False)
    def test_force_https_off_still_fixes_host(self):
        self.assertEqual(self.client.get('/about-us', HTTP_HOST='www.dasandpartners.com').status_code, 200)
        r = self.client.get('/about-us', HTTP_HOST='dasandpartners.com')
        self.assert_redirects_to(r, self.WWW + '/about-us')

    def test_canonical_robots_and_sitemap_use_www(self):
        www = dict(HTTP_HOST='www.dasandpartners.com', secure=True)
        html = self.client.get('/about-us', **www).content.decode()
        self.assertIn('<link rel="canonical" href="https://www.dasandpartners.com/about-us">', html)
        robots = self.client.get('/robots.txt', **www).content.decode()
        self.assertIn('Sitemap: https://www.dasandpartners.com/sitemap.xml', robots)
        sitemap = self.client.get('/sitemap.xml', **www).content.decode()
        self.assertNotIn('<loc>https://dasandpartners.com', sitemap)
        self.assertNotIn('<loc>http://', sitemap)
        self.assertIn('<loc>https://www.dasandpartners.com/process-engineering</loc>', sitemap)


class PageTitleTests(TestCase):
    MAIN_PAGES = [
        'home', 'about', 'our_expertise', 'our_work', 'our_people', 'careers', 'life_at_dap',
        'gallery', 'contact', 'blogs', 'news', 'architectural_engineering', 'architect_of_record',
        'oil_and_gas_engineering', 'structural_engineering', 'infrastructure',
        'construction_engineering', 'mep_engineering', 'project_management', 'villa_design',
        'villa_design_abu_dhabi', 'interior_design', 'building_information_modeling',
        'lead_consultant', 'contract_cost_consultancy', 'facilities_management_consultancy',
        'renewable_energy_consultants', 'mall_management_consultants', 'leed_consultants',
        'electrical_engineering_consultancy', 'csa_services', 'mep_services', 'eit_services',
        'hsse_services', 'bim_services', 'contract_administration', 'process_engineering', 'login',
        'engineering_consultants_dubai', 'engineering_consultants_abu_dhabi', 'engineering_consultants_sharjah',
    ]

    @staticmethod
    def head(html):
        import html as htmllib, re
        title = re.search(r'<title>(.*?)</title>', html, re.S)
        desc = re.search(r'<meta name="description" content="(.*?)">', html, re.S)
        return (htmllib.unescape(title.group(1).strip()) if title else None,
                htmllib.unescape(desc.group(1).strip()) if desc else None)

    def check(self, title, desc, where):
        self.assertTrue(title, where)
        self.assertLessEqual(len(title), 60, f'{where}: {title}')
        self.assertTrue(title.endswith('Das And Partners'), f'{where}: {title}')
        self.assertTrue(desc, where)
        self.assertLessEqual(len(desc), 155, f'{where}: {desc}')

    def test_main_pages_have_distinct_titles_and_descriptions(self):
        titles, descs = {}, {}
        for name in self.MAIN_PAGES:
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)
            title, desc = self.head(r.content.decode())
            self.check(title, desc, name)
            self.assertEqual(r.content.decode().count('<title>'), 1, name)
            titles.setdefault(title, []).append(name)
            descs.setdefault(desc, []).append(name)
        dup_t = {t: n for t, n in titles.items() if len(n) > 1}
        dup_d = {d: n for d, n in descs.items() if len(n) > 1}
        self.assertEqual(dup_t, {}, 'duplicate titles')
        self.assertEqual(dup_d, {}, 'duplicate descriptions')
        self.assertNotIn('Das And Partners Engineering Consultants in Abu Dhabi', titles)

    def test_every_static_page_in_meta_table_resolves(self):
        from das_app.page_meta import PAGES
        for name in PAGES:
            reverse(name)

    def test_blog_and_news_titles_come_from_their_data(self):
        from das_app.models import Blogs, News
        long_title = 'A very long blog title about sustainable structural engineering practice in the Gulf region'
        Blogs.objects.create(title=long_title, slug='long-post', image='blogs/x.jpg',
                             excerpt='Short excerpt for search results.', content='<p>Body</p>')
        Blogs.objects.create(title='Second post', slug='second-post', image='blogs/x.jpg',
                             content='<p>' + 'word ' * 200 + '</p>')
        News.objects.create(title='DAS wins a new villa project', slug='villa-win', image='news/x.jpg',
                            excerpt='We have been appointed lead consultant.')
        t1, d1 = self.head(self.client.get('/blog/long-post').content.decode())
        self.check(t1, d1, 'blog')
        self.assertTrue(t1.startswith('A very long blog title'))
        self.assertEqual(d1, 'Short excerpt for search results.')
        t2, d2 = self.head(self.client.get('/blog/second-post').content.decode())
        self.check(t2, d2, 'blog 2')
        self.assertEqual(t2, 'Second post | Das And Partners')
        t3, d3 = self.head(self.client.get('/news/villa-win').content.decode())
        self.check(t3, d3, 'news')
        self.assertEqual(t3, 'DAS wins a new villa project | Das And Partners')
        self.assertEqual(d3, 'We have been appointed lead consultant.')

    def test_missing_blog_or_news_is_404(self):
        self.assertEqual(self.client.get('/blog/no-such-post').status_code, 404)
        self.assertEqual(self.client.get('/news/no-such-item').status_code, 404)


class ExpertisePageTests(TestCase):
    def test_process_engineering_renders(self):
        r = self.client.get('/process-engineering')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('Process Engineering', html)
        self.assertIn('Process Design &amp; Development', html)
        self.assertIn('<title>Process Engineering in Abu Dhabi | Das And Partners</title>', html)

    def test_every_expertise_entry_is_complete_and_renders(self):
        from das_app.expertise_data import EXPERTISE_DATA
        for key in EXPERTISE_DATA:
            self.assertEqual(self.client.get(reverse('unified_expertise', args=[key])).status_code, 200, key)

    def test_unknown_key_is_404(self):
        self.assertEqual(self.client.get('/expertise/no_such_area').status_code, 404)

    def test_incomplete_entry_is_404_not_500(self):
        from unittest import mock
        from das_app import views
        broken = {'broken_area': {'title': 'Broken', 'subtitle': 'x'}}
        with mock.patch.dict(views.EXPERTISE_DATA, broken):
            self.assertEqual(self.client.get('/expertise/broken_area').status_code, 404)

    def test_placeholder_areas_still_go_back_to_our_expertise(self):
        r = self.client.get('/highways-bridges')
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r['Location'], reverse('our_expertise'))


class RetiredAddressTests(TestCase):
    """Old addresses Google still visits; their content was lost with the old server."""

    def test_retired_addresses_redirect_permanently_to_a_live_page(self):
        expected = {
            '/index.html': '/',
            '/news/january-2025': '/news',
            '/news/february-2025': '/news',
            '/news/march-2025': '/news',
            '/news/april-2025': '/news',
            '/news/may-2025': '/news',
            '/news/das-partners-every-milestone-is-powered': '/news',
            '/blog/economic-engineering-design-smart-projects': '/blogs',
            '/blog/enhancing-areas-with-the-finest-architectural': '/blogs',
            '/blog/safe-engineering-design-protecting-lives': '/blogs',
            '/blog/service-spotlight-fire-life-safety-engineering': '/blog/fire-safety-and-compliance-systems',
        }
        for old, target in expected.items():
            r = self.client.get(old)
            self.assertEqual((r.status_code, r.get('Location')), (301, target), old)


class SyncPostsCommandTests(TestCase):
    """content_posts/*.json -> Blogs rows on deploy (create-only)."""

    def setUp(self):
        import json, os, tempfile
        self.tmp = tempfile.mkdtemp()
        self.media = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, 'images', 'blogs'))
        with open(os.path.join(self.tmp, 'images', 'blogs', 'test-post.jpg'), 'wb') as fh:
            fh.write(b'\xff\xd8\xff\xd9')
        self.post = {'slug': 'test-post', 'title': 'Test Post', 'category': 'Regulations',
                     'tags': 'A, B', 'added_date': '2026-12-17T09:00:00+04:00', 'read_time': 9,
                     'is_published': True, 'featured': False, 'meta_title': 'Meta T',
                     'meta_description': 'Meta D', 'meta_keywords': 'k', 'excerpt': 'Ex',
                     'image': 'blogs/test-post.jpg', 'content': '<p>Hello</p>'}
        with open(os.path.join(self.tmp, 'test-post.json'), 'w', encoding='utf-8') as fh:
            json.dump(self.post, fh)
        with open(os.path.join(self.tmp, 'broken.json'), 'w', encoding='utf-8') as fh:
            fh.write('{not json')

    def run_cmd(self, *extra):
        from io import StringIO
        from django.core.management import call_command
        out = StringIO()
        with self.settings(MEDIA_ROOT=self.media):
            call_command('sync_posts', '--path', self.tmp, *extra, stdout=out, stderr=StringIO())
        return out.getvalue()

    def test_creates_post_and_copies_image(self):
        import os
        from das_app.models import Blogs
        self.run_cmd()
        b = Blogs.objects.get(slug='test-post')
        self.assertEqual((b.title, b.read_time, b.category.name, b.image.name),
                         ('Test Post', 9, 'Regulations', 'blogs/test-post.jpg'))
        self.assertTrue(os.path.exists(os.path.join(self.media, 'blogs', 'test-post.jpg')))

    def test_existing_post_is_never_overwritten(self):
        from das_app.models import Blogs
        self.run_cmd()
        Blogs.objects.filter(slug='test-post').update(title='Edited in admin')
        out = self.run_cmd()
        self.assertEqual(Blogs.objects.get(slug='test-post').title, 'Edited in admin')
        self.assertIn('0 created, 1 already present', out)

    def test_dry_run_writes_nothing(self):
        from das_app.models import Blogs
        self.run_cmd('--dry-run')
        self.assertFalse(Blogs.objects.filter(slug='test-post').exists())

    def test_repo_posts_are_valid(self):
        import glob, json, os
        from django.conf import settings
        folder = os.path.join(settings.BASE_DIR, 'content_posts')
        for path in glob.glob(os.path.join(folder, '*.json')):
            with open(path, encoding='utf-8') as fh:
                post = json.load(fh)
            self.assertEqual(os.path.basename(path), post['slug'] + '.json')
            self.assertTrue(os.path.exists(os.path.join(folder, 'images', post['image'])), path)
            self.assertLessEqual(len(post['meta_title']), 60)
            self.assertNotIn('</body>', post['content'])


def _ld_blocks(html):
    import json, re
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def _visible_faq(html):
    import html as htmllib, re
    qs = re.findall(r'<h3 class="seo-faq-q">(.*?)</h3>', html, re.S)
    ans = re.findall(r'<p class="seo-faq-a">(.*?)</p>', html, re.S)
    clean = lambda x: htmllib.unescape(' '.join(x.split()))
    return [(clean(q), clean(a)) for q, a in zip(qs, ans)]


class FaqSchemaMixin:
    def assert_faq_matches(self, html, expected):
        faq = [b for b in _ld_blocks(html) if b.get('@type') == 'FAQPage']
        self.assertEqual(len(faq), 1)
        schema = [(e['name'], e['acceptedAnswer']['text']) for e in faq[0]['mainEntity']]
        visible = _visible_faq(html)
        self.assertEqual(visible, schema)
        self.assertEqual(schema, list(expected))

    def assert_one_document_end(self, html):
        for tag in ('</head>', '</body>', '</html>'):
            self.assertEqual(html.count(tag), 1, tag)


@override_settings(SITE_URL='https://www.dasandpartners.com')
class HomeSeoTests(FaqSchemaMixin, TestCase):
    def test_home_title_h1_and_faq(self):
        import re
        from das_app.seo_content import HOME_FAQ
        r = self.client.get('/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('<title>Top Engineering Consultancy in the UAE | Das And Partners</title>', html)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S).group(1)
        for city in ('Dubai', 'Abu Dhabi', 'Sharjah'):
            self.assertIn(city, h1)
        self.assert_faq_matches(html, HOME_FAQ)
        self.assert_one_document_end(html)
        org = [b for b in _ld_blocks(html) if 'Organization' in (b.get('@type') or [])][0]
        self.assertEqual(org['foundingDate'], '2014')
        self.assertEqual(org['address']['addressLocality'], 'Abu Dhabi')
        self.assertNotIn('aggregateRating', org)

    def test_about_and_our_work_titles(self):
        about = self.client.get(reverse('about')).content.decode()
        self.assertIn('<title>About Our Engineering Consultancy Firm | Das And Partners</title>', about)
        self.assertIn('Engineering Consultancy Firm in Abu Dhabi', about)
        self.assertNotIn('display: none; visibility: hidden', about)
        work = self.client.get(reverse('our_work')).content.decode()
        self.assertIn('<title>Engineering Projects in Abu Dhabi &amp; UAE | Das And Partners</title>', work)


@override_settings(SITE_URL='https://www.dasandpartners.com')
class CityPageTests(FaqSchemaMixin, TestCase):
    CITIES = [
        ('engineering_consultants_dubai', '/engineering-consultants-dubai', 'dubai', 'Dubai'),
        ('engineering_consultants_abu_dhabi', '/engineering-consultants-abu-dhabi', 'abu-dhabi', 'Abu Dhabi'),
        ('engineering_consultants_sharjah', '/engineering-consultants-sharjah', 'sharjah', 'Sharjah'),
    ]

    def test_city_pages(self):
        import re
        from das_app.seo_content import CITY_FAQ
        sitemap = self.client.get('/sitemap.xml').content.decode()
        llms = self.client.get('/llms.txt').content.decode()
        for name, path, key, city in self.CITIES:
            self.assertEqual(reverse(name), path)
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            html = r.content.decode()
            self.assertIn(f'<title>Best Engineering Consultants in {city} | Das And Partners</title>', html)
            self.assertEqual(len(re.findall(r'<h1[\s>]', html)), 1, path)
            self.assert_faq_matches(html, CITY_FAQ[key])
            self.assertEqual(len(CITY_FAQ[key]), 6)
            crumbs = [b for b in _ld_blocks(html) if b.get('@type') == 'BreadcrumbList']
            self.assertEqual(len(crumbs), 1, path)
            self.assertEqual(crumbs[0]['itemListElement'][-1]['item'], 'https://www.dasandpartners.com' + path)
            self.assert_one_document_end(html)
            sister = 'https://www.dasandpartnersengineering.com/engineering-consultancy-' + key
            self.assertEqual(html.count(sister), 1, path)
            self.assertIn(f'<loc>https://www.dasandpartners.com{path}</loc>', sitemap)
            self.assertIn(f'(https://www.dasandpartners.com{path})', llms)
