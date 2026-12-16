
from typing import List
import os
import tempfile
import logging

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status,
    Request,
    UploadFile,
    File
)
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app import models, schemas
from app.database import get_db, Base, engine
from app.security import hash_password, verify_password
from app.auth import (
    create_access_token,
    get_current_user,
    require_role
)

from app.rag.chain import rag_pipeline
from app.rag.ingestion import ingest_document
from app.rag.vector_store import list_documents
from app.rag.memory import (
    create_session,
    get_user_sessions,
    get_conversation_history,
    session_belongs_to_user,
    delete_session
)

from app.core.config import APP_ENV, APP_NAME, APP_VERSION


logger = logging.getLogger(__name__)


# =====================================
# FASTAPI APPLICATION
# =====================================

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "API untuk upload dokumen PDF dan tanya jawab "
        "menggunakan Retrieval-Augmented Generation (RAG)."
    )
)

Base.metadata.create_all(bind=engine)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


# =====================================
# CORS CONFIGURATION
# =====================================

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS"
    ],
    allow_headers=[
        "Authorization",
        "Content-Type"
    ],
)


# =====================================
# ROOT & HEALTH CHECK
# =====================================

@app.get("/")
def root():
    return {
        "name": APP_NAME,
        "version": APP_VERSION,
        "env": APP_ENV,
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


# =====================================
# AUTHENTICATION
# =====================================

@app.post(
    "/auth/register",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
@limiter.limit("10/minute")
def register_user(
    request: Request,
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    existing_username = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    existing_email = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    hashed_password = hash_password(user.password)

    new_user = models.User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.post(
    "/auth/login",
    response_model=schemas.Token
)
@limiter.limit("10/minute")
def login_user(
    request: Request,
    user: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    db_user = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if not db_user or not verify_password(
        user.password,
        db_user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    access_token = create_access_token(
        data={
            "sub": str(db_user.id),
            "role": db_user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get(
    "/auth/me",
    response_model=schemas.UserResponse
)
def read_current_user(
    current_user: models.User = Depends(get_current_user)
):
    return current_user


# =====================================
# ROLE-BASED DASHBOARD
# =====================================

@app.get("/user/dashboard")
def user_dashboard(
    current_user: models.User = Depends(
        require_role("user", "admin")
    )
):
    return {
        "message": "Welcome to User Dashboard",
        "username": current_user.username,
        "role": current_user.role
    }


@app.get("/admin/dashboard")
def admin_dashboard(
    current_user: models.User = Depends(
        require_role("admin")
    )
):
    return {
        "message": "Welcome to Admin Dashboard",
        "username": current_user.username,
        "role": current_user.role
    }


# =====================================
# DOCUMENT MANAGEMENT
# Shared Knowledge Base
# =====================================

@app.post(
    "/documents/upload",
    response_model=schemas.DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED
)
def upload_document(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hanya file PDF yang diperbolehkan."
        )

    temp_path = None

    try:
        document_name = os.path.basename(file.filename)

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            temp_path = temp_file.name

            while True:
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                temp_file.write(chunk)

        result = ingest_document(
            file_path=temp_path,
            document_name=document_name
        )

        logger.info(
            "Dokumen berhasil diupload: %s oleh user ID %s",
            document_name,
            current_user.id
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except Exception:
        logger.exception(
            "Gagal memproses upload dokumen."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Terjadi kesalahan saat memproses dokumen."
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        file.file.close()


@app.get(
    "/documents",
    response_model=schemas.DocumentListResponse)
def get_documents(
    current_user: models.User = Depends(get_current_user)
):
    try:
        documents = list_documents()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception:
        logger.exception(
            "Gagal mengambil daftar dokumen."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gagal mengambil daftar dokumen."
        )


# =====================================
# CHAT WITH DOCUMENTS
# =====================================

@app.post(
    "/chat",
    response_model=schemas.ChatResponse
)
def chat_with_documents(
    payload: schemas.ChatRequest,
    current_user: models.User = Depends(get_current_user)
):
    if not session_belongs_to_user(
        payload.session_id,
        current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    try:
        result = rag_pipeline(
            question=payload.question,
            session_id=payload.session_id,
            document_id=payload.document_id
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except Exception:
        logger.exception(
            "Gagal memproses chat."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Terjadi kesalahan saat memproses dokumen."
        )


# =====================================
# SESSION MANAGEMENT
# =====================================

@app.post(
    "/sessions",
    response_model=schemas.SessionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_chat_session(
    current_user: models.User = Depends(get_current_user)
):
    return create_session(current_user.id)


@app.get(
    "/sessions",
    response_model=List[schemas.SessionListResponse]
)
def list_chat_sessions(
    current_user: models.User = Depends(get_current_user)
):
    return get_user_sessions(current_user.id)


@app.get(
    "/sessions/{session_id}/history",
    response_model=List[schemas.ConversationHistoryResponse]
)
def get_chat_history(
    session_id: str,
    current_user: models.User = Depends(get_current_user)
):
    if not session_belongs_to_user(
        session_id,
        current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    return get_conversation_history(session_id)


@app.delete(
    "/sessions/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_chat_session(
    session_id: str,
    current_user: models.User = Depends(get_current_user)
):
    deleted = delete_session(
        session_id,
        current_user.id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )

    return None
