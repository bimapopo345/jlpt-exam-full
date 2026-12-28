"""Smoke test untuk examples/jlpt_api.py — memastikan semua filter bot bekerja."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from jlpt_api import (list_exams, pick_questions, stats, to_quiz,
                      render_text, check, iter_questions)

print('=== list_exams ===')
allx = list_exams()
print('semua ujian :', len(allx))
for lv in ('n1', 'n2', 'n3', 'n4', 'n5'):
    print('  %-3s : %d ujian' % (lv.upper(), len(list_exams(lv))))
print('official only:', len(list_exams(exam_type='official_past_paper')))

print('\n=== pick_questions (kombinasi filter) ===')
cases = [
    ('acak N3 x3', dict(count=3, level='n3', seed=1)),
    ('N1 kanji_reading x2', dict(count=2, level='n1', category='kanji_reading', seed=7)),
    ('choukai + audio x2', dict(count=2, section='choukai', need_audio=True, seed=3)),
    ('dokkai + gambar', dict(count=1, category='dokkai_passage', need_image=True, seed=5)),
    ('N5 semua x5', dict(count=5, level='n5', seed=11)),
    ('official only x2', dict(count=2, exam_type='official_past_paper', seed=13)),
]
for label, kw in cases:
    qs = pick_questions(**kw)
    print('  %-24s -> %d soal | %s' % (
        label, len(qs), ', '.join('%s/%s' % (q['_level'], q['q_id']) for q in qs)))

print('\n=== jumlah soal sesuai permintaan ===')
for n in (1, 5, 20, 100):
    got = len(pick_questions(count=n, level='n3', seed=2))
    expect = min(n, len([q for q in iter_questions('n3')]))
    print('  minta %-3d -> dapat %-3d (pool N3 = %d)' % (n, got, expect))
    assert got == expect, 'count mismatch'

print('\n=== to_quiz menyembunyikan kunci ===')
q = pick_questions(count=1, level='n3', seed=42)[0]
quiz = to_quiz(q)
print('  keys:', sorted(quiz.keys()))
assert 'answer' not in quiz, 'kunci bocor!'
revealed = to_quiz(q, reveal=True)
print('  reveal answer:', revealed['answer'], '|', revealed['answer_text'])
assert revealed['answer'] == q['answer']

print('\n=== audio & gambar benar-benar ada di disk ===')
qaudio = pick_questions(count=1, need_audio=True, seed=9)[0]
qa = qaudio['audio'][0]['local']
print('  audio path:', qa, '| exists:', os.path.exists(qa))
assert os.path.exists(qa)
qimg = pick_questions(count=1, need_image=True, seed=9)[0]
qi = qimg['images'][0]['local']
print('  image path:', qi, '| exists:', os.path.exists(qi))
assert os.path.exists(qi)

print('\n=== render_text ===')
print(render_text(q).replace('\n', '\n    ')[:400])

print('\n=== check() ===')
print('  jawaban benar ->', check(q, q['answer']))
print('  jawaban salah ->', check(q, (q['answer'] % 4) + 1))

print('\n=== stats() ===')
print(json.dumps(stats(), indent=1, ensure_ascii=False))

print('\nALL BOT API TESTS PASSED')
