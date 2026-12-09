
import uuid
from datetime import datetime, timezone

from sqlalchemy import text

from app.database import engine

def get_connection():
    """
    Membuka koneksi ke PostgreSQL melalui SQLAlchemy.
    """
    return engine.connect()

def initialize_memory_database():
    """
    Membuat tabel percakapan jika belum tersedia.
    """

    with engine.begin() as connection:

        # Tabel session
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                session_id VARCHAR(100) PRIMARY KEY,
                user_id INTEGER NOT NULL,
                title VARCHAR(255) NOT NULL DEFAULT 'Percakapan baru',
                created_at TIMESTAMPTZ NOT NULL
            )
        """))

        # Tabel riwayat percakapan
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS conversation_history (
                id BIGSERIAL PRIMARY KEY,
                session_id VARCHAR(100) NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL,
                CONSTRAINT fk_conversation_session
                    FOREIGN KEY (session_id)
                    REFERENCES chat_sessions(session_id)
                    ON DELETE CASCADE
            )
        """))

        # Index untuk pencarian riwayat berdasarkan session
        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS
            idx_conversation_session
            ON conversation_history(session_id, id)
        """))

        # Index untuk pencarian session berdasarkan user
        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS
            idx_chat_sessions_user
            ON chat_sessions(user_id)
        """))

def create_session(user_id: int) -> dict:

    session_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc)

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO chat_sessions (
                    session_id,
                    user_id,
                    title,
                    created_at
                )
                VALUES (
                    :session_id,
                    :user_id,
                    :title,
                    :created_at
                )
            """),
            {
                "session_id": session_id,
                "user_id": user_id,
                "title": "Percakapan baru",
                "created_at": created_at
            }
        )

    return {
        "session_id": session_id,
        "title": "Percakapan baru",
        "created_at": created_at.isoformat(timespec="seconds")
    }

def get_user_sessions(user_id: int) -> list:

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    s.session_id,
                    s.title,
                    s.created_at,
                    MAX(c.created_at) AS last_activity
                FROM chat_sessions s
                LEFT JOIN conversation_history c
                    ON s.session_id = c.session_id
                WHERE s.user_id = :user_id
                GROUP BY
                    s.session_id,
                    s.title,
                    s.created_at
                ORDER BY s.created_at DESC
            """),
            {"user_id": user_id}
        )

        return [
            dict(row)
            for row in result.mappings().all()
        ]

def session_belongs_to_user(
    session_id: str,
    user_id: int
) -> bool:

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT 1
                FROM chat_sessions
                WHERE session_id = :session_id
                  AND user_id = :user_id
            """),
            {
                "session_id": session_id,
                "user_id": user_id
            }
        )

        return result.first() is not None

def get_conversation_history(session_id: str) -> list:

    if not session_id or not session_id.strip():
        return []

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    question,
                    answer,
                    created_at
                FROM conversation_history
                WHERE session_id = :session_id
                ORDER BY id ASC
            """),
            {"session_id": session_id}
        )

        return [
            dict(row)
            for row in result.mappings().all()
        ]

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

    created_at = datetime.now(timezone.utc)

    with engine.begin() as connection:

        # Simpan riwayat percakapan
        connection.execute(
            text("""
                INSERT INTO conversation_history (
                    session_id,
                    question,
                    answer,
                    created_at
                )
                VALUES (
                    :session_id,
                    :question,
                    :answer,
                    :created_at
                )
            """),
            {
                "session_id": session_id,
                "question": question,
                "answer": answer,
                "created_at": created_at
            }
        )

        # Gunakan pertanyaan pertama sebagai judul session
        connection.execute(
            text("""
                UPDATE chat_sessions
                SET title = :title
                WHERE session_id = :session_id
                  AND title = 'Percakapan baru'
            """),
            {
                "title": question[:80],
                "session_id": session_id
            }
        )

def delete_session(
    session_id: str,
    user_id: int
) -> bool:

    with engine.begin() as connection:

        result = connection.execute(
            text("""
                DELETE FROM chat_sessions
                WHERE session_id = :session_id
                  AND user_id = :user_id
            """),
            {
                "session_id": session_id,
                "user_id": user_id
            }
        )

        return result.rowcount > 0

# Inisialisasi tabel PostgreSQL
initialize_memory_database()