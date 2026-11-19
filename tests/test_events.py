import pytest
from datetime import datetime, timedelta
from app.models import db, Event, Registration, utc_now
from app.services import EventService, BusinessRuleError, CapacityReductionError


def test_event_creation_success(auth_client, app, sample_category):
    """Test successful event creation through form."""
    event_time = (utc_now() + timedelta(days=15)).strftime('%Y-%m-%dT10:00')
    response = auth_client.post('/events/new', data={
        'event_code': 'AI-2026',
        'name': 'Artificial Intelligence Workshop',
        'category_id': sample_category.id,
        'venue': 'Tech Hub Hall B',
        'event_date': event_time,
        'max_capacity': 50,
        'description': 'Deep dive into modern AI architectures.'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'AI-2026' in response.data
    assert b'Artificial Intelligence Workshop' in response.data

    with app.app_context():
        event = Event.query.filter_by(event_code='AI-2026').first()
        assert event is not None
        assert event.venue == 'Tech Hub Hall B'
        assert event.max_capacity == 50
        assert event.is_deleted is False


def test_edge_case_2_duplicate_event_code(auth_client, sample_event, sample_category):
    """
    Edge Case 2: Creating two events with the same event code.
    Must prevent creation and display validation error.
    """
    event_time = (utc_now() + timedelta(days=20)).strftime('%Y-%m-%dT10:00')
    response = auth_client.post('/events/new', data={
        'event_code': sample_event.event_code,  # 'CONF-2026' already exists
        'name': 'Duplicate Summit',
        'category_id': sample_category.id,
        'venue': 'Main Auditorium',
        'event_date': event_time,
        'max_capacity': 100
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'already exists' in response.data


def test_event_validation_capacity_greater_than_zero(auth_client, sample_category):
    """Business rule: Maximum capacity must be greater than zero."""
    event_time = (utc_now() + timedelta(days=5)).strftime('%Y-%m-%dT10:00')
    response = auth_client.post('/events/new', data={
        'event_code': 'ZERO-CAP',
        'name': 'Zero Capacity Event',
        'category_id': sample_category.id,
        'venue': 'Virtual',
        'event_date': event_time,
        'max_capacity': 0  # Invalid!
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'greater than zero' in response.data


def test_event_capacity_calculation_properties(app, sample_event):
    """
    Test calculated capacity properties:
    - active_registrations_count
    - available_slots
    - is_full
    - occupancy_percentage
    """
    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        assert ev.max_capacity == 3
        assert ev.active_registrations_count == 0
        assert ev.available_slots == 3
        assert ev.is_full is False
        assert ev.occupancy_percentage == 0.0

        # Add 2 active registrations
        reg1 = Registration(event_id=ev.id, attendee_name='Alice', attendee_email='alice@example.com', status='ACTIVE')
        reg2 = Registration(event_id=ev.id, attendee_name='Bob', attendee_email='bob@example.com', status='ACTIVE')
        db.session.add_all([reg1, reg2])
        db.session.commit()

        assert ev.active_registrations_count == 2
        assert ev.available_slots == 1
        assert ev.is_full is False
        assert ev.occupancy_percentage == 66.7

        # Add 3rd active registration -> reaches max capacity
        reg3 = Registration(event_id=ev.id, attendee_name='Charlie', attendee_email='charlie@example.com', status='ACTIVE')
        db.session.add(reg3)
        db.session.commit()

        assert ev.active_registrations_count == 3
        assert ev.available_slots == 0
        assert ev.is_full is True
        assert ev.occupancy_percentage == 100.0


def test_edge_case_7_reducing_capacity_below_active_registrations(auth_client, app, sample_event, sample_category):
    """
    Edge Case 7: Reducing event capacity below the number of existing active registrations.
    Must be blocked by validation with an informative error message.
    """
    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        # Register 2 attendees
        r1 = Registration(event_id=ev.id, attendee_name='User1', attendee_email='u1@example.com', status='ACTIVE')
        r2 = Registration(event_id=ev.id, attendee_name='User2', attendee_email='u2@example.com', status='ACTIVE')
        db.session.add_all([r1, r2])
        db.session.commit()

    # Attempt to edit event capacity from 3 down to 1 (when 2 active registrations exist)
    event_time = (sample_event.event_date).strftime('%Y-%m-%dT%H:%M')
    response = auth_client.post(f'/events/{sample_event.id}/edit', data={
        'event_code': sample_event.event_code,
        'name': sample_event.name,
        'category_id': sample_category.id,
        'venue': sample_event.venue,
        'event_date': event_time,
        'max_capacity': 1,  # Lower than 2 active registrations!
        'description': sample_event.description or ''
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Cannot reduce capacity to 1' in response.data

    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        assert ev.max_capacity == 3  # Capacity remains untouched


def test_edge_case_10_deleting_event_with_registrations_preserves_records(auth_client, app, sample_event):
    """
    Edge Case 10: Deleting an event that already has registration records.
    Historical registration records must be preserved!
    """
    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        # Add 1 active and 1 cancelled registration
        reg1 = Registration(event_id=ev.id, attendee_name='Historic User 1', attendee_email='hist1@example.com', status='ACTIVE')
        reg2 = Registration(event_id=ev.id, attendee_name='Historic User 2', attendee_email='hist2@example.com', status='CANCELLED')
        db.session.add_all([reg1, reg2])
        db.session.commit()
        reg1_id = reg1.id
        reg2_id = reg2.id

    # Post delete request
    response = auth_client.post(f'/events/{sample_event.id}/delete', follow_redirects=True)
    assert response.status_code == 200
    assert b'safely archived' in response.data
    assert b'historical registration records have been preserved' in response.data

    with app.app_context():
        # Verify event is soft-deleted / archived
        deleted_event = db.session.get(Event, sample_event.id)
        assert deleted_event.is_deleted is True

        # Verify historical registrations STILL exist intact in database
        saved_reg1 = db.session.get(Registration, reg1_id)
        saved_reg2 = db.session.get(Registration, reg2_id)
        assert saved_reg1 is not None
        assert saved_reg1.attendee_email == 'hist1@example.com'
        assert saved_reg2 is not None
        assert saved_reg2.attendee_email == 'hist2@example.com'

    # Check registration history page still lists the registrations with an archived badge
    history_resp = auth_client.get('/registrations/history')
    assert history_resp.status_code == 200
    assert b'hist1@example.com' in history_resp.data
    assert b'Archived Event' in history_resp.data
