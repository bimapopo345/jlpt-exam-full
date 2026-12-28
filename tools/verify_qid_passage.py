import json, glob, os, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tot = 0
ids = collections.Counter()
dup_scope = collections.defaultdict(list)
per_exam_dup = 0
passage_q = 0
passage_by_cat = collections.Counter()
dokkai_q = 0
dokkai_with_passage = 0
q_no_dupe_sections = 0
no_qid = 0

for path in sorted(glob.glob('json/*/*.json')):
    base = os.path.basename(path)
    if base.startswith('_'):
        continue
    e = json.load(open(path, encoding='utf-8'))
    seen = set()
    for s in e['sections']:
        nos = [q['q_no'] for q in s['questions']]
        if len(nos) != len(set(nos)):
            q_no_dupe_sections += 1
        for q in s['questions']:
            tot += 1
            qid = q.get('q_id')
            if not qid:
                no_qid += 1
                continue
            if qid in seen:
                per_exam_dup += 1
                dup_scope[path].append(qid)
            seen.add(qid)
            ids[qid] += 1

            if q.get('passage'):
                passage_q += 1
                passage_by_cat[q['category']] += 1
            if q.get('subgroup') == 'dokkai':
                dokkai_q += 1
                if q.get('passage'):
                    dokkai_with_passage += 1

print('=== q_id ===')
print('  total questions        :', tot)
print('  missing q_id           :', no_qid)
print('  duplicate within exam  :', per_exam_dup)
print('  exams with duplicates  :', len(dup_scope))
if dup_scope:
    for k, v in list(dup_scope.items())[:3]:
        print('    ', k, v[:5])

print('\n=== passage ===')
print('  questions with passage :', passage_q)
print('  dokkai questions       :', dokkai_q)
print('  dokkai w/ passage      :', dokkai_with_passage)
print('  q_no still duplicated in section:', q_no_dupe_sections)

print('\n=== passage by category ===')
for k, v in passage_by_cat.most_common():
    print('  %-18s %d' % (k, v))
