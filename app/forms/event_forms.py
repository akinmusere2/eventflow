from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SelectField, SubmitField, DateTimeLocalField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Optional, ValidationError
from app.models.event import Event


class EventForm(FlaskForm):
    """Form for creating and editing events."""
    event_code = StringField('Event Code', validators=[
        DataRequired(message="Event code is required."),
        Length(min=2, max=30, message="Event code must be between 2 and 30 characters.")
    ])
    name = StringField('Event Name', validators=[
        DataRequired(message="Event name is required."),
        Length(min=2, max=150, message="Event name must be between 2 and 150 characters.")
    ])
    description = TextAreaField('Description', validators=[
        Optional(),
        Length(max=2000, message="Description cannot exceed 2000 characters.")
    ])
    category_id = SelectField('Category', coerce=int, validators=[
        DataRequired(message="Please select a category.")
    ])
    venue = StringField('Venue', validators=[
        DataRequired(message="Venue is required."),
        Length(min=2, max=150, message="Venue must be between 2 and 150 characters.")
    ])
    event_date = DateTimeLocalField('Event Date & Time', format='%Y-%m-%dT%H:%M', validators=[
        DataRequired(message="A valid event date and time is required.")
    ])
    max_capacity = IntegerField('Maximum Capacity', validators=[
        InputRequired(message="Maximum capacity is required."),
        NumberRange(min=1, message="Maximum capacity must be greater than zero.")
    ])
    submit = SubmitField('Save Event')

    def __init__(self, original_event=None, *args, **kwargs):
        super(EventForm, self).__init__(*args, **kwargs)
        self.original_event = original_event

    def validate_event_code(self, field):
        """Ensure event code is globally unique (Edge Case 2)."""
        code = field.data.strip().upper()
        query = Event.query.filter(Event.event_code.ilike(code))
        if self.original_event:
            query = query.filter(Event.id != self.original_event.id)
        if query.first():
            raise ValidationError(f"Event code '{code}' already exists. Please choose a unique code.")

    def validate_max_capacity(self, field):
        """Ensure capacity is greater than zero and not reduced below active registrations."""
        if field.data is not None and field.data <= 0:
            raise ValidationError("Maximum capacity must be greater than zero.")

        if self.original_event and field.data is not None:
            active_count = self.original_event.active_registrations_count
            if field.data < active_count:
                raise ValidationError(
                    f"Cannot reduce capacity to {field.data}. There are currently {active_count} active registrations."
                )


class EventSearchFilterForm(FlaskForm):
    """Form for filtering and searching events."""
    class Meta:
        csrf = False  # Search form uses GET method; CSRF not needed for read-only query

    q = StringField('Search', validators=[Optional()])
    category_id = SelectField('Category', coerce=int, validators=[Optional()])
    date_filter = SelectField('Date', choices=[
        ('', 'All Dates'),
        ('upcoming', 'Upcoming Events'),
        ('past', 'Past Events'),
        ('today', 'Today')
    ], validators=[Optional()])
    availability = SelectField('Availability', choices=[
        ('', 'All Statuses'),
        ('available', 'Spots Available'),
        ('full', 'Fully Booked')
    ], validators=[Optional()])
    submit = SubmitField('Filter')
