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
