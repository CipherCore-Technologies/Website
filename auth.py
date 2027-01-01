# auth.py
"""Session-based auth helpers: current_user, login_required, super_admin_required."""
from functools import wraps

from flask import abort, flash, redirect, session, url_for

from db import get_db


def current_user():
    """Return the signed-in user row, or None."""
    uid = session.get('user_id')
    if not uid:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def login_required(view):
    """Any active user (admin or super_admin) may pass."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user or not user['active']:
            flash('Please sign in to continue.', 'warning')
            return redirect(url_for('public.login', next=request_path()))
        return view(*args, **kwargs)
    return wrapped


def super_admin_required(view):
    """Only super_admin may pass; other admins get a 403."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user or not user['active']:
            flash('Please sign in to continue.', 'warning')
            return redirect(url_for('public.login', next=request_path()))
        if user['role'] != 'super_admin':
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def request_path():
    """Small helper so auth.py doesn't need to import flask.request at module level."""
    from flask import request
    return request.path