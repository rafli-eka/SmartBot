import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / os.getenv("DATABASE_PATH", "smartbot.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'Percakapan baru',
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(chat_id) REFERENCES chats(id) ON DELETE CASCADE
            )
        """)

def create_chat():
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO chats(title, created_at) VALUES (?, ?)",
            ("Percakapan baru", datetime.now(timezone.utc).isoformat())
        )
        return cur.lastrowid

def list_chats():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, created_at FROM chats ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

def get_messages(chat_id):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE chat_id=? ORDER BY id",
            (chat_id,)
        ).fetchall()
        return [dict(row) for row in rows]

def save_message(chat_id, role, content):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages(chat_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (chat_id, role, content, datetime.now(timezone.utc).isoformat())
        )
        if role == "user":
            count = conn.execute(
                "SELECT COUNT(*) FROM messages WHERE chat_id=?", (chat_id,)
            ).fetchone()[0]
            if count == 1:
                title = content[:40]
                conn.execute("UPDATE chats SET title=? WHERE id=?", (title, chat_id))

def delete_chat(chat_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM chats WHERE id=?", (chat_id,))
