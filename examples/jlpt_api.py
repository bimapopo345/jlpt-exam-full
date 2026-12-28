"""Helper API untuk membangun bot kuis JLPT dari dataset ini.

Dipakai oleh contoh di README (bagian "Bangun Bot"). Semua fungsi murni
membaca file JSON + media lokal, tanpa dependency eksternal.

Contoh:
    from jlpt_api import pick_questions
    qs = pick_questions(count=5, level='n3', need_audio=True)
"""

import json
import glob
import os
import random

LEVELS = ('n1', 'n2', 'n3', 'n4', 'n5')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_cache = {}


def _path(*parts):
    return os.path.join(ROOT, *parts)


def load_exam(level, turn):
    """Muat satu ujian. Di-cache supaya bot tidak membaca disk berulang."""
    key = (level, turn)
    if key not in _cache:
        with open(_path('json', level, '%s.json' % turn), encoding='utf-8') as f:
            _cache[key] = json.load(f)
    return _cache[key]


def list_exams(level=None, exam_type=None):
    """Daftar (level, turn, meta) ujian yang tersedia.

    level      : 'n1'..'n5' atau None untuk semua
    exam_type  : 'official_past_paper' | 'textbook' | 'mock' | None
    """
    levels = [level] if level else list(LEVELS)
    out = []
    for lv in levels:
        for path in sorted(glob.glob(_path('json', lv, '*.json'))):
            name = os.path.basename(path)
            if name.startswith('_'):
                continue
            with open(path, encoding='utf-8') as f:
                e = json.load(f)
            if exam_type and e.get('exam_type') != exam_type:
                continue
            out.append({'level': lv, 'turn': e['turn'], 'year': e.get('year'),
                        'month': e.get('month'), 'exam_type': e.get('exam_type'),
                        'questions': e['total_questions'], 'title': e.get('title')})
    return out


def iter_questions(level=None, exam_type=None):
    """Iterasi semua soal, ditambah metadata asal ujiannya."""
    levels = [level] if level else list(LEVELS)
    for lv in levels:
        for path in sorted(glob.glob(_path('json', lv, '*.json'))):
            name = os.path.basename(path)
            if name.startswith('_'):
                continue
            with open(path, encoding='utf-8') as f:
                exam = json.load(f)
            if exam_type and exam.get('exam_type') != exam_type:
                continue
            for section in exam['sections']:
                for q in section['questions']:
                    q['_level'] = exam['level']
                    q['_turn'] = exam['turn']
                    q['_section'] = section['key']
                    q['_exam_type'] = exam.get('exam_type')
                    # q_id is unique only INSIDE one exam (mg_1_1 exists in every
                    # paper), so a global key needs level+turn too.
                    q['_uid'] = '%s:%s:%s' % (exam['level'].lower(),
                                              exam['turn'], q['q_id'])
                    yield q


def _has_media(q, need_audio=False, need_image=False):
    if need_audio and not any(a['available'] for a in q.get('audio', [])):
        return False
    if need_image and not any(i['available'] for i in q.get('images', [])):
        return False
    return True


def pick_questions(count=1, level=None, section=None, category=None,
                   need_audio=False, need_image=False, exam_type=None,
                   seed=None, unique_exams=True):
    """Ambil `count` soal acak sesuai filter.

    count      : jumlah soal yang diminta
    level      : 'n1'..'n5' atau None
    section    : 'moji_goi' | 'bunpou_dokkai' | 'choukai' | None
    category   : mis. 'kanji_reading', 'dokkai_passage', 'choukai'
    need_audio : hanya soal yang audionya tersedia lokal
    need_image : hanya soal yang gambarnya tersedia lokal
    exam_type  : 'official_past_paper' | 'textbook' | 'mock'
    seed       : int untuk hasil deterministik (testing)
    unique_exams: True = satu ujian hanya menyumbang satu soal, sehingga
                 satu sesi kuis tidak dipenuhi soal dari satu kertas saja

    Catatan: q_id unik hanya di dalam satu ujian (mg_1_1 ada di setiap kertas),
    jadi kunci global memakai `_uid` = level:turn:q_id.
    """
    rnd = random.Random(seed)
    pool = [q for q in iter_questions(level, exam_type)
            if (section is None or q['_section'] == section)
            and (category is None or q['category'] == category)
            and _has_media(q, need_audio, need_image)]
    if not pool:
        raise LookupError('tidak ada soal yang cocok dengan filter')

    if not unique_exams:
        return rnd.sample(pool, min(count, len(pool)))

    # Acak seluruh pool, lalu ambil satu soal per ujian sampai `count` penuh.
    # Ujian yang soalnya sudah terpakai dilewati, jadi hasilnya selalu unik dan
    # tersebar antar kertas ujian.
    rnd.shuffle(pool)
    picked, used_exams = [], set()
    for q in pool:
        exam_key = (q['_level'], q['_turn'])
        if exam_key in used_exams:
            continue
        used_exams.add(exam_key)
        picked.append(q)
        if len(picked) == count:
            break
    # Kalau permintaan melebihi jumlah ujian yang tersedia, sisa diisi soal lain
    # agar count tetap terpenuhi.
    if len(picked) < count:
        taken = {q['_uid'] for q in picked}
        for q in pool:
            if q['_uid'] in taken:
                continue
            picked.append(q)
            if len(picked) == count:
                break
    return picked


def to_quiz(q, reveal=False):
    """Bentuk payload siap kirim ke chat. Kunci disembunyikan kecuali reveal."""
    payload = {
        'id': q['q_id'],
        'uid': q.get('_uid'),
        'level': q['_level'],
        'turn': q['_turn'],
        'section': q['_section'],
        'mondai': q['mondai'],
        'mondai_title': q['mondai_title'],
        'stem': q['stem'],
        'passage': q['passage'],
        'options': [{'value': o['value'], 'text': o['text']} for o in q['options']],
        'option_count': len(q['options']),
        'audio': [a['local'] for a in q.get('audio', []) if a['available']],
        'images': [i['local'] for i in q.get('images', []) if i['available']],
        'script': q.get('script'),
    }
    if reveal:
        payload['answer'] = q['answer']
        payload['answer_text'] = next(
            (o['text'] for o in q['options'] if o['correct']), None)
    return payload


def render_text(q):
    """Render soal jadi teks polos untuk Discord/Telegram.

    Menerima soal hasil iter_questions/pick_questions (metadata `_level`,
    `_turn`, `_section`) maupun soal mentah dari JSON.
    """
    lines = []
    level = q.get('_level') or q.get('level') or '?'
    turn = q.get('_turn') or q.get('turn') or '?'
    section = q.get('_section') or q.get('section') or ''
    lines.append('[%s %s] %s' % (level.upper(), turn, section))
    if q.get('mondai'):
        lines.append('%s %s' % (q['mondai'], q.get('mondai_title') or ''))
    if q.get('passage'):
        lines.append('')
        lines.append(q['passage'])
    lines.append('')
    lines.append(q['stem'])
    lines.append('')
    for o in q['options']:
        lines.append('%d. %s' % (o['value'], o['text']))
    lines.append('')
    lines.append('Jawab 1-%d' % len(q['options']))
    return '\n'.join(lines)


def check(q, picked):
    """True bila `picked` (int) sama dengan kunci jawaban."""
    return picked == q['answer']


def stats():
    """Ringkasan ketersediaan media per level (untuk /info di bot)."""
    out = {}
    for lv in LEVELS:
        row = {'questions': 0, 'audio': 0, 'audio_ok': 0,
               'images': 0, 'images_ok': 0, 'with_passage': 0}
        for q in iter_questions(lv):
            row['questions'] += 1
            if q.get('passage'):
                row['with_passage'] += 1
            for a in q.get('audio', []):
                row['audio'] += 1
                row['audio_ok'] += 1 if a['available'] else 0
            for i in q.get('images', []):
                row['images'] += 1
                row['images_ok'] += 1 if i['available'] else 0
        out[lv] = row
    return out


if __name__ == '__main__':
    for lv, r in stats().items():
        print('%-3s q=%-5d audio=%d/%d img=%d/%d passage=%d'
              % (lv.upper(), r['questions'], r['audio_ok'], r['audio'],
                 r['images_ok'], r['images'], r['with_passage']))
