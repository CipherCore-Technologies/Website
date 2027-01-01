"""Public pages and the video API."""
import os

from flask import Blueprint, abort, current_app, jsonify, render_template, request
from jinja2 import TemplateNotFound

from db import get_db, row_to_video

public_bp = Blueprint('public', __name__)

PAGES = {
    'index', 'about', 'services', 'products', 'portfolio', 'animations',
    'contact', 'blog', 'faq', 'careers', 'privacy and policy',
}

CATEGORIES = {
    'tech-explainers', 'ai-ml', 'cybersecurity', 'programming',
    'networking', 'future-tech', 'how-tech-works',
}


@public_bp.route('/')
def index():
    return render_template('index.html')


@public_bp.route('/<page>.html')
def page(page):
    if page not in PAGES:
        abort(404)
    return render_template(f'{page}.html')


@public_bp.route('/animations/<category>.html')
def category_page(category):
    if category not in CATEGORIES:
        abort(404)
    return render_template('animations_category.html', category=category)


@public_bp.route('/api/videos')
def api_videos():
    query = "SELECT * FROM videos"
    args = ()
    category = request.args.get('category')
    if category:
        query += " WHERE category = ?"
        args = (category,)
    rows = get_db().execute(query + " ORDER BY sort_order, id", args).fetchall()
    videos = [row_to_video(r) for r in rows]
    return jsonify(videos=videos, count=len(videos))
