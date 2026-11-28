from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, utc_now


class User(UserMixin, db.Model):
    """User model for authentication and event ownership."""
    __tablename__ = 'users'

    ROLE_CREATOR = 'creator'
    ROLE_SUPERADMIN = 'superadmin'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='creator', nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    # Relationships
    events = db.relationship('Event', backref='creator', lazy='dynamic')

    @property
    def is_superadmin(self):
        """Check if user has superadmin privileges."""
        return self.role == self.ROLE_SUPERADMIN

    @property
    def is_admin(self):
        """All registered event creators operate with admin privileges over their domain."""
        return True

    def set_password(self, password):
        """Hash and store the user's password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'
