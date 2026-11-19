from app.models import db, utc_now


class Registration(db.Model):
    """Attendee registration record for an event."""
    __tablename__ = 'registrations'

    STATUS_ACTIVE = 'ACTIVE'
    STATUS_CANCELLED = 'CANCELLED'

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False, index=True)
    attendee_name = db.Column(db.String(100), nullable=False)
    attendee_email = db.Column(db.String(120), nullable=False, index=True)
    status = db.Column(db.String(20), default=STATUS_ACTIVE, nullable=False, index=True)
    registration_date = db.Column(db.DateTime, default=utc_now, nullable=False, index=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)

    @property
    def is_active(self):
        return self.status == self.STATUS_ACTIVE

    @property
    def is_cancelled(self):
        return self.status == self.STATUS_CANCELLED

    def cancel(self):
        """Cancel registration and record cancellation timestamp."""
        self.status = self.STATUS_CANCELLED
        self.cancelled_at = utc_now()

    def __repr__(self):
        return f'<Registration {self.id}: {self.attendee_email} -> Event {self.event_id} ({self.status})>'
