from datetime import timedelta
from app import create_app, db
from app.models import Category, Event, Registration, User, utc_now

app = create_app('development')

with app.app_context():
    # Fetch admin user
    admin = User.query.filter_by(email='admin@eventflow.com').first()
    admin_id = admin.id if admin else None

    # Fetch categories by name
    categories = {c.name: c for c in Category.query.all()}

    now = utc_now()

    sample_events_data = [
        {
            'event_code': 'CONF-2026-AI',
            'name': 'Global AI & Machine Learning Summit 2026',
            'category': 'Conference',
            'venue': 'Silicon Valley Convention Center, Hall 1',
            'event_date': now + timedelta(days=28, hours=4),
            'max_capacity': 250,
            'description': 'The premier global conference on generative AI, foundation models, ethical AI deployment, and neural architectures. Features keynotes from top machine learning researchers and industry pioneers.'
        },
        {
            'event_code': 'CONF-2026-CLOUD',
            'name': 'International Cloud & DevOps Expo',
            'category': 'Conference',
            'venue': 'Metropolitan Expo Center, Auditorium A',
            'event_date': now + timedelta(days=45, hours=2),
            'max_capacity': 180,
            'description': 'Explore modern container orchestration, Kubernetes at scale, GitOps workflows, serverless patterns, and multi-cloud resilience strategies.'
        },
        {
            'event_code': 'WS-PY-101',
            'name': 'Hands-On Python Microservices with Flask Workshop',
            'category': 'Workshop',
            'venue': 'Tech Innovation Hub, Lab 402',
            'event_date': now + timedelta(days=8, hours=5),
            'max_capacity': 30,
            'description': 'An intensive, hands-on session covering domain-driven design, RESTful API architecture, SQLAlchemy ORM performance, and containerized deployment with Flask.'
        },
        {
            'event_code': 'WS-DATA-202',
            'name': 'Data Engineering & Pipeline Mastery',
            'category': 'Workshop',
            'venue': 'Center for Advanced Computing, Lab 3',
            'event_date': now + timedelta(days=15, hours=3),
            'max_capacity': 25,
            'description': 'Master batch and streaming ETL pipelines using Python, SQL, Apache Kafka, and modern lakehouse architectures.'
        },
        {
            'event_code': 'SEM-SEC-01',
            'name': 'Cybersecurity Threat Landscape & Zero Trust Architecture',
            'category': 'Seminar',
            'venue': 'Grand Horizon Conference Hall',
            'event_date': now + timedelta(days=12, hours=6),
            'max_capacity': 100,
            'description': 'Executive briefings on emerging ransomware attack vectors, identity verification governance, and implementing Zero Trust across hybrid infrastructure.'
        },
        {
            'event_code': 'SEM-LEAD-02',
            'name': 'Engineering Leadership & Agile Scale Seminar',
            'category': 'Seminar',
            'venue': 'Summit Plaza Executive Boardroom',
            'event_date': now + timedelta(days=21, hours=1),
            'max_capacity': 50,
            'description': 'Actionable tactics for engineering managers and directors: building psychological safety, optimizing developer velocity, and effective technical roadmap alignment.'
        },
        {
            'event_code': 'WEB-UX-50',
            'name': 'Next-Gen UI/UX Design System Strategies',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Interactive Live Stream)',
            'event_date': now + timedelta(days=6, hours=7),
            'max_capacity': 500,
            'description': 'Learn how industry leaders maintain scalable design tokens, accessibility compliance (WCAG 2.2), and seamless component synchronization between Figma and frontends.'
        },
        {
            'event_code': 'WEB-API-88',
            'name': 'Modern API Security & OAuth 2.1 Deep Dive',
            'category': 'Webinar',
            'venue': 'Online / Virtual (Zoom Webinar Room 1)',
            'event_date': now + timedelta(days=14, hours=4),
            'max_capacity': 300,
            'description': 'Deep dive into token-based authentication, PKCE, mutual TLS, and rate-limiting defenses against credential stuffing attacks.'
        },
        {
            'event_code': 'MEET-DEV-01',
            'name': 'Full-Stack Developers & Open Source Community Meetup',
            'category': 'Meetup',
            'venue': 'Brew & Code Community Lounge, Downtown',
            'event_date': now + timedelta(days=4, hours=8),
            'max_capacity': 60,
            'description': 'Casual networking, lightning talks, and project demonstrations by local open-source software builders. Refreshments provided!'
        },
        {
            'event_code': 'WS-FULL-DEMO',
            'name': 'High-Performance System Architecture Masterclass',
            'category': 'Workshop',
            'venue': 'Executive Executive Suite 5B',
            'event_date': now + timedelta(days=11, hours=2),
            'max_capacity': 4,  # Intentionally small capacity to showcase fully booked state
            'description': 'Exclusive boutique masterclass for lead system architects on extreme latency optimization and distributed caching.'
        },
        {
            'event_code': 'PAST-RETRO-25',
            'name': 'Tech Year in Review & 2025 Industry Retrospective',
            'category': 'Seminar',
            'venue': 'Civic Auditorium Hall C',
            'event_date': now - timedelta(days=40),  # Past event for date filter testing
            'max_capacity': 120,
            'description': 'Comprehensive retrospective analyzing tech trends, framework migrations, and infrastructure shifts from the past year.'
        }
    ]

    created_events = {}
    for item in sample_events_data:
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
            created_events[item['event_code']] = event
        else:
            created_events[item['event_code']] = existing

    db.session.commit()

    # Now add realistic sample attendees to show activity and test capacity
    sample_attendees = [
        # Registrations for CONF-2026-AI
        ('CONF-2026-AI', 'Elena Vance', 'elena.vance@techcorp.io', 'ACTIVE', 'Interested in Generative AI tracks'),
        ('CONF-2026-AI', 'Marcus Brody', 'marcus.brody@analytics.com', 'ACTIVE', 'Speaker liaison requested'),
        ('CONF-2026-AI', 'Sophia Chen', 'sophia.chen@dataresearch.org', 'ACTIVE', None),
        ('CONF-2026-AI', 'David Miller', 'david.m@innovations.com', 'CANCELLED', 'Travel schedule conflict'),

        # Registrations for WS-PY-101
        ('WS-PY-101', 'Liam O Connor', 'liam.oconnor@codelabs.ie', 'ACTIVE', 'Bringing laptop with Python 3.12+'),
        ('WS-PY-101', 'Amina Yusuf', 'amina.yusuf@enterprise.co.uk', 'ACTIVE', 'Dietary: vegetarian'),
        ('WS-PY-101', 'Lucas Silva', 'lucas.silva@techbr.com', 'ACTIVE', None),

        # Fill WS-FULL-DEMO to capacity (4/4) so it exhibits 'Fully Booked'
        ('WS-FULL-DEMO', 'Katherine Janeway', 'kjaneway@starfleet.gov', 'ACTIVE', 'VIP Attendee'),
        ('WS-FULL-DEMO', 'Jean-Luc Picard', 'jpicard@academy.edu', 'ACTIVE', 'Keynote panelist'),
        ('WS-FULL-DEMO', 'Benjamin Sisko', 'bsisko@terok.org', 'ACTIVE', None),
        ('WS-FULL-DEMO', 'Christopher Pike', 'cpike@discovery.net', 'ACTIVE', None),

        # Registrations for MEET-DEV-01
        ('MEET-DEV-01', 'Maya Patel', 'maya.patel@startup.io', 'ACTIVE', 'Presenting a 5-minute lightning talk'),
        ('MEET-DEV-01', 'Tom Harris', 'tom.harris@freelance.dev', 'ACTIVE', None),
        ('MEET-DEV-01', 'Chloe Martin', 'chloe.m@designstudio.fr', 'CANCELLED', 'Rescheduled meeting'),

        # Registrations for past event
        ('PAST-RETRO-25', 'Arthur Dent', 'adent@galaxy.co.uk', 'ACTIVE', 'Attended keynote session')
    ]

    for code, name, email, status, notes in sample_attendees:
        ev = created_events.get(code)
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

    db.session.commit()
    print(f"Successfully seeded {len(created_events)} events and sample registrations!")
