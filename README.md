# AI Knowledge API

A document-based AI assistant built with **FastAPI and Retrieval-Augmented Generation (RAG)**. The application allows authenticated users to upload PDF documents and ask questions based on their contents. Responses are generated using relevant document context and include source references to help users trace the information.

The application uses a **shared document knowledge base**, allowing users to access uploaded documents, while chat sessions and conversation histories remain private to their respective owners.

**Live API:** https://ai-knowledge-api.vercel.app  
**API Documentation:** https://ai-knowledge-api.vercel.app/docs

## Key Features

- **PDF Document Ingestion** — Upload and process PDF documents into searchable text chunks.
- **Shared Knowledge Base** — Uploaded documents are available across authenticated users.
- **Document Management** — Retrieve the list of available documents and their unique identifiers.
- **RAG Pipeline** — Document loading, text splitting, embedding generation, vector retrieval, reranking, and answer generation.
- **Semantic Search** — Retrieve relevant document chunks using vector similarity.
- **AI-Powered Responses** — Generate context-aware answers using Google Gemini.
- **Source Citations** — Return document names, page numbers, and relevant source information.
- **Conversation Memory** — Maintain conversation history across chat sessions.
- **Query Rewriting** — Convert follow-up questions into standalone queries using conversation context.
- **User Authentication** — JWT-based authentication.
- **Session Privacy** — Users can only access and manage their own chat sessions.
- **Security** — Password hashing, input validation, CORS configuration, and rate limiting.

## System Architecture

The following diagram illustrates the document ingestion and question-answering workflows.

```mermaid
flowchart TD
    A["User"] --> B["FastAPI Backend"]
    B --> C["JWT Authentication"]

    C --> D["Document Upload"]
    D --> E["Document Loader"]
    E --> F["Text Splitter"]
    F --> G["Gemini Embedding"]
    G --> H[("Astra DB")]

    C --> I["Chat Endpoint"]
    I --> J["Conversation Memory"]
    J --> K["Query Rewriting"]
    K --> L["Gemini Embedding"]
    L --> M["Vector Retrieval"]
    H --> M
    M --> N["Reranking"]
    N --> O["Retrieved Context"]
    O --> P["Gemini Answer Generator"]
    P --> Q["Answer + Source Citations"]

    I --> R[("Neon PostgreSQL")]
    J --> R
```

## Tech Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| Relational Database | PostgreSQL, Neon |
| ORM | SQLAlchemy |
| Vector Database | Astra DB |
| AI / LLM | Google Gemini |
| Authentication | JWT, Passlib |
| Testing | Pytest |
| Deployment | Vercel |

## RAG Workflow

1. **Document Ingestion** — PDF files are loaded and their text content is extracted.
2. **Text Splitting** — Extracted content is divided into smaller chunks while preserving page references.
3. **Embedding Generation** — Google Gemini converts document chunks into vector embeddings.
4. **Vector Storage** — Embeddings and document metadata are stored in Astra DB.
5. **Query Processing** — User questions are rewritten when conversation context is needed.
6. **Retrieval** — Relevant document chunks are retrieved through vector similarity search.
7. **Reranking** — Retrieved chunks are evaluated and ranked based on relevance.
8. **Answer Generation** — Google Gemini generates an answer using the retrieved document context.
9. **Source Attribution** — The API returns source information, including document references and page numbers.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Authenticate and obtain an access token |
| POST | `/documents/upload` | Upload and process a PDF document |
| GET | `/documents` | Retrieve the list of available documents |
| POST | `/sessions` | Create a chat session |
| GET | `/sessions` | Retrieve the authenticated user's chat sessions |
| GET | `/sessions/{session_id}/history` | Retrieve conversation history |
| DELETE | `/sessions/{session_id}` | Delete a chat session |
| POST | `/chat` | Ask questions about uploaded documents |

Some endpoints require JWT authentication. Chat session operations are restricted to their respective owners.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/zabtsar/ai-knowledge-api.git
cd ai-knowledge-api
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file based on `.env.example`:

```powershell
copy .env.example .env
```

Configure the required database, authentication, Astra DB, and Google Gemini credentials in `.env`.

**Never commit your `.env` file or expose API keys and access tokens.**

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

Latest local test result:

**31 passed**

## Project Structure

```text
ai-knowledge-api/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── rag/
│       ├── document_loader.py
│       ├── text_splitter.py
│       ├── ingestion.py
│       ├── vector_store.py
│       ├── retriever.py
│       ├── reranker.py
│       ├── retrieval_pipeline.py
│       ├── query_rewriter.py
│       ├── answer_generator.py
│       ├── memory.py
│       └── chain.py
├── tests/
├── index.py
├── requirements.txt
├── pytest.ini
├── .env.example
└── README.md
```

## Future Improvements

- Improve RAG retrieval accuracy and evaluation.
- Add more comprehensive integration and end-to-end tests.
- Expand document management capabilities.
- Improve monitoring and API performance optimization.
- Support additional document formats.

## Author

**Zidan Absar Abdallah**

- GitHub: https://github.com/zabtsar
- LinkedIn: https://linkedin.com/in/zidanabsarabdallah

## API Demonstration

The following screenshots demonstrate the main API functionalities through the interactive Swagger documentation.

### 1. API Documentation
![API Documentation](docs/images/api-documentation.png)

### 2. PDF Document Upload
![PDF Upload](docs/images/pdf-upload.png)

### 3. Document Listing
![Document List](docs/images/document-list.png)

### 4. RAG Chat
![RAG Chat](docs/images/rag-chat.png)

### 5. Conversation History
![Conversation History](docs/images/conversation-history.png)