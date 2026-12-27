# Skema JSON — JLPT Exam Full

Dokumen ini menjelaskan setiap field dalam dataset JSON.

---

## Struktur File

```
json/
├── index.json          # Index global
├── n1/
│   ├── _index.json     # Index level N1
│   ├── 201007.json     # nama file = YYYYMM
│   └── ...
```

Nama file ujian selalu **`YYYYMM.json`** (`2024` + `07` = Juli 2024).

---

## `json/index.json`

```jsonc
{
  "generated_from": "https://testjlpt.com",
  "total_questions": 10974,
  "total_exams": 109,
  "levels": {
    "N1": {
      "exams": 34,
      "questions": 3491,
      "years": [2010, 2011, ...],
      "turns": ["201007", "201012", ...]
    }
  }
}
```

## `json/<level>/_index.json`

```jsonc
{
  "level": "N3",
  "exams": 29,
  "questions": 2948,
  "turns": {
    "201207": {
      "questions": 102,
      "answered": 102,
      "year": 2012,
      "month": 7,
      "categories": { "kanji_reading": 8, "goi": 13, ... },
      "media_missing": 0
    }
  }
}
```

---

## Dokumen Ujian (`json/<level>/<YYYYMM>.json`)

### Field tingkat atas

| Field | Tipe | Deskripsi |
|---|---|---|
| `level` | `string` | `"N1"` … `"N5"` |
| `turn` | `string` | `"YYYYMM"` — kode periode ujian |
| `year` | `int` | Tahun (2010–2026) |
| `month` | `int` | `7` atau `12` |
| `source` | `string` | URL halaman asli |
| `total_questions` | `int` | Jumlah soal |
| `answered` | `int` | Jumlah soal dengan kunci jawaban |
| `answer_coverage` | `float` | `answered / total_questions` (0.0–1.0) |
| `category_counts` | `object` | Distribusi kategori |
| `media_missing` | `int` | Jumlah media yang gagal diunduh (404) |
| `sections` | `array` | 3 section ujian |

### `sections[]`

| Field | Tipe | Deskripsi |
|---|---|---|
| `key` | `string` | `moji_goi` \| `bunpou_dokkai` \| `choukai` |
| `label_jp` | `string` | `文字・語彙` \| `文法・読解` \| `聴解` |
| `label_en` | `string` | `Vocabulary` \| `Grammar & Reading` \| `Listening` |
| `count` | `int` | Soal di section ini |
| `categories` | `object` | Distribusi kategori |
| `mondai_groups` | `array` | Soal dikelompokkan per 問題N |
| `questions` | `array` | Semua soal (flat) |

### `sections[].questions[]`

| Field | Tipe | Deskripsi |
|---|---|---|
| `q_no` | `int` | Nomor soal dalam section |
| `mondai` | `string` | `"問題1"` … `"問題14"` |
| `mondai_title` | `string` | Instruksi 問題 |
| `category` | `string` | Kategori granular (lihat tabel di bawah) |
| `subgroup` | `string` | `moji_goi` \| `bunpou` \| `dokkai` \| `choukai` |
| `stem` | `string` | Teks soal (furigana `漢字(かんじ)`) |
| `stem_translations` | `array<string>` | Terjemahan soal bila ada |
| `passage` | `string \| null` | Bacaan panjang (dokkai) |
| `passage_translations` | `array<string>` | Terjemahan bacaan |
| `options` | `array` | 4 opsi jawaban |
| `answer` | `int` | Kunci jawaban (`1`–`4`) |
| `images` | `array` | Gambar terkait soal |
| `audio` | `array` | Audio listening |
| `script` | `string \| null` | Transkrip percakapan (choukai) |
| `script_translations` | `array<string>` | Terjemahan transkrip |
| `missing_media` | `int` | Ada hanya jika media gagal diunduh |

### `options[]`

| Field | Tipe | Deskripsi |
|---|---|---|
| `value` | `int` | `1`–`4` |
| `text` | `string` | Teks opsi (furigana) |
| `translations` | `array<string>` | Terjemahan opsi |
| `correct` | `bool` | Apakah opsi ini jawaban benar |
| `points` | `int` | Nilai `data-point` asli (0 = salah) |

> **Catatan:** `points` bisa bernilai `2` atau `3` pada soal urutan (★). Semua nilai `> 0` berarti benar.

### `images[]`

| Field | Tipe | Deskripsi |
|---|---|---|
| `url` | `string` | URL asli |
| `local` | `string` | Path lokal relatif (`media/...`) |
| `available` | `bool` | Ada di folder `media/` |

### `audio[]`

| Field | Tipe | Deskripsi |
|---|---|---|
| `id` | `string` | ID elemen audio |
| `md` | `int \| null` | Nomor bagian (MD1, MD2, …) |
| `question` | `int \| null` | Nomor soal audio |
| `src` | `string` | URL asli |
| `local` | `string` | Path lokal |
| `available` | `bool` | Ada di folder `media/` |

---

## Kategori (`category`)

| Kategori | Section | Deskripsi |
|---|---|---|
| `kanji_reading` | moji_goi | 漢字読み — cara baca kanji |
| `kanji_writing` | moji_goi | 表記 — penulisan kanji |
| `goi` | moji_goi | 語彙 — kosakata |
| `goi_meaning` | moji_goi | Arti/parafrase kosakata |
| `bunpou_fill` | bunpou_dokkai | 文法 — isi rumpang |
| `bunpou_ordering` | bunpou_dokkai | 文の組み立て — susun kalimat (★) |
| `bunpou` | bunpou_dokkai | Tata bahasa umum |
| `dokkai_passage` | bunpou_dokkai | 読解 — bacaan panjang |
| `choukai` | choukai | 聴解 — listening |

---

## Catatan Format Teks

### Furigana

Kanji ditulis dengan bacaan dalam tanda kurung:

```
今日(きょう)がレポートのしめ切(き)り日(び)だった
```

### Blank (rumpang)

```html
<span class="j-ques">　　　</span>
```

direpresentasikan sebagai karakter spasi lebar `　` di dalam `stem`.

### Soal urutan (★)

```
友だちからの メールが来るまで 今日がレポートのしめ切り日だった ★ ★ということを すっかり忘れていた。
```

`★` menandai posisi yang harus diisi.

---

## Validasi

Semua file JSON lolos:

```bash
# validasi sintaks
for f in json/*/*.json; do jq empty "$f" || echo "INVALID: $f"; done

# cek coverage jawaban
jq -s 'map(.answer_coverage) | min' json/*/2*.json   # harus 1.0
```
