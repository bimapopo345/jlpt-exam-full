# Contributing

Terima kasih atas minat Anda untuk berkontribusi pada **JLPT Exam Full**.

## Cara Berkontribusi

### 1. Laporkan Bug Data

Jika menemukan soal dengan data tidak lengkap:

1. Cek file JSON di `json/<level>/<YYYYMM>.json`
2. Catat `level`, `turn`, `section`, dan `q_no`
3. Buka issue dengan template:

```text
Level: N3
Turn: 201207
Section: moji_goi
q_no: 5
Masalah: teks opsi kosong
```

### 2. Tambah Ujian Baru

Jika menemukan ujian JLPT yang belum ada:

1. Jalankan pipeline scraping (lihat README)
2. Tambahkan ke `recon/exams_found.json`
3. Jalankan `tools/harvest_serial.py` lalu `tools/parse_exam.py`
4. Verifikasi `answer_coverage == 1.0`
5. Kirim pull request

### 3. Perbaiki Script

- Fork repository
- Buat branch: `git checkout -b fix/nama-perbaikan`
- Commit dengan pesan jelas
- Push dan buka pull request

## Standar Kode

- Python 3.10+
- Tidak ada dependensi eksternal (hanya stdlib)
- Semua script harus bisa dijalankan ulang (idempotent)
- Hormati rate limit sumber (jeda 1-2 detik antar request)

## Standar Data

Setiap file JSON ujian **wajib**:

- `answer_coverage == 1.0` (semua soal punya kunci)
- `total_questions` sesuai jumlah soal aktual
- Media ditandai `available: true/false` dengan benar

## Etika

Dataset ini untuk pembelajaran. Jangan:

- Menjual kembali konten soal
- Melakukan scraping agresif (memicu rate limit)
- Menghapus atribusi sumber

## Pertanyaan

Buka issue dengan label `question`.
