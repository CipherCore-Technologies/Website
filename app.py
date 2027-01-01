# app.py
"""CipherCore Technologies — Flask application entry point.

Run:    python app.py
Visit:  http://127.0.0.1:5000/
Admin:  http://127.0.0.1:5000/login
"""
import os

from flask import (
    Flask, flash, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

from auth import current_user
from db import close_db, get_db, init_db
from blueprints.public import public_bp
from blueprints.admin import admin_bp
from blueprints.users import users_bp

ALLOWED_VIDEO_EXTS = {'mp4', 'webm', 'mov', 'm4v', 'ogg'}


# ----------------------------------------------------------------------
# App factory
# ----------------------------------------------------------------------
def create_app():
    app = Flask(
        __name__,
        template_folder='templates',
        static_folder='static',
    )
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-this')

    # Session cookie settings — important for Render (HTTPS)
    app.config['SESSION_COOKIE_SECURE'] = os.environ.get('RENDER', '') == 'true'
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

    # Upload config — must come AFTER `app` exists
    app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024   # 500 MB max per upload
    UPLOAD_DIR = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), 'static', 'videos'
    )
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    app.config['VIDEO_UPLOAD_DIR'] = UPLOAD_DIR

    # DB lifecycle
    app.teardown_appcontext(close_db)

    # Blueprints
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)      # url_prefix='/admin'
    app.register_blueprint(users_bp)      # url_prefix='/admin/users'

    # Globals available in every template
    @app.context_processor
    def inject_globals():
        db = get_db()
        settings = {r['key']: r['value'] for r in db.execute("SELECT key, value FROM settings")}
        return {
            'current_user': current_user(),
            'site_settings': settings,
        }

    # Login / logout live on the app because they're shared by
    # both the admin panel and the super admin panel.
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            db = get_db()
            user = db.execute(
                "SELECT * FROM users WHERE username = ? OR email = ?",
                (username, username),
            ).fetchone()
            if user and user['active'] and check_password_hash(user['password_hash'], password):
                session.clear()
                session['user_id'] = user['id']
                flash(f"Welcome back, {user['username']}.", 'success')
                nxt = request.args.get('next') or url_for('admin.dashboard')
                return redirect(nxt)
            flash('Invalid username or password.', 'danger')
        return render_template('login.html')

    @app.route('/logout')
    def logout():
        session.clear()
        flash('You have been signed out.', 'info')
        return redirect(url_for('login'))

    # Friendly error for oversized uploads
    @app.errorhandler(413)
    def too_large(e):
        return "That file is too large (max 500 MB).", 413

    return app


# ----------------------------------------------------------------------
# Bootstrap — init the DB inside the app context so `instance/` exists
# ----------------------------------------------------------------------
app = create_app()

with app.app_context():
    init_db()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)