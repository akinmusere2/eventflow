from datetime import datetime, date, time
from sqlalchemy import or_, and_, func
from app.models import db, Event, Registration, Category, utc_now
from app.models.event import generate_slug
from app.services.exceptions import CapacityReductionError, BusinessRuleError, EventNotFoundError


class EventService:
    """Service handling business rules and database operations for Events."""

    @staticmethod
    def generate_unique_slug(name, current_event_id=None):
        """Generate a unique URL slug based on the event name."""
        base_slug = generate_slug(name)
        slug = base_slug
        counter = 1
        while True:
            query = Event.query.filter_by(slug=slug)
            if current_event_id:
                query = query.filter(Event.id != current_event_id)
            if not query.first():
                return slug
            slug = f"{base_slug}-{counter}"
            counter += 1

    @staticmethod
    def get_event_by_identifier(identifier, include_deleted=False):
        """Fetch an event by slug or numeric ID."""
        identifier_str = str(identifier).strip()
        event = None

        # First attempt to look up by slug
        query = Event.query.filter(Event.slug == identifier_str.lower())
        if not include_deleted:
            query = query.filter_by(is_deleted=False)
        event = query.first()

        # Fallback to ID if numeric
        if not event and identifier_str.isdigit():
            query = Event.query.filter_by(id=int(identifier_str))
            if not include_deleted:
                query = query.filter_by(is_deleted=False)
            event = query.first()

        if not event:
            raise EventNotFoundError(f"Event '{identifier}' was not found.")
        return event

    @staticmethod
    def get_event_by_id(event_id, include_deleted=False):
        """Fetch an event by its primary key or slug."""
        return EventService.get_event_by_identifier(event_id, include_deleted=include_deleted)

    @staticmethod
    def get_event_by_code(event_code, include_deleted=False):
        """Fetch an event by its unique event code."""
        query = Event.query.filter(func.lower(Event.event_code) == event_code.strip().lower())
        if not include_deleted:
            query = query.filter_by(is_deleted=False)
        return query.first()

    @staticmethod
    def create_event(data, user_id=None):
        """Create a new event enforcing all business rules."""
        event_code = data.get('event_code', '').strip().upper()
        name = data.get('name', '').strip()
        venue = data.get('venue', '').strip()
        max_capacity = int(data.get('max_capacity', 0))
        event_date = data.get('event_date')
        category_id = data.get('category_id')
        description = data.get('description', '').strip()

        # Business rule validations
        if not name:
            raise BusinessRuleError("Event name is required.")
        if not venue:
            raise BusinessRuleError("Venue is required.")
        if not event_code:
            raise BusinessRuleError("Event code is required.")
        if max_capacity <= 0:
            raise BusinessRuleError("Maximum capacity must be greater than zero.")
        if not event_date:
            raise BusinessRuleError("Event date is required and must be valid.")

        # Check unique event code (Edge Case 2)
        existing_event = Event.query.filter(func.lower(Event.event_code) == event_code.lower()).first()
        if existing_event:
            raise BusinessRuleError(f"Event code '{event_code}' already exists. Please choose a unique code.")

        # Check category existence
        category = db.session.get(Category, category_id)
        if not category:
            raise BusinessRuleError("Selected category is invalid.")

        slug = EventService.generate_unique_slug(name)

        event = Event(
            event_code=event_code,
            name=name,
            slug=slug,
            venue=venue,
            description=description,
            category_id=category_id,
            event_date=event_date,
            max_capacity=max_capacity,
            created_by_id=user_id,
            is_deleted=False
        )

        db.session.add(event)
        db.session.commit()
        return event

    @staticmethod
    def update_event(event, data):
        """Update event enforcing capacity constraints and uniqueness."""
        new_name = data.get('name', event.name).strip()
        new_code = data.get('event_code', event.event_code).strip().upper()
        new_venue = data.get('venue', event.venue).strip()
        new_capacity = int(data.get('max_capacity', event.max_capacity))
        new_date = data.get('event_date', event.event_date)
        new_category_id = data.get('category_id', event.category_id)
        new_description = data.get('description', event.description)

        if not new_name:
            raise BusinessRuleError("Event name is required.")
        if not new_venue:
            raise BusinessRuleError("Venue is required.")
        if not new_code:
            raise BusinessRuleError("Event code is required.")
        if new_capacity <= 0:
            raise BusinessRuleError("Maximum capacity must be greater than zero.")

        # Check unique event code across other events
        existing = Event.query.filter(
            func.lower(Event.event_code) == new_code.lower(),
            Event.id != event.id
        ).first()
        if existing:
            raise BusinessRuleError(f"Event code '{new_code}' already exists. Please choose a unique code.")

        # Business rule: Capacity must not be reduced below the current number of active registrations (Edge Case 7)
        active_count = event.active_registrations_count
        if new_capacity < active_count:
            raise CapacityReductionError(
                f"Cannot reduce capacity to {new_capacity}. There are currently {active_count} active registrations."
            )

        event.name = new_name
        if new_name != event.name or not event.slug:
            event.slug = EventService.generate_unique_slug(new_name, current_event_id=event.id)
        event.event_code = new_code
        event.venue = new_venue
        event.max_capacity = new_capacity
        event.event_date = new_date
        event.category_id = new_category_id
        event.description = new_description

        db.session.commit()
        return event

    @staticmethod
    def delete_event(event):
        """
        Delete an event while preserving historical registration records (Edge Case 10).
        If the event has existing registrations, it is soft-deleted (archived) to preserve
        all historical records and foreign key integrity.
        """
        if event.is_deleted:
            return False

        # Soft-delete preserves registration records permanently
        event.is_deleted = True
        db.session.commit()
        return True

    @staticmethod
    def search_and_filter_events(q=None, category_id=None, date_filter=None, availability=None, include_deleted=False):
        """
        Search and filter events based on criteria (Module 5).
        - Search by name or event code.
        - Filter by category.
        - Filter by date (upcoming, past, today).
        - Filter by availability (available, full).
        """
        query = Event.query
        if not include_deleted:
            query = query.filter(Event.is_deleted == False)

        # 1. Search by name or event code (case-insensitive substring match)
        if q and q.strip():
            search_term = f"%{q.strip()}%"
            query = query.filter(
                or_(
                    Event.name.ilike(search_term),
                    Event.event_code.ilike(search_term)
                )
            )

        # 2. Filter by category
        if category_id:
            try:
                cat_id_int = int(category_id)
                if cat_id_int > 0:
                    query = query.filter(Event.category_id == cat_id_int)
            except (ValueError, TypeError):
                pass

        # 3. Filter by date
        now = utc_now()
        today_start = datetime.combine(date.today(), time.min)
        today_end = datetime.combine(date.today(), time.max)

        if date_filter == 'upcoming':
            query = query.filter(Event.event_date >= now)
        elif date_filter == 'past':
            query = query.filter(Event.event_date < now)
        elif date_filter == 'today':
            query = query.filter(Event.event_date.between(today_start, today_end))

        events = query.order_by(Event.event_date.asc()).all()

        # 4. Filter by availability (computed property)
        if availability == 'available':
            events = [e for e in events if not e.is_full]
        elif availability == 'full':
            events = [e for e in events if e.is_full]

        return events

    @staticmethod
    def get_dashboard_metrics(user=None):
        """
        Compile dashboard metrics (Module 4):
        - Total number of events
        - Total active registrations
        - Number of upcoming events
        - Number of events that have reached maximum capacity
        - Recent registration activities
        - Number of registrations per event

        If user is provided and NOT a superadmin, filters metrics to only include events
        created by that user.
        """
        now = utc_now()
        event_query = Event.query.filter_by(is_deleted=False)
        
        # Scoped to creator's events if not superadmin
        if user and not getattr(user, 'is_superadmin', False):
            event_query = event_query.filter_by(created_by_id=user.id)
            
        active_events = event_query.all()
        active_event_ids = [e.id for e in active_events]

        total_events = len(active_events)
        
        if active_event_ids:
            total_active_registrations = Registration.query.filter(
                Registration.event_id.in_(active_event_ids),
                Registration.status == Registration.STATUS_ACTIVE
            ).count()

            # Recent registration activities (latest 10) for scoped events
            recent_registrations = Registration.query.filter(
                Registration.event_id.in_(active_event_ids)
            ).order_by(
                Registration.registration_date.desc()
            ).limit(10).all()
        else:
            total_active_registrations = 0
            recent_registrations = []

        upcoming_events_count = sum(1 for e in active_events if e.event_date >= now)
        full_events_count = sum(1 for e in active_events if e.is_full)

        # Registration breakdown per active event
        registrations_per_event = []
        for e in sorted(active_events, key=lambda x: x.event_date):
            registrations_per_event.append({
                'event': e,
                'active_count': e.active_registrations_count,
                'cancelled_count': e.cancelled_registrations_count,
                'total_count': e.total_registrations_count,
                'capacity': e.max_capacity,
                'available_slots': e.available_slots,
                'occupancy_pct': e.occupancy_percentage,
                'is_full': e.is_full
            })

        return {
            'total_events': total_events,
            'total_active_registrations': total_active_registrations,
            'upcoming_events_count': upcoming_events_count,
            'full_events_count': full_events_count,
            'recent_registrations': recent_registrations,
            'registrations_per_event': registrations_per_event
        }
