# AI Knowledge API
## Retrieval-Augmented Generation (RAG) System

### 1. Project Overview

AI Knowledge API merupakan aplikasi berbasis Retrieval-Augmented Generation (RAG) yang memungkinkan pengguna memperoleh jawaban berdasarkan informasi dari dokumen PDF yang telah dimasukkan ke dalam sistem.

Sistem menggabungkan teknologi embedding, vector database, dan Large Language Model (LLM) untuk mengambil informasi relevan dan menghasilkan jawaban berdasarkan konteks dokumen.

### 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Embedding Model | Gemini Embedding |
| Large Language Model | Gemini |
| Vector Database | Astra DB |
| PDF Processing | PyPDF |
| Database Access | Astra DB Data API |
| Visualization | Matplotlib |

### 3. System Architecture

Sistem memiliki dua proses utama:

**A. Document Ingestion**

1. Pengguna memasukkan dokumen PDF.
2. Sistem mengekstrak teks dan nomor halaman.
3. Teks dibagi menjadi beberapa chunks.
4. Setiap chunk diubah menjadi embedding.
5. Embedding dan metadata disimpan ke Astra DB.

**B. Question Answering**

1. Pengguna mengirim pertanyaan.
2. Sistem mengubah pertanyaan menjadi embedding.
3. Retriever mencari chunks berdasarkan kemiripan vector.
4. Sistem menerapkan similarity threshold.
5. Chunks yang relevan disusun menjadi context.
6. Gemini menghasilkan jawaban berdasarkan context.
7. Jawaban dan informasi sumber dikembalikan kepada pengguna.

### 4. RAG Configuration

| Parameter | Value |
|---|---:|
| Chunk Size | 1000 characters |
| Chunk Overlap | 200 characters |
| Top K | 4 |
| Similarity Threshold | 0.80 |
| LLM Temperature | 0.1 |
| Embedding Dimensions | 768 |

### 5. Evaluation Methodology

Evaluasi dilakukan melalui lima pendekatan:

1. **RAG Answer Evaluation** — menguji kesesuaian perilaku jawaban dengan pertanyaan.
2. **Retrieval Quality Testing** — memeriksa apakah retriever menemukan chunk yang relevan.
3. **Retrieval Metrics** — mengukur Precision@K, Recall@K, dan Mean Reciprocal Rank.
4. **Answer Quality Evaluation** — menilai Answer Relevancy dan Faithfulness menggunakan LLM-as-a-Judge.
5. **Robustness Testing** — menguji variasi bahasa, typo, pertanyaan singkat, pertanyaan ambigu, pertanyaan di luar domain, dan prompt injection.

### 6. Evaluation Results

| Evaluation | Result |
|---|---:|
| RAG Answer Evaluation | 6/6 passed |
| Retrieval Quality Testing | 3/3 passed |
| Answer Relevancy | 1.00 |
| Faithfulness | 1.00 |
| Robustness Testing | 6/6 passed |

**Retrieval Metrics**

| Metric | Overall | Answerable Queries |
|---|---:|---:|
| Precision@3 | 0.2667 | 0.3333 |
| Recall@3 | Not calculated | 1.0000 |
| MRR | 0.6667 | 0.8333 |

### 7. Project Limitations

1. Dataset pengujian masih relatif kecil.
2. Precision@3 menunjukkan masih terdapat hasil retrieval yang kurang relevan.
3. Evaluasi Answer Relevancy dan Faithfulness menggunakan Gemini yang juga digunakan untuk menghasilkan jawaban.
4. Robustness evaluation masih menggunakan pemeriksaan berbasis frasa penolakan dan belum sepenuhnya mengevaluasi makna jawaban.
5. Ketahanan terhadap prompt injection belum diuji dengan variasi serangan yang luas.

### 8. Future Development

1. Menambah jumlah dokumen dan test cases.
2. Mengoptimalkan strategi retrieval.
3. Mengembangkan semantic evaluation.
4. Meningkatkan keamanan terhadap prompt injection.
5. Mengembangkan frontend untuk interaksi pengguna.
6. Menambahkan monitoring dan logging untuk penggunaan API.

### 9. Conclusion

Proyek ini mengimplementasikan sistem RAG yang mengintegrasikan PDF processing, embedding generation, vector search, dan LLM-based answer generation.

Evaluasi awal menunjukkan sistem mampu menjawab pertanyaan berdasarkan dokumen serta menangani beberapa variasi input pengguna.

Hasil pengujian juga menunjukkan peluang pengembangan, terutama pada peningkatan precision retrieval, perluasan dataset evaluasi, dan penguatan robustness testing.