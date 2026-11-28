import os
import sys
from app import create_app, db
from app.models import Category, User

app = create_app(os.getenv('FLASK_ENV', 'development'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Ensure default categories exist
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

        # Ensure default superadmin account exists
        admin = User.query.filter_by(email='admin@eventflow.com').first()
        if not admin:
            admin = User(username='admin', email='admin@eventflow.com', role=User.ROLE_SUPERADMIN)
            admin.set_password('admin123')
            db.session.add(admin)
        else:
            admin.role = User.ROLE_SUPERADMIN

        db.session.commit()

    port = 5001
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    elif os.environ.get('PORT'):
        port = int(os.environ.get('PORT'))

    app.run(host='0.0.0.0', port=port, debug=False)
