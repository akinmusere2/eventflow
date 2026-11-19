from datetime import datetime, timedelta
from app.models import db, Event, Registration, Category, utc_now
from app.services import EventService


def test_edge_case_8_search_non_existent_event(client, sample_event):
    """
    Edge Case 8: Searching for an event that does not exist.
    Must return empty results and display user-friendly message.
    """
    response = client.get('/events?q=NonExistentEventCode9999')
    assert response.status_code == 200
    assert b'No Matching Events Found' in response.data
    assert b'Reset All Filters' in response.data


def test_search_by_name(client, sample_event):
    """Search events by substring in name."""
    response = client.get('/events?q=Global+Tech')
    assert response.status_code == 200
    assert b'CONF-2026' in response.data
    assert b'Global Tech Summit' in response.data


def test_search_by_event_code(client, sample_event):
    """Search events by event code."""
    response = client.get('/events?q=CONF-2026')
    assert response.status_code == 200
    assert b'Global Tech Summit' in response.data


def test_filter_by_category(client, app, sample_event):
    """Filter events by category."""
    with app.app_context():
        workshop_cat = Category.query.filter_by(name='Workshop').first()
        ws_event = Event(
            event_code='WS-101',
            name='Python Deep Dive Workshop',
            category_id=workshop_cat.id,
            venue='Lab 3',
            event_date=utc_now() + timedelta(days=10),
            max_capacity=20
        )
        db.session.add(ws_event)
        db.session.commit()
        ws_cat_id = workshop_cat.id

    # Filter for Workshop
    response = client.get(f'/events?category_id={ws_cat_id}')
    assert response.status_code == 200
    assert b'Python Deep Dive Workshop' in response.data
    assert b'CONF-2026' not in response.data


def test_filter_by_date_upcoming_and_past(client, app, sample_category):
    """Filter events by date: upcoming vs past."""
    with app.app_context():
        past_event = Event(
            event_code='PAST-01',
            name='Historical Retrospective 2024',
            category_id=sample_category.id,
            venue='Archive Hall',
            event_date=utc_now() - timedelta(days=20),
            max_capacity=50
        )
        future_event = Event(
            event_code='FUT-01',
            name='Future Horizons 2027',
            category_id=sample_category.id,
            venue='Future Dome',
            event_date=utc_now() + timedelta(days=40),
            max_capacity=50
        )
        db.session.add_all([past_event, future_event])
        db.session.commit()

    # Filter upcoming
    resp_upcoming = client.get('/events?date_filter=upcoming')
    assert resp_upcoming.status_code == 200
    assert b'Future Horizons 2027' in resp_upcoming.data
    assert b'Historical Retrospective 2024' not in resp_upcoming.data

    # Filter past
    resp_past = client.get('/events?date_filter=past')
    assert resp_past.status_code == 200
    assert b'Historical Retrospective 2024' in resp_past.data
    assert b'Future Horizons 2027' not in resp_past.data


def test_filter_by_availability(client, app, sample_category):
    """Filter events by availability: available vs fully booked."""
    with app.app_context():
        full_event = Event(
            event_code='FULL-01',
            name='Sold Out Expo',
            category_id=sample_category.id,
            venue='Center Arena',
            event_date=utc_now() + timedelta(days=15),
            max_capacity=1
        )
        open_event = Event(
            event_code='OPEN-01',
            name='Open Spaces Conference',
            category_id=sample_category.id,
            venue='Open Pavilion',
            event_date=utc_now() + timedelta(days=25),
            max_capacity=100
        )
        db.session.add_all([full_event, open_event])
        db.session.commit()

        # Fill full_event
        reg = Registration(event_id=full_event.id, attendee_name='Full Attendee', attendee_email='full@test.com', status='ACTIVE')
        db.session.add(reg)
        db.session.commit()

    # Filter availability = full
    resp_full = client.get('/events?availability=full')
    assert resp_full.status_code == 200
    assert b'Sold Out Expo' in resp_full.data
    assert b'Open Spaces Conference' not in resp_full.data

    # Filter availability = available
    resp_avail = client.get('/events?availability=available')
    assert resp_avail.status_code == 200
    assert b'Open Spaces Conference' in resp_avail.data
    assert b'Sold Out Expo' not in resp_avail.data
