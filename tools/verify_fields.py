import json, glob, os, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tot = 0
has_answer = 0
opt_with_value = 0
opt_with_correct_flag = 0
opt_with_text = 0
correct_matches_answer = 0
correct_mismatch = []
img_q = 0
audio_q = 0
ck_total = 0
ck_script = 0
ck_audio = 0
q_without_options = []

for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f or '_missing' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            tot += 1
            opts = q['options']
            if not opts:
                q_without_options.append((f, s['key'], q['q_no']))
            if q['answer'] is not None:
                has_answer += 1
            for o in opts:
                if isinstance(o.get('value'), int):
                    opt_with_value += 1
                if o.get('text'):
                    opt_with_text += 1
                if 'correct' in o:
                    opt_with_correct_flag += 1
            # does the option flagged correct match q['answer']?
            flagged = [o['value'] for o in opts if o.get('correct')]
            if flagged and q['answer'] in flagged and len(flagged) >= 1:
                correct_matches_answer += 1
            elif flagged and q['answer'] not in flagged:
                correct_mismatch.append((f, q['q_no'], q['answer'], flagged))
            if q['images']:
                img_q += 1
            if q['audio']:
                audio_q += 1
            if s['key'] == 'choukai':
                ck_total += 1
                if q['script']:
                    ck_script += 1
                if q['audio']:
                    ck_audio += 1

print('=== FIELD COVERAGE ===')
print('  total questions            :', tot)
print('  with answer key            :', has_answer, '(%.1f%%)' % (100.0*has_answer/tot))
print('  questions with options     :', tot - len(q_without_options))
print('  questions with 0 options   :', len(q_without_options))
print()
print('  option objects total       :', opt_with_correct_flag)
print('  ...has integer value 1-N   :', opt_with_value)
print('  ...has text                :', opt_with_text)
print('  ...has correct flag        :', opt_with_correct_flag)
print()
print('  answer == flagged correct  :', correct_matches_answer)
print('  mismatch answer/correct    :', len(correct_mismatch))
for m in correct_mismatch[:5]:
    print('     ', m)
print()
print('=== MEDIA ATTACHMENT ===')
print('  questions with images      :', img_q)
print('  questions with audio       :', audio_q)
print('  choukai questions          :', ck_total)
print('  choukai with audio         :', ck_audio)
print('  choukai with transcript    :', ck_script)

# distribution of option counts and correct-answer values
cnt = collections.Counter()
ansvals = collections.Counter()
for f in glob.glob('json/*/*.json'):
    if '_index' in f or '_missing' in f:
        continue
    for s in json.load(open(f, encoding='utf-8'))['sections']:
        for q in s['questions']:
            cnt[len(q['options'])] += 1
            if q['answer']:
                ansvals[q['answer']] += 1
print()
print('=== OPTION COUNT DISTRIBUTION ===')
for k, v in sorted(cnt.items()):
    print('  %d options : %d questions' % (k, v))
print()
print('=== CORRECT ANSWER VALUE DISTRIBUTION ===')
for k in sorted(ansvals):
    print('  answer %s : %d' % (k, ansvals[k]))
