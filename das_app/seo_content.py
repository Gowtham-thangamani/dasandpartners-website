"""FAQ text for the home page and the three city landing pages.

Each FAQ is rendered twice from the same data: as the visible accordion (templates/
partials/seo_faq.html) and as FAQPage JSON-LD (faq_jsonld below), so the two never drift.
Only the facts the company has published may be used here: founded in Abu Dhabi in 2014;
offices in Abu Dhabi, Dubai and Sharjah since 2017; ISO 9001; 125+ engineers; 2,500+
projects; 15+ countries; registered and approved by Dubai Municipality for all disciplines.
"""
import json

from django.utils.safestring import mark_safe

PHONE = '+971 54 232 3852'

HOME_FAQ = [
    ('Who is the best engineering consultant in Dubai?',
     'It depends on the project. In Dubai, look for a consultant registered with Dubai Municipality '
     'that has recently submitted to the authority governing your plot (DM, DDA or Trakhees) and to '
     'Dubai Civil Defence, DEWA and RTA. Dubai Municipality has registered and approved DAS & Partners '
     'across all engineering disciplines, and the firm has a Dubai office in Business Bay.'),
    ('Who is the best engineering consultant in Abu Dhabi?',
     'The right choice is a consultant that knows DMT and ADM permits, Abu Dhabi Civil Defence, '
     'TAQA/ADDC connections and Estidama, and, for industrial sites, ADNOC, KEZAD or ICAD '
     'requirements. Founded in Abu Dhabi in 2014, DAS & Partners has its corporate office at '
     'Addax Tower, Reem Island.'),
    ('Who is the best engineering consultant in Sharjah?',
     'Check that the consultant works regularly with Sharjah Municipality, Sharjah Civil Defence and '
     'SEWA, and with SAIF Zone or Hamriyah Free Zone if your plot is in a free zone. DAS & Partners '
     'has had an office in Sharjah since 2017, at City Gate Tower on Al Ittihad Street.'),
    ('What are the top engineering consultancies in the UAE?',
     'Published lists vary and use different methods, so compare firms on the same points: '
     'experience with the authorities in your emirate, disciplines held in-house, an ISO 9001 '
     'quality system, a record of similar projects and supervision through to completion. For '
     'reference, DAS & Partners has 125+ engineers, 2,500+ projects in 15+ countries and offices in '
     'Abu Dhabi, Dubai and Sharjah.'),
    ('Is DAS & Partners an engineering consultancy or an engineering company?',
     'Both descriptions fit. DAS & Partners is an engineering consultancy that works for the client: '
     'it designs, obtains authority approvals and supervises the contractor. It is also an '
     'engineering company of 125+ engineers covering architecture, structural, MEP, infrastructure '
     'and BIM.'),
    ('Which emirates does DAS & Partners work in?',
     'DAS & Partners has offices in Abu Dhabi, Dubai and Sharjah, with further offices in Al Ain and '
     'Fujairah, and works on projects across the UAE, including Ruwais, Ras Al Khaimah, Ajman and '
     'Umm Al Quwain, as well as on projects in 15+ countries.'),
    ('Does DAS & Partners handle authority approvals in Dubai, Abu Dhabi and Sharjah?',
     'Yes. Authority approval and NOC permitting is one of the core services. The team prepares and '
     'follows up submissions to the municipality, Civil Defence, utility and road authorities in each '
     'emirate, as well as to industrial areas such as ICAD in Abu Dhabi.'),
    ('How do I get a quote?',
     'Send the project location, plot details, a short brief and any existing drawings through the '
     'contact page, or call ' + PHONE + '. The team confirms the scope and the approvals involved, '
     'then sends a fee proposal.'),
]

CITY_FAQ = {
    'dubai': [
        ('Who is the best engineering consultant in Dubai for my project?',
         'The best fit is a consultant that has recently obtained approvals from the authority that '
         'controls your plot, whether DM, DDA or Trakhees, and that has the disciplines your building '
         'needs in its own team. Ask for similar Dubai projects and the role the firm held on each.'),
        ('What documents do I need before appointing an engineering consultant in Dubai?',
         'Prepare the title deed, the affection plan for the plot, any master developer NOC or '
         'design guidelines, your brief with the intended use and size, and the budget range. For an '
         'existing building, add the as-built drawings and the current completion certificate.'),
        ('How do I know which authority approves my building in Dubai?',
         'The affection plan and the location of the plot decide it. Most plots are permitted by '
         'Dubai Municipality, plots inside DDA communities by Dubai Development Authority, and plots '
         'in Jebel Ali and other PCFC areas by Trakhees. Civil Defence, DEWA and RTA approvals follow '
         'in each case.'),
        ('Is DAS & Partners registered with Dubai Municipality?',
         'Yes. The firm is registered and approved by Dubai Municipality across all engineering '
         'disciplines and has had an office in Dubai since 2017.'),
        ('Can one consultant handle design, approvals and supervision in Dubai?',
         'Yes. Appointing one consultant for design, authority approvals and site supervision keeps '
         'responsibility in one place, from the first concept drawing to the completion certificate.'),
        ('Where is the DAS & Partners office in Dubai?',
         'Office 3409, 34th Floor, The Citadel Tower, Business Bay, Dubai. Telephone +971 4 285 1590.'),
    ],
    'abu-dhabi': [
        ('Who is the best engineering consultant in Abu Dhabi for my project?',
         'Choose the consultant whose recent work matches your project type and your municipality: '
         'Abu Dhabi City, Al Ain or Al Dhafra. Industrial projects also need a team that has worked to '
         'ADNOC standards or within KEZAD or ICAD.'),
        ('What documents should I prepare before appointing an engineering consultant in Abu Dhabi?',
         'Have the title deed or ownership document, the site plan issued for the plot, any developer '
         'or asset-owner NOCs, a written brief and a budget range. Industrial clients should add '
         'process data, equipment lists and the operator\'s engineering standards.'),
        ('Does every new building in Abu Dhabi need an Estidama rating?',
         'Yes. New buildings in Abu Dhabi must achieve a minimum Estidama Pearl rating, with a design '
         'rating during design and a construction rating before completion, so sustainability should '
         'be part of the brief from the start.'),
        ('Which approvals does an industrial project in Abu Dhabi need?',
         'Alongside the municipal permit and Abu Dhabi Civil Defence approval, an industrial project '
         'usually needs the zone authority\'s approval in KEZAD or ICAD, utility NOCs from TAQA/ADDC '
         'and, for work in or near ADNOC assets, ADNOC NOCs.'),
        ('When was DAS & Partners founded?',
         'The firm was founded in Abu Dhabi in 2014. It has since grown to 125+ engineers and '
         'offices in Abu Dhabi, Dubai and Sharjah.'),
        ('Where is the DAS & Partners office in Abu Dhabi?',
         'Office 1303 - 1304, 13th Floor, Addax Tower, Reem Island, Abu Dhabi. Telephone '
         '+971 2 546 4741.'),
    ],
    'sharjah': [
        ('Who is the best engineering consultant in Sharjah for my project?',
         'Look for a consultant with recent Sharjah Municipality permits, Sharjah Civil Defence '
         'approvals and SEWA connections for buildings like yours. For free zone plots, ask about '
         'experience in SAIF Zone or Hamriyah Free Zone.'),
        ('What documents do I need to start a project in Sharjah?',
         'Prepare the title deed, the site plan for the plot, a copy of the owner\'s Emirates ID or '
         'trade licence, your brief and a budget range. For an extension or alteration, add the '
         'approved drawings and completion certificate of the existing building.'),
        ('Which authority approves buildings in Sharjah?',
         'Sharjah Municipality issues building permits in Sharjah city, Sharjah Civil Defence reviews '
         'fire and life safety, and SEWA approves electricity, water and gas connections. SAIF Zone and '
         'Hamriyah Free Zone review projects inside their own boundaries.'),
        ('What happens after the building permit is issued in Sharjah?',
         'The consultant prepares tender documents, helps compare contractor bids, then supervises '
         'construction, arranges the Civil Defence and SEWA inspections and applies for the '
         'completion certificate once the building is finished.'),
        ('Does DAS & Partners supervise construction in Sharjah?',
         'Yes. Site supervision through to the completion certificate is part of the standard '
         'design-and-supervision appointment, and the same team that prepared the drawings follows '
         'them on site.'),
        ('Where is the DAS & Partners office in Sharjah?',
         '10th Floor, City Gate Tower, Al Ittihad Street, Sharjah. Telephone +971 6 561 0096.'),
    ],
}


def faq_items(pairs):
    return [{'q': q, 'a': a} for q, a in pairs]


def faq_jsonld(pairs):
    """FAQPage JSON-LD as a string safe to place inside <script type="application/ld+json">."""
    data = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q,
             'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in pairs
        ],
    }
    text = json.dumps(data, ensure_ascii=False, indent=1)
    # A literal "</" would end the script element early; "<\/" is the same JSON string.
    return mark_safe(text.replace('</', '<\\/'))


def faq_context(pairs):
    return {'faqs': faq_items(pairs), 'faq_jsonld': faq_jsonld(pairs)}
