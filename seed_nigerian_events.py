import os
from datetime import timedelta
from app import create_app, db
from app.models import Category, Event, Registration, User, utc_now

app = create_app('development')

with app.app_context():
    # Fetch or verify admin
    admin = User.query.filter_by(email='admin@eventflow.com').first()
    if not admin:
        admin = User(username='admin', email='admin@eventflow.com')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
    admin_id = admin.id

    # Clean existing registrations and events to make way for Nigerian events
    Registration.query.delete()
    Event.query.delete()
    db.session.commit()

    # Ensure categories exist
    categories = {c.name: c for c in Category.query.all()}
    now = utc_now()

    nigerian_events_data = [
        # --- CONFERENCES ---
        {
            'event_code': 'LTF-2026',
            'name': 'Lagos Tech Fest 2026',
            'category': 'Conference',
            'venue': 'Landmark Centre, Water Corporation Drive, Victoria Island, Lagos',
            'event_date': now + timedelta(days=25, hours=9),
            'max_capacity': 500,
            'description': 'Nigeria’s premier technology gathering uniting over 5,000 founders, software engineers, and venture capitalists. Key tracks cover African payment infrastructure, artificial intelligence, and frontier market scaling.'
        },
        {
            'event_code': 'NFW-2026',
            'name': 'Nigeria FinTech Week & Digital Assets Summit',
            'category': 'Conference',
            'venue': 'Eko Convention Centre, Eko Hotel & Suites, Victoria Island, Lagos',
            'event_date': now + timedelta(days=34, hours=10),
            'max_capacity': 400,
            'description': 'Annual gathering of commercial banks, neobanks, switch providers, and regulators exploring financial inclusion, cross-border remittance, and Open Banking standard adoption in West Africa.'
        },
        {
            'event_code': 'AIC-ABJ-26',
            'name': 'Abuja International Cyber Security & Critical Infrastructure Summit',
            'category': 'Conference',
            'venue': 'Congress Hall, Transcorp Hilton, Maitama, Abuja, FCT',
            'event_date': now + timedelta(days=19, hours=9),
            'max_capacity': 250,
            'description': 'High-level federal summit convening cybersecurity experts, defense personnel, and telco executives addressing national data sovereignty, cloud security, and financial fraud deterrence.'
        },
        {
            'event_code': 'PHC-ENERGY-26',
            'name': 'Niger Delta Energy & Green Transition Conference',
            'category': 'Conference',
            'venue': 'Hotel Presidential, Aba Road, Port Harcourt, Rivers State',
            'event_date': now + timedelta(days=42, hours=10),
            'max_capacity': 300,
            'description': 'Keynote presentations and panels exploring gas monetization, decentralized solar microgrids, and local content development across the oil and renewable energy value chain.'
        },

        # --- WORKSHOPS ---
        {
            'event_code': 'WS-YABA-PY',
            'name': 'Hands-on Python & Flask Backend Masterclass',
            'category': 'Workshop',
            'venue': 'CcHUB (Co-Creation Hub), 294 Herbert Macaulay Way, Yaba, Lagos',
            'event_date': now + timedelta(days=7, hours=10),
            'max_capacity': 35,
            'description': 'Intensive coding session on building scalable microservices with Python, Flask 3, PostgreSQL, Celery task queues, and Docker containerization.'
        },
        {
            'event_code': 'WS-FLUTTER-KAN',
            'name': 'Cross-Platform Mobile App Workshop with Flutter & Dart',
            'category': 'Workshop',
            'venue': 'Kano State Tech Hub, Bompai Industrial Area, Kano',
            'event_date': now + timedelta(days=14, hours=11),
            'max_capacity': 25,
            'description': 'Hands-on practical development workshop for Northern Nigerian mobile builders. Building offline-first transactional apps tailored for emerging market connectivity.'
        },
        {
            'event_code': 'WS-DATA-ENG',
            'name': 'Big Data & Analytics Engineering Bootcamp',
            'category': 'Workshop',
            'venue': 'Roar Nigeria Hub, University of Nigeria, Nsukka, Enugu State',
            'event_date': now + timedelta(days=16, hours=10),
            'max_capacity': 28,
            'description': 'Practical exercises using Apache Spark, dbt, Python, and SQL to clean, transform, and analyze nationwide telecom and e-commerce transaction streams.'
        },
        {
            'event_code': 'WS-NOLLYWOOD',
            'name': 'Nollywood Screenwriting & Cinematic Post-Production Workshop',
            'category': 'Workshop',
            'venue': 'Terra Kulture Arts Centre, Tiamiyu Savage St, Victoria Island, Lagos',
            'event_date': now + timedelta(days=11, hours=13),
            'max_capacity': 5,  # Intentionally small capacity to showcase Fully Booked
            'description': 'Exclusive boutique masterclass for film directors and colorists on HDR grading, sound design, and narrative pacing for streaming releases.'
        },

        # --- SEMINARS ---
        {
            'event_code': 'SEM-AGRI-IB',
            'name': 'Agribusiness & Export Finance Master Seminar',
            'category': 'Seminar',
            'venue': 'International Conference Centre, University of Ibadan, Oyo State',
            'event_date': now + timedelta(days=12, hours=9),
            'max_capacity': 120,
            'description': 'Practical strategies on value addition for cocoa, cashew, and cassava, securing non-oil export funding via NEXIM Bank, and navigating international phytosanitary standards.'
        },
        {
            'event_code': 'SEM-PROP-LEKKI',
            'name': 'Lekki-Epe Free Zone Real Estate & Urban Infrastructure Seminar',
            'category': 'Seminar',
            'venue': 'The Civic Centre, Ozumba Mbadiwe Avenue, Victoria Island, Lagos',
            'event_date': now + timedelta(days=22, hours=10),
            'max_capacity': 85,
            'description': 'Evaluating the economic catalysts of the Dangote Refinery, Lekki Deep Sea Port, and proposed Green Line Rail on commercial real estate yields.'
        },
        {
            'event_code': 'SEM-LEAD-ABJ',
            'name': 'Public Sector Digital Transformation & GovTech Seminar',
            'category': 'Seminar',
            'venue': 'Abuja Continental Hotel, Wuse Zone 4, Abuja',
            'event_date': now + timedelta(days=30, hours=10),
            'max_capacity': 70,
            'description': 'Best practices in migrating federal MDAs to citizen-centric digital portals, interoperable identity (NIN), and secure document verification systems.'
        },

        # --- WEBINARS ---
        {
            'event_code': 'WEB-NAIRA-PAY',
            'name': 'The Future of Domestic Settlement & Central Bank Digital Currency',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Livestreamed via Zoom & YouTube)',
            'event_date': now + timedelta(days=5, hours=14),
            'max_capacity': 500,
            'description': 'Technical breakdown of the NIBSS Instant Payments (NIP) architecture, contactless NFC payments, and cNaira interoperability for merchant collections.'
        },
        {
            'event_code': 'WEB-REMOTE-DEV',
            'name': 'How Nigerian Engineers Can Land Global Remote Roles in 2026',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Interactive Google Meet Live)',
            'event_date': now + timedelta(days=9, hours=18),
            'max_capacity': 600,
            'description': 'Senior Nigerian engineers working at Google, Stripe, and Microsoft share insider advice on system design interviews, asynchronous communications, and tax compliance.'
        },
        {
            'event_code': 'WEB-CLOUD-COST',
            'name': 'AWS & GCP Cost Optimization Tactics for African Startups',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Live Webinar)',
            'event_date': now + timedelta(days=18, hours=16),
            'max_capacity': 350,
            'description': 'How to dramatically reduce dollar-denominated cloud expenses with spot instances, right-sizing databases, and edge caching on African points of presence.'
        },

        # --- MEETUPS ---
        {
            'event_code': 'MEET-YABA-FOUND',
            'name': 'Yaba Tech Founders & Angel Investors Monthly Breakfast',
            'category': 'Meetup',
            'venue': 'Capital Club, 6 Club Road, Ikoyi, Lagos',
            'event_date': now + timedelta(days=3, hours=8),
            'max_capacity': 40,
            'description': 'Intimate monthly mixer connecting pre-seed and seed-stage Nigerian startup founders with high-net-worth angel syndicates.'
        },
        {
            'event_code': 'MEET-KAD-OSS',
            'name': 'Kaduna Open Source Software Contributors Community Hangout',
            'category': 'Meetup',
            'venue': 'Kaduna ICT Hub, Park Road, Kaduna City',
            'event_date': now + timedelta(days=8, hours=14),
            'max_capacity': 45,
            'description': 'Collaborative bug squash and hackathon session for open-source libraries maintained by developers across Northern Nigeria.'
        },
        {
            'event_code': 'MEET-ENUGU-DEV',
            'name': 'Coal City Tech Community & Creatives Meetup',
            'category': 'Meetup',
            'venue': 'Genesis Hotel Hall, Independence Layout, Enugu',
            'event_date': now + timedelta(days=13, hours=15),
            'max_capacity': 50,
            'description': 'Networking, tech lightning talks, UI showcase, and palm wine mixer for Eastern Nigerian engineers and digital creators.'
        },
        {
            'event_code': 'MEET-GBAGADA-JS',
            'name': 'JavaScript & Node.js Lagos Community Hangout',
            'category': 'Meetup',
            'venue': 'Zone Tech Park, Plot 9 Gbagada Industrial Scheme, Lagos',
            'event_date': now + timedelta(days=17, hours=12),
            'max_capacity': 6,  # Small capacity to show full capacity
            'description': 'Live code reviews, TypeScript deep dives, Next.js 15 features, and free small chops for attendees!'
        },

        # --- PAST EVENTS (for Date Filter Testing) ---
        {
            'event_code': 'PAST-LAG-CYBER',
            'name': 'Lagos CyberDefend Annual Conference 2025',
            'category': 'Conference',
            'venue': 'MUSON Centre, Onikan, Lagos Island, Lagos',
            'event_date': now - timedelta(days=45, hours=9),
            'max_capacity': 200,
            'description': 'The 2025 gathering reviewing West African enterprise threat vectors, payment switch vulnerabilities, and incident response runbooks.'
        },
        {
            'event_code': 'PAST-ABJ-AI',
            'name': 'Nigeria National AI Strategy Roundtable 2025',
            'category': 'Seminar',
            'venue': 'NAF Conference Centre, Kado District, Abuja',
            'event_date': now - timedelta(days=60, hours=10),
            'max_capacity': 150,
            'description': 'Consultative stakeholder sessions reviewing national AI policy, indigenous language LLMs, and compute cluster procurement.'
        }
    ]

    created_events = {}
    for item in nigerian_events_data:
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
        created_events[item['event_code']] = event

    db.session.commit()

    # --- SEED REALISTIC NIGERIAN ATTENDEES ---
    sample_attendees = [
        # LTF-2026 (Lagos Tech Fest)
        ('LTF-2026', 'Chinedu Okonkwo', 'chinedu.okonkwo@paystack.com', 'ACTIVE', 'Speaker - Track A'),
        ('LTF-2026', 'Ngozi Adeleke', 'ngozi.adeleke@moniepoint.com', 'ACTIVE', 'VIP Delegate'),
        ('LTF-2026', 'Babatunde Fashola', 'babatunde.f@flutterwave.com', 'ACTIVE', 'Interested in Cross-border rails'),
        ('LTF-2026', 'Aisha Mohammed', 'aisha.m@kuda.com', 'ACTIVE', None),
        ('LTF-2026', 'Emeka Nwosu', 'emeka.nwosu@interswitch.com', 'CANCELLED', 'Company board meeting clash'),

        # NFW-2026 (Nigeria FinTech Week)
        ('NFW-2026', 'Olumide Bakare', 'olumide.b@zenithbank.com', 'ACTIVE', 'Corporate Banking Delegation'),
        ('NFW-2026', 'Fatima Bello', 'fatima.bello@accessbank.com', 'ACTIVE', 'Treasury Operations Lead'),
        ('NFW-2026', 'Chukwudi Eze', 'c.eze@opay-inc.com', 'ACTIVE', 'Merchant acquisition lead'),
        ('NFW-2026', 'Yetunde Adeyemi', 'yetunde.a@piggyvest.com', 'CANCELLED', 'Attending London fintech summit'),

        # WS-YABA-PY (CcHUB Python Masterclass)
        ('WS-YABA-PY', 'Toluwalase Adelekan', 'tolu.adelekan@devs.ng', 'ACTIVE', 'Bringing Linux workstation'),
        ('WS-YABA-PY', 'Somtochukwu Okafor', 'somto.okafor@andela.com', 'ACTIVE', None),
        ('WS-YABA-PY', 'Ibrahim Danladi', 'ibrahim.d@alx.ng', 'ACTIVE', 'Requires vegetarian meal'),

        # WS-NOLLYWOOD (Terra Kulture - FULLY BOOKED 5/5)
        ('WS-NOLLYWOOD', 'Funke Akindele', 'funke.akindele@scenone.ng', 'ACTIVE', 'Lead Filmmaker'),
        ('WS-NOLLYWOOD', 'Kunle Afolayan', 'kunle.a@kapmotion.com', 'ACTIVE', 'Executive Producer'),
        ('WS-NOLLYWOOD', 'Genevieve Nnaji', 'genevieve.n@themoviestudio.ng', 'ACTIVE', 'Directorial track'),
        ('WS-NOLLYWOOD', 'Richard Mofe-Damijo', 'rmd@rmdproductions.com', 'ACTIVE', 'Narrative Lead'),
        ('WS-NOLLYWOOD', 'Kemi Adetiba', 'kemi.a@kingofboys.ng', 'ACTIVE', 'Cinematography track'),

        # MEET-GBAGADA-JS (Zone Tech Park - FULLY BOOKED 6/6)
        ('MEET-GBAGADA-JS', 'Damilola Ojo', 'dami.ojo@vgg.ng', 'ACTIVE', 'Lightning talk speaker'),
        ('MEET-GBAGADA-JS', 'Kelechi Iheanacho', 'k.iheanacho@techlagos.com', 'ACTIVE', None),
        ('MEET-GBAGADA-JS', 'Osas Ighodaro', 'osas.i@creatives.ng', 'ACTIVE', None),
        ('MEET-GBAGADA-JS', 'Zainab Abubakar', 'zainab.a@kanotech.org', 'ACTIVE', None),
        ('MEET-GBAGADA-JS', 'Femi Otedola', 'femi.o@zenon.ng', 'ACTIVE', 'Special sponsor guest'),
        ('MEET-GBAGADA-JS', 'Chioma Chukwuka', 'chioma.c@lagosdevs.org', 'ACTIVE', None),

        # AIC-ABJ-26 (Abuja Cyber Security)
        ('AIC-ABJ-26', 'Mustapha Sanusi', 'm.sanusi@nitda.gov.ng', 'ACTIVE', 'NITDA Representative'),
        ('AIC-ABJ-26', 'Blessing Obi', 'blessing.obi@ncc.gov.ng', 'ACTIVE', 'NCC Regulatory Affairs'),
        ('AIC-ABJ-26', 'Halima Aliyu', 'halima.aliyu@galaxy.net.ng', 'CANCELLED', 'Official federal assignment'),

        # MEET-YABA-FOUND (Angel Breakfast)
        ('MEET-YABA-FOUND', 'Iyinoluwa Aboyeji', 'iyin@future.africa', 'ACTIVE', 'Angel Syndicate Partner'),
        ('MEET-YABA-FOUND', 'Shola Akinlade', 'shola@paystack.com', 'ACTIVE', 'Angel investor'),
        ('MEET-YABA-FOUND', 'Mitchell Elegbe', 'm.elegbe@interswitch.com', 'ACTIVE', 'Keynote Mentor'),

        # PAST-LAG-CYBER (Past Event)
        ('PAST-LAG-CYBER', 'Dr. Obinna Okoye', 'obinna.okoye@unilag.edu.ng', 'ACTIVE', 'Presented paper on DDoS attacks')
    ]

    for code, name, email, status, notes in sample_attendees:
        ev = created_events.get(code)
        if ev:
            reg = Registration(
                event_id=ev.id,
                attendee_name=name,
                attendee_email=email,
                status=status,
                registration_date=now - timedelta(days=3),
                notes=notes
            )
            if status == 'CANCELLED':
                reg.cancelled_at = now - timedelta(days=1)
            db.session.add(reg)

    db.session.commit()
    print(f"Successfully created {len(created_events)} Nigerian events and {len(sample_attendees)} attendees!")
