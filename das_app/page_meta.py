"""Per-page <title> and meta description.

Every page used to share one generic title ("Das And Partners Engineering Consultants in
Abu Dhabi"). base.html now prints PAGE_TITLE / PAGE_DESCRIPTION:

* static pages get theirs from PAGES, looked up by URL name (context processor below);
* blog, news and expertise views pass their own, built from the page's data, which
  override the context processor's values.

Titles are at most 60 characters with the brand at the end; descriptions at most 155.
"""
from django.utils.html import strip_tags
from django.utils.text import Truncator

BRAND = 'Das And Partners'
TITLE_MAX = 60
DESCRIPTION_MAX = 155

DEFAULT_TITLE = 'Engineering Consultants in Abu Dhabi | Das And Partners'
DEFAULT_DESCRIPTION = ('Das And Partners - engineering consultants in Abu Dhabi, Dubai and Sharjah '
                       'for design, supervision, BIM and NOC permitting services.')

# URL name -> (page name, description). The page name gets " | Das And Partners" appended.
PAGES = {
    'home': ('Engineering Consultants in Abu Dhabi',
             'Das And Partners is an engineering consultancy in Abu Dhabi, Dubai and Sharjah '
             'offering design, supervision, BIM and authority approval services.'),
    'about': ('About Us - Engineering Consultancy',
              'Learn about Das And Partners: our story, mission and the multidisciplinary engineering '
              'team delivering projects across the UAE.'),
    'our_expertise': ('Our Expertise - Engineering Services',
                      'Explore our engineering expertise: architecture, structural, MEP, infrastructure, '
                      'BIM, project management and consultancy services in the UAE.'),
    'our_work': ('Our Work - Engineering Projects',
                 'A selection of residential, commercial and infrastructure projects designed and '
                 'supervised by Das And Partners across the UAE.'),
    'our_people': ('Our People - Leadership and Team',
                   'Meet the engineers, architects and leaders behind Das And Partners engineering '
                   'consultancy in Abu Dhabi.'),
    'news': ('News - Project and Industry Updates',
             'Latest project news, company announcements and UAE construction industry updates '
             'from Das And Partners.'),
    'blogs': ('Blog - Engineering Insights',
              'Articles on engineering, design, construction, sustainability and authority approvals '
              'in the UAE from the Das And Partners team.'),
    'careers': ('Careers - Engineering Jobs in the UAE',
                'Join Das And Partners. See current engineering and design vacancies in Abu Dhabi '
                'and apply online.'),
    'contact': ('Contact Us - Abu Dhabi Office',
                'Contact Das And Partners for engineering consultancy, design and supervision '
                'enquiries in Abu Dhabi, Dubai and Sharjah.'),
    'gallery': ('Gallery - Life and Events',
                'Photos from Das And Partners team events, sports, cultural celebrations, CSR '
                'activities and annual dinners.'),
    'life_at_dap': ('Life at Das And Partners',
                    'What it is like to work at Das And Partners: our culture, workplace and the '
                    'people who make it.'),
    'login': ('Content Portal Login',
              'Sign in to the Das And Partners content portal.'),
    'architectural_engineering': ('Architectural Engineering in Abu Dhabi',
                                  'Architectural engineering and design services in Abu Dhabi that '
                                  'blend creative design with precise, buildable engineering.'),
    'architect_of_record': ('Architect of Record Services in Abu Dhabi',
                            'Architect of Record services in Abu Dhabi: design responsibility, '
                            'authority submissions and project coordination.'),
    'oil_and_gas_engineering': ('Oil and Gas Engineering Consultants',
                                'Oil and gas engineering consultancy in the UAE covering design, '
                                'safety and project support for energy facilities.'),
    'structural_engineering': ('Structural Engineering Consultants',
                               'Structural engineering consultants in Abu Dhabi for concrete, steel '
                               'and composite structures, from analysis to design.'),
    'infrastructure': ('Infrastructure and Utilities Consultants',
                       'Infrastructure and utilities engineering in Abu Dhabi: roads, drainage, '
                       'water and power networks designed for the long term.'),
    'construction_engineering': ('Construction Engineering Services',
                                 'Construction engineering and site supervision services in Abu Dhabi '
                                 'that keep projects safe, on time and on budget.'),
    'mep_engineering': ('MEP Engineering Consultants in Abu Dhabi',
                        'MEP engineering consultants in Abu Dhabi designing efficient mechanical, '
                        'electrical and plumbing systems for buildings.'),
    'project_management': ('Project Management Consultants',
                           'Project management consultancy in Abu Dhabi: planning, cost control, risk '
                           'management and delivery from concept to handover.'),
    'villa_design': ('Villa Design and Engineering Services',
                     'Villa design and engineering services in the UAE: architecture, structure and '
                     'MEP for private homes, from concept to approval.'),
    'villa_design_abu_dhabi': ('Villa Design in Abu Dhabi',
                               'Luxury and private villa design in Abu Dhabi, with architectural, '
                               'structural and authority approval support.'),
    'interior_design': ('Interior Design Consultants in Abu Dhabi',
                        'Interior design services in Abu Dhabi for residential, commercial and '
                        'hospitality spaces, from concept to fit-out.'),
    'building_information_modeling': ('Building Information Modeling (BIM)',
                                      'Building Information Modeling in Abu Dhabi: 3D models, clash '
                                      'detection and coordinated drawings for every discipline.'),
    'lead_consultant': ('Lead Consultant Services in Abu Dhabi',
                        'Lead consultant services in Abu Dhabi: coordinating design teams, approvals '
                        'and supervision under one accountable consultant.'),
    'contract_cost_consultancy': ('Contract and Cost Consultancy',
                                  'Contract and cost consultancy in Abu Dhabi: estimates, tendering, '
                                  'cost control and contract management.'),
    'facilities_management_consultancy': ('Facilities Management Consultancy',
                                          'Facilities management consultancy in the UAE: maintenance '
                                          'strategies, audits and operational efficiency.'),
    'renewable_energy_consultants': ('Renewable Energy Consultants in the UAE',
                                     'Renewable energy consultants in the UAE for solar and '
                                     'energy-efficient building design and feasibility studies.'),
    'mall_management_consultants': ('Mall Management Consultants',
                                    'Mall management consultancy in the UAE: operations, maintenance '
                                    'planning and tenant coordination for retail centres.'),
    'leed_consultants': ('LEED and Sustainability Consultants',
                         'LEED and green building consultants in Abu Dhabi supporting certification, '
                         'Estidama and sustainable design.'),
    'electrical_engineering_consultancy': ('Electrical Engineering Consultancy',
                                           'Electrical engineering consultancy in Abu Dhabi: power '
                                           'distribution, lighting and low-current system design.'),
    'csa_services': ('Civil, Structural and Architectural Services',
                     'Civil, structural and architectural (CSA) engineering services for buildings '
                     'and industrial facilities in the UAE.'),
    'mep_services': ('MEP Services - Integrated Building Systems',
                     'Mechanical, electrical and plumbing (MEP) design and supervision services for '
                     'buildings and facilities in the UAE.'),
    'eit_services': ('EIT Services - Instrumentation and Telecom',
                     'Electronics, instrumentation and telecommunication (EIT) engineering services '
                     'for modern facilities in the UAE.'),
    'hsse_services': ('HSSE Services - Health, Safety and Environment',
                      'Health, safety, security and environment (HSSE) services, audits and '
                      'compliance support for UAE projects.'),
    'bim_services': ('BIM Services - Modeling and Coordination',
                     'BIM services in the UAE: 3D modeling, clash detection, coordination and '
                     'documentation for design and construction.'),
    'contract_administration': ('Contract Administration Services',
                                'Contract administration services in the UAE: contract management, '
                                'claims, variations and procurement support.'),
}


def make_title(name):
    """'<name> | Das And Partners', shortened at a word boundary to fit TITLE_MAX."""
    name = ' '.join(strip_tags(str(name or '')).split())
    suffix = f' | {BRAND}'
    if not name:
        return DEFAULT_TITLE
    if name == BRAND:
        return BRAND
    room = TITLE_MAX - len(suffix)
    if len(name) > room:
        name = Truncator(name).chars(room, truncate='…')
    return name + suffix


def make_description(text, fallback=DEFAULT_DESCRIPTION):
    text = ' '.join(strip_tags(str(text or '')).split())
    if not text:
        text = fallback
    if len(text) > DESCRIPTION_MAX:
        text = Truncator(text).chars(DESCRIPTION_MAX, truncate='…')
    return text


def page_meta(request):
    """Context processor: PAGE_TITLE / PAGE_DESCRIPTION for the current URL name."""
    match = getattr(request, 'resolver_match', None)
    entry = PAGES.get(match.url_name) if match else None
    if not entry:
        return {'PAGE_TITLE': DEFAULT_TITLE, 'PAGE_DESCRIPTION': DEFAULT_DESCRIPTION}
    name, description = entry
    return {'PAGE_TITLE': make_title(name), 'PAGE_DESCRIPTION': make_description(description)}


def meta_for_blog(blog):
    title = getattr(blog, 'meta_title', '') or blog.title
    description = (getattr(blog, 'meta_description', '') or blog.excerpt
                   or Truncator(strip_tags(blog.content or '')).words(40, truncate=''))
    return {'PAGE_TITLE': make_title(title),
            'PAGE_DESCRIPTION': make_description(description, fallback=blog.title)}


def meta_for_news(news):
    description = news.excerpt or Truncator(strip_tags(getattr(news, 'content', '') or '')).words(40, truncate='')
    return {'PAGE_TITLE': make_title(news.title),
            'PAGE_DESCRIPTION': make_description(description, fallback=news.title)}


def meta_for_expertise(data):
    name = f"{data['title']} in Abu Dhabi"
    if len(name) > TITLE_MAX - len(f' | {BRAND}'):
        name = data['title']
    return {'PAGE_TITLE': make_title(name),
            'PAGE_DESCRIPTION': make_description(data.get('hero_description') or data.get('overview_description'))}
