from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import login_required, current_user
from app.models import db, User, Event, Registration
from app.services import EventService

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
def home():
    """
    Public-facing Homepage showcasing featured events, live stats,
    and platform capabilities.
    """
    upcoming_events = EventService.search_and_filter_events(date_filter='upcoming')[:6]
    metrics = EventService.get_dashboard_metrics()
    return render_template(
        'home.html',
        upcoming_events=upcoming_events,
        metrics=metrics,
        title='Empowering Africa’s Leading Events'
    )


@dashboard_bp.route('/dashboard')
@login_required
def index():
    """
    Dashboard providing summary metrics (Module 4):
    - For regular Event Creators: only shows metrics, events, and activities created by them.
    - For Superadmin: shows system-wide metrics and management across all creators and events.
    """
    metrics = EventService.get_dashboard_metrics(user=current_user)
    return render_template(
        'dashboard/index.html',
        metrics=metrics,
        title='Executive Command Center' if current_user.is_superadmin else 'My Creator Dashboard'
    )


@dashboard_bp.route('/admin/creators', methods=['GET'])
@login_required
def admin_creators():
    """
    Superadmin Panel: Manage all registered event creators and all created events.
    Access restricted to Superadmin only.
    """
    if not current_user.is_superadmin:
        flash("Access denied. Superadmin privileges are required to manage all event creators.", "danger")
        return redirect(url_for('dashboard.index'))

    # Retrieve all users and their event statistics
    creators = User.query.order_by(User.created_at.desc()).all()
    all_events = Event.query.order_by(Event.created_at.desc()).all()
    
    return render_template(
        'dashboard/admin_creators.html',
        creators=creators,
        all_events=all_events,
        title='Superadmin: Manage Creators & Events'
    )


@dashboard_bp.route('/admin/creators/<int:user_id>/toggle-role', methods=['POST'])
@login_required
def toggle_creator_role(user_id):
    """
    Superadmin action: Promote or demote user role between creator and superadmin.
    Prevents demoting self to maintain system access.
    """
    if not current_user.is_superadmin:
        flash("Access denied. Superadmin privileges required.", "danger")
        return redirect(url_for('dashboard.index'))

    user = db.session.get(User, user_id)
    if not user:
        flash(f"User #{user_id} not found.", "warning")
        return redirect(url_for('dashboard.admin_creators'))

    if user.id == current_user.id:
        flash("You cannot alter your own superadmin role.", "warning")
        return redirect(url_for('dashboard.admin_creators'))

    if user.is_superadmin:
        user.role = User.ROLE_CREATOR
        flash(f"User '{user.username}' demoted to Event Creator.", "info")
    else:
        user.role = User.ROLE_SUPERADMIN
        flash(f"User '{user.username}' promoted to Superadmin.", "success")

    db.session.commit()
    return redirect(url_for('dashboard.admin_creators'))
