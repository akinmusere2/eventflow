from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional, ValidationError
from app.models import db, Event, Registration


class AttendeeRegistrationForm(FlaskForm):
    """Form for registering an attendee to an event."""
    event_id = SelectField('Event', coerce=int, validators=[
        DataRequired(message="Please select an event.")
    ])
    attendee_name = StringField('Full Name', validators=[
        DataRequired(message="Full name is required."),
        Length(min=2, max=100, message="Full name must be between 2 and 100 characters.")
    ])
    attendee_email = StringField('Email Address', validators=[
        DataRequired(message="Email address is required."),
        Email(message="Please enter a valid email address."),
        Length(max=120, message="Email must be at most 120 characters.")
    ])
    notes = TextAreaField('Notes / Special Requirements', validators=[
        Optional(),
        Length(max=500, message="Notes cannot exceed 500 characters.")
    ])
    submit = SubmitField('Complete Registration')

    def validate_event_id(self, field):
        """Validate that the event exists, is active, and is not full."""
        event = db.session.get(Event, field.data)
        if not event or event.is_deleted:
            raise ValidationError("The selected event does not exist or has been archived.")
        if event.is_full:
            raise ValidationError(f"Event '{event.name}' is already at maximum capacity ({event.max_capacity} attendees).")

    def validate(self, extra_validators=None):
        """Cross-field validation for duplicate registrations on the same event."""
        initial_validation = super(AttendeeRegistrationForm, self).validate(extra_validators=extra_validators)
        if not initial_validation:
            return False

        event = db.session.get(Event, self.event_id.data)
        if event:
            # Check if attendee email is already actively registered for this event (Edge Case 4)
            existing = Registration.query.filter_by(
                event_id=event.id,
                attendee_email=self.attendee_email.data.strip().lower(),
                status=Registration.STATUS_ACTIVE
            ).first()
            if existing:
                self.attendee_email.errors.append(
                    f"An attendee with email '{self.attendee_email.data}' is already actively registered for '{event.name}'."
                )
                return False

        return True
