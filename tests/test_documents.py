
from app.main import app


def get_auth_headers(client):
    """Register and login a test user to obtain a JWT token."""
    register_response = client.post(
        "/auth/register",
        json={
            "username": "documenttester",
            "email": "documenttester@example.com",
            "password": "TestPassword123"
        }
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "username": "documenttester",
            "password": "TestPassword123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_upload_pdf_success(client, monkeypatch):
    """Authenticated user can upload a PDF document."""

    headers = get_auth_headers(client)

    # Mock ingestion so the test does not call Gemini or Astra DB.
def mock_ingest_document(file_path, document_name):
    return {
        "document_id": "test-document-id-123",
        "document_name": document_name,
        "total_characters": 1200,
        "total_chunks": 3,
        "status": "success"
    }

    monkeypatch.setattr(
        "app.main.ingest_document",
        mock_ingest_document
    )

    response = client.post(
        "/documents/upload",
        headers=headers,
        files={
            "file": (
                "testing.pdf",
                b"%PDF-1.4 dummy PDF content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["document_name"] == "testing.pdf"
    assert data["total_characters"] == 1200
    assert data["total_chunks"] == 3
    assert data["status"] == "success"


def test_upload_pdf_without_token(client):
    """Uploading a PDF without JWT must be rejected."""

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "testing.pdf",
                b"%PDF-1.4 dummy PDF content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 401


def test_upload_non_pdf_file(client):
    """Uploading a non-PDF file must be rejected."""

    headers = get_auth_headers(client)

    response = client.post(
        "/documents/upload",
        headers=headers,
        files={
            "file": (
                "testing.txt",
                b"This is a text file",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Hanya file PDF yang diperbolehkan."
    )
