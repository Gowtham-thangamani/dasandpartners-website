from django.urls import path
from django.views.generic import RedirectView
from .views import *
from .views import city_page

# Old addresses whose content was lost with the previous server. Google still visits them, so each
# one goes to the closest live page. If a post is ever restored under the same slug, remove its line
# here, because these routes are matched before the news and blog pages.
RETIRED_ADDRESSES = {
    'index.html': '/',
    'news/january-2025': '/news',
    'news/february-2025': '/news',
    'news/march-2025': '/news',
    'news/april-2025': '/news',
    'news/may-2025': '/news',
    'news/das-partners-every-milestone-is-powered': '/news',
    'blog/economic-engineering-design-smart-projects': '/blogs',
    'blog/enhancing-areas-with-the-finest-architectural': '/blogs',
    'blog/safe-engineering-design-protecting-lives': '/blogs',
    'blog/service-spotlight-fire-life-safety-engineering': '/blog/fire-safety-and-compliance-systems',
}

urlpatterns = [
    path(old, RedirectView.as_view(url=target, permanent=True)) for old, target in RETIRED_ADDRESSES.items()
] + [
    path('', home, name='home'),
    path('about-us', about, name='about'),
    path('our-expertise', our_expertise, name='our_expertise'),
    path('our-work', our_work, name='our_work'),
    path('news', news, name='news'),
    path('news/<slug:slug>', news_details, name='news_details'),
    path('blogs', blogs, name='blogs'),
    path('blog/<slug:slug>', blog_details, name='blog_details'),
    path('careers', careers, name='careers'),
    path('jobs-feed', jobs_feed, name='jobs_feed'),
    path('apply', apply, name='apply'),
    path('project-enquiry', project_enquiry, name='project_enquiry'),
    path('contact-us', contact, name='contact'),
    path('our-people', our_people, name='our_people'),
    path('gallery', gallery, name='gallery'),
    path('architectural-engineering', architectural_engineering, name='architectural_engineering'),
    path('architect-of-record', architect_of_record, name='architect_of_record'),
    path('oil-and-gas-engineering', oil_and_gas_engineering, name='oil_and_gas_engineering'),
    path('structural-engineering', structural_engineering, name='structural_engineering'),
    path('infrastructure', infrastructure, name='infrastructure'),
    path('construction-engineering', construction_engineering, name='construction_engineering'),
    path('mep-engineering', mep_engineering, name='mep_engineering'),
    path('project_management', project_management, name='project_management'),
    path('villa_design', villa_design, name='villa_design'),
    path('villa-design-abu-dhabi', villa_design_abu_dhabi, name='villa_design_abu_dhabi'),
    path('interior_design', interior_design, name='interior_design'),
    path('building-information-modeling', building_information_modeling, name='building_information_modeling'),
    path('lead-consultant', lead_consultant, name='lead_consultant'),
    path('contract-cost-consultancy', contract_cost_consultancy, name='contract_cost_consultancy'),
    path('facilities-management-consultancy', facilities_management_consultancy, name='facilities_management_consultancy'),
    path('renewable-energy-consultants', renewable_energy_consultants, name='renewable_energy_consultants'),
    path('mall-management-consultants', mall_management_consultants, name='mall_management_consultants'),
    path('leed-consultants', leed_consultants, name='leed_consultants'),
    path('electrical-engineering-consultancy', electrical_engineering_consultancy, name='electrical_engineering_consultancy'),

    # City landing pages (client guides). The sister site www.dasandpartnersengineering.com has its
    # own /engineering-consultancy-<city> pages; these are written separately and link to them.
    path('engineering-consultants-dubai', city_page('dubai'), name='engineering_consultants_dubai'),
    path('engineering-consultants-abu-dhabi', city_page('abu-dhabi'), name='engineering_consultants_abu_dhabi'),
    path('engineering-consultants-sharjah', city_page('sharjah'), name='engineering_consultants_sharjah'),

    path('life', life_at_dap, name='life_at_dap'),

    path('login', login, name='login'),

    path('subscribe/', subscribe_newsletter, name='subscribe_newsletter'),

    # New Service URLs
    path('csa-services', csa_services, name='csa_services'),
    path('mep-services', mep_services, name='mep_services'),
    path('eit-services', eit_services, name='eit_services'),
    path('hsse-services', hsse_services, name='hsse_services'),
    path('bim-services', bim_services, name='bim_services'),
    path('contract-administration', contract_administration, name='contract_administration'),

    # Unified expertise URL pattern
    path('expertise/<str:expertise_key>', unified_expertise, name='unified_expertise'),

    # Expertise areas listed on /our-expertise that have no page of their own yet: these
    # send visitors back to /our-expertise (temporary redirect) instead of a 404.
    # Add a complete EXPERTISE_DATA entry and switch the route to unified_expertise to publish one.
    path('highways-bridges', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='highways_bridges'),
    path('transport-planning', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='transport_planning'),
    path('landscaping-public-realm', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='landscaping_public_realm'),
    path('urban-master-planning', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='urban_master_planning'),
    path('environmental', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='environmental'),
    path('industrial-design', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='industrial_design'),
    path('infrastructure-transport', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='infrastructure_transport'),
    path('landscape', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='landscape'),
    path('land-surveying', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='land_surveying'),
    path('urban-master-planning-2', RedirectView.as_view(pattern_name='our_expertise', permanent=False), name='urban_master_planning_2'),
    path('process-engineering', unified_expertise, {'expertise_key': 'process_engineering'}, name='process_engineering'),

    # Authentication URLs
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    
    # Content Management Portal URLs
    path('content-dashboard/', content_dashboard, name='content_dashboard'),
    path('add-news/', add_news, name='add_news'),
    path('add-blog/', add_blog, name='add_blog'),
    path('news-list/', news_list, name='news_list'),
    path('blog-list/', blog_list, name='blog_list'),
    path('edit-news/<int:news_id>/', edit_news, name='edit_news'),
    path('edit-blog/<int:blog_id>/', edit_blog, name='edit_blog'),
    path('delete-news/<int:news_id>/', delete_news, name='delete_news'),
    path('delete-blog/<int:blog_id>/', delete_blog, name='delete_blog'),

]
