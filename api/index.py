import os
import shutil
from flask import Flask, send_from_directory
from app import create_app, db

# On Vercel serverless, /tmp is writable while the project directory is read-only
# Copy events.db to /tmp/events.db so SQLite operations (writes, sessions, registrations) work seamlessly
BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
SRC_DB = os.path.join(BASE_DIR, 'events.db')
TMP_DB = '/tmp/events.db'

if not os.path.exists(TMP_DB) and os.path.exists(SRC_DB):
    try:
        shutil.copy2(SRC_DB, TMP_DB)
    except Exception:
        pass

# Configure environment to point to writable /tmp SQLite database if running on Vercel
if os.path.exists(TMP_DB):
    os.environ['DATABASE_URL'] = f'sqlite:///{TMP_DB}'

app = create_app('production')

# Explicit static files route to serve CSS, JS, images correctly on Vercel
@app.route('/static/<path:filename>')
def serve_static(filename):
    static_folder = os.path.join(BASE_DIR, 'app', 'static')
    return send_from_directory(static_folder, filename)

# Debug endpoint to verify DB path and /tmp contents
@app.route('/debug')
def debug_info():
    import json, glob
    db_url = os.getenv('DATABASE_URL', 'not set')
    tmp_files = glob.glob('/tmp/*')
    return json.dumps({
        'DATABASE_URL': db_url,
        'tmp_files': tmp_files,
        'exists_tmp_db': os.path.exists(TMP_DB)
    })

# Ensure SQLAlchemy uses the env DB URL after app creation
if app.config.get('SQLALCHEMY_DATABASE_URI') != os.getenv('DATABASE_URL'):
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
