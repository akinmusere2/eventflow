from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.models import Event, Registration
from app.forms import AttendeeRegistrationForm
from app.services import (
    RegistrationService,
    DuplicateRegistrationError,
    EventFullError,
    AlreadyCancelledError,
    RegistrationNotFoundError,
    EventNotFoundError,
    BusinessRuleError
)

registrations_bp = Blueprint('registrations', __name__, url_prefix='/registrations')


@registrations_bp.route('', methods=['GET'])
def index():
    """View all registered attendees with optional search and status filtering (Module 3)."""
    status_filter = request.args.get('status', '').strip().upper()
    event_id = request.args.get('event_id', type=int)
    search_term = request.args.get('q', '').strip()

    registrations = RegistrationService.get_all_registrations(
        event_id=event_id,
        status=status_filter if status_filter in ['ACTIVE', 'CANCELLED'] else None,
        search_term=search_term
    )

    events = Event.query.filter_by(is_deleted=False).order_by(Event.name.asc()).all()

    return render_template(
        'registrations/index.html',
        registrations=registrations,
        events=events,
        selected_event_id=event_id,
        selected_status=status_filter,
        search_term=search_term,
        title='Registrations Directory'
    )


@registrations_bp.route('/new', methods=['GET', 'POST'])
def create():
    """
    Register an attendee for an event (Module 3 & Visitor Self-Registration).
    Open to both public visitors and authenticated users without requiring an account.
    Handles Edge Case 3 (Event at capacity) and Edge Case 4 (Duplicate active email).
    """
    form = AttendeeRegistrationForm()
    # Populate available active events for selection
    active_events = Event.query.filter_by(is_deleted=False).order_by(Event.name.asc()).all()
    form.event_id.choices = [(e.id, f"{e.name} ({e.event_code}) - {e.available_slots} slots available") for e in active_events]

    # Pre-select event from query param if provided
    preselected_event_id = request.args.get('event_id', type=int)
    if request.method == 'GET' and preselected_event_id:
        if any(e.id == preselected_event_id for e in active_events):
            form.event_id.data = preselected_event_id

    if form.validate_on_submit():
        try:
            registration = RegistrationService.register_attendee(
                event_id=form.event_id.data,
                attendee_name=form.attendee_name.data,
                attendee_email=form.attendee_email.data,
                notes=form.notes.data
            )
            flash(
                f"Registration successful! {registration.attendee_name} has been registered for '{registration.event.name}'.",
                'success'
            )
            return redirect(url_for('registrations.detail', id=registration.id))
        except EventFullError as e:
            flash(str(e), 'danger')
        except DuplicateRegistrationError as e:
            flash(str(e), 'danger')
        except (BusinessRuleError, EventNotFoundError) as e:
            flash(str(e), 'danger')

    return render_template(
        'registrations/create.html',
        form=form,
        active_events=active_events,
        title='Register Attendee'
    )


@registrations_bp.route('/<int:id>', methods=['GET'])
def detail(id):
    """View individual attendee registration details."""
    try:
        registration = RegistrationService.get_registration_by_id(id)
    except RegistrationNotFoundError:
        flash(f"Registration #{id} was not found.", 'warning')
        return redirect(url_for('registrations.index'))

    return render_template(
        'registrations/detail.html',
        registration=registration,
        title=f"Registration #{registration.id}"
    )


@registrations_bp.route('/<int:id>/cancel', methods=['POST'])
@login_required
def cancel(id):
    """
    Cancel an existing registration (Edge Cases 5 & 6).
    Frees up a registration slot and preserves historical record.
    """
    try:
        registration = RegistrationService.cancel_registration(id)
        flash(
            f"Registration #{registration.id} for {registration.attendee_name} has been cancelled successfully. A slot has been freed up.",
            'info'
        )
    except AlreadyCancelledError as e:
        flash(str(e), 'warning')
    except RegistrationNotFoundError:
        flash(f"Registration #{id} was not found.", 'danger')

    # Redirect back to referring page or detail
    redirect_target = request.referrer or url_for('registrations.index')
    return redirect(redirect_target)


@registrations_bp.route('/history', methods=['GET'])
def history():
    """
    View complete chronological registration history (Module 3 & Edge Case 10).
    Preserves and displays all past active, cancelled, and archived event registrations.
    """
    event_id = request.args.get('event_id', type=int)
    history_records = RegistrationService.get_registration_history(event_id=event_id)
    all_events = Event.query.order_by(Event.name.asc()).all()

    return render_template(
        'registrations/history.html',
        registrations=history_records,
        events=all_events,
        selected_event_id=event_id,
        title='Registration Audit History'
    )
