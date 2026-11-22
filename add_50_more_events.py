import os
from datetime import timedelta
from app import create_app, db
from app.models import Category, Event, Registration, User, utc_now

app = create_app('development')

with app.app_context():
    admin = User.query.filter_by(email='admin@eventflow.com').first()
    admin_id = admin.id if admin else None
    categories = {c.name: c for c in Category.query.all()}
    now = utc_now()

    new_events_data = [
        # 1
        {
            'event_code': 'FINTEC-LAG-51',
            'name': 'Lagos Fintech Summit 2027',
            'category': 'Conference',
            'venue': 'Eko Hotel & Suites, Victoria Island, Lagos',
            'event_date': now + timedelta(days=10),
            'max_capacity': 800,
            'description': 'The Lagos Fintech Summit brings together Africa\'s top financial technology innovators, regulators, and investors. Attendees will explore trends in digital banking, mobile payments, and blockchain adoption across Nigeria. This is the definitive gathering for fintech professionals shaping the future of African finance.',
        },
        # 2
        {
            'event_code': 'AGRI-KN-51',
            'name': 'Kano Agricultural Innovation Forum',
            'category': 'Conference',
            'venue': 'Kano State Trade and Investment Expo Centre, Kano',
            'event_date': now + timedelta(days=15),
            'max_capacity': 600,
            'description': 'This forum convenes farmers, agritech startups, and government officials to discuss modern farming techniques applicable to Northern Nigeria. Topics include irrigation, soil management, and digital tools for smallholder farmers. Participants will gain actionable insights into boosting crop yields and market access.',
        },
        # 3
        {
            'event_code': 'HLTH-ABJ-51',
            'name': 'Abuja Healthcare Technology Conference',
            'category': 'Conference',
            'venue': 'Transcorp Hilton, Maitama, Abuja',
            'event_date': now + timedelta(days=20),
            'max_capacity': 500,
            'description': 'Healthcare professionals and technology leaders will converge to discuss telemedicine, electronic health records, and AI-driven diagnostics in Nigeria. The conference features keynote sessions from leading physicians and healthtech founders. Attendees leave with frameworks for deploying scalable digital health solutions.',
        },
        # 4
        {
            'event_code': 'AI-TECH-PH-51',
            'name': 'Port Harcourt AI & Data Science Meetup',
            'category': 'Meetup',
            'venue': 'Innovation Hub, GRA Phase 2, Port Harcourt',
            'event_date': now + timedelta(days=7),
            'max_capacity': 150,
            'description': 'A community-driven meetup for AI enthusiasts, data scientists, and machine-learning engineers in Rivers State. Members present projects, share career tips, and collaborate on open-source Nigerian datasets. New attendees are warmly welcomed regardless of experience level.',
        },
        # 5
        {
            'event_code': 'EDU-IBD-51',
            'name': 'Ibadan Education Reform Workshop',
            'category': 'Workshop',
            'venue': 'University of Ibadan Conference Centre, Ibadan',
            'event_date': now + timedelta(days=25),
            'max_capacity': 200,
            'description': 'This hands-on workshop gathers educators, curriculum designers, and policy makers to co-create modern STEM curricula for Nigerian secondary schools. Facilitators guide participants through project-based learning models and digital classroom strategies. Each participant leaves with a ready-to-deploy lesson plan template.',
        },
        # 6
        {
            'event_code': 'OIL-GAS-PH-52',
            'name': 'Oil & Gas Sustainability Seminar – Port Harcourt',
            'category': 'Seminar',
            'venue': 'Novotel Port Harcourt, Port Harcourt',
            'event_date': now + timedelta(days=30),
            'max_capacity': 300,
            'description': 'Industry experts examine the environmental and economic implications of Nigeria\'s energy transition away from fossil fuels. The seminar covers carbon trading, renewable energy integration, and regulatory compliance for upstream operators. Panellists include executives from major IOCs operating in the Niger Delta.',
        },
        # 7
        {
            'event_code': 'WMSTEM-ABJ-51',
            'name': 'Women in STEM Leadership Summit – Abuja',
            'category': 'Conference',
            'venue': 'Sheraton Abuja Hotel, Abuja',
            'event_date': now + timedelta(days=35),
            'max_capacity': 400,
            'description': 'Celebrating and amplifying the voices of Nigerian women in science, technology, engineering, and mathematics. The summit features mentorship roundtables, keynote addresses by pioneering women in tech, and a pitch competition for female-led STEM startups. Scholarships and fellowships are announced at the closing gala.',
        },
        # 8
        {
            'event_code': 'REAL-EST-LAG-52',
            'name': 'Lagos Real Estate Investment Forum',
            'category': 'Conference',
            'venue': 'Federal Palace Hotel, Victoria Island, Lagos',
            'event_date': now + timedelta(days=40),
            'max_capacity': 700,
            'description': 'Real estate developers, mortgage lenders, and institutional investors gather to analyse the Lagos property market outlook. Sessions cover affordable housing, PropTech disruption, and REITs regulation in Nigeria. Networking dinners connect buyers with verified project developers.',
        },
        # 9
        {
            'event_code': 'HR-LEAD-ENU-51',
            'name': 'HR & Leadership Excellence Workshop – Enugu',
            'category': 'Workshop',
            'venue': 'Nike Lake Resort, Enugu',
            'event_date': now + timedelta(days=12),
            'max_capacity': 120,
            'description': 'Human resource professionals and line managers participate in immersive leadership simulations and talent management best-practice sessions. The workshop uses case studies drawn from leading South-East Nigerian companies. Participants earn a CPD-accredited certificate upon completion.',
        },
        # 10
        {
            'event_code': 'CLMT-WEB-51',
            'name': 'Climate Action Webinar – Nigerian Perspective',
            'category': 'Webinar',
            'venue': 'Online (Zoom)',
            'event_date': now + timedelta(days=8),
            'max_capacity': 1000,
            'description': 'This free webinar connects Nigerian environmental scientists, NGOs, and policy advocates to discuss nationally determined contributions and community-level climate adaptation strategies. Expert panellists share case studies from coastal erosion in Lagos and desertification in the Sahel. Attendees receive a curated resource pack after the session.',
        },
        # 11
        {
            'event_code': 'CRTV-FAH-LAG-52',
            'name': 'Lagos Fashion & Creative Economy Summit',
            'category': 'Conference',
            'venue': 'Landmark Centre, Oniru, Lagos',
            'event_date': now + timedelta(days=45),
            'max_capacity': 600,
            'description': 'Nigeria\'s vibrant fashion designers, stylists, and creative entrepreneurs converge to explore export markets, brand building, and fashion-tech integration. The summit includes a runway showcase spotlighting indigenous fabrics and contemporary Nigerian aesthetics. Investors pitch funding opportunities to selected emerging designers.',
        },
        # 12
        {
            'event_code': 'YENTPR-KD-51',
            'name': 'Youth Entrepreneurship Bootcamp – Kaduna',
            'category': 'Workshop',
            'venue': 'Murtala Square Business Hub, Kaduna',
            'event_date': now + timedelta(days=18),
            'max_capacity': 250,
            'description': 'A three-day intensive bootcamp equipping young Kaduna entrepreneurs aged 18–35 with business-plan writing, digital marketing, and access-to-finance skills. Facilitators are successful Nigerian business owners who have scaled local startups. Graduates pitch to a panel of angel investors on the final day.',
        },
        # 13
        {
            'event_code': 'MEDIA-ABJ-52',
            'name': 'Nigerian Media & Digital Journalism Conference',
            'category': 'Conference',
            'venue': 'Nicon Luxury Hotel, Abuja',
            'event_date': now + timedelta(days=50),
            'max_capacity': 350,
            'description': 'Editors, reporters, and media executives gather to debate press freedom, misinformation, and the monetisation of digital news in Nigeria. Workshops on investigative journalism, data reporting, and audience engagement run alongside plenary sessions. The event is accredited by the Nigerian Press Council.',
        },
        # 14
        {
            'event_code': 'MUSIC-IND-LAG-53',
            'name': 'Afrobeats Music Industry Symposium',
            'category': 'Seminar',
            'venue': 'Terra Kulture Arena, Victoria Island, Lagos',
            'event_date': now + timedelta(days=22),
            'max_capacity': 300,
            'description': 'Music producers, record labels, streaming executives, and artists discuss royalty frameworks, international distribution, and intellectual property protection for Afrobeats. Live performance showcases highlight emerging artists from across the country. The symposium culminates in a networking mixer with industry A-listers.',
        },
        # 15
        {
            'event_code': 'BCHAIN-LAG-54',
            'name': 'Blockchain & Web3 Innovation Meetup – Lagos',
            'category': 'Meetup',
            'venue': 'Co-Creation Hub, Yaba, Lagos',
            'event_date': now + timedelta(days=9),
            'max_capacity': 200,
            'description': 'Web3 developers, NFT artists, and DeFi enthusiasts connect to share project updates and collaborate on blockchain solutions for Nigerian commerce. Lightning talks cover smart contract auditing, crypto regulation, and play-to-earn models. Doors open to all skill levels, from beginners to senior Solidity developers.',
        },
        # 16
        {
            'event_code': 'CLNRGY-BNC-51',
            'name': 'Clean Energy Investment Forum – Benin City',
            'category': 'Conference',
            'venue': 'Protea Hotel Select Benin City, Benin City',
            'event_date': now + timedelta(days=55),
            'max_capacity': 400,
            'description': 'Investors, government agencies, and solar energy companies converge to explore off-grid electrification projects across Edo and Delta States. The forum includes project site visits, feasibility presentation panels, and signing ceremonies for power purchase agreements. A dedicated SME pavilion showcases local clean-energy manufacturers.',
        },
        # 17
        {
            'event_code': 'GOVTECH-ABJ-52',
            'name': 'GovTech & Digital Public Services Seminar',
            'category': 'Seminar',
            'venue': 'National Information Technology Development Agency (NITDA), Abuja',
            'event_date': now + timedelta(days=28),
            'max_capacity': 250,
            'description': 'Civil servants, IT vendors, and policy specialists examine the deployment of e-government platforms, national ID systems, and open data portals across Nigeria. Case studies include NIMC integration and FIRS tax automation. The seminar proposes a national digital transformation roadmap for 2027–2030.',
        },
        # 18
        {
            'event_code': 'LOGIS-LAG-55',
            'name': 'Logistics & Supply Chain Innovation Conference',
            'category': 'Conference',
            'venue': 'Radisson Blu Hotel, Ikeja GRA, Lagos',
            'event_date': now + timedelta(days=60),
            'max_capacity': 500,
            'description': 'Supply chain directors, logistics startups, and port authorities discuss last-mile delivery, cold chain infrastructure, and digital freight platforms reshaping Nigerian commerce. Keynotes address the Lekki Deep Sea Port impact and cross-border trade corridors with ECOWAS neighbours. Exhibition stands feature the latest fleet-management technologies.',
        },
        # 19
        {
            'event_code': 'PSYCH-WEB-51',
            'name': 'Mental Health & Workplace Wellbeing Webinar',
            'category': 'Webinar',
            'venue': 'Online (Microsoft Teams)',
            'event_date': now + timedelta(days=6),
            'max_capacity': 800,
            'description': 'HR managers and mental health practitioners explore evidence-based strategies for reducing burnout and building psychologically safe workplaces in Nigerian organisations. Presenters share data from recent employee wellbeing surveys and demonstrate simple resilience-building frameworks. Participants receive a toolkit for implementing an in-house wellness programme.',
        },
        # 20
        {
            'event_code': 'CRPRT-GOV-KD-52',
            'name': 'Corporate Governance Workshop – Kaduna',
            'category': 'Workshop',
            'venue': 'Hamdala Hotel, Kaduna',
            'event_date': now + timedelta(days=33),
            'max_capacity': 180,
            'description': 'Board directors, company secretaries, and audit committee members undertake a practical workshop on Nigerian SEC governance codes, anti-corruption compliance, and ESG reporting. Role-play exercises simulate board decision-making under ethical pressure. The Institute of Directors Nigeria awards CPD credits to participants.',
        },
        # 21
        {
            'event_code': 'CLBR-FOOD-CLB-51',
            'name': 'Calabar Food & Culinary Arts Festival Seminar',
            'category': 'Seminar',
            'venue': 'Cross River International Convention Centre, Calabar',
            'event_date': now + timedelta(days=70),
            'max_capacity': 350,
            'description': 'Chefs, food entrepreneurs, and nutrition experts celebrate the richness of Nigerian cuisine and its export potential. Seminars focus on food safety standards, packaging for export, and the global rise of Afro-fusion cooking. Live cooking demonstrations are followed by a tasting session and business networking.',
        },
        # 22
        {
            'event_code': 'INSUR-WEB-52',
            'name': 'InsurTech & Digital Insurance Webinar',
            'category': 'Webinar',
            'venue': 'Online (Zoom)',
            'event_date': now + timedelta(days=14),
            'max_capacity': 600,
            'description': 'Insurance executives, regulators, and technology providers examine how AI-driven underwriting and mobile micro-insurance are expanding coverage across Nigeria. Speakers highlight recent NAICOM regulatory sandbox pilots. Attendees gain a blueprint for launching or improving digital insurance products in the Nigerian market.',
        },
        # 23
        {
            'event_code': 'YOUT-LEAD-JOS-51',
            'name': 'Youth Leadership & Civic Engagement Seminar – Jos',
            'category': 'Seminar',
            'venue': 'Plateau Youth Empowerment Centre, Jos',
            'event_date': now + timedelta(days=38),
            'max_capacity': 200,
            'description': 'Young leaders aged 18–30 from Plateau State gather to develop civic skills, community organising strategies, and policy advocacy techniques. Distinguished alumni in government and civil society share personal journeys and mentorship advice. Participants draft action plans for local community development projects.',
        },
        # 24
        {
            'event_code': 'LGTECH-IBD-52',
            'name': 'LegalTech & Law Practice Innovation Workshop',
            'category': 'Workshop',
            'venue': 'Premier Hotel, Ibadan',
            'event_date': now + timedelta(days=43),
            'max_capacity': 150,
            'description': 'Nigerian lawyers and legal professionals explore contract automation, e-discovery tools, and AI-powered research platforms to modernise law practice. Facilitators walk participants through live demos of leading LegalTech SaaS platforms. The workshop is accredited by the Nigerian Bar Association for continuing legal education.',
        },
        # 25
        {
            'event_code': 'EXPORT-WRI-51',
            'name': 'Export Trade & Commerce Conference – Warri',
            'category': 'Conference',
            'venue': 'McDonald\'s Event Centre, Warri',
            'event_date': now + timedelta(days=65),
            'max_capacity': 300,
            'description': 'Business owners and exporters from Delta State learn about NEPC non-oil export incentives, standards compliance, and international trade finance instruments. Country-specific market access sessions cover the EU, North America, and Asia-Pacific corridors. Exhibitors showcase export-ready products from agriculture, cosmetics, and artisan crafts.',
        },
        # 26
        {
            'event_code': 'SAAS-STARTUP-LAG-56',
            'name': 'SaaS Startup Founders Meetup – Lagos',
            'category': 'Meetup',
            'venue': 'Seedspace Lagos, Yaba, Lagos',
            'event_date': now + timedelta(days=11),
            'max_capacity': 100,
            'description': 'Founders of Nigerian B2B SaaS companies meet to share growth metrics, pricing strategies, and customer success playbooks. Peer-to-peer roundtables allow candid discussion of challenges specific to African market SaaS businesses. Each meetup ends with an informal mixer and investor introductions.',
        },
        # 27
        {
            'event_code': 'ACCTG-WEB-53',
            'name': 'Digital Accounting & Tax Compliance Webinar',
            'category': 'Webinar',
            'venue': 'Online (Google Meet)',
            'event_date': now + timedelta(days=16),
            'max_capacity': 700,
            'description': 'Accountants, SME owners, and tax practitioners receive practical guidance on FIRS e-filing requirements, transfer pricing documentation, and cloud accounting adoption in Nigeria. Expert facilitators clarify recent Finance Act amendments with real-world examples. Participants receive a compliance checklist and updated tax calendar.',
        },
        # 28
        {
            'event_code': 'INFRSEC-ABJ-53',
            'name': 'Cybersecurity & Information Security Conference – Abuja',
            'category': 'Conference',
            'venue': 'Abuja Continental Hotel, Abuja',
            'event_date': now + timedelta(days=75),
            'max_capacity': 450,
            'description': 'CISOs, IT auditors, and government security officers examine the evolving cyber threat landscape facing Nigerian public and private institutions. Conference tracks cover endpoint security, cloud security governance, and incident response best practices. NITDA presents the updated Nigerian Cybersecurity Framework.',
        },
        # 29
        {
            'event_code': 'FILM-NLW-ENU-52',
            'name': 'Nollywood Film Business Workshop – Enugu',
            'category': 'Workshop',
            'venue': 'Garden City Grand Hotel, Enugu',
            'event_date': now + timedelta(days=48),
            'max_capacity': 180,
            'description': 'Film producers, directors, and distributors learn co-production financing models, streaming platform negotiation, and international film festival submission strategies. Facilitators include veteran Nollywood producers and international entertainment lawyers. Participants pitch their projects to a panel of distributors and streaming executives.',
        },
        # 30
        {
            'event_code': 'HLTH-WRK-OWR-51',
            'name': 'Community Health Workers Training Workshop – Owerri',
            'category': 'Workshop',
            'venue': 'Imo State University Teaching Hospital Auditorium, Owerri',
            'event_date': now + timedelta(days=20),
            'max_capacity': 200,
            'description': 'Primary health care coordinators and community health extension workers receive updated training on malaria case management, maternal health, and nutrition counselling protocols. Simulation stations allow hands-on practice with diagnostic tools. The workshop is certified by the Imo State Ministry of Health.',
        },
        # 31
        {
            'event_code': 'RETL-ECOM-LAG-57',
            'name': 'Retail & E-Commerce Innovation Summit – Lagos',
            'category': 'Conference',
            'venue': 'Four Points by Sheraton, Oniru, Lagos',
            'event_date': now + timedelta(days=80),
            'max_capacity': 600,
            'description': 'Retail executives, e-commerce founders, and logistics partners examine omnichannel strategies, social commerce, and payment gateway optimisation for Nigerian shoppers. Breakout sessions address customer retention, returns management, and AI-driven personalisation at scale. The summit expo showcases Nigeria\'s fastest-growing D2C brands.',
        },
        # 32
        {
            'event_code': 'FRNT-DEV-ILR-51',
            'name': 'Frontend Developers Meetup – Ilorin',
            'category': 'Meetup',
            'venue': 'Kwara State University ICT Hub, Ilorin',
            'event_date': now + timedelta(days=13),
            'max_capacity': 120,
            'description': 'React, Vue, and Angular developers in Ilorin share project showcases, accessibility best practices, and performance optimisation tips. Open-source contributors present their libraries and invite collaborators. The meetup includes a code-along session building a civic-tech mini-application for Kwara State.',
        },
        # 33
        {
            'event_code': 'REALTY-ABK-51',
            'name': 'Abeokuta Real Estate & Urban Development Forum',
            'category': 'Seminar',
            'venue': 'Olusegun Obasanjo Presidential Library, Abeokuta',
            'event_date': now + timedelta(days=52),
            'max_capacity': 250,
            'description': 'Town planners, mortgage banks, and real estate developers explore the urbanisation challenges and investment opportunities in Ogun State. Expert speakers present data on population growth corridors along the Sagamu-Ore expressway and Lagos-Abeokuta road. Panellists propose a smart city master plan for Abeokuta\'s next decade.',
        },
        # 34
        {
            'event_code': 'BNKNG-FIN-UYO-51',
            'name': 'Banking & Financial Inclusion Seminar – Uyo',
            'category': 'Seminar',
            'venue': 'Ibom Icon Hotel & Golf Resort, Uyo',
            'event_date': now + timedelta(days=58),
            'max_capacity': 300,
            'description': 'Microfinance bank managers, fintech operators, and CBN officials discuss strategies for reaching the unbanked population in Akwa Ibom and neighbouring states. Sessions cover agent banking, USSD payment ecosystems, and financial literacy programming for rural communities. Participants co-design a regional financial inclusion action plan.',
        },
        # 35
        {
            'event_code': 'DEVOPS-WEB-54',
            'name': 'DevOps & Cloud Engineering Webinar',
            'category': 'Webinar',
            'venue': 'Online (Zoom)',
            'event_date': now + timedelta(days=5),
            'max_capacity': 900,
            'description': 'Nigerian cloud engineers and DevOps practitioners learn advanced Kubernetes orchestration, CI/CD pipeline design, and site reliability engineering principles. Presenters share real-world Nigerian infrastructure war stories and solutions. Attendees receive a curated AWS and Azure certification study guide at the end of the session.',
        },
        # 36
        {
            'event_code': 'CONF-TOURISM-CLB-52',
            'name': 'Tourism & Hospitality Investment Conference – Calabar',
            'category': 'Conference',
            'venue': 'Transcorp Hotels Calabar, Calabar',
            'event_date': now + timedelta(days=90),
            'max_capacity': 400,
            'description': 'Government tourism boards, hotel operators, and travel agencies examine how to position Nigeria and especially Cross River State as a world-class tourism destination. Sessions cover eco-tourism development, visa facilitation, and airline route expansion. The conference concludes with a cocktail reception and site visit to Calabar Wildlife Sanctuary.',
        },
        # 37
        {
            'event_code': 'WKSHP-DATA-ASB-51',
            'name': 'Data Analytics for Government Workshop – Asaba',
            'category': 'Workshop',
            'venue': 'Delta State Government House, Asaba',
            'event_date': now + timedelta(days=37),
            'max_capacity': 100,
            'description': 'Civil servants and local government staff learn to use Power BI and Python for public sector data analysis and performance dashboards. Facilitators customise exercises around Delta State budget and healthcare data. The workshop produces three live dashboards handed over to the Ministry of Economic Planning.',
        },
        # 38
        {
            'event_code': 'HR-CONF-LAG-58',
            'name': 'HR Tech & People Analytics Conference – Lagos',
            'category': 'Conference',
            'venue': 'Lagos Oriental Hotel, Victoria Island, Lagos',
            'event_date': now + timedelta(days=100),
            'max_capacity': 550,
            'description': 'Chief People Officers and HR technology vendors explore AI-powered recruitment, predictive attrition modelling, and OKR-based performance management tools. Demo stages let attendees trial HRMS platforms and payroll automation solutions. The event is endorsed by the Chartered Institute of Personnel Management of Nigeria.',
        },
        # 39
        {
            'event_code': 'HEALTH-DIGIT-MID-51',
            'name': 'Digital Health Seminar – Maiduguri',
            'category': 'Seminar',
            'venue': 'University of Maiduguri Conference Hall, Maiduguri',
            'event_date': now + timedelta(days=62),
            'max_capacity': 200,
            'description': 'Health IT officers and clinicians from Borno and Yobe States discuss electronic patient records, telemedicine infrastructure, and mobile diagnostics in conflict-affected health facilities. NGO representatives present community health worker app deployments. The seminar produces a Borno State digital health implementation roadmap.',
        },
        # 40
        {
            'event_code': 'ISLMFIN-SKT-51',
            'name': 'Islamic Finance & Non-Interest Banking Seminar – Sokoto',
            'category': 'Seminar',
            'venue': 'Giginya Boutique Hotel, Sokoto',
            'event_date': now + timedelta(days=68),
            'max_capacity': 250,
            'description': 'Scholars, bankers, and entrepreneurs explore Shariah-compliant financing structures, sukuk bonds, and takaful insurance products gaining traction across Northern Nigeria. CBN non-interest banking unit officials present recent regulatory updates and product guidelines. The event supports access to ethical finance for Sokoto State SMEs.',
        },
        # 41
        {
            'event_code': 'MFCT-CMPST-ONT-51',
            'name': 'Manufacturing & Composite Materials Workshop – Onitsha',
            'category': 'Workshop',
            'venue': 'Onitsha Main Market Business Hub, Onitsha',
            'event_date': now + timedelta(days=44),
            'max_capacity': 150,
            'description': 'Factory owners and production engineers from Anambra State\'s industrial corridor learn about composite plastics, quality management systems, and export certification for manufactured goods. Practical sessions cover ISO 9001 implementation and lean manufacturing waste reduction. Participants tour a local facility applying the new techniques.',
        },
        # 42
        {
            'event_code': 'CRTCH-AKR-51',
            'name': 'Creative Tech & Digital Arts Workshop – Akure',
            'category': 'Workshop',
            'venue': 'Federal University of Technology Akure (FUTA) Innovation Lab, Akure',
            'event_date': now + timedelta(days=29),
            'max_capacity': 130,
            'description': 'Graphic designers, motion artists, and game developers from Ondo State participate in hands-on tutorials covering 3D modelling, motion graphics, and indie game development with Unity. Facilitators are industry professionals with international portfolio credits. Participants build and showcase a mini-project by the end of the two-day workshop.',
        },
        # 43
        {
            'event_code': 'LGIST-ENE-MKT-51',
            'name': 'Energy Market Logistics Conference – Enugu',
            'category': 'Conference',
            'venue': 'Coal Camp Business District Conference Centre, Enugu',
            'event_date': now + timedelta(days=110),
            'max_capacity': 350,
            'description': 'Energy traders, commodity logistics firms, and regulatory agencies discuss the downstream petroleum supply chain, gas distribution networks, and renewable energy commodity markets. Case studies examine LPG last-mile distribution models in South-East Nigeria. The conference produces a white paper submitted to NMDPRA.',
        },
        # 44
        {
            'event_code': 'PSYCH-YTH-WEB-55',
            'name': 'Youth Mental Health Awareness Webinar',
            'category': 'Webinar',
            'venue': 'Online (YouTube Live)',
            'event_date': now + timedelta(days=17),
            'max_capacity': 1000,
            'description': 'Psychologists, school counsellors, and youth advocates address anxiety, social media addiction, and examination stress affecting Nigerian secondary and tertiary students. Practical coping strategies and campus mental health resource directories are shared live. Viewers can submit anonymous questions answered by panellist therapists in real time.',
        },
        # 45
        {
            'event_code': 'CONF-AGRTCH-IBD-53',
            'name': 'AgriTech South-West Conference – Ibadan',
            'category': 'Conference',
            'venue': 'International Institute of Tropical Agriculture (IITA), Ibadan',
            'event_date': now + timedelta(days=120),
            'max_capacity': 500,
            'description': 'Scientists, agritech startups, and development finance institutions present innovations in precision agriculture, drone-based crop monitoring, and climate-smart farming for South-Western Nigeria. Field demonstration plots showcase drought-resistant cassava and maize varieties. Grant opportunities from USAID and AfDB are detailed during the funding session.',
        },
        # 46
        {
            'event_code': 'WKSHP-SCTY-JOS-52',
            'name': 'Peacebuilding & Social Cohesion Workshop – Jos',
            'category': 'Workshop',
            'venue': 'Plateau Peace Building Agency, Jos',
            'event_date': now + timedelta(days=56),
            'max_capacity': 100,
            'description': 'Community leaders, religious figures, and civil society representatives from Plateau State participate in structured dialogue and conflict-resolution skill-building sessions. Facilitators use the contact hypothesis framework adapted for Middle Belt intercommunal dynamics. Participants jointly develop community peace charters and early-warning reporting systems.',
        },
        # 47
        {
            'event_code': 'EHEALTH-WEB-56',
            'name': 'eHealth & mHealth Innovations Webinar',
            'category': 'Webinar',
            'venue': 'Online (Zoom)',
            'event_date': now + timedelta(days=23),
            'max_capacity': 750,
            'description': 'Health app developers, medical practitioners, and Ministry of Health officials explore the latest mHealth solutions addressing maternal mortality, malaria, and HIV management across Nigeria. Speakers demo apps deployed in rural Lagos and Bauchi communities. Policy-makers receive a framework for regulating digital health applications under Nigerian law.',
        },
        # 48
        {
            'event_code': 'SCSTRT-MEET-BNC-52',
            'name': 'Social Enterprise Startup Meetup – Benin City',
            'category': 'Meetup',
            'venue': 'University of Benin Entrepreneurship Hub, Benin City',
            'event_date': now + timedelta(days=19),
            'max_capacity': 130,
            'description': 'Social entrepreneurs, impact investors, and development sector professionals in Edo State share strategies for blending commercial viability with social mission. Pitches focus on waste management, education tech, and micro-irrigation ventures. A mentorship speed-dating session closes the evening programme.',
        },
        # 49
        {
            'event_code': 'CONF-LGSL-LAG-59',
            'name': 'Nigerian Legal Scholars Annual Conference – Lagos',
            'category': 'Conference',
            'venue': 'Nigerian Law School, Victoria Island, Lagos',
            'event_date': now + timedelta(days=150),
            'max_capacity': 400,
            'description': 'Law professors, senior advocates, and judicial officers present peer-reviewed papers on constitutional law, international arbitration, and technology law developments in Nigeria. The conference publishes a special edition of the Lagos Law Review featuring selected papers. Continuing education credits are awarded to all registered attendees.',
        },
        # 50
        {
            'event_code': 'CONF-INNOV-ABJ-54',
            'name': 'Nigeria National Innovation & Startup Conference',
            'category': 'Conference',
            'venue': 'International Conference Centre, Abuja',
            'event_date': now + timedelta(days=180),
            'max_capacity': 1000,
            'description': 'The flagship national gathering of Nigeria\'s startup ecosystem, bringing together founders, VCs, government ministries, and global technology partners. Thematic tracks cover deep tech, climate tech, femtech, and future-of-work innovations. The conference culminates in the Nigeria Startup Awards ceremony honouring the year\'s most impactful ventures.',
        },
    ]

    added_count = 0
    for data in new_events_data:
        if not Event.query.filter_by(event_code=data['event_code']).first():
            cat = categories.get(data['category'])
            if cat:
                ev = Event(
                    event_code=data['event_code'],
                    name=data['name'],
                    category_id=cat.id,
                    venue=data['venue'],
                    event_date=data['event_date'],
                    max_capacity=data['max_capacity'],
                    description=data['description'],
                    created_by_id=admin_id,
                    created_at=now,
                )
                db.session.add(ev)
                added_count += 1

    db.session.commit()
    print(f'Successfully added {added_count} new Nigerian events!')
    print(f'Total events in list: {len(new_events_data)}')
