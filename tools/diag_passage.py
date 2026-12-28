import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

h = open('raw/n2/201207/bunpou_dokkai.html', encoding='utf-8', errors='replace').read()
blocks = re.split(r'<li class="examListItem[^"]*">', h)[1:]
print('blocks:', len(blocks))

# find the first dokkai block (問題10-ish) and dump full markup
for i, b in enumerate(blocks, 1):
    m = re.search(r'<span class="j-waku-q">(\d+)</span>', b)
    qno = int(m.group(1)) if m else None
    ex = re.search(r'data-examtype="(\w+)"', b)
    if ex and ex.group(1) == 'dkType':
        print('=' * 30, 'block', i, 'q_no', qno, 'len', len(b))
        print(b[:4000])
        break
