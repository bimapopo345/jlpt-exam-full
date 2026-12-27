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
| `bunpou_ordering` | 475 | Susun kalimat (★) |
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
├── media/                     # Gambar & audio (tidak di-commit, lihat .gitignore)
│   ├── jlptn1img/             # Gambar N1
│   ├── jlptn1aud/             # Audio N1
│   └── ...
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
