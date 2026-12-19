"""robots.txt, sitemap.xml and the canonical URL for dasandpartners.com.

Both files returned 404 and no page had a canonical tag. The site answers on
http/https and with/without www, so every page carries a canonical pointing at
SITE_URL (https://www.dasandpartners.com unless the SITE_URL env var says otherwise).
"""
from django.conf import settings
from django.http import HttpResponse
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.utils.html import escape

from .models import Blogs, News


def site_url():
    return (getattr(settings, 'SITE_URL', '') or 'https://www.dasandpartners.com').rstrip('/')


# Public pages, by URL name. Logins, forms that only make sense from a link
# (apply, project-enquiry), the content portal and feeds are left out on purpose.
SITEMAP_PAGES = [
    ('home', '1.0'), ('about', '0.8'), ('our_expertise', '0.8'), ('our_work', '0.8'),
    ('our_people', '0.6'), ('careers', '0.6'), ('life_at_dap', '0.5'), ('gallery', '0.5'),
    ('contact', '0.7'), ('blogs', '0.7'), ('news', '0.6'),
    ('architectural_engineering', '0.7'), ('architect_of_record', '0.7'),
    ('oil_and_gas_engineering', '0.7'), ('structural_engineering', '0.7'),
    ('infrastructure', '0.7'), ('construction_engineering', '0.7'), ('mep_engineering', '0.7'),
    ('project_management', '0.7'), ('villa_design', '0.7'), ('villa_design_abu_dhabi', '0.7'),
    ('interior_design', '0.7'), ('building_information_modeling', '0.7'), ('lead_consultant', '0.7'),
    ('contract_cost_consultancy', '0.7'), ('facilities_management_consultancy', '0.7'),
    ('renewable_energy_consultants', '0.7'), ('mall_management_consultants', '0.7'),
    ('leed_consultants', '0.7'), ('electrical_engineering_consultancy', '0.7'),
    ('csa_services', '0.7'), ('mep_services', '0.7'), ('eit_services', '0.7'),
    ('hsse_services', '0.7'), ('bim_services', '0.7'), ('contract_administration', '0.7'),
    ('process_engineering', '0.7'),
    ('engineering_consultants_dubai', '0.8'), ('engineering_consultants_abu_dhabi', '0.8'),
    ('engineering_consultants_sharjah', '0.8'),
]
# Not listed: the /highways-bridges ... /urban-master-planning-2 "expertise" URLs. They have
# no page yet and redirect to /our-expertise, so they are not final 200 pages.


def sitemap_paths():
    """(path, lastmod date or None, priority) for every public page, blog and news item."""
    out = []
    for name, prio in SITEMAP_PAGES:
        try:
            out.append((reverse(name), None, prio))
        except NoReverseMatch:
            continue
    now = timezone.now()
    for b in Blogs.objects.filter(is_published=True, added_date__lte=now).order_by('-added_date'):
        if b.slug:
            out.append((reverse('blog_details', args=[b.slug]), b.added_date, '0.6'))
    for n in News.objects.filter(added_date__lte=now).order_by('-added_date'):
        if n.slug:
            out.append((reverse('news_details', args=[n.slug]), n.added_date, '0.5'))
    return out


def sitemap_xml(request):
    base = site_url()
    rows = []
    for path, lastmod, prio in sitemap_paths():
        lm = f'<lastmod>{lastmod.date().isoformat()}</lastmod>' if lastmod else ''
        rows.append(f'  <url><loc>{escape(base + path)}</loc>{lm}<priority>{prio}</priority></url>')
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + '\n'.join(rows) + '\n</urlset>\n')
    return HttpResponse(body, content_type='application/xml')


def robots_txt(request):
    body = '\n'.join([
        'User-agent: *',
        'Disallow: /admin/',
        'Disallow: /login',
        'Disallow: /logout/',
        'Disallow: /content-dashboard/',
        'Disallow: /ckeditor/',
        'Disallow: /captcha/',
        '',
        f'Sitemap: {site_url()}/sitemap.xml',
        '',
    ])
    return HttpResponse(body, content_type='text/plain')


def canonical(request):
    """Template context: CANONICAL_URL (SITE_URL + path, query string dropped) and SITE_URL."""
    return {'CANONICAL_URL': site_url() + request.path, 'SITE_URL': site_url()}

# IndexNow (Bing, Yandex, etc.): the key file must be served at /<key>.txt
INDEXNOW_KEY = '61e8ab87dbc3f58009365143fa8e5537'


def indexnow_key(request):
    return HttpResponse(INDEXNOW_KEY, content_type='text/plain')


# llms.txt: a plain-text summary of the site for AI assistants and AI search (https://llmstxt.org).
LLMS_PAGES = [
    ('home', 'Home'), ('about', 'About DAS & Partners'), ('our_expertise', 'Our expertise'),
    ('our_work', 'Projects'), ('contact', 'Contact and offices'),
    ('engineering_consultants_dubai', 'Engineering consultants in Dubai: client guide'),
    ('engineering_consultants_abu_dhabi', 'Engineering consultants in Abu Dhabi: client guide'),
    ('engineering_consultants_sharjah', 'Engineering consultants in Sharjah: client guide'),
    ('architectural_engineering', 'Architectural engineering'), ('structural_engineering', 'Structural engineering'),
    ('mep_engineering', 'MEP engineering'), ('infrastructure', 'Infrastructure engineering'),
    ('oil_and_gas_engineering', 'Oil and gas engineering'), ('project_management', 'Project management'),
    ('villa_design', 'Villa design'), ('villa_design_abu_dhabi', 'Villa design in Abu Dhabi'),
    ('interior_design', 'Interior design'), ('bim_services', 'BIM services'),
    ('lead_consultant', 'Lead consultant'), ('architect_of_record', 'Architect of record'),
    ('contract_cost_consultancy', 'Cost consultancy'), ('renewable_energy_consultants', 'Renewable energy consultants'),
    ('leed_consultants', 'LEED consultants'), ('electrical_engineering_consultancy', 'Electrical engineering'),
    ('csa_services', 'Civil and structural (CSA) services'), ('facilities_management_consultancy', 'Facilities management'),
    ('blogs', 'Blog'), ('news', 'News'),
]


def llms_txt(request):
    base = site_url()
    lines = [
        '# DAS & Partners Engineering Consultancy',
        '',
        '> Multidisciplinary engineering consultancy founded in Abu Dhabi in 2014, with offices in '
        'Abu Dhabi, Dubai and Sharjah. 125+ engineers and 2,500+ projects across 15+ countries. '
        'Services: architecture, structural, MEP, infrastructure, BIM, project management, '
        'authority approvals and site supervision across the UAE. ISO 9001 certified.',
        '',
        '## Key pages',
    ]
    for name, label in LLMS_PAGES:
        try:
            lines.append(f'- [{label}]({base}{reverse(name)})')
        except NoReverseMatch:
            continue
    posts = Blogs.objects.filter(is_published=True, added_date__lte=timezone.now()).order_by('-added_date')[:25]
    posts = [b for b in posts if b.slug]
    if posts:
        lines += ['', '## Latest articles']
        for b in posts:
            lines.append(f'- [{b.title}]({base}{reverse("blog_details", args=[b.slug])})')
    lines += ['', '## Related', '- [DAS & Partners Engineering (main engineering site)](https://www.dasandpartnersengineering.com/)', '']
    return HttpResponse('\n'.join(lines), content_type='text/plain; charset=utf-8')
