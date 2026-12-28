"""Uji perilaku acak pada examples/jlpt_api.py.

Membuktikan: acak per level, acak semua level, jumlah soal, dan benar-benar acak
(tidak selalu soal yang sama).
"""
import os
import sys
import collections

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'examples'))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from jlpt_api import pick_questions, iter_questions, list_exams

FAIL = []


def check(label, cond, detail=''):
    status = 'OK  ' if cond else 'FAIL'
    print('  [%s] %s %s' % (status, label, detail))
    if not cond:
        FAIL.append(label)


print('=== 1. ACAK PER LEVEL (level terkunci) ===')
for lv in ('n1', 'n2', 'n3', 'n4', 'n5'):
    qs = pick_questions(count=10, level=lv)
    levels = {q['_level'] for q in qs}
    check('%s hanya berisi %s' % (lv.upper(), lv.upper()),
          levels == {lv.upper()}, '-> %s' % levels)

print('\n=== 2. ACAK SEMUA LEVEL (tanpa filter level) ===')
seen = collections.Counter()
uniq_ids = set()
for _ in range(40):
    for q in pick_questions(count=1):
        seen[q['_level']] += 1
        uniq_ids.add((q['_level'], q['_turn'], q['q_id']))
print('  distribusi 40 undian:', dict(seen))
check('menjangkau >= 3 level berbeda', len(seen) >= 3, '-> %d level' % len(seen))
check('soal tidak selalu sama', len(uniq_ids) > 30,
      '-> %d soal unik dari 40 undian' % len(uniq_ids))

print('\n=== 3. JUMLAH SOAL (count) ===')
for n in (1, 3, 7, 25, 50):
    qs = pick_questions(count=n, level='n3')
    check('count=%d terpenuhi' % n, len(qs) == n, '-> %d' % len(qs))

pool_n3 = sum(1 for _ in iter_questions('n3'))
qs = pick_questions(count=pool_n3 + 500, level='n3')
check('count > pool dikembalikan sebesar pool', len(qs) == pool_n3,
      '-> %d (pool N3=%d)' % (len(qs), pool_n3))

print('\n=== 4. TIDAK ADA DUPLIKAT DALAM SATU UNDIAN ===')
qs = pick_questions(count=50, level='n2')
uids = [q['_uid'] for q in qs]
check('50 soal unik (uid)', len(uids) == len(set(uids)),
      '-> %d unik / %d' % (len(set(uids)), len(uids)))

# q_id hanya unik per ujian, jadi duplikat q_id antar kertas itu wajar.
# N2 hanya punya 32 kertas, jadi 50 soal pasti memakai 32 kertas + 18 soal
# tambahan dari kertas yang sudah terpakai (fallback yang memang disengaja).
exams = {(q['_level'], q['_turn']) for q in qs}
n2_exams = len({(e['level'], e['turn']) for e in list_exams(level='n2')})
check('satu soal per kertas selama kertas masih ada',
      len(exams) == min(len(qs), n2_exams),
      '-> %d kertas untuk %d soal (N2 punya %d kertas)'
      % (len(exams), len(qs), n2_exams))

# mode boleh satu kertas
qs2 = pick_questions(count=50, level='n2', unique_exams=False)
uids2 = [q['_uid'] for q in qs2]
check('unique_exams=False tetap unik (uid)', len(uids2) == len(set(uids2)),
      '-> %d unik / %d' % (len(set(uids2)), len(uids2)))

print('\n=== 5. BENAR-BENAR ACAK (dua undian tanpa seed) ===')
a = [q['q_id'] for q in pick_questions(count=8, level='n1')]
b = [q['q_id'] for q in pick_questions(count=8, level='n1')]
check('undian berbeda', a != b, '-> %s vs %s' % (a[:3], b[:3]))

print('\n=== 6. SEED = HASIL DETERMINISTIK (untuk tes bot) ===')
a = [q['q_id'] for q in pick_questions(count=5, level='n4', seed=123)]
b = [q['q_id'] for q in pick_questions(count=5, level='n4', seed=123)]
c = [q['q_id'] for q in pick_questions(count=5, level='n4', seed=999)]
check('seed sama -> sama', a == b, '-> %s' % a)
check('seed beda -> beda', a != c, '-> %s' % c)

print('\n=== 7. ACAK SECTION ===')
for sec in ('moji_goi', 'bunpou_dokkai', 'choukai'):
    qs = pick_questions(count=15, section=sec)
    got = {q['_section'] for q in qs}
    check('section=%s terkunci' % sec, got == {sec}, '-> %s' % got)

print('\n=== 8. ACAK KATEGORI ===')
for cat in ('kanji_reading', 'kanji_writing', 'bunpou_ordering',
            'dokkai_passage', 'goi_meaning'):
    qs = pick_questions(count=10, category=cat)
    got = {q['category'] for q in qs}
    check('category=%s terkunci' % cat, got == {cat}, '-> %s' % got)

print('\n=== 9. ACAK DENGAN MEDIA ===')
qs = pick_questions(count=20, need_audio=True)
ok_audio = all(any(a['available'] for a in q['audio']) for q in qs)
fit = [a['local'] for q in qs for a in q['audio'] if a['available']]
check('20 soal ber-audio semua punya audio tersedia', ok_audio,
      '-> %d file' % len(fit))
check('file audio benar-benar ada di disk', all(os.path.exists(p) for p in fit))

qs = pick_questions(count=20, need_image=True)
ok_img = all(any(i['available'] for i in q['images']) for q in qs)
check('20 soal bergambar semua punya gambar tersedia', ok_img)

print('\n=== 10. ACAK TIPE UJIAN ===')
qs = pick_questions(count=20, exam_type='official_past_paper')
types = {q['_exam_type'] for q in qs}
check('exam_type terkunci', types == {'official_past_paper'}, '-> %s' % types)

print('\n=== 11. DISTRIBUSI LEVEL PROPORSIONAL ===')
dist = collections.Counter()
for _ in range(60):
    dist[pick_questions(count=1)[0]['_level']] += 1
print('  60 undian:', dict(sorted(dist.items())))
check('semua 5 level muncul', len(dist) == 5, '-> %d level' % len(dist))

print('\n' + ('SEMUA UJI ACAK LULUS' if not FAIL else 'GAGAL: %s' % FAIL))
sys.exit(1 if FAIL else 0)
