import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

h = open('raw/n3/201207/choukai.html', encoding='utf-8', errors='replace').read()
blocks = re.split(r'<li class="examListItem[^"]*">', h)[1:]
print('choukai blocks:', len(blocks))
for i, b in enumerate(blocks[:4], 1):
    print('=' * 20, 'block', i, 'len', len(b))
    print('data-point:', re.findall(r'data-point="(\d+)"', b)[:8])
    # show option area
    m = re.search(r'<ol[^>]*>.*?</ol>', b, re.S)
    print('OPTIONS AREA:', (m.group(0)[:900] if m else 'NONE'))
    print('has examQuestionList:', 'examQuestionList' in b)
    print('radios:', re.findall(r'<input[^>]*type="radio"[^>]*>', b)[:6])
    print()
