from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utc_now():
    """Helper to return current naive UTC datetime for SQLAlchemy columns and comparisons."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


from app.models.user import User
from app.models.category import Category
from app.models.event import Event
from app.models.registration import Registration

__all__ = ['db', 'utc_now', 'User', 'Category', 'Event', 'Registration']
