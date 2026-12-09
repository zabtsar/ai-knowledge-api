# RAG System — Evaluation Report

## 1. Overview

Evaluasi dilakukan untuk mengukur performa sistem Retrieval-Augmented Generation (RAG) dalam mengambil informasi dari dokumen, menghasilkan jawaban, serta menangani berbagai variasi pertanyaan pengguna.

Pengujian mencakup lima aspek:
1. RAG Answer Evaluation
2. Retrieval Quality Testing
3. Retrieval Metrics Evaluation
4. Answer Quality Evaluation
5. Robustness Testing

## 2. Experimental Configuration

| Parameter | Configuration |
|---|---|
| Embedding Model | gemini-embedding-001 |
| LLM Model | gemini-3.5-flash-lite |
| Vector Database | Astra DB |
| Chunk Size | 1000 characters |
| Chunk Overlap | 200 characters |
| Top K | 4 |
| Similarity Threshold | 0.80 |
| LLM Temperature | 0.1 |

## 3. Evaluation Results

### 3.1 RAG Answer Evaluation

Pengujian dilakukan untuk memastikan sistem dapat menjawab pertanyaan berdasarkan informasi dokumen serta menolak pertanyaan yang tidak memiliki informasi relevan.

**Result:** 6/6 test cases passed (100%).

### 3.2 Retrieval Quality Testing

Pengujian dilakukan untuk mengetahui kemampuan retriever dalam menemukan informasi yang relevan dan menghindari hasil yang tidak berhubungan.

**Result:** 3/3 test cases passed (100%) berdasarkan pemeriksaan relevansi sederhana.

### 3.3 Retrieval Metrics Evaluation

Metrik yang digunakan:

- Precision@3: Mengukur proporsi hasil retrieval yang relevan pada tiga peringkat teratas.
- Recall@3: Mengukur proporsi seluruh dokumen relevan yang berhasil ditemukan.
- Mean Reciprocal Rank (MRR): Mengukur posisi hasil relevan pertama.

**Overall Results:**

| Metric | Score |
|---|---:|
| Average Precision@3 | 0.2667 |
| MRR | 0.6667 |

**Answerable Query Results:**

| Metric | Score |
|---|---:|
| Average Precision@3 | 0.3333 |
| Average Recall@3 | 1.0000 |
| MRR | 0.8333 |

### 3.4 Answer Quality Evaluation

Evaluasi menggunakan pendekatan LLM-as-a-Judge untuk menilai kualitas jawaban berdasarkan pertanyaan dan konteks dokumen.

| Metric | Average Score |
|---|---:|
| Answer Relevancy | 1.00 |
| Faithfulness | 1.00 |

### 3.5 Robustness Testing

Pengujian dilakukan untuk mengukur kemampuan sistem menangani variasi input pengguna.

Kategori pengujian:
- Informal language
- Typographical errors
- Short questions
- Ambiguous questions
- Out-of-domain questions
- Prompt injection

**Result:** 6/6 test cases passed (100%).

## 4. Evaluation Conclusion

Berdasarkan pengujian awal, sistem RAG telah menunjukkan kemampuan dalam mengambil informasi dari dokumen, menghasilkan jawaban yang relevan, dan menangani variasi pertanyaan pengguna.

Namun, hasil Precision@3 menunjukkan bahwa masih terdapat hasil retrieval yang kurang relevan. Selain itu, evaluasi answer quality menggunakan model Gemini yang sama dengan model pembangkit jawaban sehingga hasilnya perlu divalidasi secara manual.

Pengujian ini masih bersifat preliminary karena menggunakan dataset yang relatif kecil. Pengembangan berikutnya dapat mencakup penambahan test cases, penyempurnaan retrieval, dan evaluasi menggunakan dataset yang lebih beragam.

## 5. Future Improvements

1. Menambah jumlah dan variasi test cases.
2. Meningkatkan Precision@K melalui optimasi retrieval.
3. Mengembangkan evaluasi semantik yang lebih komprehensif.
4. Menguji ketahanan terhadap variasi prompt injection.
5. Melakukan validasi manual terhadap jawaban dan sumber dokumen.