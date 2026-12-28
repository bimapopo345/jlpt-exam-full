# JLPT Exam Full — Dataset Soal Ujian JLPT N1–N5

Dataset **JSON terstruktur** berisi arsip soal **Japanese Language Proficiency Test (JLPT)** level **N1, N2, N3, N4, N5** — lengkap dengan teks soal, 3–4 pilihan jawaban, kunci jawaban, furigana, gambar, audio listening, transkrip, dan terjemahan.

Dirancang untuk **bot komunitas** (Discord / Telegram / WhatsApp), aplikasi kuis, situs belajar, maupun riset NLP Jepang.

```
126 ujian · 12.581 soal · 100% kunci jawaban · 4.312 media (2,4 GB) · semua di dalam repo
```

---

## Daftar Isi

1. [Quick Start (60 detik)](#1-quick-start-60-detik)
2. [Statistik Dataset](#2-statistik-dataset)
3. [Struktur Repository](#3-struktur-repository)
4. [Anatomi File JSON](#4-anatomi-file-json)
5. [Referensi Field Lengkap](#5-referensi-field-lengkap)
6. [Cookbook — Resep Siap Pakai](#6-cookbook--resep-siap-pakai)
7. [Filter & Pencarian](#7-filter--pencarian)
8. [Media: Gambar & Audio](#8-media-gambar--audio)
9. [Bangun Bot](#9-bangun-bot)
10. [Cakupan Tahun & Level](#10-cakupan-tahun--level)
11. [Sumber Data & Metode](#11-sumber-data--metode)
12. [FAQ](#12-faq)
13. [Lisensi & Disclaimer](#13-lisensi--disclaimer)

---

## 1. Quick Start (60 detik)

```bash
git clone https://github.com/bimapopo345/jlpt-exam-full.git
cd jlpt-exam-full
```

Buka satu ujian:

```bash
cat json/n3/201207.json | head -40
```

Atau langsung dari Python — tanpa dependency apa pun:

```python
import json

exam = json.load(open('json/n3/201207.json', encoding='utf-8'))
print(exam['level'], exam['year'], exam['month'], '->', exam['total_questions'], 'soal')

q = exam['sections'][0]['questions'][0]
print(q['stem'])                 # teks soal
for o in q['options']:           # pilihan jawaban
    print(o['value'], o['text'], '<-- BENAR' if o['correct'] else '')
print('kunci:', q['answer'])
```

Output:

```
N3 2012 7 -> 102 soal
スポーツで汗(あせ)をかいたので、シャワーをあびた。
1 あせ <-- BENAR
2 ごみ
3 よごれ
4 なみだ
kunci: 1
```

Selesai. JSON sudah bisa dipakai langsung — tidak ada server, tidak ada API key, tidak ada build step.

---

## 2. Statistik Dataset

### Per level

| Level | Ujian | Soal | Rentang tahun |
|---|---:|---:|---|
| **N1** | 32 | 3.301 | 2010–2026 |
| **N2** | 32 | 3.334 | 2010–2026 |
| **N3** | 31 | 3.147 | 2010–2026 |
| **N4** | 19 | 1.755 | 2011–2026 |
| **N5** | 12 | 1.044 | 2011–2025 |
| **Total** | **126** | **12.581** | **2010–2026** |

### Per section

| Section | `key` | Soal |
|---|---|---:|
| 文字・語彙 (Vocabulary) | `moji_goi` | 3.876 |
| 文法・読解 (Grammar & Reading) | `bunpou_dokkai` | 4.931 |
| 聴解 (Listening) | `choukai` | 3.774 |

### Per kategori

| `category` | Section | Jumlah | Deskripsi |
|---|---|---:|---|
| `choukai` | choukai | 3.774 | Listening comprehension |
| `dokkai_passage` | bunpou_dokkai | 2.699 | Bacaan panjang (semua blok `dkType`) |
| `goi` | moji_goi | 2.424 | Kosakata umum |
| `bunpou_fill` | bunpou_dokkai | 1.107 | Isi rumpang tata bahasa |
| `bunpou` | bunpou_dokkai | 505 | Tata bahasa umum |
| `bunpou_ordering` | bunpou_dokkai | 620 | Susun kalimat (★) |
| `kanji_reading` | moji_goi | 598 | Cara baca kanji (漢字読み) |
| `goi_meaning` | moji_goi | 507 | Arti / parafrase kosakata |
| `kanji_writing` | moji_goi | 347 | Penulisan kanji (表記) |

### Format jawaban

| Format | Jumlah soal | Keterangan |
|---|---:|---|
| 4 pilihan (1–4) | 11.025 | 文字・語彙, 文法・読解 |
| 3 pilihan (1–3) | 1.556 | 聴解 問題4 (即時応答) & 問題5 (統合理解) |

> **Penting untuk bot:** jumlah opsi **tidak selalu 4**. Selalu baca `len(q['options'])`.

### Tipe ujian

| `exam_type` | Jumlah | Arti |
|---|---:|---|
| `official_past_paper` | 109 | Kertas ujian JLPT resmi (Juli/Desember) |
| `textbook` | 14 | 新日本語 (materi buku teks) |
| `mock` | 3 | 完全模試 (mock test terbitan) |

### Media

| Jenis | File | Ukuran | Lokasi |
|---|---:|---:|---|
| Audio `.m4a` | 3.709 | 2,28 GB | `media/jlptnXaud/uYYYYMM/` |
| Gambar `.jpg` | 603 | 117 MB | `media/jlptnXimg/` |
| **Total** | **4.312** | **2,4 GB** | `media/` |

---

## 3. Struktur Repository

```text
jlpt-exam-full/
├── README.md                    # Dokumentasi ini
├── SCHEMA.md                    # Skema JSON (referensi tipe data)
├── CONTRIBUTING.md              # Panduan kontribusi
├── LICENSE                      # MIT + catatan hak cipta soal
├── package.json                 # Metadata npm
│
├── json/                        # ★ DATASET UTAMA
│   ├── index.json               # Index global semua level
│   ├── _missing_media.json      # 3 file yang 404 di sumber
│   ├── n1/
│   │   ├── _index.json          # Index level N1
│   │   ├── 201007.json          # ujian Juli 2010
│   │   ├── 201012.json          # ujian Desember 2010
│   │   └── … (32 file ujian)
│   ├── n2/  (32 ujian)
│   ├── n3/  (31 ujian)
│   ├── n4/  (19 ujian, termasuk shin1–8 & zet1–3)
│   └── n5/  (12 ujian, termasuk shin1–8)
│
├── media/                       # ★ MEDIA (ikut clone)
│   ├── jlptn1img/  (26 gambar)
│   ├── jlptn1aud/uYYYYMM/  (1.069 audio)
│   ├── jlptn2img/  (38)   jlptn2aud/ (954)
│   ├── jlptn3img/  (190)  jlptn3aud/ (866)
│   ├── jlptn4img/  (205)  jlptn4aud/ (532)
│   └── jlptn5img/  (144)  jlptn5aud/ (288)
│
├── tools/                       # Pipeline scraping (reproduksi)
│   ├── login.py                 # Login sesi testjlpt.com
│   ├── enumerate_all.py         # Enumerasi semua ujian dari index
│   ├── bruteforce_turns.py      # Probe turn YYYYMM
│   ├── harvest_serial.py        # Ambil HTML mentah per section
│   ├── harvest_special.py       # Ambil ujian slug (shin/zet)
│   ├── parse_exam.py            # HTML -> JSON
│   ├── postprocess.py           # Kategorisasi + flag media
│   ├── fetch_media.py           # Unduh gambar & audio
│   ├── audit.py                 # Audit kelengkapan dataset
│   ├── verify_fields.py         # Verifikasi field & kunci jawaban
│   └── probe_legacy.py          # Bukti tidak ada ujian pra-2010
│
├── raw/                         # HTML mentah (gitignored)
├── recon/                       # Data recon (gitignored)
└── dist/                        # Artefak build (gitignored)
```

### Penamaan file

| Pola | Arti | Contoh |
|---|---|---|
| `json/{level}/{YYYYMM}.json` | Ujian resmi | `json/n3/201207.json` = N3 Juli 2012 |
| `json/{level}/shin{n}.json` | Materi 新日本語 ke-n | `json/n4/shin1.json` |
| `json/{level}/zet{n}.json` | Mock 完全模試 ke-n | `json/n4/zet1.json` |
| `json/{level}/_index.json` | Ringkasan level | – |
| `json/index.json` | Ringkasan global | – |

---

## 4. Anatomi File JSON

Satu file = satu ujian (3 section, ±90–105 soal).

```jsonc
{
  "level": "N3",
  "turn": "201207",
  "year": 2012,
  "month": 7,
  "date_known": true,
  "exam_type": "official_past_paper",
  "source": "https://testjlpt.com/en/jlpt-n3-test-201207/",

  "total_questions": 102,
  "answered": 102,
  "answer_coverage": 1.0,
  "category_counts": { "kanji_reading": 8, "goi": 13, "…": 0 },
  "media_missing": 0,

  "sections": [
    {
      "key": "moji_goi",
      "label_jp": "文字・語彙",
      "label_en": "Vocabulary",
      "count": 35,
      "categories": { "kanji_reading": 8, "goi": 27 },
      "mondai_groups": [ … ],
      "questions": [
        {
          "q_no": 1,
          "mondai": "問題1",
          "mondai_title": "の言葉の読み方として最もよいものを、1・2・3・4から一つ選びなさい。",
          "subgroup": "moji_goi",
          "category": "kanji_reading",

          "stem": "スポーツで汗(あせ)をかいたので、シャワーをあびた。",
          "stem_translations": [],
          "passage": null,
          "passage_translations": [],

          "options": [
            { "value": 1, "text": "あせ", "translations": [], "correct": true,  "points": 1 },
            { "value": 2, "text": "ごみ", "translations": [], "correct": false, "points": 0 },
            { "value": 3, "text": "よごれ","translations": [], "correct": false, "points": 0 },
            { "value": 4, "text": "なみだ","translations": [], "correct": false, "points": 0 }
          ],

          "answer": 1,
          "images": [],
          "audio": [],
          "script": null,
          "script_translations": []
        }
      ]
    },
    { "key": "bunpou_dokkai", "…": "…" },
    { "key": "choukai", "…": "…" }
  ]
}
```

---

## 5. Referensi Field Lengkap

### 5.1 Tingkat dokumen ujian

| Field | Tipe | Nullable | Deskripsi |
|---|---|:--:|---|
| `level` | `string` | – | `"N1"` … `"N5"` |
| `turn` | `string` | – | Kode periode: `"YYYYMM"` untuk ujian resmi, atau slug `"shin1"` / `"zet1"` |
| `year` | `int` | ✅ | Tahun (2010–2026). `null` untuk ujian slug |
| `month` | `int` | ✅ | `7` atau `12`. `null` untuk ujian slug |
| `date_known` | `bool` | – | `false` menandai ujian tanpa tanggal terbit (bukan gagal parse) |
| `exam_type` | `string` | – | `official_past_paper` \| `textbook` \| `mock` |
| `title` | `string` | ✅ | Judul asli, mis. `"新日本語N4_1"` (hanya ujian slug) |
| `series` | `string` | ✅ | `"shin"` / `"zet"` (hanya ujian slug) |
| `series_no` | `int` | ✅ | Nomor seri (hanya ujian slug) |
| `source` | `string` | – | URL halaman asli |
| `total_questions` | `int` | – | Jumlah soal dalam ujian |
| `answered` | `int` | – | Soal yang punya kunci jawaban (= total) |
| `answer_coverage` | `float` | – | `answered / total_questions`, selalu `1.0` |
| `category_counts` | `object` | – | `{kategori: jumlah}` |
| `media_missing` | `int` | – | Jumlah media 404 untuk ujian ini (0 atau 2) |
| `sections` | `array` | – | Tepat 3 elemen |

### 5.2 Objek section

| Field | Tipe | Deskripsi |
|---|---|---|
| `key` | `string` | `moji_goi` \| `bunpou_dokkai` \| `choukai` |
| `label_jp` | `string` | `文字・語彙` \| `文法・読解` \| `聴解` |
| `label_en` | `string` | `Vocabulary` \| `Grammar & Reading` \| `Listening` |
| `count` | `int` | Jumlah soal section |
| `categories` | `object` | Distribusi kategori dalam section |
| `mondai_groups` | `array` | Soal dikelompokkan per `問題N` (untuk navigasi UI) |
| `questions` | `array` | Semua soal, urut sesuai urutan ujian |

### 5.3 Objek soal

| Field | Tipe | Nullable | Deskripsi |
|---|---|:--:|---|
| `q_id` | `string` | – | **ID unik dalam satu ujian** (`mg_1_1`, `bp_2_18`, `ck_4_11`), diambil dari atribut `name` grup radio di sumber. 12.581 soal terverifikasi unik, 0 duplikat |
| `q_no` | `int` | – | Nomor soal seperti tercetak di kertas. **Tidak unik di section `choukai`** (sumber memakai `1番` per 問題 sehingga nomor berulang) — gunakan `q_id` sebagai kunci |
| `mondai` | `string` | ✅ | `"問題1"` … `"問題14"` |
| `mondai_title` | `string` | – | Instruksi 問題 (teks lengkap) |
| `subgroup` | `string` | ✅ | `moji_goi` \| `bunpou` \| `dokkai` \| `choukai` |
| `category` | `string` | – | Kategori granular (lihat tabel §2) |
| `stem` | `string` | – | Teks soal, furigana format `漢字(かんじ)` |
| `stem_translations` | `array<string>` | – | Terjemahan soal (bila ada di sumber) |
| `passage` | `string` | ✅ | Teks bacaan untuk soal dokkai, sudah dipisahkan dari `stem`. Terisi pada **2.149 soal**; `null` pada 20 soal dokkai lain karena bacaannya berupa gambar dan sudah terwakili di `images` |
| `passage_translations` | `array<string>` | – | Terjemahan bacaan |
| `options` | `array` | – | 3 atau 4 opsi |
| `answer` | `int` | ✅ | Nomor opsi benar (1–4). `null` bila tak ada opsi |
| `images` | `array` | – | Gambar terkait soal |
| `audio` | `array` | – | Audio listening |
| `script` | `string` | ✅ | Transkrip percakapan (choukai) |
| `script_translations` | `array<string>` | – | Terjemahan transkrip |
| `missing_media` | `int` | ✅ | Hanya ada jika ada media gagal unduh |

### 5.4 Objek opsi

| Field | Tipe | Deskripsi |
|---|---|---|
| `value` | `int` | Nomor opsi (`1`–`4`, atau `1`–`3` untuk 問題4/5) |
| `text` | `string` | Teks opsi (dengan furigana) |
| `translations` | `array<string>` | Terjemahan opsi |
| `correct` | `bool` | `true` = jawaban benar |
| `points` | `int` | Nilai mentah sumber: `0` salah; `1/2/3` benar |

> `answer` dan `correct` selalu konsisten (0 mismatch di 12.581 soal). `points` berguna untuk soal urutan (★) yang nilainya 2 atau 3.

### 5.5 Objek gambar

| Field | Tipe | Deskripsi |
|---|---|---|
| `url` | `string` | URL asli di sumber |
| `local` | `string` | Path lokal relatif, mis. `media/jlptn3img/20127N3dk7.38.1.jpg` |
| `available` | `bool` | `true` = file ada di repo |

### 5.6 Objek audio

| Field | Tipe | Nullable | Deskripsi |
|---|---|:--:|---|
| `id` | `string` | ✅ | ID elemen audio di sumber |
| `md` | `int` | ✅ | Nomor bagian (MD1, MD2, …) |
| `question` | `int` | ✅ | Nomor soal audio |
| `src` | `string` | – | URL asli (apa adanya, termasuk bila penamaannya rusak) |
| `resolved_src` | `string` | ✅ | URL yang benar-benar ada, bila `src` rusak (`MDs` → `MD1`) |
| `local` | `string` | – | Path lokal relatif |
| `available` | `bool` | – | `true` = file ada di repo |

### 5.7 Format teks

**Furigana** — kanji diikuti bacaan dalam tanda kurung:

```
今日(きょう)がレポートのしめ切(き)り日(び)だった
```

**Rumpang** — spasi lebar `　` (U+3000) di dalam `stem`:

```
わたしに（ とって ）、今(いま)一番(いちばん)大切(たいせつ)なものは…
```

**Soal urutan (★)** — `★` menandai posisi yang harus diisi:

```
友だちからの メールが来るまで 今日がレポートのしめ切り日だった ★ ★ということを すっかり忘れていた。
```

---

## 6. Cookbook — Resep Siap Pakai

### 6.1 Muat semua ujian satu level

```python
import json, glob, os

def load_level(level: str):
    """level: 'n1'..'n5'"""
    for path in sorted(glob.glob(f'json/{level}/*.json')):
        if os.path.basename(path).startswith('_'):
            continue
        yield json.load(open(path, encoding='utf-8'))

for exam in load_level('n3'):
    print(f"{exam['turn']}  {exam['total_questions']:3d} soal  {exam['exam_type']}")
```

### 6.2 Flatten semua soal jadi satu list

```python
import json, glob, os

def all_questions(levels=('n1','n2','n3','n4','n5')):
    for lv in levels:
        for path in sorted(glob.glob(f'json/{lv}/*.json')):
            if os.path.basename(path).startswith('_'):
                continue
            exam = json.load(open(path, encoding='utf-8'))
            for section in exam['sections']:
                for q in section['questions']:
                    q['_level'] = exam['level']
                    q['_turn'] = exam['turn']
                    q['_section'] = section['key']
                    yield q

qs = list(all_questions())
print(len(qs), 'soal total')     # 12581
```

### 6.3 Ambil satu soal acak (untuk kuis)

```python
import json, glob, random

paths = [p for p in glob.glob('json/*/*.json') if not p.split('\\')[-1].startswith('_')]
exam = json.load(open(random.choice(paths), encoding='utf-8'))
q = random.choice(random.choice(exam['sections'])['questions'])

print(f"[{exam['level']} {exam['turn']}] {q['mondai']}")
print(q['stem'])
for o in q['options']:
    print(f"  {o['value']}. {o['text']}")
print('Jawaban:', q['answer'])
```

### 6.4 Ambil semua soal satu kategori

```python
import json, glob

def by_category(cat: str):
    out = []
    for path in glob.glob('json/*/*.json'):
        if path.split('\\')[-1].startswith('_'):
            continue
        exam = json.load(open(path, encoding='utf-8'))
        for s in exam['sections']:
            for q in s['questions']:
                if q['category'] == cat:
                    out.append(q)
    return out

kanji = by_category('kanji_reading')
print(len(kanji), 'soal kanji reading')     # 598
```

### 6.5 Render soal ke teks (tanpa furigana)

Furigana berguna untuk pelajar, tapi berisik untuk tampilan sederhana:

```python
import re

def strip_furigana(text: str) -> str:
    """'汗(あせ)' -> '汗'"""
    return re.sub(r'\([ぁ-んァ-ヴー]+\)', '', text)

print(strip_furigana('スポーツで汗(あせ)をかいたので、シャワーをあびた。'))
# スポーツで汗をかいたので、シャワーをあびた。
```

### 6.6 Ambil bacaan + soal dokkai berpasangan

```python
import json, glob

for path in glob.glob('json/n2/*.json'):
    exam = json.load(open(path, encoding='utf-8'))
    for s in exam['sections']:
        if s['key'] != 'bunpou_dokkai':
            continue
        for q in s['questions']:
            if q['passage']:
                print('=== PASSAGE ===')
                print(q['passage'][:300])
                print('=== SOAL ===')
                print(q['stem'])
                print('opsi:', [o['text'] for o in q['options']], '->', q['answer'])
                break
```

### 6.7 Buat sesi ujian lengkap dengan timer

```python
import json

exam = json.load(open('json/n3/201207.json', encoding='utf-8'))

def start_exam(exam):
    """Kembalikan struktur sesi tanpa membocorkan kunci jawaban."""
    session = {'level': exam['level'], 'turn': exam['turn'], 'sections': []}
    for s in exam['sections']:
        questions = []
        for q in s['questions']:
            questions.append({
                'q_id': q['q_id'],
                'q_no': q['q_no'],
                'stem': q['stem'],
                'passage': q['passage'],
                'options': [{'value': o['value'], 'text': o['text']} for o in q['options']],
                'images': q.get('images', []),
                'audio': q.get('audio', []),
            })
        session['sections'].append({
            'key': s['key'], 'label': s['label_en'],
            'count': s['count'], 'questions': questions,
        })
    return session

def grade(exam, answers):
    """answers: {'moji_goi': {'mg_1_1': 2, 'mg_1_2': 4, ...}, ...} -> skor.

    Kunci jawaban HARUS di-key dengan q_id, bukan q_no: q_no berulang di section
    choukai (28 soal hanya 9 nomor unik), sehingga keying pakai q_no membuat
    choukai hanya terhitung ~50%.
    """
    result = {}
    for s in exam['sections']:
        picked = answers.get(s['key'], {})
        correct = sum(1 for q in s['questions'] if picked.get(q['q_id']) == q['answer'])
        result[s['key']] = {'correct': correct, 'total': s['count'],
                            'percent': round(100 * correct / s['count'], 1)}
    return result

print(start_exam(exam)['sections'][0]['questions'][0])
# {'q_id': 'mg_1_1', 'q_no': 1, 'stem': '...', 'options': [...], ...}
```

### 6.8 Cari soal berdasarkan kata

```python
import json, glob

def search(word: str, level: str = None):
    pattern = f'json/{level}/*.json' if level else 'json/*/*.json'
    hits = []
    for path in glob.glob(pattern):
        if path.split('\\')[-1].startswith('_'):
            continue
        exam = json.load(open(path, encoding='utf-8'))
        for s in exam['sections']:
            for q in s['questions']:
                if word in q['stem'] or word in (q['passage'] or ''):
                    hits.append((exam['level'], exam['turn'], q['mondai'], q['q_no']))
    return hits

print(search('漢字', 'n3')[:5])
```

### 6.9 Bonus: buat file kuis Anki (TSV)

```python
import json, glob, csv

with open('jlpt_quiz.tsv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['Front', 'Back', 'Tags'])
    for path in glob.glob('json/n5/*.json'):
        if path.split('\\')[-1].startswith('_'):
            continue
        exam = json.load(open(path, encoding='utf-8'))
        for s in exam['sections']:
            for q in s['questions']:
                front = q['stem'] + '<br>' + ' / '.join(o['text'] for o in q['options'])
                back = next(o['text'] for o in q['options'] if o['correct'])
                w.writerow([front, back, f"jlpt N5 {q['category']}"])
```

### 6.10 JavaScript / Node.js

```javascript
import fs from 'node:fs';
import path from 'node:path';

const exam = JSON.parse(
  fs.readFileSync(path.join('json', 'n3', '201207.json'), 'utf8')
);

const questions = exam.sections.flatMap(s =>
  s.questions.map(q => ({ ...q, section: s.key }))
);

const q = questions[Math.floor(Math.random() * questions.length)];

console.log(`${q.mondai} (${q.category})`);
console.log(q.stem);
q.options.forEach(o => console.log(`  ${o.value}. ${o.text}`));
console.log(`Jawaban: ${q.answer} dari ${q.options.length} pilihan`);
```

### 6.11 Bash + jq

```bash
# daftar semua ujian N1
jq -r '.turns | to_entries[] | "\(.key)  \(.value.questions) soal"' json/n1/_index.json

# semua stem soal kanji_reading di N3 201207
jq -r '.sections[].questions[] | select(.category=="kanji_reading") | .stem' json/n3/201207.json

# total soal per kategori di seluruh dataset
jq -s '[.[] | select(.sections) | .category_counts | to_entries[]]
       | group_by(.key)
       | map({category: .[0].key, total: (map(.value) | add)})
       | sort_by(-.total)' json/*/2*.json json/*/shin*.json json/*/zet*.json

# cek integritas: semua ujian harus answer_coverage == 1
jq -s '[.[] | select(.answer_coverage != null) | select(.answer_coverage != 1)] | length' \
   json/*/*.json
```

### 6.12 Hitung progres belajar sendiri

```python
import json, os

PROGRESS = 'progress.json'

def load_progress():
    return json.load(open(PROGRESS, encoding='utf-8')) if os.path.exists(PROGRESS) else {}

def save_answer(level, turn, section, q_id, picked):
    """q_id, bukan q_no: q_no berulang di section choukai."""
    p = load_progress()
    p.setdefault(level, {}).setdefault(turn, {}).setdefault(section, {})[q_id] = picked
    json.dump(p, open(PROGRESS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def score(level, turn):
    p = load_progress().get(level, {}).get(turn, {})
    exam = json.load(open(f'json/{level}/{turn}.json', encoding='utf-8'))
    out = {}
    for s in exam['sections']:
        picked = p.get(s['key'], {})
        ok = sum(1 for q in s['questions'] if picked.get(q['q_id']) == q['answer'])
        out[s['key']] = f'{ok}/{s["count"]}'
    return out

# contoh pemakaian (jawaban ck_1_1 pada N3 201207 adalah 4)
save_answer('n3', '201207', 'choukai', 'ck_1_1', 4)
print(score('n3', '201207'))    # {'moji_goi': '0/35', 'bunpou_dokkai': '0/39', 'choukai': '1/28'}
```

---

## 7. Filter & Pencarian

### 7.1 Level & tahun

```python
import json, glob

def exams_between(year_from: int, year_to: int, level: str = None):
    pattern = f'json/{level}/*.json' if level else 'json/*/*.json'
    for path in glob.glob(pattern):
        if path.split('\\')[-1].startswith('_'):
            continue
        e = json.load(open(path, encoding='utf-8'))
        if e['year'] and year_from <= e['year'] <= year_to:
            yield e
```

### 7.2 Hanya ujian resmi (bukan materi buku)

```python
import json, glob

official = []
for path in glob.glob('json/*/*.json'):
    if path.split('\\')[-1].startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    if e['exam_type'] == 'official_past_paper':
        official.append(e)

print(len(official), 'kertas ujian resmi')   # 109
```

### 7.3 Soal bergambar / ber-audio saja

```python
import json, glob

def with_media(kind='image', available_only=True):
    out = []
    for path in glob.glob('json/*/*.json'):
        if path.split('\\')[-1].startswith('_'):
            continue
        e = json.load(open(path, encoding='utf-8'))
        for s in e['sections']:
            for q in s['questions']:
                items = q['images'] if kind == 'image' else q['audio']
                if items and (not available_only or all(i['available'] for i in items)):
                    out.append((e['level'], e['turn'], s['key'], q))
    return out

print(len(with_media('image')), 'soal bergambar')   # 626
print(len(with_media('audio')), 'soal ber-audio')   # 3710
```

### 7.4 Soal 3 pilihan saja (即時応答)

```python
import json, glob

three = []
for path in glob.glob('json/*/*.json'):
    if path.split('\\')[-1].startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            if len(q['options']) == 3:
                three.append(q)
print(len(three))   # 1556
```

### 7.5 Level kesulitan berbasis kanji

Untuk memilih soal sesuai kemampuan pembaca:

```python
import json, glob, re

def kanji_ratio(text: str) -> float:
    """Perkiraan kepadatan kanji; makin tinggi makin sulit."""
    text = re.sub(r'\([ぁ-んァ-ヴー]+\)', '', text or '')
    if not text:
        return 0.0
    kanji = len(re.findall(r'[一-龥]', text))
    return kanji / len(text)

# ambil 20 soal N1 dengan kepadatan kanji tertinggi
rows = []
for path in glob.glob('json/n1/*.json'):
    if path.split('\\')[-1].startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            rows.append((kanji_ratio(q['stem'] + (q['passage'] or '')), q['stem']))

for ratio, stem in sorted(rows, reverse=True)[:20]:
    print(f'{ratio:.2f}  {stem[:60]}')
```

---

## 8. Media: Gambar & Audio

**Semua media ada di dalam repo.** Tidak ada Git LFS, tidak ada Release asset, tidak ada unduhan terpisah — satu `git clone` sudah membawa JSON + gambar + audio.

```bash
ls media/jlptn3img/20127N3dk7.38.1.jpg                    # gambar
ls "media/jlptn3aud/u201207/JLPTN3-201207-MD1 (1).m4a"    # audio
```

### 8.1 Kenapa aman tanpa Git LFS

Batas GitHub adalah **100 MB per file**, bukan total repo. File media terbesar di sini hanya **3,23 MB**, jadi 2,4 GB media masuk sebagai objek Git biasa. `.gitattributes` sengaja tidak ada supaya `*.m4a` tidak dialihkan ke LFS.

> Catatan operasional: push awal 2,28 GB dalam satu request ditolak server (`RPC failed; HTTP 500`). Media di-commit bertahap per level (± 180–730 MB per push).

### 8.2 Memetakan audio ke soal

```json
{
  "q_no": 1,
  "audio": [
    {
      "id": "n311",
      "md": 1,
      "question": 1,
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
for s in exam['sections']:
    for q in s['questions']:
        for a in q.get('audio', []):
            if a['available']:
                print(q['q_no'], '->', a['local'])
                assert os.path.exists(a['local'])
```

### 8.3 Format audio

| Aspek | Nilai |
|---|---|
| Container | MP4 / M4A (`ftypM4A`) |
| Codec | AAC (encode Lavc59) |
| Ekstensi | `.m4a` |
| Rata-rata ukuran | ~615 KB |
| Terbesar | 3,23 MB (audit `JLPTN2-202412-MD5`) |

Contoh memutar di Python:

```python
# pip install playsound3  (atau pakai ffplay/pafy)
from playsound3 import playsound
playsound('media/jlptn1aud/u201007/JLPTN1-201007-MD1 (1).m4a')
```

### 8.4 Gambar kunci jawaban (`kotae`)

Sebagian soal dokkai punya dua gambar: soal dan kunci bergambar. Nama berakhiran `-kotae` menandai gambar kunci:

```text
media/jlptn5img/ShinN5D4dk32.jpg         # soal
media/jlptn5img/ShinN5D4dk32-kotae.jpg   # kunci
```

### 8.5 Konversi audio untuk Discord/Telegram

Discord membatasi ukuran lampiran; konversi ke Opus kecil jika perlu:

```bash
# butuh ffmpeg
for f in media/jlptn3aud/u201207/*.m4a; do
  ffmpeg -y -i "$f" -c:a libopus -b:a 32k "${f%.m4a}.ogg"
done
```

### 8.6 Aset yang benar-benar hilang di sumber

3 file mengembalikan HTTP 404 dan tidak punya varian nama lain maupun salinan Wayback:

| File | Ujian | Keterangan |
|---|---|---|
| `jlptn2aud/u202307/JLPTN2-202307-MD4 (11).m4a` | N2 202307 | Audio soal 11; `MD4 (10)` & `MD5 (1)` ada, `(11)` tidak |
| `jlptn5img/ShinN5D4dk32.jpg` | N5 shin4 | Gambar soal 32 (もんだい6) |
| `jlptn5img/ShinN5D4dk32-kotae.jpg` | N5 shin4 | Gambar kunci soal 32 |

Daftarnya di [`json/_missing_media.json`](json/_missing_media.json). Semua soal lain `available: true`.

> Sebagian URL audio di sumber memakai penamaan rusak `...-MDs (n).m4a` padahal file sebenarnya `...-MD1 (n).m4a`. Dataset menyimpan `src` asli apa adanya dan menambahkan `resolved_src`, sehingga jejak sumber tetap utuh.

---

## 9. Bangun Bot

Semua contoh di bagian ini memakai **`examples/jlpt_api.py`** — helper ~200 baris tanpa dependency, yang sudah menangani pemilihan soal, filter, dan pengambilan media.

```python
import sys; sys.path.insert(0, 'examples')
from jlpt_api import (list_exams, pick_questions, to_quiz,
                      render_text, check, stats)
```

### 9.1 Fungsi yang tersedia

| Fungsi | Kegunaan |
|---|---|
| `list_exams(level=None, exam_type=None)` | Daftar ujian: level, turn, tahun, tipe, jumlah soal |
| `pick_questions(count, level, section, category, need_audio, need_image, exam_type, seed, unique_exams)` | Ambil N soal acak sesuai filter |
| `to_quiz(q, reveal=False)` | Payload siap kirim; kunci **disembunyikan** kecuali `reveal=True` |
| `render_text(q)` | Render soal jadi teks (untuk chat) |
| `check(q, picked)` | `True` bila jawaban benar |
| `stats()` | Ringkasan ketersediaan media per level |

```python
# 3 soal acak N3
qs = pick_questions(count=3, level='n3')

# 5 soal listening yang audionya tersedia lokal
qs = pick_questions(count=5, section='choukai', need_audio=True)

# 2 soal kanji reading N1 dari kertas ujian resmi saja
qs = pick_questions(count=2, level='n1', category='kanji_reading',
                    exam_type='official_past_paper')

# hasil selalu sama untuk seed yang sama (berguna untuk unit test bot)
qs = pick_questions(count=5, level='n4', seed=123)
```

### 9.2 Perilaku acak (sudah diuji)

Semua klaim di tabel ini berasal dari `examples/test_random.py` (13 kelompok uji, semuanya lulus). Jalankan sendiri dengan:

```bash
py examples/test_random.py      # 13 kelompok uji acak
py examples/test_jlpt_api.py    # smoke test API bot
```

| Skenario | Cara memanggil | Perilaku terverifikasi |
|---|---|---|
| Acak satu level | `pick_questions(count=10, level='n3')` | 100% soal N3, tidak pernah bocor ke level lain |
| Acak semua level | `pick_questions(count=10)` | 5 level terjangkau; 40 undian → 40 soal berbeda |
| Jumlah soal | `count=1 / 3 / 7 / 25 / 50` | jumlah yang dikembalikan persis sama dengan permintaan |
| Permintaan melebihi pool | `count=99999, level='n3'` | dikembalikan sebesar pool (3.147), tidak error |
| Count besar (fallback) | `count=500 / 1000` | penuh tanpa duplikat: N5 500 & 1000, N1 1000, N4 500 — semua `_uid` unik |
| Fallback pakai semua kertas dulu | `count=1000, level='n5'` | 12 kertas N5 terpakai semuanya sebelum mengulang kertas |
| Fallback menyebar rata | `count=500, level='n5'` | maks 51 soal/kertas, rata-rata 41,7 pada 12 kertas (tidak menumpuk) |
| Sebar antar kertas | `unique_exams=True` (default) | satu soal per kertas ujian, seluas mungkin |
| Sebar + filter bagian | `section='moji_goi' \| 'bunpou_dokkai' \| 'choukai'` | tetap 1 soal/kertas: 20 soal dari 20 kertas berbeda (pool 31 kertas N3) |
| Sebar + filter kategori | `category='kanji_reading'` dst. | tetap 1 soal/kertas: 20 soal dari 20 kertas (N1 kanji_reading, dokkai_passage, goi_meaning, bunpou_ordering) |
| Sebar + dua filter | `level='n2', section='choukai', category='choukai'` | 20 soal dari 20 kertas, kedua filter tetap terkunci |
| Boleh satu kertas | `unique_exams=False` | acak murni dari seluruh pool, tetap tanpa duplikat |
| Deterministik | `seed=123` | dua panggilan dengan seed sama → hasil identik |
| Acak per bagian | `section='moji_goi' \| 'bunpou_dokkai' \| 'choukai'` | section terkunci tepat |
| Acak per kategori | `category='kanji_reading'` dst. | kategori terkunci tepat |
| Acak per tipe ujian | `exam_type='official_past_paper'` | hanya kertas resmi, tanpa textbook/mock |
| Wajib ada audio | `need_audio=True` | semua soal punya file audio yang benar-benar ada di disk |
| Wajib ada gambar | `need_image=True` | semua soal punya file gambar yang ada di disk |

> **Kenapa ada `unique_exams`?** `q_id` hanya unik di dalam satu kertas ujian (`mg_1_1` ada di setiap ujian), jadi kunci global memakai `_uid` = `level:turn:q_id`, mis. `n2:201207:mg_1_1`. Mode default menyebar satu soal per kertas agar satu sesi kuis tidak didominasi satu ujian; kalau butuh 50 soal dari 32 kertas N2, sisa 18 soal diambil dari kertas yang sudah terpakai.

### 9.3 Ketersediaan media (terverifikasi)

| Level | Soal | Audio tersedia | Gambar tersedia | Punya `passage` |
|---|---:|---:|---:|---:|
| N1 | 3.301 | 1.069 / 1.069 | 37 / 37 | 767 |
| N2 | 3.334 | 954 / 955 | 59 / 59 | 649 |
| N3 | 3.147 | 866 / 866 | 240 / 240 | 493 |
| N4 | 1.755 | 532 / 532 | 233 / 233 | 172 |
| N5 | 1.044 | 288 / 288 | 166 / 168 | 68 |
| **Total** | **12.581** | **3.709 / 3.710** | **735 / 737** | **2.149** |

Hanya **3 aset** yang hilang di server sumber (lihat §8.6). Semua soal lain bertanda `available: true`, jadi bot aman memanggil `need_audio=True` / `need_image=True` — filter itu otomatis membuang soal yang medianya tidak ada.

### 9.4 Discord — slash command

```python
# pip install discord.py
import os, sys, discord
from discord import app_commands

sys.path.insert(0, 'examples')
from jlpt_api import pick_questions, to_quiz, check

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

# state sederhana: pesan_id -> jawaban
PENDING = {}

LEVELS = [
    app_commands.Choice(name='N1', value='n1'),
    app_commands.Choice(name='N2', value='n2'),
    app_commands.Choice(name='N3', value='n3'),
    app_commands.Choice(name='N4', value='n4'),
    app_commands.Choice(name='N5', value='n5'),
]

SECTIONS = [
    app_commands.Choice(name='Semua', value='all'),
    app_commands.Choice(name='文字・語彙 (kosakata)', value='moji_goi'),
    app_commands.Choice(name='文法・読解 (tata bahasa & bacaan)', value='bunpou_dokkai'),
    app_commands.Choice(name='聴解 (listening)', value='choukai'),
]


@client.event
async def on_ready():
    await tree.sync()
    print('bot siap:', client.user)


@tree.command(name='quiz', description='Soal JLPT acak')
@app_commands.describe(level='Level JLPT', jumlah='Berapa soal (1-25)',
                       bagian='Bagian ujian', audio='Sertakan audio')
@app_commands.choices(level=LEVELS, bagian=SECTIONS)
async def quiz(interaction: discord.Interaction,
               level: app_commands.Choice[str] = None,
               jumlah: int = 1,
               bagian: app_commands.Choice[str] = None,
               audio: bool = False):
    await interaction.response.defer(thinking=True)

    jumlah = max(1, min(jumlah, 25))
    section = None if (not bagian or bagian.value == 'all') else bagian.value
    lvl = level.value if level else None

    try:
        qs = pick_questions(count=jumlah, level=lvl, section=section,
                            need_audio=audio)
    except LookupError:
        await interaction.followup.send('Tidak ada soal yang cocok dengan filter itu.')
        return

    for q in qs:
        payload = to_quiz(q)                    # kunci tidak ikut terkirim
        PENDING[str(interaction.id) + q['id']] = q['answer']

        lines = [f"**{payload['level'].upper()} {payload['turn']} — {payload['section']}**",
                 f"`{payload['mondai']}` {payload['mondai_title'] or ''}", '']
        if payload['passage']:
            lines += [payload['passage'][:1200], '']
        lines += [payload['stem'], '']
        lines += [f"**{o['value']}.** {o['text']}" for o in payload['options']]
        lines += ['', f"Jawab 1-{payload['option_count']}"]

        files = []
        for path in payload['audio'] + payload['images']:
            if os.path.exists(path):
                files.append(discord.File(path))

        await interaction.followup.send('\n'.join(lines)[:1990], files=files)

        if payload['script']:
            await interaction.followup.send(f"||**Transkrip:** {payload['script'][:1500]}||")


@tree.command(name='info', description='Statistik dataset')
async def info(interaction: discord.Interaction):
    s = stats()
    lines = ['**JLPT Exam Full**', '']
    for lv, r in s.items():
        lines.append(f"`{lv.upper()}` {r['questions']} soal · "
                     f"audio {r['audio_ok']}/{r['audio']} · "
                     f"gambar {r['images_ok']}/{r['images']}")
    await interaction.response.send_message('\n'.join(lines))


client.run(os.environ['DISCORD_TOKEN'])
```

> Untuk jawaban yang dinilai otomatis, kirim soal satu per satu dan simpan `PENDING[message_id] = q['answer']`, lalu bandingkan pada `on_message`.

### 9.5 Telegram (Node.js, Telegraf)

```javascript
// npm i telegraf
import { Telegraf, Input } from 'telegraf';
import fs from 'node:fs';
import path from 'node:path';

const bot = new Telegraf(process.env.BOT_TOKEN);
const LEVELS = ['n1', 'n2', 'n3', 'n4', 'n5'];
const sessions = new Map();          // chatId -> { answer, options }

function randomQuestion(level) {
  const lv = level || LEVELS[Math.floor(Math.random() * LEVELS.length)];
  const dir = path.join('json', lv);
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.json') && !f.startsWith('_'));
  const exam = JSON.parse(
    fs.readFileSync(path.join(dir, files[Math.floor(Math.random() * files.length)]), 'utf8')
  );
  const section = exam.sections[Math.floor(Math.random() * exam.sections.length)];
  const q = section.questions[Math.floor(Math.random() * section.questions.length)];
  return { exam, section, q };
}

// /quiz [level] [jumlah]
bot.command('quiz', async ctx => {
  const [, lv, n] = ctx.message.text.split(' ');
  const count = Math.max(1, Math.min(Number(n) || 1, 10));
  const level = LEVELS.includes((lv || '').toLowerCase()) ? lv.toLowerCase() : null;

  for (let i = 0; i < count; i++) {
    const { exam, section, q } = randomQuestion(level);

    let text = `*${exam.level} ${exam.turn}* — ${q.mondai}\n\n`;
    if (q.passage) text += `${q.passage.slice(0, 900)}\n\n`;
    text += `${q.stem}\n\n`;
    text += q.options.map(o => `${o.value}. ${o.text}`).join('\n');
    text += `\n\n_Jawab 1-${q.options.length}_`;

    await ctx.replyWithMarkdown(text);

    const audio = q.audio.find(a => a.available && fs.existsSync(a.local));
    if (audio) await ctx.replyWithAudio(Input.fromLocalFile(audio.local));

    const img = q.images.find(i => i.available && fs.existsSync(i.local));
    if (img) await ctx.replyWithPhoto(Input.fromLocalFile(img.local));

    sessions.set(ctx.chat.id, { answer: q.answer, total: q.options.length });
  }
});

bot.on('text', async ctx => {
  const s = sessions.get(ctx.chat.id);
  if (!s) return;
  const picked = Number(ctx.message.text);
  if (!Number.isInteger(picked) || picked < 1 || picked > s.total) return;

  await ctx.reply(picked === s.answer
    ? `✅ Benar! Jawaban ${s.answer}`
    : `❌ Salah. Jawaban ${s.answer}`);
  sessions.delete(ctx.chat.id);
});

bot.launch();
```

### 9.6 WhatsApp (whatsapp-web.js)

```javascript
// npm i whatsapp-web.js qrcode-terminal
const { Client, LocalAuth, MessageMedia } = require('whatsapp-web.js');
const fs = require('fs');
const path = require('path');

const client = new Client({ authStrategy: new LocalAuth() });
const LEVELS = ['n1', 'n2', 'n3', 'n4', 'n5'];

async function buildQuiz(level, count) {
  const out = [];
  for (let i = 0; i < count; i++) {
    const lv = level || LEVELS[Math.floor(Math.random() * LEVELS.length)];
    const dir = path.join('json', lv);
    const files = fs.readdirSync(dir).filter(f => f.endsWith('.json') && !f.startsWith('_'));
    const exam = JSON.parse(
      fs.readFileSync(path.join(dir, files[Math.floor(Math.random() * files.length)]), 'utf8')
    );
    const s = exam.sections[Math.floor(Math.random() * exam.sections.length)];
    const q = s.questions[Math.floor(Math.random() * s.questions.length)];
    out.push({ exam, q });
  }
  return out;
}

client.on('message', async msg => {
  const m = msg.body.match(/^!jlpt(?:\s+(n[1-5]))?(?:\s+(\d+))?$/i);
  if (!m) return;

  const level = m[1] ? m[1].toLowerCase() : null;
  const count = Math.max(1, Math.min(Number(m[2]) || 1, 5));

  for (const { exam, q } of await buildQuiz(level, count)) {
    let text = `*${exam.level} ${exam.turn}* — ${q.mondai}\n\n`;
    if (q.passage) text += `${q.passage.slice(0, 800)}\n\n`;
    text += `${q.stem}\n\n`;
    text += q.options.map(o => `${o.value}. ${o.text}`).join('\n');
    text += `\n\n_Jawab 1-${q.options.length}_`;
    await msg.reply(text);

    const a = q.audio.find(x => x.available);
    if (a && fs.existsSync(a.local)) await msg.reply(MessageMedia.fromFilePath(a.local));

    const i = q.images.find(x => x.available);
    if (i && fs.existsSync(i.local)) await msg.reply(MessageMedia.fromFilePath(i.local));
  }
});

client.initialize();
```

### 9.7 HTTP API (FastAPI) — dipakai lintas bot

Kalau ingin satu backend untuk banyak bot, bungkus dataset jadi service:

```python
# pip install fastapi uvicorn
import os, sys, json
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

sys.path.insert(0, 'examples')
from jlpt_api import (list_exams, load_exam, pick_questions,
                      to_quiz, check)

app = FastAPI(title='JLPT Dataset API', version='2.0.0')


@app.get('/health')
def health():
    return {'ok': True, 'version': '2.0.0'}


@app.get('/exams')
def exams(level: str = None, exam_type: str = None):
    return list_exams(level=level, exam_type=exam_type)


@app.get('/exam/{level}/{turn}')
def exam(level: str, turn: str):
    try:
        return load_exam(level.lower(), turn)
    except FileNotFoundError:
        raise HTTPException(404, 'exam not found')


@app.get('/quiz')
def quiz(level: str = None, section: str = None, category: str = None,
         count: int = 1, audio: bool = False, image: bool = False,
         exam_type: str = None, reveal: bool = False):
    """Ambil N soal acak. Kunci hanya dikirim bila reveal=true."""
    try:
        qs = pick_questions(count=count, level=level, section=section,
                            category=category, need_audio=audio,
                            need_image=image, exam_type=exam_type)
    except LookupError:
        raise HTTPException(404, 'no question matches the filter')
    return [to_quiz(q, reveal=reveal) for q in qs]


@app.post('/quiz/{level}/{turn}/{q_id}/check')
def answer(level: str, turn: str, q_id: str, picked: int):
    exam = load_exam(level.lower(), turn)
    for s in exam['sections']:
        for q in s['questions']:
            if q['q_id'] == q_id:
                return {'correct': check(q, picked), 'answer': q['answer'],
                        'option_count': len(q['options'])}
    raise HTTPException(404, 'question not found')


@app.get('/media/{path:path}')
def media(path: str):
    p = os.path.join('media', path)
    if not os.path.isfile(p):
        raise HTTPException(404, 'media not found')
    return FileResponse(p)

# uvicorn main:app --reload
```

Pemakaian:

```bash
# 5 soal N3, sertakan audio
curl -s 'localhost:8000/quiz?level=n3&count=5&audio=true' | jq '.[0]'

# soal listening dengan pembahasan lengkap
curl -s 'localhost:8000/quiz?section=choukai&count=1&reveal=true' | jq

# nilai jawaban
curl -s -X POST 'localhost:8000/quiz/n3/201207/ck_1_1/check' -H 'Content-Type: application/json' -d '4'

# ambil audio langsung
curl -s -o audio.m4a \
  'localhost:8000/media/jlptn3aud/u201207/JLPTN3-201207-MD1%20(1).m4a'
```

### 9.8 Kerangka bot Diskord minimal (proses sendiri)

Kalau tidak ingin hosting server HTTP, bot bisa memuat `jlpt_api` langsung:

```python
import os, sys
os.chdir('/path/ke/jlpt-exam-full')
sys.path.insert(0, 'examples')
from jlpt_api import pick_questions, to_quiz

qs = pick_questions(count=1, level='n3', need_audio=True, seed=None)
quiz = to_quiz(qs[0])
print(quiz['stem'], quiz['options'], quiz['audio'])
```

### 9.9 Tips operasional

| Masalah | Solusi |
|---|---|
| Audio tidak terkirim | Periksa `available: true` **dan** `os.path.exists(a['local'])` |
| Discord menolak file besar | Konversi ke Opus 32k (§8.5), satu per satu |
| Kunci jawaban bocor | Jangan pernah kirim `q['answer']`; pakai `to_quiz()` lalu nilai di server |
| Bot terasa lambat | `load_exam()` sudah cache di memori; jangan `json.load` ulang per request |
| Perlu soal deterministik untuk tes | Pakai `seed=<int>` di `pick_questions()` |

---

## 10. Cakupan Tahun & Level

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

Ditambah 17 ujian non-tanggal: N4 `shin1–8`, N4 `zet1–3`, N5 `shin1–8`.

### Bukti: era 1999–2009 tidak tersedia di sumber

Klaim "tidak ada ujian sebelum 2010" diuji lewat **lima kanal terpisah**, semuanya nihil. Semua probe dapat direproduksi dengan script di `tools/`.

| # | Kanal | Script | Metode | Hasil |
|---|---|---|---|---|
| 1 | Halaman index level | `probe_legacy.py` | Semua `<a href>` di `/en/jlpt-n{1..5}-exams/` | Hanya turn `YYYYMM` ≥ 201007 + slug `shin`/`zet`. **0 tautan pra-2010** |
| 2 | Pagination index | `enumerate_all.py` | Iterasi `/en/jlpt-nX-exams/2/`, `/3/`, … sampai tidak ada tautan baru | N1: 32, N2: 32, N3: 31, N4: 19, N5: 12 — semua ≥ 2010 atau slug. **0 tambahan pra-2010** |
| 3 | Slug legacy | `probe_legacy.py` | Uji `jlpt-1-exams`, `jlpt-2-exams`, `jlpt-3-exams`, `jlpt-4-exams`, `kyu-jlpt-exams`, `old-jlpt-exams`, `jlpt-old-exams`, `jlpt-exams`, `jlpt-level-exams` | **Semua HTTP 404** |
| 4 | Sitemap | `probe_pre2010.py` | Parse `/wp-sitemap.xml` + seluruh sub-sitemap | 0 URL ujian (sitemap hanya halaman statis) |
| 5 | Brute-force tanggal | `probe_pre2010.py`, `bruteforce_turns.py` | GET `/en/jlpt-n{1..5}-test-YYYYMM/` untuk 1999–2009 × {07,12} | **0 halaman valid** |

Brute-force pembanding untuk 2010–2026 dengan metode sama menghasilkan 109 ujian — jadi nihilnya hasil 1999–2009 bukan artefak metode.

**Kesimpulan:** sumber tidak menyimpan ujian sebelum Juli 2010 dalam format N1–N5.

---

## 11. Sumber Data & Metode

Data diambil dari **[testjlpt.com](https://testjlpt.com)**, platform latihan JLPT berformat ujian asli.

### 11.1 Arsitektur API (hasil reverse engineering)

| Jalur | Endpoint | Fungsi |
|---|---|---|
| REST | `GET /wp-json/jlpt/v1/jlpt-top-show` | Papan peringkat (publik) |
| REST | `POST /wp-json/jlpt/v1/jlpt-result-save` | Simpan hasil (perlu auth) |
| REST | `POST /wp-json/jlpt/v1/jlpt-result-view` | Lihat hasil (perlu auth) |
| **AJAX** | `POST /wp-admin/admin-ajax.php` | **Sumber soal** |

Action `jlptExamShow_New` mengembalikan seluruh HTML soal:

```http
POST /wp-admin/admin-ajax.php
Content-Type: application/x-www-form-urlencoded
X-Requested-With: XMLHttpRequest

action=jlptExamShow_New
&_ajax_nonce=<nonce dari halaman ujian>
&examLevel=n3          # n1 | n2 | n3 | n4 | n5
&examTurn=201207       # YYYYMM atau slug (shin1, zet1)
&examTypeObj=mg        # mg = 文字・語彙 | bp,dk = 文法・読解 | ck = 聴解
&lang=en
```

> ⚠️ Handler ini **wajib login** — tanpa sesi valid server membalas `HTTP 400` dengan body `0`.

### 11.2 Kunci jawaban

Kunci tertanam di atribut `data-point` tiap opsi:

| `data-point` | Arti |
|---|---|
| `0` | Salah |
| `1`, `2`, `3` | **Benar** (nilai > 0 = benar; 2/3 muncul di soal urutan) |

### 11.3 Reproduksi dataset

```bash
py tools/login.py              # 1. login sesi
py tools/enumerate_all.py      # 2. enumerasi semua ujian dari index
py tools/harvest_serial.py     # 3. ambil HTML mentah (rate-limit aware)
py tools/harvest_special.py    # 4. ambil ujian slug shin/zet
py tools/parse_exam.py         # 5. HTML -> JSON
py tools/postprocess.py        # 6. kategori + flag media
py tools/fetch_media.py        # 7. unduh gambar & audio
py tools/audit.py              # 8. audit kelengkapan
py tools/verify_fields.py      # 9. verifikasi field & kunci jawaban
```

### 11.4 Integritas data

Hasil `tools/verify_fields.py` pada dataset final:

```text
total questions            : 12581
with answer key            : 12581 (100.0%)
questions with options     : 12581
questions with 0 options   : 0

option objects total       : 48768
...has integer value 1-N   : 48768
...has text                : 48768
...has correct flag        : 48768

answer == flagged correct  : 12581
mismatch answer/correct    : 0
```

---

## 12. FAQ

**Q: Apakah ini soal JLPT asli?**
A: Ya, arsip soal JLPT yang dipublikasikan ulang oleh testjlpt.com dalam format latihan interaktif. 109 di antaranya kertas ujian resmi, 17 lainnya materi terbitan (新日本語, 完全模試).

**Q: Kenapa hanya 2010–2026?**
A: Format JLPT N1–N5 baru berlaku sejak Juli 2010. Sebelumnya memakai sistem 1級–4級 dengan struktur berbeda, dan sumber tidak menyimpannya (§10).

**Q: Apakah audio listening termasuk?**
A: Ya — 3.709 file audio `.m4a` di `media/`, ikut dalam `git clone`. 1 file 404 di sumber (daftar di `json/_missing_media.json`).

**Q: Kenapa ada soal dengan 3 pilihan, bukan 4?**
A: 聴解 問題4 (即時応答) dan 問題5 (統合理解) memang 3 pilihan di ujian JLPT asli. Total 1.556 soal. Bot wajib membaca `len(q['options'])`.

**Q: Bisa dipakai untuk bot Discord/Telegram?**
A: Ya — lihat §9. Ada contoh Discord.py, Telegraf, whatsapp-web.js, dan FastAPI.

**Q: Apakah ada furigana?**
A: Ya, format `漢字(かんじ)` di `stem` dan `options[].text`. Untuk menampilkan tanpa furigana gunakan `strip_furigana()` (§6.5).

**Q: Apakah ada terjemahan?**
A: `stem_translations`, `passage_translations`, `script_translations`, dan `options[].translations` berisi terjemahan **bila tersedia di sumber** (umumnya Vietnam). Banyak soal tidak punya terjemahan — array kosong.

**Q: Berapa ukuran clone?**
A: ±2,4 GB, sekitar 4 menit pada koneksi 10 Mbps. Tidak butuh Git LFS.

**Q: Apakah kunci jawaban bisa salah?**
A: Kunci diambil langsung dari atribut `data-point` sumber, bukan ditebak. 100% soal punya kunci dan `answer` selalu konsisten dengan `options[].correct` (0 mismatch).

**Q: Bagaimana kalau saya hanya butuh N5?**
A: Hapus level lain setelah clone untuk hemat ruang:

```bash
rm -rf json/n1 json/n2 json/n3 json/n4
rm -rf media/jlptn1img media/jlptn1aud media/jlptn2img media/jlptn2aud \
       media/jlptn3img media/jlptn3aud media/jlptn4img media/jlptn4aud
```

---

## 13. Lisensi & Disclaimer

- **Kode** (`tools/`, contoh di README): [MIT License](LICENSE)
- **Konten soal, gambar, dan audio**: hak cipta milik **Japan Foundation / JEES**. Dataset ini untuk **pembelajaran dan riset**, bukan untuk dijual kembali.

Jika Anda pemegang hak dan ingin konten dihapus, buka issue di repository ini.
