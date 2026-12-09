from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from pydantic import Field
from pydantic import Field, EmailStr

# Schema untuk membuat Document
class DocumentCreate(BaseModel):
    title: str
    content: Optional[str] = None
    user_id: Optional[int] = None

# Schema untuk memperbarui Document
class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

# Schema untuk menampilkan Document
class DocumentResponse(BaseModel):
    id: int
    title: str
    content: Optional[str]
    user_id: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=100)
    password: str = Field(..., min_length=8)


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

class UserCreate(BaseModel):
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_]+$"
    )

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=72
    )


from typing import List, Optional



class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Pertanyaan yang ingin diajukan pengguna"
    )
    session_id: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Identitas sesi percakapan pengguna"
    )

class ChatSource(BaseModel):
    document_name: str
    chunk_index: int
    page_number: Optional[int] = None
    similarity: Optional[float] = None
    rerank_score: Optional[float] = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: List[ChatSource]


class DocumentUploadResponse(BaseModel):
    document_name: str
    total_characters: int
    total_chunks: int
    status: str


class SessionResponse(BaseModel):
    session_id: str
    title: str
    created_at: str

class SessionListResponse(BaseModel):
    session_id: str
    title: str
    created_at: str
    last_activity: Optional[str] = None

class ConversationHistoryResponse(BaseModel):
    question: str
    answer: str
    created_at: str