import os
from datetime import datetime
from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from app.config import config_by_name
from app.models import db, User, Category, utc_now

login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_name=None):
    """Application factory for Flask app."""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name['default']))

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from app.routes import auth_bp, dashboard_bp, events_bp, registrations_bp, errors_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(registrations_bp)
    app.register_blueprint(errors_bp)

    # Context processors and template helpers
    @app.context_processor
    def inject_global_vars():
        return {
            'now': utc_now(),
            'app_name': 'EventFlow'
        }

    # Custom CLI commands for database setup and seeding
    @app.cli.command('init-db')
    def init_db():
        """Initialize database tables and default categories."""
        db.create_all()
        seed_categories_if_empty()
        print("Database initialized successfully.")

    @app.cli.command('seed-data')
    def seed_data():
        """Seed sample categories and demo user."""
        seed_categories_if_empty()
        print("Sample data seeded successfully.")

    return app


def seed_categories_if_empty():
    """Seed initial categories if none exist."""
    categories = [
        ('Conference', 'Large formal meetings for discussion, consultation, or presentation.'),
        ('Workshop', 'Hands-on practical sessions focused on intensive work and skills development.'),
        ('Seminar', 'Academic or professional instructional presentations with interactive discussion.'),
        ('Webinar', 'Online interactive seminars and presentation events.'),
        ('Meetup', 'Informal gatherings of people with shared professional or social interests.')
    ]
    for name, desc in categories:
        if not Category.query.filter_by(name=name).first():
            cat = Category(name=name, description=desc)
            db.session.add(cat)
    db.session.commit()
