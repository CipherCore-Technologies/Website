"""CipherCore Technologies — Flask application entry point.

Run:    python app.py
Visit:  http://127.0.0.1:5000/
"""
import os

from flask import Flask

from auth import current_user
from db import close_db, get_db, init_db
from blueprints.public import public_bp


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-this')

    app.config['SESSION_COOKIE_SECURE'] = os.environ.get('RENDER', '') == 'true'
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

    app.teardown_appcontext(close_db)
    app.register_blueprint(public_bp)

    @app.context_processor
    def inject_globals():
        db = get_db()
        settings = {r['key']: r['value'] for r in db.execute("SELECT key, value FROM settings")}
        return {'current_user': current_user(), 'site_settings': settings}

    return app


app = create_app()

with app.app_context():
    init_db()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
