import pytest
from app.models import User
from app.models import db


def test_user_password_hashing(app):
    """Verify that password hashing works securely with Werkzeug."""
    with app.app_context():
        user = User(username='testsec', email='sec@example.com')
        user.set_password('MyStrongPassword!2026')
        assert user.password_hash != 'MyStrongPassword!2026'
        assert user.check_password('MyStrongPassword!2026') is True
        assert user.check_password('WrongPassword') is False


def test_user_registration_success(client, app):
    """Test successful user registration."""
    response = client.post('/auth/register', data={
        'username': 'newuser',
        'email': 'newuser@example.com',
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Your account has been created successfully' in response.data

    with app.app_context():
        user = User.query.filter_by(email='newuser@example.com').first()
        assert user is not None
        assert user.username == 'newuser'


def test_edge_case_1_register_existing_email(client, sample_user):
    """
    Edge Case 1: Registering an account with an existing email address.
    Must reject registration and display validation error.
    """
    response = client.post('/auth/register', data={
        'username': 'differentuser',
        'email': 'admin@example.com',  # Existing email from sample_user fixture
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'An account with this email address already exists' in response.data


def test_user_login_success(client, sample_user):
    """Test user login with valid credentials."""
    response = client.post('/auth/login', data={
        'email': 'admin@example.com',
        'password': 'securepassword123'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Welcome back' in response.data
    assert b'Dashboard' in response.data


def test_user_login_invalid_credentials(client, sample_user):
    """Test login failure on incorrect password."""
    response = client.post('/auth/login', data={
        'email': 'admin@example.com',
        'password': 'incorrectpassword'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Invalid email or password' in response.data


def test_user_logout(auth_client):
    """Test user logout."""
    response = auth_client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'You have been logged out successfully' in response.data


@pytest.mark.parametrize("protected_url", [
    '/dashboard',
    '/events/new',
    '/events/1/edit',
    '/registrations/new',
])
def test_edge_case_9_unauthenticated_access_redirect(client, protected_url):
    """
    Edge Case 9: Accessing protected pages without authentication.
    Must redirect unauthenticated users to login page with warning flash message.
    """
    response = client.get(protected_url, follow_redirects=False)
    assert response.status_code == 302
    assert '/auth/login' in response.location

    # Follow redirect to verify login page and warning message
    redirected = client.get(protected_url, follow_redirects=True)
    assert redirected.status_code == 200
    assert b'Please log in to access this page' in redirected.data
