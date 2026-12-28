import io

NEW = r'''## 9. Bangun Bot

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
| `pick_questions(count, level, section, category, need_audio, need_image, exam_type, seed)` | Ambil N soal acak sesuai filter |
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
```

### 9.2 Ketersediaan media (terverifikasi)

| Level | Soal | Audio tersedia | Gambar tersedia | Punya `passage` |
|---|---:|---:|---:|---:|
| N1 | 3.301 | 1.069 / 1.069 | 37 / 37 | 767 |
| N2 | 3.334 | 954 / 955 | 59 / 59 | 649 |
| N3 | 3.147 | 866 / 866 | 240 / 240 | 493 |
| N4 | 1.755 | 532 / 532 | 233 / 233 | 172 |
| N5 | 1.044 | 288 / 288 | 166 / 168 | 68 |
| **Total** | **12.581** | **3.709 / 3.710** | **735 / 737** | **2.149** |

Hanya **3 aset** yang hilang di server sumber (lihat §8.6). Semua soal lain bertanda `available: true`, jadi bot aman memanggil `need_audio=True` / `need_image=True` — filter itu otomatis membuang soal yang medianya tidak ada.

### 9.3 Discord — slash command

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

### 9.4 Telegram (Node.js, Telegraf)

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

### 9.5 WhatsApp (whatsapp-web.js)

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

### 9.6 HTTP API (FastAPI) — dipakai lintas bot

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

### 9.7 Kerangka bot Diskord minimal (proses sendiri)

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

### 9.8 Tips operasional

| Masalah | Solusi |
|---|---|
| Audio tidak terkirim | Periksa `available: true` **dan** `os.path.exists(a['local'])` |
| Discord menolak file besar | Konversi ke Opus 32k (§8.5), satu per satu |
| Kunci jawaban bocor | Jangan pernah kirim `q['answer']`; pakai `to_quiz()` lalu nilai di server |
| Bot terasa lambat | `load_exam()` sudah cache di memori; jangan `json.load` ulang per request |
| Perlu soal deterministik untuk tes | Pakai `seed=<int>` di `pick_questions()` |
'''

src = open('README.md', encoding='utf-8').read()
i = src.find('## 9. Contoh Bot')
j = src.find('## 10. Cakupan')
assert i != -1 and j != -1 and j > i, (i, j)
out = src[:i] + NEW + '\n---\n\n' + src[j:]
open('README.md', 'w', encoding='utf-8').write(out)
print('README rewritten. old §9 len =', j - i, '| new len =', len(NEW))
