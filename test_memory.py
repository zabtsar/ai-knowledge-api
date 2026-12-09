
from app.rag.memory import (
    get_conversation_history,
    save_conversation
)


def test_save_and_get_conversation():
    session_id = "test-user-001"

    save_conversation(
        session_id,
        "Apa itu sequence diagram?",
        "Sequence diagram menggambarkan interaksi antarobjek."
    )

    history = get_conversation_history(session_id)

    assert len(history) == 1
    assert history[0]["question"] == "Apa itu sequence diagram?"
    assert "interaksi antarobjek" in history[0]["answer"]


def test_conversation_is_separated_by_session():
    session_a = "test-user-002"
    session_b = "test-user-003"

    save_conversation(
        session_a,
        "Apa itu database?",
        "Database adalah kumpulan data."
    )

    history_a = get_conversation_history(session_a)
    history_b = get_conversation_history(session_b)

    assert len(history_a) == 1
    assert len(history_b) == 0


def test_conversation_history_is_appended():
    session_id = "test-user-004"

    save_conversation(
        session_id,
        "Apa itu API?",
        "API adalah antarmuka komunikasi antar aplikasi."
    )

    save_conversation(
        session_id,
        "Apa fungsinya?",
        "API memungkinkan aplikasi saling berkomunikasi."
    )

    history = get_conversation_history(session_id)

    assert len(history) == 2
    assert history[1]["question"] == "Apa fungsinya?"
