from app.routes.auth import auth_bp
from app.routes.dashboard import dashboard_bp
from app.routes.events import events_bp
from app.routes.registrations import registrations_bp
from app.routes.errors import errors_bp

__all__ = ['auth_bp', 'dashboard_bp', 'events_bp', 'registrations_bp', 'errors_bp']
