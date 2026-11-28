from datetime import datetime, timedelta
from app.models import db, Event, Registration, Category, User, utc_now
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


def test_creator_dashboard_shows_only_own_events(app, client, sample_category):
    """
    Verify that an event creator only sees his or her own created events and metrics on the dashboard,
    while a superadmin sees all created events across the platform.
    """
    with app.app_context():
        # Creator 1
        creator1 = User(username='creator_one', email='creator1@example.com', role=User.ROLE_CREATOR)
        creator1.set_password('pass123')
        # Creator 2
        creator2 = User(username='creator_two', email='creator2@example.com', role=User.ROLE_CREATOR)
        creator2.set_password('pass123')
        # Superadmin
        superadmin = User(username='super_boss', email='boss@example.com', role=User.ROLE_SUPERADMIN)
        superadmin.set_password('pass123')

        db.session.add_all([creator1, creator2, superadmin])
        db.session.commit()

        # Creator 1's Event
        e1 = Event(
            event_code='CREATOR1-EV',
            name='Creator One Exclusive Summit',
            category_id=sample_category.id,
            venue='Lagos Hub',
            event_date=utc_now() + timedelta(days=7),
            max_capacity=50,
            created_by_id=creator1.id
        )
        # Creator 2's Event
        e2 = Event(
            event_code='CREATOR2-EV',
            name='Creator Two Private Workshop',
            category_id=sample_category.id,
            venue='Abuja Tech Park',
            event_date=utc_now() + timedelta(days=14),
            max_capacity=30,
            created_by_id=creator2.id
        )
        db.session.add_all([e1, e2])
        db.session.commit()

        # Add registration to e1
        r1 = Registration(event_id=e1.id, attendee_name='Reg User', attendee_email='reg@test.com', status='ACTIVE')
        db.session.add(r1)
        db.session.commit()

    # 1. Login as Creator 1 -> Should only see Creator 1's event
    client.post('/auth/login', data={'email': 'creator1@example.com', 'password': 'pass123'}, follow_redirects=True)
    resp1 = client.get('/dashboard')
    assert resp1.status_code == 200
    assert b'Creator One Exclusive Summit' in resp1.data
    assert b'CREATOR1-EV' in resp1.data
    assert b'Creator Two Private Workshop' not in resp1.data
    assert b'CREATOR2-EV' not in resp1.data
    client.get('/auth/logout', follow_redirects=True)

    # 2. Login as Creator 2 -> Should only see Creator 2's event
    client.post('/auth/login', data={'email': 'creator2@example.com', 'password': 'pass123'}, follow_redirects=True)
    resp2 = client.get('/dashboard')
    assert resp2.status_code == 200
    assert b'Creator Two Private Workshop' in resp2.data
    assert b'CREATOR2-EV' in resp2.data
    assert b'Creator One Exclusive Summit' not in resp2.data
    assert b'CREATOR1-EV' not in resp2.data
    client.get('/auth/logout', follow_redirects=True)

    # 3. Login as Superadmin -> Should see ALL events from both creators
    client.post('/auth/login', data={'email': 'boss@example.com', 'password': 'pass123'}, follow_redirects=True)
    resp3 = client.get('/dashboard')
    assert resp3.status_code == 200
    assert b'Creator One Exclusive Summit' in resp3.data
    assert b'Creator Two Private Workshop' in resp3.data
    assert b'Manage Creators' in resp3.data
    client.get('/auth/logout', follow_redirects=True)


def test_superadmin_manage_creators_panel(app, client):
    """
    Verify superadmin panel access:
    - Only superadmin can access /admin/creators and toggle roles.
    - Regular creators are forbidden / redirected with error message.
    """
    with app.app_context():
        creator = User(username='plain_creator', email='plain@example.com', role=User.ROLE_CREATOR)
        creator.set_password('pass123')
        admin = User(username='real_superadmin', email='super@example.com', role=User.ROLE_SUPERADMIN)
        admin.set_password('pass123')
        db.session.add_all([creator, admin])
        db.session.commit()
        creator_id = creator.id

    # 1. Unauthenticated -> redirects to login
    unauth_resp = client.get('/admin/creators', follow_redirects=False)
    assert unauth_resp.status_code == 302

    # 2. Regular Creator -> denied access
    client.post('/auth/login', data={'email': 'plain@example.com', 'password': 'pass123'}, follow_redirects=True)
    denied_resp = client.get('/admin/creators', follow_redirects=True)
    assert denied_resp.status_code == 200
    assert b'Access denied' in denied_resp.data
    client.get('/auth/logout', follow_redirects=True)

    # 3. Superadmin -> granted access and can view all creators
    client.post('/auth/login', data={'email': 'super@example.com', 'password': 'pass123'}, follow_redirects=True)
    admin_resp = client.get('/admin/creators', follow_redirects=True)
    assert admin_resp.status_code == 200
    assert b'Superadmin Control Panel' in admin_resp.data
    assert b'plain_creator' in admin_resp.data

    # 4. Superadmin toggles creator role to superadmin
    toggle_resp = client.post(f'/admin/creators/{creator_id}/toggle-role', follow_redirects=True)
    assert toggle_resp.status_code == 200
    assert b'promoted to Superadmin' in toggle_resp.data

    with app.app_context():
        c = db.session.get(User, creator_id)
        assert c.is_superadmin is True


def test_event_edit_and_delete_permissions(app, client, sample_category):
    """
    Verify event edit and delete restrictions:
    - Creator cannot edit or delete another creator's event.
    - Superadmin can manage (edit and delete) any created event.
    """
    with app.app_context():
        user_a = User(username='user_alpha', email='alpha@test.com', role=User.ROLE_CREATOR)
        user_a.set_password('pass123')
        user_b = User(username='user_beta', email='beta@test.com', role=User.ROLE_CREATOR)
        user_b.set_password('pass123')
        super_user = User(username='super_power', email='superp@test.com', role=User.ROLE_SUPERADMIN)
        super_user.set_password('pass123')

        db.session.add_all([user_a, user_b, super_user])
        db.session.commit()

        # Event owned by User A
        event_a = Event(
            event_code='EVENT-ALPHA',
            name='Alpha Event',
            category_id=sample_category.id,
            venue='Alpha Hall',
            event_date=utc_now() + timedelta(days=20),
            max_capacity=100,
            created_by_id=user_a.id
        )
        db.session.add(event_a)
        db.session.commit()
        event_a_id = event_a.id

    # 1. User B logs in and attempts to edit User A's event -> Denied
    client.post('/auth/login', data={'email': 'beta@test.com', 'password': 'pass123'}, follow_redirects=True)
    edit_denied = client.get(f'/events/{event_a_id}/edit', follow_redirects=True)
    assert b'Permission denied. You can only edit events that you created' in edit_denied.data

    # User B attempts to delete User A's event -> Denied
    delete_denied = client.post(f'/events/{event_a_id}/delete', follow_redirects=True)
    assert b'Permission denied. You can only delete events that you created' in delete_denied.data
    client.get('/auth/logout', follow_redirects=True)

    # 2. Superadmin logs in and can edit and delete User A's event -> Allowed
    client.post('/auth/login', data={'email': 'superp@test.com', 'password': 'pass123'}, follow_redirects=True)
    edit_allowed = client.get(f'/events/{event_a_id}/edit', follow_redirects=True)
    assert edit_allowed.status_code == 200
    assert b'Edit Event: Alpha Event' in edit_allowed.data

    # Superadmin deletes event
    delete_allowed = client.post(f'/events/{event_a_id}/delete', follow_redirects=True)
    assert delete_allowed.status_code == 200
    assert b'has been removed successfully' in delete_allowed.data

    with app.app_context():
        ev = db.session.get(Event, event_a_id)
        assert ev.is_deleted is True

