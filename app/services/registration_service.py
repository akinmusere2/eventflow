from sqlalchemy import or_, func
from app.models import db, Event, Registration, utc_now
from app.services.exceptions import (
    BusinessRuleError,
    DuplicateRegistrationError,
    EventFullError,
    AlreadyCancelledError,
    EventNotFoundError,
    RegistrationNotFoundError
)


class RegistrationService:
    """Service handling business rules and database operations for Event Registrations."""

    @staticmethod
    def get_registration_by_id(registration_id):
        """Fetch registration by ID."""
        registration = db.session.get(Registration, registration_id)
        if not registration:
            raise RegistrationNotFoundError(f"Registration #{registration_id} was not found.")
        return registration

    @staticmethod
    def register_attendee(event_id, attendee_name, attendee_email, notes=None):
        """
        Register an attendee for an event enforcing all business rules:
        - Event must exist and not be deleted/archived.
        - Event must not be full (Edge Case 3).
        - Attendee cannot register twice for same event using same email (Edge Case 4).
        """
        # Validate inputs
        name = attendee_name.strip() if attendee_name else ''
        email = attendee_email.strip().lower() if attendee_email else ''

        if not name:
            raise BusinessRuleError("Attendee full name is required.")
        if not email:
            raise BusinessRuleError("Attendee email is required.")

        # Ensure event exists and is active
        event = db.session.get(Event, event_id)
        if not event or event.is_deleted:
            raise EventNotFoundError("The selected event does not exist or has been archived.")

        # Rule: Event capacity must not be exceeded (Edge Case 3)
        if event.is_full:
            raise EventFullError(
                f"Registration failed: Event '{event.name}' has reached its maximum capacity of {event.max_capacity} attendees."
            )

        # Rule: Duplicate registration prevention (Edge Case 4)
        # Check if an ACTIVE registration already exists for this email on this event
        existing_active = Registration.query.filter_by(
            event_id=event.id,
            attendee_email=email,
            status=Registration.STATUS_ACTIVE
        ).first()

        if existing_active:
            raise DuplicateRegistrationError(
                f"Attendee with email '{email}' is already actively registered for '{event.name}'."
            )

        # Create new active registration
        registration = Registration(
            event_id=event.id,
            attendee_name=name,
            attendee_email=email,
            status=Registration.STATUS_ACTIVE,
            registration_date=utc_now(),
            notes=notes.strip() if notes else None
        )

        db.session.add(registration)
        db.session.commit()
        return registration

    @staticmethod
    def cancel_registration(registration_id):
        """
        Cancel an existing active registration (Edge Cases 5 & 6):
        - If already cancelled, raises AlreadyCancelledError.
        - Updates status to CANCELLED and marks cancellation timestamp.
        - Frees up a slot automatically for future registrations.
        """
        registration = RegistrationService.get_registration_by_id(registration_id)

        # Edge Case 6: Attempting to cancel an already-cancelled registration
        if registration.status == Registration.STATUS_CANCELLED:
            raise AlreadyCancelledError(
                f"Registration #{registration.id} for {registration.attendee_name} is already cancelled."
            )

        # Edge Case 5: Successfully cancel registration
        registration.cancel()
        db.session.commit()
        return registration

    @staticmethod
    def get_all_registrations(event_id=None, status=None, search_term=None):
        """Fetch registrations with optional filters."""
        query = Registration.query.join(Event)

        if event_id:
            query = query.filter(Registration.event_id == event_id)

        if status and status.upper() in [Registration.STATUS_ACTIVE, Registration.STATUS_CANCELLED]:
            query = query.filter(Registration.status == status.upper())

        if search_term and search_term.strip():
            term = f"%{search_term.strip()}%"
            query = query.filter(
                or_(
                    Registration.attendee_name.ilike(term),
                    Registration.attendee_email.ilike(term),
                    Event.name.ilike(term),
                    Event.event_code.ilike(term)
                )
            )

        return query.order_by(Registration.registration_date.desc()).all()

    @staticmethod
    def get_registration_history(event_id=None):
        """
        Retrieve complete chronological history of registrations including cancelled ones
        and registrations for deleted/archived events to satisfy historical auditing.
        """
        query = Registration.query.join(Event)
        if event_id:
            query = query.filter(Registration.event_id == event_id)

        return query.order_by(Registration.registration_date.desc()).all()
