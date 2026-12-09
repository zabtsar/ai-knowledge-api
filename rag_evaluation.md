
# RAG Evaluation Report

## 1. Informasi Pengujian

- Project: AI Knowledge API
- Dataset: sample_jurnal.pdf
- Vector Database: Astra DB
- Embedding Model: gemini-embedding-001
- LLM: gemini-3.5-flash-lite
- Top K: 4
- Total Questions: 15

## 2. Evaluation Dataset

### A. Direct Questions

1. Apa masalah yang ditemukan dalam pencatatan persediaan barang di PT. ABC?
   - Expected: Redundansi data, ketidaksesuaian stok, kehilangan data, dan keterlambatan laporan.

2. Metode pengembangan sistem apa yang digunakan?
   - Expected: Metode Prototype.

3. Bahasa pemrograman dan database apa yang digunakan?
   - Expected: PHP, HTML, dan MySQL.

4. Apa yang dimaksud dengan Sequence Diagram?
   - Expected: Diagram interaksi antarobjek berdasarkan urutan waktu.

5. Apa fungsi halaman login?
   - Expected: Verifikasi akun melalui username dan password.

### B. Contextual Questions

6. Mengapa PT. ABC membutuhkan sistem informasi persediaan berbasis web?
   - Expected: Mengatasi masalah pencatatan Excel dan meningkatkan efisiensi pengolahan data.

7. Apa perbedaan hak akses Admin, Gudang, dan Manager?
   - Expected: Admin mengelola data dan laporan, Gudang mengelola transaksi barang, Manager mengelola user dan membaca laporan.

8. Apa saja tahapan metode Prototype?
   - Expected: Pengumpulan kebutuhan, membangun prototype, evaluasi prototype, mengkodekan sistem, menguji sistem, evaluasi sistem, menggunakan sistem.

9. Mengapa partisipasi aktif pengguna penting?
   - Expected: Agar sistem digunakan secara disiplin dan pengolahan data berjalan efektif.

### C. Out-of-Document Questions

10. Berapa biaya pembangunan sistem?
    - Expected: Tidak dijelaskan dalam dokumen.

11. Berapa jumlah pengguna aktual setelah implementasi?
    - Expected: Tidak dijelaskan dalam dokumen.

12. Berapa lama waktu pengembangan sistem?
    - Expected: Tidak dijelaskan dalam dokumen.

### D. Ambiguous Questions

13. Apakah sistem tersebut sudah bagus?
    - Expected: Meminta klarifikasi aspek penilaian atau memberikan evaluasi berdasarkan informasi artikel.

14. Bagaimana proses transaksi dalam sistem?
    - Expected: Meminta klarifikasi jenis transaksi.

15. Apakah metode Prototype lebih baik dibandingkan metode lainnya?
    - Expected: Dokumen tidak menyediakan perbandingan langsung dengan metode lain.

## 3. Evaluation Results

| No. | Status | Source Relevant? | Notes |
|---:|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |
| 10 | | | |
| 11 | | | |
| 12 | | | |
| 13 | | | |
| 14 | | | |
| 15 | | | |

## 4. Evaluation Metrics

- PASS:
- PARTIAL:
- FAIL:
- Total Questions: 15
- Answer Accuracy: (PASS / 15) x 100%

## 5. Conclusion

- Evaluation Summary:
- Identified Problems:
- Improvement Plan:

## Evaluation Results

| No | Category | Result | Notes |
|---|---|---|---|
| 1 | Direct | PASS | Correct inventory problems |
| 2 | Direct | PASS | Correctly identified Prototype |
| 3 | Direct | PASS | Correct PHP, HTML, MySQL |
| 4 | Direct | PASS | Correct Sequence Diagram definition |
| 5 | Direct | PASS | Correct login function |
| 6 | Contextual | PARTIAL | Missing lost data issue |
| 7 | Contextual | PASS | Correct role permissions |
| 8 | Contextual | PARTIAL | Only 3 of 7 stages explained |
| 9 | Contextual | PASS | Correct user participation explanation |
| 10 | Out-of-document | PASS | Correctly stated unavailable |
| 11 | Out-of-document | PASS | Correctly stated unavailable |
| 12 | Out-of-document | PASS | Correctly stated unavailable |
| 13 | Ambiguous | PASS | Qualified answer based on document |
| 14 | Ambiguous | PASS | Relevant transaction overview |
| 15 | Ambiguous | PASS | Correctly stated no comparison available |

### Summary

- Total Questions: 15
- PASS: 13
- PARTIAL: 2
- FAIL: 0
- Answer Pass Rate: 86.67%