
# Konfigurasi text splitting
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
CHUNK_SEPARATOR = "\n"

# Konfigurasi embedding
EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768

DOC_TASK_TYPE = None
QUERY_TASK_TYPE = "RETRIEVAL_QUERY"

# Konfigurasi vector search
TOP_K = 4
SEARCH_TYPE = "similarity"
SCORE_THRESHOLD = 0.80

# Konfigurasi LLM
LLM_MODEL = "gemini-3.5-flash-lite"
LLM_TEMPERATURE = 0.1
LLM_STREAMING = False

# Konfigurasi conversation history
HISTORY_TEMPLATE = "{sender_name}: {text}"
CONTEXT_SEPARATOR = "\n"
