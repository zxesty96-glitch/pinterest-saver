
import sqlite3
from datetime import datetime, timezone

DB_NAME = "pinterest_saver.db"


def connect():
    db = sqlite3.connect(DB_NAME)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                first_name TEXT,
                created_at TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS downloads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                original_url TEXT NOT NULL,
                media_type TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT NOT NULL
            )
        """)


def save_user(telegram_id, username=None, first_name=None):
    with connect() as db:
        db.execute("""
            INSERT INTO users
            (telegram_id, username, first_name, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                username = excluded.username,
                first_name = excluded.first_name
        """, (
            telegram_id,
            username,
            first_name,
            datetime.now(timezone.utc).isoformat()
        ))


def add_download(telegram_id, url, media_type=None):
    with connect() as db:
        cursor = db.execute("""
            INSERT INTO downloads
            (telegram_id, original_url, media_type, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            telegram_id,
            url,
            media_type,
            datetime.now(timezone.utc).isoformat()
        ))
        return cursor.lastrowid


def get_history(telegram_id, limit=30):
    with connect() as db:
        rows = db.execute("""
            SELECT * FROM downloads
            WHERE telegram_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (telegram_id, limit)).fetchall()

        return [dict(row) for row in rows]


def update_download_status(download_id, status):
    with connect() as db:
        db.execute("""
            UPDATE downloads
            SET status = ?
            WHERE id = ?
        """, (status, download_id))


def get_statistics():
    with connect() as db:
        users = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        downloads = db.execute(
            "SELECT COUNT(*) FROM downloads"
        ).fetchone()[0]

        return {
            "users": users,
            "downloads": downloads
        }


init_db()
