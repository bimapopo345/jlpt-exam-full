"""Jalankan contoh-contoh kode dari README untuk memastikan tidak ada yang rusak."""
import json, glob, os, re, random, sys, io, csv

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print('--- 6.1 load_level ---')
def load_level(level):
    for path in sorted(glob.glob(f'json/{level}/*.json')):
        if os.path.basename(path).startswith('_'):
            continue
        yield json.load(open(path, encoding='utf-8'))
n = sum(1 for _ in load_level('n3'))
print('N3 exams:', n)

print('\n--- 6.2 all_questions ---')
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
print('total:', sum(1 for _ in all_questions()))

print('\n--- 6.3 random question ---')
paths = [p for p in glob.glob('json/*/*.json') if not os.path.basename(p).startswith('_')]
exam = json.load(open(random.choice(paths), encoding='utf-8'))
q = random.choice(random.choice(exam['sections'])['questions'])
print('picked:', exam['level'], exam['turn'], q['mondai'], 'opts=', len(q['options']), 'ans=', q['answer'])

print('\n--- 6.4 by_category ---')
def by_category(cat):
    out = []
    for path in glob.glob('json/*/*.json'):
        if os.path.basename(path).startswith('_'):
            continue
        e = json.load(open(path, encoding='utf-8'))
        for s in e['sections']:
            for qq in s['questions']:
                if qq['category'] == cat:
                    out.append(qq)
    return out
print('kanji_reading:', len(by_category('kanji_reading')))

print('\n--- 6.5 strip_furigana ---')
def strip_furigana(text):
    return re.sub(r'\([ぁ-んァ-ヴー]+\)', '', text)
src = 'スポーツで汗(あせ)をかいたので、シャワーをあびた。'
out = strip_furigana(src)
print(repr(src), '->', repr(out))
assert '(あせ)' not in out

print('\n--- 6.6 dokkai passage ---')
found = 0
for path in glob.glob('json/n2/*.json')[:4]:
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        if s['key'] != 'bunpou_dokkai':
            continue
        for qq in s['questions']:
            if qq['passage']:
                found += 1
                break
print('ujian dengan passage:', found)

print('\n--- 6.7 start_exam / grade ---')
exam = json.load(open('json/n3/201207.json', encoding='utf-8'))
def start_exam(exam):
    session = {'level': exam['level'], 'turn': exam['turn'], 'sections': []}
    for s in exam['sections']:
        questions = []
        for qq in s['questions']:
            questions.append({
                'q_no': qq['q_no'], 'stem': qq['stem'], 'passage': qq['passage'],
                'options': [{'value': o['value'], 'text': o['text']} for o in qq['options']],
                'images': qq.get('images', []), 'audio': qq.get('audio', []),
            })
        session['sections'].append({'key': s['key'], 'label': s['label_en'],
                                    'count': s['count'], 'questions': questions})
    return session
def grade(exam, answers):
    result = {}
    for s in exam['sections']:
        picked = answers.get(s['key'], {})
        correct = sum(1 for qq in s['questions'] if picked.get(str(qq['q_no'])) == qq['answer'])
        result[s['key']] = {'correct': correct, 'total': s['count'],
                            'percent': round(100 * correct / s['count'], 1)}
    return result
sess = start_exam(exam)
assert 'answer' not in sess['sections'][0]['questions'][0], 'answer leaked!'
print('session ok, no answer leak. keys:', list(sess['sections'][0]['questions'][0]))

# jawab semua dengan kunci -> harus 100%
full = {s['key']: {str(qq['q_no']): qq['answer'] for qq in s['questions']} for s in exam['sections']}
print('grade with all correct:', grade(exam, full))

print('\n--- 6.8 search ---')
def search(word, level=None):
    pattern = f'json/{level}/*.json' if level else 'json/*/*.json'
    hits = []
    for path in glob.glob(pattern):
        if os.path.basename(path).startswith('_'):
            continue
        e = json.load(open(path, encoding='utf-8'))
        for s in e['sections']:
            for qq in s['questions']:
                if word in qq['stem'] or word in (qq['passage'] or ''):
                    hits.append((e['level'], e['turn'], qq['mondai'], qq['q_no']))
    return hits
print('hits for 漢字 in n3:', len(search('漢字', 'n3')))

print('\n--- 7.2 official only ---')
official = 0
for path in glob.glob('json/*/*.json'):
    if os.path.basename(path).startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    if e['exam_type'] == 'official_past_paper':
        official += 1
print('official:', official)

print('\n--- 7.3 with_media ---')
def with_media(kind='image', available_only=True):
    out = []
    for path in glob.glob('json/*/*.json'):
        if os.path.basename(path).startswith('_'):
            continue
        e = json.load(open(path, encoding='utf-8'))
        for s in e['sections']:
            for qq in s['questions']:
                items = qq['images'] if kind == 'image' else qq['audio']
                if items and (not available_only or all(i['available'] for i in items)):
                    out.append((e['level'], e['turn'], s['key'], qq))
    return out
print('images:', len(with_media('image')), '| audio:', len(with_media('audio')))

print('\n--- 7.4 three-option ---')
three = 0
for path in glob.glob('json/*/*.json'):
    if os.path.basename(path).startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for qq in s['questions']:
            if len(qq['options']) == 3:
                three += 1
print('3-option:', three)

print('\n--- 7.5 kanji_ratio ---')
def kanji_ratio(text):
    text = re.sub(r'\([ぁ-んァ-ヴー]+\)', '', text or '')
    if not text:
        return 0.0
    return len(re.findall(r'[一-龥]', text)) / len(text)
rows = []
for path in glob.glob('json/n1/*.json')[:3]:
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for qq in s['questions']:
            rows.append((kanji_ratio(qq['stem'] + (qq['passage'] or '')), qq['stem']))
print('rows:', len(rows), '| max ratio: %.2f' % max(r for r, _ in rows))

print('\n--- 6.9 Anki TSV ---')
with open('_test_quiz.tsv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['Front', 'Back', 'Tags'])
    n2 = 0
    for path in glob.glob('json/n5/*.json'):
        if os.path.basename(path).startswith('_'):
            continue
        e = json.load(open(path, encoding='utf-8'))
        for s in e['sections']:
            for qq in s['questions']:
                front = qq['stem'] + '<br>' + ' / '.join(o['text'] for o in qq['options'])
                back = next(o['text'] for o in qq['options'] if o['correct'])
                w.writerow([front, back, f"jlpt N5 {qq['category']}"])
                n2 += 1
print('anki rows:', n2)
os.remove('_test_quiz.tsv')

print('\n--- media path resolve ---')
ok = bad = 0
for path in glob.glob('json/*/*.json'):
    if os.path.basename(path).startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    for s in e['sections']:
        for qq in s['questions']:
            for a in qq.get('audio', []):
                if a['available']:
                    if os.path.exists(a['local']):
                        ok += 1
                    else:
                        bad += 1
print('audio paths ok:', ok, 'bad:', bad)

print('\nALL README EXAMPLES OK')
