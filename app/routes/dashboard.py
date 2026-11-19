from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.services import EventService

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
def home():
    """Root URL redirects to dashboard if authenticated, else to login."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('auth.login'))


@dashboard_bp.route('/dashboard')
@login_required
def index():
    """
    Dashboard providing summary metrics (Module 4):
    - Total events
    - Total active registrations
    - Number of upcoming events
    - Number of events at max capacity
    - Recent registration activities
    - Registrations per event
    """
    metrics = EventService.get_dashboard_metrics()
    return render_template('dashboard/index.html', metrics=metrics, title='Dashboard')
