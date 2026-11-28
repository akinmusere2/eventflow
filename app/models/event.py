import re
from app.models import db, utc_now


def generate_slug(text):
    """Generate a clean URL-friendly slug from an event name."""
    text = (text or '').strip().lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text).strip('-')
    return text or 'event'


class Event(db.Model):
    """Event model representing conferences, workshops, seminars, etc."""
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    event_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    name = db.Column(db.String(150), nullable=False, index=True)
    slug = db.Column(db.String(180), unique=True, nullable=True, index=True)
    description = db.Column(db.Text, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    venue = db.Column(db.String(150), nullable=False)
    event_date = db.Column(db.DateTime, nullable=False, index=True)
    max_capacity = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # Soft delete flag to preserve historical registration records when an event is deleted
    is_deleted = db.Column(db.Boolean, default=False, nullable=False, index=True)

    # Relationships
    registrations = db.relationship('Registration', backref='event', lazy='dynamic')

    @property
    def active_registrations_count(self):
        """Count only ACTIVE registrations."""
        return self.registrations.filter_by(status='ACTIVE').count()

    @property
    def cancelled_registrations_count(self):
        """Count CANCELLED registrations."""
        return self.registrations.filter_by(status='CANCELLED').count()

    @property
    def total_registrations_count(self):
        """Total historical registrations count."""
        return self.registrations.count()

    @property
    def available_slots(self):
        """Available spots left for active registrations."""
        return max(0, self.max_capacity - self.active_registrations_count)

    @property
    def is_full(self):
        """Check if event has reached or exceeded maximum capacity."""
        return self.active_registrations_count >= self.max_capacity

    @property
    def url_slug(self):
        """Return the event's slug, generating from name if missing, or falling back to ID."""
        if self.slug:
            return self.slug
        return generate_slug(self.name) or str(self.id)

    @property
    def occupancy_percentage(self):
        """Calculate occupancy percentage for progress display."""
        if self.max_capacity <= 0:
            return 100.0
        return min(100.0, round((self.active_registrations_count / self.max_capacity) * 100, 1))

    @property
    def is_upcoming(self):
        """Check if the event is scheduled in the future."""
        return self.event_date >= utc_now()

    def __repr__(self):
        return f'<Event {self.event_code}: {self.name}>'
