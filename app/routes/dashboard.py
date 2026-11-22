from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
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
    - Total events
    - Total active registrations
    - Number of upcoming events
    - Number of events at max capacity
    - Recent registration activities
    - Registrations per event
    """
    metrics = EventService.get_dashboard_metrics()
    return render_template('dashboard/index.html', metrics=metrics, title='Executive Dashboard')
