import os
from app import create_app, db
from app.models import Category, User

app = create_app(os.getenv('FLASK_ENV', 'production'))

with app.app_context():
    try:
        db.create_all()
        default_categories = [
            ('Conference', 'Large formal meetings for discussion or presentation.'),
            ('Workshop', 'Hands-on practical sessions focused on intensive work and skills development.'),
            ('Seminar', 'Academic or professional instructional presentations with interactive discussion.'),
            ('Webinar', 'Online interactive seminars and presentation events.'),
            ('Meetup', 'Informal gatherings of people with shared interests.')
        ]
        for name, desc in default_categories:
            if not Category.query.filter_by(name=name).first():
                db.session.add(Category(name=name, description=desc))

        admin = User.query.filter_by(email='admin@eventflow.com').first()
        if not admin:
            admin = User(username='admin', email='admin@eventflow.com', role=User.ROLE_SUPERADMIN)
            admin.set_password('admin123')
            db.session.add(admin)
        else:
            admin.role = User.ROLE_SUPERADMIN

        db.session.commit()
    except Exception:
        pass
