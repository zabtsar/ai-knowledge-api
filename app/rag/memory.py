
import sqlite3
import uuid

from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "conversations.db"

def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row
    return connection

def initialize_memory_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Tabel session
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL DEFAULT 'Percakapan baru',
                created_at TEXT NOT NULL
            )
        """)

        # Tabel riwayat percakapan
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_conversation_session
            ON conversation_history(session_id, id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_chat_sessions_user
            ON chat_sessions(user_id)
        """)

        connection.commit()

    finally:
        connection.close()

def create_session(user_id: int) -> dict:
    session_id = str(uuid.uuid4())
    created_at = datetime.now().isoformat(timespec="seconds")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO chat_sessions (
                session_id,
                user_id,
                title,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            session_id,
            user_id,
            "Percakapan baru",
            created_at
        ))

        connection.commit()

        return {
            "session_id": session_id,
            "title": "Percakapan baru",
            "created_at": created_at
        }

    finally:
        connection.close()

def get_user_sessions(user_id: int) -> list:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.session_id,
                s.title,
                s.created_at,
                MAX(c.created_at) AS last_activity
            FROM chat_sessions s
            LEFT JOIN conversation_history c
                ON s.session_id = c.session_id
            WHERE s.user_id = ?
            GROUP BY s.session_id
            ORDER BY s.created_at DESC
        """, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()

def session_belongs_to_user(
    session_id: str,
    user_id: int
) -> bool:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT 1
            FROM chat_sessions
            WHERE session_id = ? AND user_id = ?
        """, (session_id, user_id))

        return cursor.fetchone() is not None

    finally:
        connection.close()

def get_conversation_history(session_id: str) -> list:
    if not session_id or not session_id.strip():
        return []

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT question, answer, created_at
            FROM conversation_history
            WHERE session_id = ?
            ORDER BY id ASC
        """, (session_id,))

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    finally:
        connection.close()

def save_conversation(
    session_id: str,
    question: str,
    answer: str
):
    if not session_id or not session_id.strip():
        raise ValueError("Session ID tidak boleh kosong.")

    if not question or not question.strip():
        raise ValueError("Pertanyaan tidak boleh kosong.")

    if not answer or not answer.strip():
        raise ValueError("Jawaban tidak boleh kosong.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        created_at = datetime.now().isoformat(
            timespec="seconds"
        )

        cursor.execute("""
            INSERT INTO conversation_history (
                session_id,
                question,
                answer,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            session_id,
            question,
            answer,
            created_at
        ))

        # Gunakan pertanyaan pertama sebagai judul session
        cursor.execute("""
            UPDATE chat_sessions
            SET title = ?
            WHERE session_id = ?
              AND title = 'Percakapan baru'
        """, (
            question[:80],
            session_id
        ))

        connection.commit()

    finally:
        connection.close()

def delete_session(
    session_id: str,
    user_id: int
) -> bool:
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT 1
            FROM chat_sessions
            WHERE session_id = ? AND user_id = ?
        """, (session_id, user_id))

        if cursor.fetchone() is None:
            return False

        cursor.execute("""
            DELETE FROM conversation_history
            WHERE session_id = ?
        """, (session_id,))

        cursor.execute("""
            DELETE FROM chat_sessions
            WHERE session_id = ? AND user_id = ?
        """, (session_id, user_id))

        connection.commit()
        return True

    finally:
        connection.close()

initialize_memory_database()