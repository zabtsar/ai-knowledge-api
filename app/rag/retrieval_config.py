# Jumlah kandidat yang diambil dari Astra DB
RETRIEVAL_TOP_K = 10

# Jumlah chunk terbaik setelah proses reranking
RERANK_TOP_N = 4

# Model Gemini yang digunakan untuk reranking
RERANK_MODEL = "gemini-3.5-flash-lite"

# Temperature rendah agar penilaian lebih konsisten
RERANK_TEMPERATURE = 0.0

# Skor minimum hasil reranking
RERANK_SCORE_THRESHOLD = 0.50