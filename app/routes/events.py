from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.models import Category, Event, Registration
from app.forms import EventForm, EventSearchFilterForm
from app.services import EventService, BusinessRuleError, CapacityReductionError, EventNotFoundError

events_bp = Blueprint('events', __name__, url_prefix='/events')


@events_bp.route('', methods=['GET'])
def index():
    """List events with search and filtering capabilities (Module 5)."""
    filter_form = EventSearchFilterForm(request.args)
    # Populate category choices
    categories = Category.query.order_by(Category.name.asc()).all()
    filter_form.category_id.choices = [(-1, 'All Categories')] + [(c.id, c.name) for c in categories]

    q = request.args.get('q', '').strip()
    category_id = request.args.get('category_id', type=int)
    date_filter = request.args.get('date_filter', '').strip()
    availability = request.args.get('availability', '').strip()

    events = EventService.search_and_filter_events(
        q=q,
        category_id=category_id if category_id and category_id > 0 else None,
        date_filter=date_filter,
        availability=availability
    )

    is_filtered = bool(q or (category_id and category_id > 0) or date_filter or availability)

    return render_template(
        'events/index.html',
        events=events,
        form=filter_form,
        is_filtered=is_filtered,
        title='Events Directory'
    )


@events_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new event with validation (Module 2)."""
    form = EventForm()
    categories = Category.query.order_by(Category.name.asc()).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        try:
            event = EventService.create_event(
                data={
                    'name': form.name.data,
                    'event_code': form.event_code.data,
                    'category_id': form.category_id.data,
                    'venue': form.venue.data,
                    'event_date': form.event_date.data,
                    'max_capacity': form.max_capacity.data,
                    'description': form.description.data
                },
                user_id=current_user.id
            )
            flash(f"Event '{event.name}' ({event.event_code}) has been created successfully!", 'success')
            return redirect(url_for('events.detail', identifier=event.url_slug))
        except BusinessRuleError as e:
            flash(str(e), 'danger')

    return render_template('events/create.html', form=form, title='Create New Event')


@events_bp.route('/<identifier>', methods=['GET'])
@events_bp.route('/<int:id>', methods=['GET'])
def detail(identifier=None, id=None):
    """View event details, capacity status, and registered attendees by slug or ID."""
    target = identifier if identifier is not None else id
    try:
        event = EventService.get_event_by_identifier(target, include_deleted=True)
    except EventNotFoundError:
        flash(f"Event '{target}' was not found.", 'warning')
        return redirect(url_for('events.index'))

    # If accessed by numeric ID, optionally redirect to canonical SEO-friendly slug
    if identifier is None or str(identifier).isdigit():
        if event.slug and str(identifier) != event.slug:
            return redirect(url_for('events.detail', identifier=event.slug), code=301)

    active_registrations = event.registrations.filter_by(status='ACTIVE').order_by(Registration.registration_date.desc()).all()
    cancelled_registrations = event.registrations.filter_by(status='CANCELLED').order_by(Registration.registration_date.desc()).all()

    return render_template(
        'events/detail.html',
        event=event,
        active_registrations=active_registrations,
        cancelled_registrations=cancelled_registrations,
        title=f"Event: {event.name}"
    )


@events_bp.route('/<identifier>/edit', methods=['GET', 'POST'])
@events_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(identifier=None, id=None):
    """
    Edit event information with capacity constraint validation (Edge Case 7).
    Access rule: Superadmin can manage all events. Regular creators can only edit their own created events.
    """
    target = identifier if identifier is not None else id
    try:
        event = EventService.get_event_by_identifier(target, include_deleted=False)
    except EventNotFoundError:
        flash(f"Event '{target}' was not found or is archived.", 'warning')
        return redirect(url_for('events.index'))

    # Permission check: Creator owns event or User is Superadmin
    if not current_user.is_superadmin and event.created_by_id != current_user.id:
        flash("Permission denied. You can only edit events that you created.", "danger")
        return redirect(url_for('events.detail', identifier=event.url_slug))

    form = EventForm(original_event=event, obj=event)
    categories = Category.query.order_by(Category.name.asc()).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        try:
            EventService.update_event(
                event=event,
                data={
                    'name': form.name.data,
                    'event_code': form.event_code.data,
                    'category_id': form.category_id.data,
                    'venue': form.venue.data,
                    'event_date': form.event_date.data,
                    'max_capacity': form.max_capacity.data,
                    'description': form.description.data
                }
            )
            flash(f"Event '{event.name}' has been updated successfully!", 'success')
            return redirect(url_for('events.detail', identifier=event.url_slug))
        except CapacityReductionError as e:
            flash(str(e), 'danger')
        except BusinessRuleError as e:
            flash(str(e), 'danger')

    return render_template('events/edit.html', form=form, event=event, title=f"Edit Event: {event.name}")


@events_bp.route('/<identifier>/delete', methods=['POST'])
@events_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(identifier=None, id=None):
    """
    Delete or archive an event while preserving historical registrations (Edge Case 10).
    Access rule: Superadmin can delete any event. Regular creators can only delete their own created events.
    """
    target = identifier if identifier is not None else id
    try:
        event = EventService.get_event_by_identifier(target, include_deleted=False)
    except EventNotFoundError:
        flash(f"Event '{target}' was not found or is already archived.", 'warning')
        return redirect(url_for('events.index'))

    # Permission check: Creator owns event or User is Superadmin
    if not current_user.is_superadmin and event.created_by_id != current_user.id:
        flash("Permission denied. You can only delete events that you created.", "danger")
        return redirect(url_for('events.detail', identifier=event.url_slug))

    total_regs = event.total_registrations_count
    EventService.delete_event(event)

    if total_regs > 0:
        flash(
            f"Event '{event.name}' has been safely archived. All {total_regs} historical registration records have been preserved.",
            'info'
        )
    else:
        flash(f"Event '{event.name}' has been removed successfully.", 'success')

    return redirect(url_for('events.index'))
