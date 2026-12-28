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


def exams_in_pool(level=None, section=None, category=None):
    """Jumlah kertas ujian berbeda yang masih punya soal setelah filter."""
    keys = set()
    for q in iter_questions(level):
        if section is not None and q['_section'] != section:
            continue
        if category is not None and q['category'] != category:
            continue
        keys.add((q['_level'], q['_turn']))
    return len(keys)


print('\n=== 12. unique_exams LINTAS SECTION & KATEGORI ===')
# Selama jumlah kertas >= count, setiap soal harus dari kertas berbeda.
for sec in ('moji_goi', 'bunpou_dokkai', 'choukai'):
    n_exams = exams_in_pool('n3', section=sec)
    want = min(20, n_exams)
    qs = pick_questions(count=want, level='n3', section=sec)
    exams = {(q['_level'], q['_turn']) for q in qs}
    check('section=%s: 1 soal/kertas pada %d kertas' % (sec, want),
          len(exams) == want and {q['_section'] for q in qs} == {sec},
          '-> %d kertas / %d soal (pool %d kertas)'
          % (len(exams), len(qs), n_exams))

# Tidak semua kategori ada di semua level (kanji_writing hanya N2/N3), jadi
# level diambil dari data, bukan hardcode. Satu kali pindai untuk semua kategori.
CAT_LEVELS = collections.defaultdict(set)
for q in iter_questions():
    CAT_LEVELS[q['category']].add(q['_level'].lower())

for cat in ('kanji_reading', 'kanji_writing', 'bunpou_ordering',
            'dokkai_passage', 'goi_meaning'):
    lv = sorted(CAT_LEVELS[cat])[0]
    n_exams = exams_in_pool(lv, category=cat)
    want = min(20, n_exams)
    qs = pick_questions(count=want, level=lv, category=cat)
    exams = {(q['_level'], q['_turn']) for q in qs}
    check('category=%s (%s): 1 soal/kertas pada %d kertas' % (cat, lv.upper(), want),
          len(exams) == want and {q['category'] for q in qs} == {cat},
          '-> %d kertas / %d soal (pool %d kertas)'
          % (len(exams), len(qs), n_exams))

# Kombinasi dua filter sekaligus.
n_exams = exams_in_pool('n2', section='choukai', category='choukai')
want = min(20, n_exams)
qs = pick_questions(count=want, level='n2', section='choukai',
                    category='choukai')
exams = {(q['_level'], q['_turn']) for q in qs}
check('N2 choukai+choukai: 1 soal/kertas', len(exams) == want,
      '-> %d kertas / %d soal (pool %d kertas)'
      % (len(exams), len(qs), n_exams))

print('\n=== 13. COUNT BESAR & PERILAKU FALLBACK ===')
for lv, n in (('n5', 500), ('n5', 1000), ('n1', 1000), ('n4', 500)):
    qs = pick_questions(count=n, level=lv)
    uids = [q['_uid'] for q in qs]
    exams = [(q['_level'], q['_turn']) for q in qs]
    n_exams = len({e for e in exams})
    pool = sum(1 for _ in iter_questions(lv))
    # Semua kertas terpakai dulu, baru sisa diisi ulang dari kertas yang ada.
    check('%s count=%d -> penuh & tanpa duplikat' % (lv.upper(), n),
          len(qs) == min(n, pool) and len(uids) == len(set(uids)),
          '-> %d soal, %d unik, %d kertas (pool %d soal)'
          % (len(qs), len(set(uids)), n_exams, pool))
    check('%s count=%d -> semua kertas terpakai sebelum fallback' % (lv.upper(), n),
          n_exams == min(n, pool, len({(q['_level'], q['_turn'])
                                       for q in iter_questions(lv)})),
          '-> %d kertas terpakai' % n_exams)

# Fallback benar-benar menyebar rata: 500 soal dari 12 kertas N5 tidak boleh
# menumpuk di satu kertas saja.
qs = pick_questions(count=500, level='n5')
per_exam = collections.Counter((q['_level'], q['_turn']) for q in qs)
top = max(per_exam.values())
avg = 500 / len(per_exam)
check('fallback menyebar rata (maks <= 2x rata-rata)', top <= 2 * avg,
      '-> maks %d/kertas, rata-rata %.1f, %d kertas'
      % (top, avg, len(per_exam)))

# count besar dengan filter section tetap terkunci dan unik.
qs = pick_questions(count=500, section='choukai')
uids = [q['_uid'] for q in qs]
check('count=500 section=choukai -> terkunci & unik',
      len(qs) == 500 and len(uids) == len(set(uids))
      and {q['_section'] for q in qs} == {'choukai'},
      '-> %d soal, %d unik' % (len(qs), len(set(uids))))

# count besar dengan unique_exams=False harus tetap unik (sample tanpa
# pengembalian), dan hasilnya berbeda dari mode default.
a = [q['_uid'] for q in pick_questions(count=300, level='n2')]
b = [q['_uid'] for q in pick_questions(count=300, level='n2',
                                       unique_exams=False)]
check('mode default vs unique_exams=False berbeda',
      a != b and len(b) == len(set(b)),
      '-> %d vs %d soal, %d unik' % (len(a), len(b), len(set(b))))

print('\n' + ('SEMUA UJI ACAK LULUS' if not FAIL else 'GAGAL: %s' % FAIL))
sys.exit(1 if FAIL else 0)
