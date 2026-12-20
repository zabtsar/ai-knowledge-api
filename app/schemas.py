
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# =====================================
# AUTHENTICATION
# =====================================

class UserCreate(BaseModel):
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_]+$",
    )
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=72)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


# =====================================
# DOCUMENT INGESTION
# =====================================

class DocumentUploadResponse(BaseModel):
    document_id: str
    document_name: str
    total_characters: int
    total_chunks: int
    status: str


class DocumentListItem(BaseModel):
    document_id: str
    document_name: str


class DocumentListResponse(BaseModel):
    total_documents: int
    documents: List[DocumentListItem]


# =====================================
# CHAT
# =====================================

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=2000
    )
    session_id: str = Field(
        ...,
        min_length=1,
        max_length=100
    )
    document_id: Optional[str] = None


class ChatSource(BaseModel):
    source_id: int
    document_id: Optional[str] = None
    document_name: str
    chunk_index: int
    page_number: Optional[int] = None
    similarity: Optional[float] = None
    rerank_score: Optional[float] = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: List[ChatSource]


# =====================================
# SESSION MANAGEMENT
# =====================================

class SessionResponse(BaseModel):
    session_id: str
    title: str
    created_at: datetime


class SessionListResponse(BaseModel):
    session_id: str
    title: str
    created_at: datetime
    last_activity: Optional[datetime] = None


class ConversationHistoryResponse(BaseModel):
    question: str
    answer: str
    created_at: datetime
