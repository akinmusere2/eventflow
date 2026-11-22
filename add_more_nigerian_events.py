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
        # --- CONFERENCES ---
        {
            'event_code': 'NES-2026-ABJ',
            'name': 'Nigeria Economic Summit 2026',
            'category': 'Conference',
            'venue': 'Congress Hall, Transcorp Hilton, Maitama, Abuja, FCT',
            'event_date': now + timedelta(days=32, hours=9),
            'max_capacity': 600,
            'description': 'The annual premier public-private dialogue addressing national fiscal stability, infrastructure deficit financing, and youth employment roadmaps.'
        },
        {
            'event_code': 'DEVFEST-LAGOS',
            'name': 'DevFest Lagos 2026 (Google Developers Group)',
            'category': 'Conference',
            'venue': 'Landmark Centre, Water Corporation Drive, Victoria Island, Lagos',
            'event_date': now + timedelta(days=21, hours=8),
            'max_capacity': 800,
            'description': 'The largest developer gathering in Sub-Saharan Africa featuring Android, Cloud, AI, and Web technologies. Includes hands-on code labs and community showcases.'
        },
        {
            'event_code': 'PYCON-NG-2026',
            'name': 'PyCon Nigeria 2026 Annual Conference',
            'category': 'Conference',
            'venue': 'Multi-Purpose Hall, University of Lagos (UNILAG), Akoka, Yaba, Lagos',
            'event_date': now + timedelta(days=18, hours=9),
            'max_capacity': 450,
            'description': 'National gathering of Nigerian Pythonistas. Deep dives into Python 3.14, Django, Flask, machine learning with PyTorch, and hardware automation with MicroPython.'
        },
        {
            'event_code': 'OSCA-FEST-26',
            'name': 'Open Source Community Africa (OSCA) Festival 2026',
            'category': 'Conference',
            'venue': 'The Zone Tech Park, Plot 9 Gbagada Industrial Scheme, Lagos',
            'event_date': now + timedelta(days=27, hours=10),
            'max_capacity': 350,
            'description': 'Celebrating the next billion creators. Keynotes, workshops, and open-source contribution hackathons for African software developers, designers, and advocates.'
        },
        {
            'event_code': 'EDO-INNOV-26',
            'name': 'Edo State Tech & Creative Innovation Summit',
            'category': 'Conference',
            'venue': 'Victor Uwaifo Creative Hub, Airport Road, Benin City, Edo State',
            'event_date': now + timedelta(days=29, hours=9),
            'max_capacity': 280,
            'description': 'Showcasing South-South Nigeria tech talent, animation studios, and public-private tech hubs driving digital governance and creative exports.'
        },
        {
            'event_code': 'CALABAR-TOUR-26',
            'name': 'Calabar International Cultural Tourism & Creative Economy Expo',
            'category': 'Conference',
            'venue': 'Calabar International Convention Centre (CICC), Summit Hills, Calabar',
            'event_date': now + timedelta(days=38, hours=10),
            'max_capacity': 320,
            'description': 'Exploring cultural heritage monetization, eco-tourism resorts in Cross River State, and festival event logistics management.'
        },
        {
            'event_code': 'IBADAN-TECH-26',
            'name': 'Ibadan Tech Expo & Emerging Founders Summit',
            'category': 'Conference',
            'venue': 'International Conference Centre, University of Ibadan, Oyo State',
            'event_date': now + timedelta(days=15, hours=9),
            'max_capacity': 300,
            'description': 'Highlighting the thriving startup ecosystem in Oyo State: fintech, agritech, and software engineering talent thriving outside Lagos.'
        },

        # --- WORKSHOPS ---
        {
            'event_code': 'WS-DSN-AI',
            'name': 'Data Science Nigeria (DSN) Hands-on Deep Learning Bootcamp',
            'category': 'Workshop',
            'venue': 'Artificial Intelligence Hub, University of Lagos, Akoka, Lagos',
            'event_date': now + timedelta(days=10, hours=10),
            'max_capacity': 40,
            'description': 'Intensive practical workshop building computer vision models for malaria detection and natural language processing for Yoruba, Hausa, and Igbo languages.'
        },
        {
            'event_code': 'WS-AFROBEAT-PROD',
            'name': 'Afrobeat Sound Design & Spatial Audio Mixing Masterclass',
            'category': 'Workshop',
            'venue': 'Terra Kulture Soundstage, Tiamiyu Savage St, Victoria Island, Lagos',
            'event_date': now + timedelta(days=13, hours=13),
            'max_capacity': 20,
            'description': 'Hands-on sound engineering with top hitmakers: analog synthesis, log-drum programming, Dolby Atmos immersive mixing, and royalty tracking.'
        },
        {
            'event_code': 'WS-JOS-AGRI',
            'name': 'Plateau Cold-Chain Logistics & Greenhouse Farming Workshop',
            'category': 'Workshop',
            'venue': 'Hill Station Conference Complex, Tudun Wada, Jos, Plateau State',
            'event_date': now + timedelta(days=23, hours=10),
            'max_capacity': 35,
            'description': 'Practical training on solar-powered cold storage, high-yield strawberry/exotic vegetable cultivation, and perishables freight to Lagos/Abuja supermarkets.'
        },
        {
            'event_code': 'WS-DELTA-MARI',
            'name': 'Maritime Logistics & Offshore Supply Chain Workshop',
            'category': 'Workshop',
            'venue': 'Warri Tech Hub, Effurun-Sapele Road, Warri, Delta State',
            'event_date': now + timedelta(days=17, hours=11),
            'max_capacity': 30,
            'description': 'Technical operations training covering vessel bunkering, cabotage compliance, and automated port cargo manifest systems in the Niger Delta.'
        },
        {
            'event_code': 'WS-KAD-KUBER',
            'name': 'Enterprise Kubernetes & Site Reliability Engineering (SRE) Bootcamp',
            'category': 'Workshop',
            'venue': 'Kaduna ICT Hub, Park Road, Kaduna City',
            'event_date': now + timedelta(days=9, hours=10),
            'max_capacity': 25,
            'description': 'Hands-on cluster administration, ingress controllers, Prometheus monitoring, and disaster recovery runbooks for northern Nigerian cloud architects.'
        },
        {
            'event_code': 'WS-KANO-GRAIN',
            'name': 'Northern Nigeria Grain Grading & Digital Commodity Warehousing',
            'category': 'Workshop',
            'venue': 'Murtala Muhammad Library Complex, Ahmadu Bello Way, Kano',
            'event_date': now + timedelta(days=14, hours=9),
            'max_capacity': 50,
            'description': 'Standardizing grain moisture testing, electronic warehouse receipts (EWR), and commodity trading on the AFEX exchange for sorghum and maize.'
        },
        {
            'event_code': 'WS-ANIM-ALAUSA',
            'name': '3D Character Animation & Motion Capture Masterclass',
            'category': 'Workshop',
            'venue': 'NECA House Auditorium, Hakeem Balogun St, Alausa, Ikeja, Lagos',
            'event_date': now + timedelta(days=16, hours=11),
            'max_capacity': 4,  # Small capacity to show Full Capacity
            'description': 'Intimate boutique workshop for 3D animators mastering Blender and Unreal Engine 5 for African historical epics and game cinematics.'
        },

        # --- SEMINARS ---
        {
            'event_code': 'SEM-DANGOTE-FREE',
            'name': 'Dangote Free Zone Industrialization & Port Logistics Seminar',
            'category': 'Seminar',
            'venue': 'The Civic Centre, Ozumba Mbadiwe Ave, Victoria Island, Lagos',
            'event_date': now + timedelta(days=26, hours=10),
            'max_capacity': 100,
            'description': 'Evaluating the downstream petrochemical integration, freight corridors, and tax incentive regimes of the Lekki Free Trade Zone.'
        },
        {
            'event_code': 'SEM-OWERRI-DIGI',
            'name': 'Imo Digital Economy & Tech Ecosystem Seminar',
            'category': 'Seminar',
            'venue': 'Imo Concorde Hotel Hall, Port Harcourt Road, Owerri, Imo State',
            'event_date': now + timedelta(days=20, hours=11),
            'max_capacity': 90,
            'description': 'Empowering youth with digital skills, software engineering bootcamps, and broadband penetration across the South-Eastern tech corridor.'
        },
        {
            'event_code': 'SEM-ILORIN-CASHEW',
            'name': 'Kwara Cashew & Shea Butter Processing Value-Chain Seminar',
            'category': 'Seminar',
            'venue': 'Kwara State Banquet Hall, Ahmadu Bello Way, GRA, Ilorin',
            'event_date': now + timedelta(days=24, hours=10),
            'max_capacity': 80,
            'description': 'Navigating direct farmer off-take agreements, organic certification, and roasting machinery financing for export to Europe and the US.'
        },
        {
            'event_code': 'SEM-ABEOKUTA-IND',
            'name': 'Ogun State Industrial Automation & Smart Manufacturing Seminar',
            'category': 'Seminar',
            'venue': 'June 12 Cultural Centre, Kuto, Abeokuta, Ogun State',
            'event_date': now + timedelta(days=28, hours=9),
            'max_capacity': 110,
            'description': 'Modernizing factory robotics, IoT sensor telemetry, and captive gas power plants across the Agbara and Sagamu industrial corridors.'
        },

        # --- WEBINARS ---
        {
            'event_code': 'WEB-OPEN-BANK',
            'name': 'Open Banking Nigeria: Building with Account Aggregation APIs',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Livestream via Zoom & YouTube)',
            'event_date': now + timedelta(days=6, hours=15),
            'max_capacity': 700,
            'description': 'Technical integration session for developers building credit scoring, identity verification, and direct debit payment services using Open Banking Nigeria protocols.'
        },
        {
            'event_code': 'WEB-FINTECH-REG',
            'name': 'CBN Licensing & Compliance Playbook for African Fintechs',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Interactive Google Meet Live)',
            'event_date': now + timedelta(days=11, hours=16),
            'max_capacity': 500,
            'description': 'Legal counsel and regulatory experts break down Payment Service Bank (PSB), Switching, and Super-Agent capital and compliance requirements.'
        },
        {
            'event_code': 'WEB-AI-HEALTH',
            'name': 'AI Diagnostics & Telemedicine Frontiers in Nigeria',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Zoom Webinar Room 2)',
            'event_date': now + timedelta(days=19, hours=17),
            'max_capacity': 400,
            'description': 'Showcasing African healthtech startups deploying predictive AI for diagnostic radiology, maternal care tracking, and pharmaceutical supply chain integrity.'
        },
        {
            'event_code': 'WEB-CRYPTO-STABLE',
            'name': 'USDC & Stablecoins in African Cross-Border Trade Settlements',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Live Interactive Stage)',
            'event_date': now + timedelta(days=22, hours=18),
            'max_capacity': 650,
            'description': 'How Nigerian import-export merchants and multinational conglomerates utilize regulated stablecoins to settle supplier invoices in minutes.'
        },

        # --- MEETUPS ---
        {
            'event_code': 'MEET-VI-VC',
            'name': 'Victoria Island Venture Capital & LP Cocktail Mixer',
            'category': 'Meetup',
            'venue': 'Radisson Blu Anchorage, Ozumba Mbadiwe, VI, Lagos',
            'event_date': now + timedelta(days=5, hours=18),
            'max_capacity': 50,
            'description': 'An evening of discreet dealmaking, term sheet alignment, and portfolio reviews with local and international venture capital fund partners.'
        },
        {
            'event_code': 'MEET-IKEJA-PRODUCT',
            'name': 'Lagos Product Managers & UX Researchers Guild Meetup',
            'category': 'Meetup',
            'venue': 'Hub One (First City Monument Bank), 10 Hughes Ave, Yaba, Lagos',
            'event_date': now + timedelta(days=9, hours=14),
            'max_capacity': 45,
            'description': 'Lightning talks on product discovery, customer journey maps in emerging markets, and roadmapping when unit economics shift rapidly.'
        },
        {
            'event_code': 'MEET-ASABA-CREAT',
            'name': 'Asaba Film Village Creators & Writers Monthly Roundtable',
            'category': 'Meetup',
            'venue': 'Asaba Film City Media Center, Asaba, Delta State',
            'event_date': now + timedelta(days=15, hours=16),
            'max_capacity': 5,  # Small capacity to show Full Capacity
            'description': 'Collaboration session for Nollywood screenwriters, casting directors, and sound designers reviewing upcoming production scripts.'
        },
        {
            'event_code': 'MEET-PH-FOUND',
            'name': 'Garden City Tech Founders & Hardware Hackers Meetup',
            'category': 'Meetup',
            'venue': 'Ken Saro-Wiwa Innovation Hub, Stadium Road, Port Harcourt',
            'event_date': now + timedelta(days=25, hours=15),
            'max_capacity': 55,
            'description': 'IoT builders, embedded firmware engineers, and agritech founders collaborating on solar telemetry and remote water-monitoring sensor nodes.'
        },

        # --- PAST EVENTS (for Historical Audit Testing) ---
        {
            'event_code': 'PAST-ABJ-GOVTECH',
            'name': 'Nigeria Digital Identity & NIN Interoperability Forum 2025',
            'category': 'Seminar',
            'venue': 'Abuja Continental Hotel, Wuse Zone 4, Abuja',
            'event_date': now - timedelta(days=75, hours=10),
            'max_capacity': 180,
            'description': 'Retrospective stakeholder summit assessing national identity database harmonisation and biometric authentication rollout.'
        },
        {
            'event_code': 'PAST-KANO-COMM',
            'name': 'Sahel Agro-Commodity Export Strategy Assembly 2025',
            'category': 'Conference',
            'venue': 'Royal Tropicana Hotel, Central Business District, Kano',
            'event_date': now - timedelta(days=90, hours=9),
            'max_capacity': 220,
            'description': '2025 assembly on sesame seed, ginger, and hibiscus export volumes and foreign exchange repatriation mechanisms.'
        }
    ]

    added_events_count = 0
    created_events_map = {}

    for item in new_events_data:
        existing = Event.query.filter_by(event_code=item['event_code']).first()
        if not existing:
            cat = categories.get(item['category'], list(categories.values())[0])
            event = Event(
                event_code=item['event_code'],
                name=item['name'],
                description=item['description'],
                category_id=cat.id,
                venue=item['venue'],
                event_date=item['event_date'],
                max_capacity=item['max_capacity'],
                created_by_id=admin_id,
                is_deleted=False
            )
            db.session.add(event)
            db.session.flush()
            created_events_map[item['event_code']] = event
            added_events_count += 1
        else:
            created_events_map[item['event_code']] = existing

    db.session.commit()

    # --- ADD SAMPLE REALISTIC ATTENDEES FOR SOME OF THE NEW EVENTS ---
    new_attendees = [
        # DevFest Lagos
        ('DEVFEST-LAGOS', 'Fisayo Fosudo', 'fisayo@techvisuals.ng', 'ACTIVE', 'Tech reviewer & Keynote Guest'),
        ('DEVFEST-LAGOS', 'Timi Ajiboye', 'timi@buycoins.africa', 'ACTIVE', 'Speaker - Crypto Track'),
        ('DEVFEST-LAGOS', 'Ire Aderinokun', 'ire@hellobits.com', 'ACTIVE', 'Frontend Architecture Lead'),
        ('DEVFEST-LAGOS', 'Adora Nwodo', 'adora@adorahack.com', 'ACTIVE', 'Cloud Systems Track'),
        ('DEVFEST-LAGOS', 'Victor Asemota', 'asemota@swifta.com', 'ACTIVE', 'Advisory panelist'),

        # PyCon Nigeria 2026
        ('PYCON-NG-2026', 'Prosper Otemuyiwa', 'prosper@forloop.africa', 'ACTIVE', 'Keynote on Dev Community Growth'),
        ('PYCON-NG-2026', 'Mubarak Aminu', 'mubarak.a@abu.edu.ng', 'ACTIVE', 'Presenting paper on MicroPython IoT'),
        ('PYCON-NG-2026', 'Zubaida Bello', 'zubaida@kanotech.ng', 'ACTIVE', 'Django & Async REST APIs'),
        ('PYCON-NG-2026', 'Chidiebere Eze', 'chidi.eze@enugudevs.com', 'CANCELLED', 'Examinations reschedule'),

        # WS-ANIM-ALAUSA (Fully Booked 4/4)
        ('WS-ANIM-ALAUSA', 'Ridwan Moshood', 'ridwan@toontribe.ng', 'ACTIVE', 'Lead Concept Artist'),
        ('WS-ANIM-ALAUSA', 'Malik Afegbua', 'malik@slickcity.ng', 'ACTIVE', 'AI Film Director'),
        ('WS-ANIM-ALAUSA', 'Ebele Okoye', 'ebele@shrinkart.com', 'ACTIVE', 'Traditional Animator'),
        ('WS-ANIM-ALAUSA', 'Dami Solesi', 'dami@smidsanimation.com', 'ACTIVE', 'Studio Executive'),

        # MEET-ASABA-CREAT (Fully Booked 5/5)
        ('MEET-ASABA-CREAT', 'Zubby Michael', 'zubby@nollywoodlive.ng', 'ACTIVE', 'Lead Action Actor'),
        ('MEET-ASABA-CREAT', 'Destiny Etiko', 'destiny@dramastudios.ng', 'ACTIVE', 'Producer'),
        ('MEET-ASABA-CREAT', 'Yul Edochie', 'yul.edochie@films.ng', 'ACTIVE', 'Screenplay Writer'),
        ('MEET-ASABA-CREAT', 'Mercy Johnson', 'mercy@mjofilms.com', 'ACTIVE', 'Executive Cast'),
        ('MEET-ASABA-CREAT', 'Ken Erics', 'ken.erics@musicdrama.ng', 'ACTIVE', 'Soundtrack Director'),

        # NES-2026-ABJ
        ('NES-2026-ABJ', 'Dr. Ngozi Okonjo-Iweala', 'ngozi@tradeorg.int', 'ACTIVE', 'Honorary Keynote Address'),
        ('NES-2026-ABJ', 'Aigboje Aig-Imoukhuede', 'aigboje@coronation.ng', 'ACTIVE', 'Private Sector Panel Lead'),
        ('NES-2026-ABJ', 'Muhammadu Sanusi II', 'sanusi.ii@khalifa.org', 'ACTIVE', 'Keynote on Monetary Policy'),

        # PAST-ABJ-GOVTECH (Past Event)
        ('PAST-ABJ-GOVTECH', 'Aliyu Aziz', 'aliyu.aziz@nimc.gov.ng', 'ACTIVE', 'Former DG NIMC - Keynote Speaker')
    ]

    added_attendees_count = 0
    for code, name, email, status, notes in new_attendees:
        ev = created_events_map.get(code)
        if ev:
            existing_reg = Registration.query.filter_by(event_id=ev.id, attendee_email=email).first()
            if not existing_reg:
                reg = Registration(
                    event_id=ev.id,
                    attendee_name=name,
                    attendee_email=email,
                    status=status,
                    registration_date=now - timedelta(days=2),
                    notes=notes
                )
                if status == 'CANCELLED':
                    reg.cancelled_at = now - timedelta(days=1)
                db.session.add(reg)
                added_attendees_count += 1

    db.session.commit()
    print(f"Successfully added {added_events_count} new Nigerian events and {added_attendees_count} new attendees!")
