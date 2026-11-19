from app.models import db


class Category(db.Model):
    """Category model for grouping events (e.g., Conference, Workshop, Seminar)."""
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.String(255), nullable=True)

    # Relationships
    events = db.relationship('Event', backref='category', lazy='dynamic')

    def __repr__(self):
        return f'<Category {self.name}>'
