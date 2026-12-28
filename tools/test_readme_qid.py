import json, os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

exam = json.load(open('json/n3/201207.json', encoding='utf-8'))

# --- §6.7 start_exam / grade (q_id-keyed) ---
def start_exam(exam):
    session = {'level': exam['level'], 'turn': exam['turn'], 'sections': []}
    for s in exam['sections']:
        questions = []
        for q in s['questions']:
            questions.append({
                'q_id': q['q_id'], 'q_no': q['q_no'], 'stem': q['stem'],
                'passage': q['passage'],
                'options': [{'value': o['value'], 'text': o['text']} for o in q['options']],
                'images': q.get('images', []), 'audio': q.get('audio', []),
            })
        session['sections'].append({'key': s['key'], 'label': s['label_en'],
                                    'count': s['count'], 'questions': questions})
    return session


def grade(exam, answers):
    result = {}
    for s in exam['sections']:
        picked = answers.get(s['key'], {})
        correct = sum(1 for q in s['questions'] if picked.get(q['q_id']) == q['answer'])
        result[s['key']] = {'correct': correct, 'total': s['count'],
                            'percent': round(100 * correct / s['count'], 1)}
    return result


sess = start_exam(exam)
first = sess['sections'][0]['questions'][0]
print('start_exam first question keys:', list(first))
assert 'answer' not in first, 'answer leaked into session!'

full = {s['key']: {q['q_id']: q['answer'] for q in s['questions']} for s in exam['sections']}
print('grade all-correct (q_id keyed):', grade(exam, full))
for k, v in grade(exam, full).items():
    assert v['percent'] == 100.0, f'{k} not 100%'

# --- proof that q_no keying is broken ---
broken = {s['key']: {q['q_no']: q['answer'] for q in s['questions']} for s in exam['sections']}
print('grade all-correct (q_no keyed, the old bug):', grade(exam, broken))

# --- §6.12 progress helpers ---
PROGRESS = os.path.join(os.environ['TEMP'], '_test_progress.json')
if os.path.exists(PROGRESS):
    os.remove(PROGRESS)


def load_progress():
    return json.load(open(PROGRESS, encoding='utf-8')) if os.path.exists(PROGRESS) else {}


def save_answer(level, turn, section, q_id, picked):
    p = load_progress()
    p.setdefault(level, {}).setdefault(turn, {}).setdefault(section, {})[q_id] = picked
    json.dump(p, open(PROGRESS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def score(level, turn):
    p = load_progress().get(level, {}).get(turn, {})
    exam2 = json.load(open(f'json/{level}/{turn}.json', encoding='utf-8'))
    out = {}
    for s in exam2['sections']:
        picked = p.get(s['key'], {})
        ok = sum(1 for q in s['questions'] if picked.get(q['q_id']) == q['answer'])
        out[s['key']] = f'{ok}/{s["count"]}'
    return out


save_answer('n3', '201207', 'choukai', 'ck_1_1', 4)   # 4 is the real answer
result = score('n3', '201207')
print('score after 1 correct choukai answer:', result)
assert result['choukai'] == '1/28', result
os.remove(PROGRESS)

print('\nALL README SNIPPETS OK')
