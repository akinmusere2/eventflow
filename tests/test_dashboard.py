from datetime import datetime, timedelta
from app.models import db, Event, Registration, Category, utc_now
from app.services import EventService


def test_dashboard_metrics_compilation(app, sample_user, sample_category):
    """Test dashboard metrics computation under varied event states."""
    with app.app_context():
        # Event 1: upcoming with capacity 2 (1 active registration)
        e1 = Event(
            event_code='DASH-1',
            name='Upcoming Partial',
            category_id=sample_category.id,
            venue='Hall 1',
            event_date=utc_now() + timedelta(days=5),
            max_capacity=2
        )
        # Event 2: upcoming with capacity 1 (1 active registration -> FULL)
        e2 = Event(
            event_code='DASH-2',
            name='Upcoming Full',
            category_id=sample_category.id,
            venue='Hall 2',
            event_date=utc_now() + timedelta(days=10),
            max_capacity=1
        )
        # Event 3: past event
        e3 = Event(
            event_code='DASH-3',
            name='Past Event',
            category_id=sample_category.id,
            venue='Hall 3',
            event_date=utc_now() - timedelta(days=5),
            max_capacity=10
        )
        # Event 4: archived / deleted event
        e4 = Event(
            event_code='DASH-4',
            name='Archived Event',
            category_id=sample_category.id,
            venue='Hall 4',
            event_date=utc_now() + timedelta(days=2),
            max_capacity=5,
            is_deleted=True
        )
        db.session.add_all([e1, e2, e3, e4])
        db.session.commit()

        # Registrations:
        # e1 has 1 active, 1 cancelled
        r1 = Registration(event_id=e1.id, attendee_name='A1', attendee_email='a1@test.com', status='ACTIVE')
        r2 = Registration(event_id=e1.id, attendee_name='A2', attendee_email='a2@test.com', status='CANCELLED')
        # e2 has 1 active (so e2 is full)
        r3 = Registration(event_id=e2.id, attendee_name='B1', attendee_email='b1@test.com', status='ACTIVE')
        db.session.add_all([r1, r2, r3])
        db.session.commit()

        metrics = EventService.get_dashboard_metrics()

        # Active events: e1, e2, e3 (3 total, e4 is deleted)
        assert metrics['total_events'] == 3
        # Total active registrations: r1 and r3 (2 total)
        assert metrics['total_active_registrations'] == 2
        # Upcoming events (e1, e2): 2
        assert metrics['upcoming_events_count'] == 2
        # Full events (e2): 1
        assert metrics['full_events_count'] == 1
        # Recent registrations
        assert len(metrics['recent_registrations']) == 3
        # Registrations per event contains 3 entries
        assert len(metrics['registrations_per_event']) == 3


def test_dashboard_view_authenticated(auth_client):
    """Test dashboard route rendering for logged-in user."""
    response = auth_client.get('/dashboard')
    assert response.status_code == 200
    assert b'Dashboard' in response.data
    assert b'Total Events' in response.data
    assert b'Active Registrations' in response.data
    assert b'Upcoming Events' in response.data
    assert b'Events at Full Capacity' in response.data


def test_public_homepage_rendering(client, sample_event):
    """Test that public homepage renders successfully with featured events and branding."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Empowering Africa' in response.data
    assert b'Explore All Events' in response.data
    assert b'CONF-2026' in response.data
