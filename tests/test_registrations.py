import pytest
from app.models import db, Event, Registration
from app.services import (
    RegistrationService,
    DuplicateRegistrationError,
    EventFullError,
    AlreadyCancelledError
)


def test_successful_attendee_registration(auth_client, app, sample_event):
    """Test successful attendee registration via UI."""
    response = auth_client.post('/registrations/new', data={
        'event_id': sample_event.id,
        'attendee_name': 'Sarah Connor',
        'attendee_email': 'sarah@example.com',
        'notes': 'VIP speaker attendee'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Registration successful' in response.data
    assert b'Sarah Connor' in response.data
    assert b'CONF-2026' in response.data

    with app.app_context():
        reg = Registration.query.filter_by(attendee_email='sarah@example.com').first()
        assert reg is not None
        assert reg.status == 'ACTIVE'
        assert reg.notes == 'VIP speaker attendee'


def test_edge_case_4_duplicate_registration_prevented(auth_client, app, sample_event):
    """
    Edge Case 4: Registering the same email address twice for the same event.
    Must be blocked by validation.
    """
    # First registration
    auth_client.post('/registrations/new', data={
        'event_id': sample_event.id,
        'attendee_name': 'John Reese',
        'attendee_email': 'john.reese@example.com'
    }, follow_redirects=True)

    # Second registration with exact same email and event
    response = auth_client.post('/registrations/new', data={
        'event_id': sample_event.id,
        'attendee_name': 'John Duplicate',
        'attendee_email': 'john.reese@example.com'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'already actively registered' in response.data

    with app.app_context():
        # Verify only one registration exists
        count = Registration.query.filter_by(
            event_id=sample_event.id,
            attendee_email='john.reese@example.com'
        ).count()
        assert count == 1


def test_edge_case_3_registration_prevented_when_event_is_full(auth_client, app, sample_event):
    """
    Edge Case 3: Registering an attendee when an event has reached maximum capacity.
    sample_event has max_capacity = 3.
    """
    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        # Register 3 attendees to fill it completely
        for i in range(1, 4):
            reg = Registration(
                event_id=ev.id,
                attendee_name=f'Attendee {i}',
                attendee_email=f'attendee{i}@example.com',
                status='ACTIVE'
            )
            db.session.add(reg)
        db.session.commit()
        assert ev.is_full is True
        assert ev.available_slots == 0

    # Attempt to register a 4th attendee
    response = auth_client.post('/registrations/new', data={
        'event_id': sample_event.id,
        'attendee_name': 'Extra Attendee',
        'attendee_email': 'extra@example.com'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'maximum capacity' in response.data

    with app.app_context():
        extra = Registration.query.filter_by(attendee_email='extra@example.com').first()
        assert extra is None


def test_edge_cases_5_and_6_registration_cancellation_and_repeat_cancellation(auth_client, app, sample_event):
    """
    Edge Case 5: Cancelling an existing registration frees up slot.
    Edge Case 6: Attempting to cancel an already-cancelled registration fails.
    """
    # 1. Register an attendee
    auth_client.post('/registrations/new', data={
        'event_id': sample_event.id,
        'attendee_name': 'Harold Finch',
        'attendee_email': 'finch@example.com'
    }, follow_redirects=True)

    with app.app_context():
        reg = Registration.query.filter_by(attendee_email='finch@example.com').first()
        reg_id = reg.id
        ev = db.session.get(Event, sample_event.id)
        assert ev.active_registrations_count == 1
        assert ev.available_slots == 2

    # 2. Edge Case 5: Cancel the registration
    cancel_resp = auth_client.post(f'/registrations/{reg_id}/cancel', follow_redirects=True)
    assert cancel_resp.status_code == 200
    assert b'cancelled successfully' in cancel_resp.data

    with app.app_context():
        reg = db.session.get(Registration, reg_id)
        assert reg.status == 'CANCELLED'
        assert reg.cancelled_at is not None

        # Verify cancelled registration does NOT count towards capacity and slot is freed!
        ev = db.session.get(Event, sample_event.id)
        assert ev.active_registrations_count == 0
        assert ev.available_slots == 3

    # 3. Edge Case 6: Attempt to cancel the exact same registration again
    second_cancel_resp = auth_client.post(f'/registrations/{reg_id}/cancel', follow_redirects=True)
    assert second_cancel_resp.status_code == 200
    assert b'is already cancelled' in second_cancel_resp.data


def test_slot_freed_by_cancellation_can_be_taken_by_new_attendee(app, sample_event):
    """
    Verify business rule:
    Cancelling a registration when full frees up a slot and allows a new attendee to register.
    """
    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        # Fill capacity 3
        r1 = RegistrationService.register_attendee(ev.id, 'User 1', 'u1@test.com')
        r2 = RegistrationService.register_attendee(ev.id, 'User 2', 'u2@test.com')
        r3 = RegistrationService.register_attendee(ev.id, 'User 3', 'u3@test.com')

        assert ev.is_full is True
        assert ev.available_slots == 0

        # Attempting 4th user raises EventFullError
        with pytest.raises(EventFullError):
            RegistrationService.register_attendee(ev.id, 'User 4', 'u4@test.com')

        # Cancel User 2
        RegistrationService.cancel_registration(r2.id)

        # Slot is now freed (available_slots = 1)
        assert ev.is_full is False
        assert ev.available_slots == 1

        # Now User 4 can register successfully!
        r4 = RegistrationService.register_attendee(ev.id, 'User 4', 'u4@test.com')
        assert r4 is not None
        assert ev.active_registrations_count == 3
        assert ev.is_full is True


def test_registration_history_preserved(app, sample_event):
    """Verify that registration history is preserved accurately with all statuses."""
    with app.app_context():
        ev = db.session.get(Event, sample_event.id)
        r1 = RegistrationService.register_attendee(ev.id, 'Hist User 1', 'hist1@test.com')
        r2 = RegistrationService.register_attendee(ev.id, 'Hist User 2', 'hist2@test.com')
        RegistrationService.cancel_registration(r1.id)

        history = RegistrationService.get_registration_history(event_id=ev.id)
        assert len(history) == 2
        # History contains both active and cancelled
        statuses = [item.status for item in history]
        assert 'ACTIVE' in statuses
        assert 'CANCELLED' in statuses


def test_public_visitor_can_register_without_login(client, sample_event, app):
    """
    Verify that public visitors (unauthenticated users) can register for events
    without having to create an account or sign in.
    """
    # 1. Visitor can view registration form without login redirect
    get_resp = client.get(f'/registrations/new?event_id={sample_event.id}')
    assert get_resp.status_code == 200
    assert b'Register Attendee' in get_resp.data

    # 2. Visitor submits registration form
    post_resp = client.post('/registrations/new', data={
        'event_id': sample_event.id,
        'attendee_name': 'Ngozi Okonjo',
        'attendee_email': 'ngozi.visitor@example.com',
        'notes': 'Keynote listener'
    }, follow_redirects=True)

    assert post_resp.status_code == 200
    assert b'Registration successful!' in post_resp.data
    assert b'Ngozi Okonjo' in post_resp.data

    # 3. Verify in database
    with app.app_context():
        reg = Registration.query.filter_by(attendee_email='ngozi.visitor@example.com').first()
        assert reg is not None
        assert reg.attendee_name == 'Ngozi Okonjo'
        assert reg.event_id == sample_event.id
        assert reg.status == 'ACTIVE'

        ev = db.session.get(Event, sample_event.id)
        assert ev.active_registrations_count == 1

