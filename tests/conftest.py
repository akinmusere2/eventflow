import pytest
from datetime import datetime, timedelta
from app import create_app, db
from app.models import User, Category, Event, Registration, utc_now


@pytest.fixture
def app():
    """Create and configure a clean testing app instance with in-memory database."""
    app = create_app('testing')

    with app.app_context():
        db.session.expire_on_commit = False
        db.create_all()

        # Seed standard categories
        categories = [
            Category(name='Conference', description='Large conferences'),
            Category(name='Workshop', description='Hands-on workshops'),
            Category(name='Seminar', description='Educational seminars')
        ]
        db.session.add_all(categories)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def sample_user(app):
    """Create a default test creator user."""
    user = User(username='testadmin', email='admin@example.com', role=User.ROLE_CREATOR)
    user.set_password('securepassword123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def superadmin_user(app):
    """Create a superadmin user."""
    admin = User(username='superadmin', email='superadmin@example.com', role=User.ROLE_SUPERADMIN)
    admin.set_password('superpassword123')
    db.session.add(admin)
    db.session.commit()
    return admin


@pytest.fixture
def superadmin_client(client, superadmin_user):
    """A test client logged in with superadmin_user."""
    client.post('/auth/login', data={
        'email': 'superadmin@example.com',
        'password': 'superpassword123'
    }, follow_redirects=True)
    return client


@pytest.fixture
def auth_client(client, sample_user):
    """A test client logged in with sample_user."""
    client.post('/auth/login', data={
        'email': 'admin@example.com',
        'password': 'securepassword123'
    }, follow_redirects=True)
    return client


@pytest.fixture
def sample_category(app):
    """Return the first seed category."""
    return Category.query.filter_by(name='Conference').first()


@pytest.fixture
def sample_event(app, sample_user, sample_category):
    """Create a sample event with capacity 3."""
    event = Event(
        event_code='CONF-2026',
        name='Global Tech Summit',
        description='Annual tech conference',
        category_id=sample_category.id,
        venue='Silicon Convention Center',
        event_date=utc_now() + timedelta(days=30),
        max_capacity=3,
        created_by_id=sample_user.id
    )
    db.session.add(event)
    db.session.commit()
    return event
