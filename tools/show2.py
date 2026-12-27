import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

for tag in ['bp_dk', 'ck']:
    fn = 'raw/n3/201207/%s.html' % tag
    h = open(fn, encoding='utf-8', errors='replace').read()
    print('=' * 25, tag, len(h))
    print('audio tags:', len(re.findall(r'<audio', h)))
    print('img tags:', len(re.findall(r'<img', h)))
    print('data-examtype vals:', sorted(set(re.findall(r'data-examtype="([^"]+)"', h))))
    print('examListItem:', len(re.findall(r'class="examListItem', h)))
    print('question lists:', len(re.findall(r'class="examQuestionList"', h)))
    for m in re.findall(r'<audio[^>]*>.{0,400}?</audio>', h, re.S)[:3]:
        print('AUDIO:', m[:400])
    for m in re.findall(r'<img[^>]*>', h)[:8]:
        print('IMG:', m[:200])
    print('--- first 2500 chars')
    print(h[:2500])
    print()
