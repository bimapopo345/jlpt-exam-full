# JLPT Exam Full — Dataset Soal Ujian JLPT N1–N5 (2010–2026)

Dataset **terstruktur JSON** berisi soal ujian **Japanese Language Proficiency Test (JLPT)** level **N1, N2, N3, N4, N5**, lengkap dengan:

- **文字・語彙 (Moji/Goi)** — Kanji reading, kanji writing, kosakata
- **文法・読解 (Bunpou/Dokkai)** — tata bahasa, susun kalimat, bacaan panjang
- **聴解 (Choukai)** — listening, transkrip, dan audio

Semua soal dilengkapi **opsi jawaban (1–4)**, **kunci jawaban**, **gambar** (untuk dokkai & choukai), **audio m4a**, **transkrip**, dan **terjemahan** bila tersedia di sumber.

> **Total: 109 ujian · 10.974 soal · 100% kunci jawaban terverifikasi**

---

## Daftar Isi

- [Fitur](#fitur)
- [Statistik Dataset](#statistik-dataset)
- [Struktur Repository](#struktur-repository)
- [Skema JSON](#skema-json)
- [Contoh Penggunaan](#contoh-penggunaan)
- [Cakupan Tahun & Level](#cakupan-tahun--level)
- [Sumber Data & Metode Scraping](#sumber-data--metode-scraping)
- [FAQ](#faq)
- [Lisensi & Disclaimer](#lisensi--disclaimer)

---

## Fitur

| Fitur | Keterangan |
|---|---|
| 📚 **10.974 soal** | Dari 109 ujian JLPT resmi (format ujian sebenarnya) |
| ✅ **Kunci jawaban 100%** | Setiap soal punya `answer` yang valid (1–4) |
| 🈶 **Furigana** | Kanji disertai bacaan dalam format `漢字(かんじ)` |
| 🖼️ **Gambar lokal** | 3.619 file gambar & audio tersimpan di `media/` |
| 🎧 **Audio listening** | File `.m4a` per soal choukai |
| 📝 **Transkrip** | Script percakapan listening |
| 🔤 **Terjemahan** | Terjemahan Vietnam/Inggris bila tersedia di sumber |
| 🗂️ **Kategori granular** | `kanji_reading`, `kanji_writing`, `goi`, `bunpou_fill`, `dokkai_passage`, `choukai`, dll |
| 🔢 **Terstruktur** | JSON per ujian, index per level, index global |

---

## Statistik Dataset

| Level | Ujian | Soal | Tahun |
|---|---:|---:|---|
| **N1** | 32 | 3.301 | 2010–2026 |
| **N2** | 32 | 3.334 | 2010–2026 |
| **N3** | 31 | 3.147 | 2010–2026 |
| **N4** | 10 | 876 | 2011–2026 |
| **N5** | 4 | 316 | 2011–2026 |
| **Total** | **109** | **10.974** | **2010–2026** |

### Distribusi Kategori Soal

| Kategori | Jumlah | Deskripsi |
|---|---:|---|
| `choukai` | 3.330 | Listening comprehension |
| `dokkai_passage` | 2.178 | Bacaan panjang |
| `goi` | 1.832 | Kosakata umum |
| `bunpou_fill` | 1.107 | Isi rumpang tata bahasa |
| `bunpou` | 600 | Tata bahasa umum |
| `kanji_reading` | 598 | Cara baca kanji |
| `goi_meaning` | 507 | Arti kosakata |
| `bunpou_ordering` | 620 | Susun kalimat (★) |
| `kanji_writing` | 347 | Penulisan kanji (表記) |

---

## Struktur Repository

```text
jlpt-exam-full/
├── README.md                  # Dokumentasi ini
├── SCHEMA.md                  # Skema JSON lengkap
├── LICENSE                    # Lisensi
├── CONTRIBUTING.md            # Panduan kontribusi
├── .gitignore
│
├── json/                      # ★ Dataset utama
│   ├── index.json             # Index global (semua level)
│   ├── n1/
│   │   ├── _index.json        # Index level N1
│   │   ├── 201007.json        # Ujian Juli 2010
│   │   ├── 201012.json        # Ujian Desember 2010
│   │   └── ... (34 file)
│   ├── n2/                    # 34 ujian
│   ├── n3/                    # 29 ujian
│   ├── n4/                    # 10 ujian
│   └── n5/                    # 4 ujian
│
├── media/                     # ✅ Gambar DI-COMMIT ke repo (117 MB)
│   ├── jlptn1img/             # 26 gambar N1
│   ├── jlptn2img/             # 38 gambar N2
│   ├── jlptn3img/             # 190 gambar N3
│   ├── jlptn4img/             # 205 gambar N4
│   ├── jlptn5img/             # 144 gambar N5
│   └── jlptnXaud/             # Audio: unduh dari Releases (lihat di bawah)
│
├── tools/                     # Script scraping & parsing
│   ├── login.py               # Login sesi
│   ├── bruteforce_turns.py    # Deteksi semua ujian tersedia
│   ├── harvest_serial.py      # Ambil HTML mentah per section
│   ├── parse_exam.py          # HTML -> JSON
│   ├── postprocess.py          # Kategorisasi + flag media
│   └── fetch_media.py         # Unduh gambar & audio
│
├── raw/                       # HTML mentah (tidak di-commit)
├── recon/                     # Data recon (tidak di-commit)
└── examples/                  # Contoh kode konsumsi dataset
```

---

## Skema JSON

Lihat **[SCHEMA.md](SCHEMA.md)** untuk dokumentasi lengkap.

### Ringkasan cepat

```jsonc
{
  "level": "N3",
  "turn": "201207",          // YYYYMM
  "year": 2012,
  "month": 7,
  "source": "https://testjlpt.com/en/jlpt-n3-test-201207/",
  "total_questions": 102,
  "answered": 102,
  "answer_coverage": 1.0,
  "category_counts": { "kanji_reading": 8, "goi": 13, ... },
  "media_missing": 0,
  "sections": [
    {
      "key": "moji_goi",
      "label_jp": "文字・語彙",
      "label_en": "Vocabulary",
      "count": 35,
      "mondai_groups": [ ... ],
      "questions": [
        {
          "q_no": 1,
          "mondai": "問題1",
          "mondai_title": "の言葉の読み方として最もよいものを...",
          "category": "kanji_reading",
          "stem": "スポーツで汗(あせ)をかいたので、シャワーをあびた。",
          "stem_translations": [],
          "passage": null,
          "options": [
            { "value": 1, "text": "あせ", "correct": true, "points": 1 },
            { "value": 2, "text": "ごみ", "correct": false, "points": 0 }
          ],
          "answer": 1,
          "images": [],
          "audio": [],
          "script": null
        }
      ]
    }
  ]
}
```

---

## Media: Gambar & Audio

**Semua media ada di dalam repo.** Tidak ada Git LFS, tidak ada Release asset, tidak ada langkah unduh tambahan — satu `git clone` sudah membawa JSON + gambar + audio sekaligus.

```bash
git clone https://github.com/bimapopo345/jlpt-exam-full.git
cd jlpt-exam-full
ls media/jlptn3img/20127N3dk7.38.1.jpg      # gambar
ls "media/jlptn3aud/u201207/JLPTN3-201207-MD1 (1).m4a"   # audio
```

| Jenis | Folder | File | Ukuran |
|---|---|---:|---:|
| Gambar | `media/jlptnXimg/` | 603 | 117 MB |
| Audio | `media/jlptnXaud/uYYYYMM/` | 3.709 | 2,28 GB |
| **Total** | `media/` | **4.312** | **2,4 GB** |

### Kenapa aman tanpa Git LFS

Batas GitHub adalah **100 MB per file**, bukan total repo. File audio terbesar di sini hanya **3,23 MB**, jadi 2,4 GB media masuk sebagai objek Git biasa. Git LFS tidak dipakai sama sekali — `.gitattributes` sengaja tidak ada agar `*.m4a` tidak dialihkan ke LFS.

> Catatan operasional: push awal sebesar 2,28 GB dalam satu request ditolak server (`RPC failed; HTTP 500`). Media di-commit bertahap per level (± 180–730 MB per push) agar berhasil.

### Memetakan audio ke soal

Setiap soal `聴解` menyimpan path lokalnya, jadi bot tidak perlu menebak nama file:

```json
{
  "q_no": 1,
  "audio": [
    {
      "id": "n311",
      "md": 1,
      "src": "https://testjlpt.com/wp-content/uploads/jlptn3aud/u201207/JLPTN3-201207-MD1%20(1).m4a",
      "local": "media/jlptn3aud/u201207/JLPTN3-201207-MD1 (1).m4a",
      "available": true
    }
  ]
}
```

```python
import json, os

exam = json.load(open('json/n3/201207.json', encoding='utf-8'))
for section in exam['sections']:
    for q in section['questions']:
        for a in q.get('audio', []):
            if a['available']:
                path = a['local']          # dipakai langsung oleh bot
                assert os.path.exists(path)
```

### Gambar kunci jawaban (kotae)

Sumber menyimpan dua gambar untuk sebagian soal dokkai: soal dan kunci bergambar. Keduanya terpisah dan keduanya tersedia lokal — `ShinN5D4dk32.jpg` (soal) dan `ShinN5D4dk32-kotae.jpg` (kunci). Nama berakhiran `-kotae` itu sendiri adalah penanda bahwa gambar berisi jawaban.

### Aset yang benar-benar hilang di sumber

3 file mengembalikan HTTP 404 dan tidak punya varian nama lain maupun salinan Wayback: 1 audio N2 202307 (`MD4 (11).m4a`) dan 2 gambar N5 shin4. Daftarnya di [`json/_missing_media.json`](json/_missing_media.json). Semua soal lain bertanda `available: true`.

---

## Contoh Penggunaan

### Python — muat semua soal N3

```python
import json, glob

for path in sorted(glob.glob('json/n3/*.json')):
    if path.endswith('_index.json'):
        continue
    exam = json.load(open(path, encoding='utf-8'))
    print(f"{exam['level']} {exam['year']}/{exam['month']:02d} — {exam['total_questions']} soal")

    for section in exam['sections']:
        for q in section['questions']:
            # q['stem'], q['options'], q['answer'], q['category']
            pass
```

### Python — ambil semua soal kanji reading

```python
import json, glob

kanji_questions = []
for path in glob.glob('json/*/*.json'):
    if path.endswith('_index.json'):
        continue
    exam = json.load(open(path, encoding='utf-8'))
    for section in exam['sections']:
        for q in section['questions']:
            if q['category'] == 'kanji_reading':
                kanji_questions.append(q)

print(f"{len(kanji_questions)} soal kanji reading")
```

### JavaScript — quiz bot komunitas

```javascript
import exam from './json/n3/201207.json' with { type: 'json' };

const allQuestions = exam.sections.flatMap(s => s.questions);
const q = allQuestions[Math.floor(Math.random() * allQuestions.length)];

console.log(q.stem);
q.options.forEach(o => console.log(`${o.value}. ${o.text}`));
console.log(`Jawaban: ${q.answer}`);
```

### Query JSON dengan jq

```bash
# Semua soal N1 tahun 2024
jq '.sections[].questions[]' json/n1/202407.json

# Hitung soal per kategori di semua level
jq -s '[.[] | .category_counts | to_entries[]] | group_by(.key)
       | map({category: .[0].key, total: (map(.value) | add)})' json/*/2*.json
```

---

## Cakupan Tahun & Level

| Tahun | Jul | Des | N1 | N2 | N3 | N4 | N5 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 2010 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2011 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2012 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2013 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2014 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2015 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2016 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2017 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2018 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2019 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2020 | ❌ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2021 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | – |
| 2022 | ✅ | ✅ | ✅ | ✅ | ✅ | – | – |
| 2023 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | – |
| 2024 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | – |
| 2025 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2026 | ✅ | – | ✅ | ✅ | ✅ | ✅ | – |

> JLPT resmi baru memakai format N1–N5 sejak **Juli 2010**. Ujian sebelum 2010 memakai format lama (1級–4級) dan tidak dipublikasikan dalam format ini oleh sumber. Cakupan dataset mengikuti ketersediaan aktual di sumber.

### Bukti: era 1999–2009 (format 1級–4級) tidak tersedia di sumber

Klaim "tidak ada ujian sebelum 2010" diuji lewat **lima kanal terpisah**, semuanya nihil. Semua probe dapat direproduksi dengan script di `tools/`.

| # | Kanal | Script | Metode | Hasil |
|---|---|---|---|---|
| 1 | Halaman index level | `tools/probe_legacy.py` | Ambil semua `<a href>` di `/en/jlpt-n{1..5}-exams/` | Hanya berisi turn `YYYYMM` ≥ 201007 + slug `shin`/`zet`. **0 tautan pra-2010** |
| 2 | Pagination index | `tools/enumerate_all.py` | Iterasi halaman `/en/jlpt-nX-exams/2/`, `/3/`, … sampai tidak ada tautan baru | N1: 32, N2: 32, N3: 31, N4: 19, N5: 12 — seluruhnya ≥ 2010 atau slug. **0 tambahan pra-2010** |
| 3 | Slug legacy | `tools/probe_legacy.py` | Uji `jlpt-1-exams`, `jlpt-2-exams`, `jlpt-3-exams`, `jlpt-4-exams`, `kyu-jlpt-exams`, `old-jlpt-exams`, `jlpt-old-exams`, `jlpt-exams`, `jlpt-level-exams` | **Semua HTTP 404** |
| 4 | Sitemap | `tools/probe_pre2010.py` | Parse `/wp-sitemap.xml` + seluruh sub-sitemap, cari URL `test-`/`jlpt-` | 0 URL ujian di sitemap (sitemap hanya memuat halaman statis) |
| 5 | Brute-force tanggal | `tools/probe_pre2010.py`, `tools/bruteforce_turns.py` | GET `/en/jlpt-n{1..5}-test-YYYYMM/` untuk 1999–2009 × {07,12} | **0 halaman valid** (`startExamBtn` tidak ditemukan) |

Brute-force pembanding untuk 2010–2026 dengan metode yang sama menghasilkan 109 ujian, jadi metode probe terbukti mampu mendeteksi ujian bila memang ada — nihilnya hasil 1999–2009 bukan artefak metode.

**Kesimpulan:** sumber tidak menyimpan ujian sebelum Juli 2010 dalam format N1–N5. Dataset tidak dapat memperluas ke 1999–2009 tanpa sumber lain di luar testjlpt.com.

### Tipe ujian di dataset

Field `exam_type` membedakan asal tiap ujian:

| `exam_type` | Jumlah | Contoh `title` | `date_known` |
|---|---:|---|---|
| `official_past_paper` | 109 | – (tanggal di `year`/`month`) | `true` |
| `mock` | 3 | 完全模試N4_1 | `false` |
| `textbook` | 14 | 新日本語N4_1 | `false` |

Ujian `mock` dan `textbook` adalah materi latihan terbitan (完全模試 / 新日本語), bukan kertas ujian resmi, dan sumber tidak menerbitkan tanggal untuknya — karena itu `year`/`month` bernilai `null` dengan `date_known: false` sebagai penanda eksplisit, bukan kegagalan parsing.

### Media yang benar-benar hilang di sumber

Dari 4.315 aset (3.710 audio, 737 gambar), **3 file mengembalikan HTTP 404** dan sudah diverifikasi tidak punya varian nama lain (`.mp3`, `kotae`, `MD1`, huruf besar) maupun salinan di Wayback Machine:

| File | Ujian | Keterangan |
|---|---|---|
| `jlptn2aud/u202307/JLPTN2-202307-MD4 (11).m4a` | N2 202307 | Audio soal 11; `MD4 (10)` dan `MD5 (1)` ada, `(11)` tidak |
| `jlptn5img/ShinN5D4dk32.jpg` | N5 shin4 | Gambar soal 32 (もんだい6) |
| `jlptn5img/ShinN5D4dk32-kotae.jpg` | N5 shin4 | Gambar kunci soal 32 |

Daftar lengkap ada di [`json/_missing_media.json`](json/_missing_media.json). Semua entri lain bertanda `available: true`.

> Catatan: sebagian URL audio di sumber memakai penamaan rusak `...-MDs (n).m4a` padahal file sebenarnya `...-MD1 (n).m4a`. Dataset menyimpan `src` asli apa adanya dan menambahkan `resolved_src` berisi URL yang benar-benar ada, sehingga jejak sumber tetap utuh.

---

## Sumber Data & Metode Scraping

Data diambil dari **[testjlpt.com](https://testjlpt.com)**, platform latihan JLPT yang menyediakan ujian format asli dengan penilaian otomatis.

### Arsitektur API (hasil reverse engineering)

Situs menggunakan WordPress dengan dua jalur data:

| Jalur | Endpoint | Fungsi |
|---|---|---|
| REST | `GET /wp-json/jlpt/v1/jlpt-top-show` | Papan peringkat (publik) |
| REST | `POST /wp-json/jlpt/v1/jlpt-result-save` | Simpan hasil (perlu auth) |
| REST | `POST /wp-json/jlpt/v1/jlpt-result-view` | Lihat hasil (perlu auth) |
| **AJAX** | `POST /wp-admin/admin-ajax.php` | **Sumber soal** |

**Action `jlptExamShow_New`** mengembalikan seluruh HTML soal:

```http
POST /wp-admin/admin-ajax.php
Content-Type: application/x-www-form-urlencoded
X-Requested-With: XMLHttpRequest

action=jlptExamShow_New
&_ajax_nonce=<nonce dari halaman ujian>
&examLevel=n3          # n1 | n2 | n3 | n4 | n5
&examTurn=201207       # YYYYMM
&examTypeObj=mg        # mg = 文字・語彙 | bp,dk = 文法・読解 | ck = 聴解
&lang=en
```

> ⚠️ Handler ini **wajib login** — tanpa sesi valid, server membalas `HTTP 400` dengan body `0`.

### Format opsi: 4 pilihan vs 3 pilihan

JLPT memakai **dua format opsi**, dan keduanya sudah benar di dataset:

| Format | Section | 問題 | Jumlah soal | Keterangan |
|---|---|---|---:|---|
| **4 pilihan (1–4)** | 文字・語彙, 文法・読解 | 問題1…問題14 | 11.025 | Format standar |
| **3 pilihan (1–3)** | 聴解 | 問題4 (即時応答), 問題5 (統合理解) | 1.556 | Format asli JLPT |

1.556 soal beropsi 3 itu **bukan cacat parsing** — 問題4 (即時応答 / immediate response) dan 問題5 (統合理解 / integrated understanding) memang hanya menyediakan tiga pilihan pada ujian JLPT sesungguhnya. Bot **wajib** membaca `len(options)` dan tidak mengasumsikan selalu 4.

```python
n = len(q['options'])          # 4 atau 3
print(f"{q['answer']} dari 1-{n}")   # tampilkan sesuai jumlah opsi nyata
```

### Kunci Jawaban

Kunci tertanam di atribut `data-point` pada setiap opsi:

| `data-point` | Arti |
|---|---|
| `0` | Salah |
| `1`, `2`, `3` | **Benar** (nilai >0 = benar; 2/3 muncul di soal urutan) |

### Pipeline

```bash
py tools/login.py              # 1. login sesi
py tools/bruteforce_turns.py   # 2. deteksi 109 ujian tersedia
py tools/harvest_serial.py     # 3. ambil HTML mentah (rate-limit aware)
py tools/parse_exam.py         # 4. HTML -> JSON
py tools/postprocess.py        # 5. kategori + flag media
py tools/fetch_media.py        # 6. unduh gambar & audio
```

---

## FAQ

**Q: Apakah ini soal JLPT asli?**
A: Ya, ini arsip soal ujian JLPT yang dipublikasikan ulang oleh testjlpt.com dalam format latihan interaktif.

**Q: Kenapa hanya 2010–2026?**
A: Format JLPT N1–N5 baru berlaku sejak Juli 2010. Sebelumnya memakai sistem 1級–4級 yang berbeda struktur.

**Q: Apakah audio listening termasuk?**
A: Ya, 3.619 file gambar & audio tersedia di `media/`. 65 file mengembalikan 404 dari server sumber dan ditandai `missing_media` di JSON.

**Q: Bisa dipakai untuk bot komunitas?**
A: Ya. Struktur JSON dirancang agar mudah dikonsumsi bot Discord/Telegram/WhatsApp. Lihat folder `examples/`.

**Q: Apakah ada furigana?**
A: Ya, kanji ditulis format `漢字(かんじ)` di field `stem` dan `options[].text`.

---

## Kategori Pencarian (SEO)

`JLPT N1 soal` · `JLPT N2 bank soal` · `JLPT N3 latihan` · `JLPT N4 listening` · `JLPT N5 kosakata` · `download soal JLPT PDF` · `kunci jawaban JLPT` · `JLPT 文字語彙 問題` · `JLPT 文法 読解` · `JLPT 聴解 audio` · `Japanese Language Proficiency Test dataset` · `JLPT exam JSON API` · `JLPT 過去問 データベース` · `JLPT mock test dataset` · `日本語能力試験 問題集` · `JLPT kanji reading practice` · `JLPT dokkai passage` · `JLPT choukai transcript`

---

## Lisensi & Disclaimer

- **Kode** (`tools/`, `examples/`): [MIT License](LICENSE)
- **Konten soal**: Hak cipta milik **Japan Foundation / JEES**. Dataset ini untuk **pembelajaran dan riset**, bukan untuk dijual kembali.

Jika Anda pemegang hak dan ingin konten dihapus, buka issue di repository ini.
