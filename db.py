# db.py
"""Database helpers, connection management, and the video seed catalogue."""
import json
import os
import sqlite3
from datetime import datetime

from flask import g
from werkzeug.security import generate_password_hash

# Paths (resolved relative to this file so it works from any cwd)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
os.makedirs(INSTANCE_DIR, exist_ok=True)
DB_PATH = os.path.join(INSTANCE_DIR, 'ciphercore.db')


# ----------------------------------------------------------------------
# Seed catalogue — populated into the DB on first run only.
# Manage videos afterwards via /admin/videos.
# ----------------------------------------------------------------------
SAMPLE_BASE = "https://storage.googleapis.com/gtv-videos-bucket/sample/"

VIDEO_CATALOG = [
    {"category": "tech-explainers", "title": "How Wi-Fi Actually Works",
     "duration": "4:12", "description": "From router to device in under five minutes.",
     "url": SAMPLE_BASE + "BigBuckBunny.mp4"},
    {"category": "tech-explainers", "title": "What Happens When You Google Something",
     "description": "A three-part look at what happens the instant you hit search.",
     "parts": [
         {"title": "Typing and Autocomplete", "duration": "2:15", "url": SAMPLE_BASE + "ForBiggerBlazes.mp4"},
         {"title": "Crawling and Indexing", "duration": "3:40", "url": SAMPLE_BASE + "ForBiggerEscapes.mp4"},
         {"title": "Ranking and Results", "duration": "3:05", "url": SAMPLE_BASE + "ForBiggerFun.mp4"},
     ]},
    {"category": "tech-explainers", "title": "Inside a Smartphone",
     "duration": "6:40", "description": "The components that make your phone work.", "url": "#"},
    {"category": "ai-ml", "title": "Neural Networks in 3 Minutes",
     "duration": "3:00", "description": "The building blocks of modern AI, visualized.",
     "url": SAMPLE_BASE + "ElephantsDream.mp4"},
    {"category": "ai-ml", "title": "How ChatGPT-Style Models Work",
     "description": "A short series breaking down large language models from the ground up.",
     "parts": [
         {"title": "Tokens and Embeddings", "duration": "4:20", "url": SAMPLE_BASE + "ForBiggerJoyrides.mp4"},
         {"title": "Attention, Explained Visually", "duration": "5:45", "url": SAMPLE_BASE + "ForBiggerMeltdowns.mp4"},
         {"title": "From Training to a Chat Reply", "duration": "6:10", "url": SAMPLE_BASE + "Sintel.mp4"},
     ]},
    {"category": "ai-ml", "title": "Machine Learning vs. AI",
     "duration": "4:28", "description": "Clearing up the most confused terms in tech.", "url": "#"},
    {"category": "cybersecurity", "title": "Anatomy of a Phishing Attack",
     "description": "How a phishing attempt unfolds, from first contact to payoff.",
     "parts": [
         {"title": "The Bait: Crafting the Message", "duration": "2:50", "url": SAMPLE_BASE + "SubaruOutbackOnStreetAndDirt.mp4"},
         {"title": "The Hook: What Happens If You Click", "duration": "3:15", "url": SAMPLE_BASE + "TearsOfSteel.mp4"},
     ]},
    {"category": "cybersecurity", "title": "What Is a Firewall, Really?",
     "duration": "4:02", "description": "The gatekeeper of your network, explained.", "url": "#"},
    {"category": "cybersecurity", "title": "Password Security Basics",
     "duration": "3:47", "description": "Why \"P@ssw0rd123\" still isn't safe.", "url": "#"},
    {"category": "programming", "title": "Python Programming Basics",
     "description": "A beginner series covering Python fundamentals, one concept at a time.",
     "parts": [
         {"title": "What Are Variables?", "duration": "4:12", "url": SAMPLE_BASE + "VolkswagenGTIReview.mp4"},
         {"title": "Data Types Explained", "duration": "5:00", "url": SAMPLE_BASE + "WeAreGoingOnBullrun.mp4"},
         {"title": "Lists and Loops", "duration": "6:10", "url": SAMPLE_BASE + "WhatCarCanYouGetForAGrand.mp4"},
         {"title": "Writing Your First Function", "duration": "5:30", "url": SAMPLE_BASE + "BigBuckBunny.mp4"},
     ]},
    {"category": "programming", "title": "What Is an API?",
     "duration": "4:50", "description": "How apps talk to each other, visualized.", "url": "#"},
    {"category": "programming", "title": "Compilers vs. Interpreters",
     "duration": "5:20", "description": "What actually happens when you run code.", "url": "#"},
    {"category": "programming", "title": "Git Branching Explained",
     "duration": "6:05", "description": "Merge, rebase, and branch — animated.", "url": "#"},
    {"category": "networking", "title": "How the Internet Actually Works",
     "description": "The full round trip a request makes, broken into three stops.",
     "parts": [
         {"title": "Your Device to the Router", "duration": "2:40", "url": SAMPLE_BASE + "ForBiggerBlazes.mp4"},
         {"title": "Through the ISP and Backbone", "duration": "3:10", "url": SAMPLE_BASE + "ForBiggerEscapes.mp4"},
         {"title": "Reaching the Server and Back", "duration": "2:50", "url": SAMPLE_BASE + "ForBiggerFun.mp4"},
     ]},
    {"category": "networking", "title": "DNS Explained Simply",
     "duration": "4:33", "description": "The internet's phonebook, broken down.", "url": "#"},
    {"category": "networking", "title": "What Is a VPN?",
     "duration": "4:15", "description": "Encrypted tunnels, demystified.", "url": "#"},
    {"category": "future-tech", "title": "Quantum Computing, Simplified",
     "description": "Qubits and superposition, broken into three digestible parts.",
     "parts": [
         {"title": "What Is a Qubit?", "duration": "2:30", "url": SAMPLE_BASE + "ElephantsDream.mp4"},
         {"title": "Superposition and Entanglement", "duration": "3:20", "url": SAMPLE_BASE + "Sintel.mp4"},
         {"title": "Real-World Quantum Uses", "duration": "3:00", "url": SAMPLE_BASE + "TearsOfSteel.mp4"},
     ]},
    {"category": "future-tech", "title": "The Rise of Edge Computing",
     "duration": "4:40", "description": "Why processing is moving closer to you.", "url": "#"},
    {"category": "future-tech", "title": "What Comes After 5G?",
     "duration": "5:10", "description": "A look at what's next in connectivity.", "url": "#"},
    {"category": "how-tech-works", "title": "How a CPU Processes Instructions",
     "description": "The fetch-decode-execute cycle, one stage at a time.",
     "parts": [
         {"title": "Fetch", "duration": "2:10", "url": SAMPLE_BASE + "ForBiggerJoyrides.mp4"},
         {"title": "Decode", "duration": "2:25", "url": SAMPLE_BASE + "ForBiggerMeltdowns.mp4"},
         {"title": "Execute", "duration": "2:35", "url": SAMPLE_BASE + "VolkswagenGTIReview.mp4"},
     ]},
    {"category": "how-tech-works", "title": "How Data Is Stored on a Hard Drive",
     "duration": "5:18", "description": "Spinning platters and magnetic bits explained.", "url": "#"},
    {"category": "how-tech-works", "title": "How Batteries Charge and Discharge",
     "duration": "4:55", "description": "The chemistry behind everyday power.", "url": "#"},
]


# ----------------------------------------------------------------------
# Connection helpers
# ----------------------------------------------------------------------
def get_db():
    """Return the per-request SQLite connection (stored on flask.g)."""
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(exc=None):
    """Close the request's DB connection."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Create tables, seed settings/users, and populate videos on first run."""
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT UNIQUE NOT NULL,
            email         TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role          TEXT NOT NULL DEFAULT 'admin',
            active        INTEGER NOT NULL DEFAULT 1,
            created_at    TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS pages (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            slug         TEXT UNIQUE NOT NULL,
            title        TEXT NOT NULL,
            content      TEXT NOT NULL DEFAULT '',
            published    INTEGER NOT NULL DEFAULT 1,
            updated_at   TEXT NOT NULL,
            updated_by   INTEGER
        );

        CREATE TABLE IF NOT EXISTS videos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            category    TEXT NOT NULL,
            title       TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            duration    TEXT,
            url         TEXT,
            parts_json  TEXT,
            sort_order  INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT NOT NULL,
            updated_at  TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS settings (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
    """)
    db.commit()

    # Default settings
    for key, value in [
        ('site_name', 'CipherCore Technologies'),
        ('contact_email', 'ciphercoretechzw@proton.me'),
        ('footer_text', '© 2026 CipherCore Technologies'),
    ]:
        db.execute(
            "INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)",
            (key, value),
        )

    # Default super admin
    row = db.execute("SELECT id FROM users WHERE role = 'super_admin'").fetchone()
    if not row:
        db.execute(
            """INSERT INTO users(username, email, password_hash, role, active, created_at)
               VALUES (?, ?, ?, 'super_admin', 1, ?)""",
            (
                'superadmin',
                'superadmin@ciphercore.local',
                generate_password_hash('ChangeMe123!'),
                datetime.utcnow().isoformat(),
            ),
        )

    # Seed videos from VIDEO_CATALOG only if the table is empty
    video_count = db.execute("SELECT COUNT(*) FROM videos").fetchone()[0]
    if video_count == 0:
        now = datetime.utcnow().isoformat()
        for order, v in enumerate(VIDEO_CATALOG):
            parts = v.get('parts')
            parts_json = json.dumps(parts) if parts else None
            db.execute(
                """INSERT INTO videos(category, title, description, duration, url,
                            parts_json, sort_order, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (v['category'], v['title'], v.get('description', ''),
                 v.get('duration'), v.get('url'), parts_json, order, now, now),
            )

    db.commit()
    db.close()


# ----------------------------------------------------------------------
# Row → dict helper (shared by public + admin routes)
# ----------------------------------------------------------------------
def row_to_video(row):
    """Convert a `videos` row to the dict shape used by /api/videos and the admin UI."""
    v = {
        'id': row['id'],
        'category': row['category'],
        'title': row['title'],
        'description': row['description'],
        'duration': row['duration'],
        'url': row['url'],
    }
    if row['parts_json']:
        try:
            v['parts'] = json.loads(row['parts_json'])
        except Exception:
            v['parts'] = []
    return v