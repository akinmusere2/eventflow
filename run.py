import os
from app import create_app, db
from app.models import Category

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
        db.session.commit()

    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
