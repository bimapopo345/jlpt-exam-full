import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

fn = sys.argv[1]
h = open(fn, encoding='utf-8', errors='replace').read()

for pat in ['examQuestionList', 'examQuestionListItem', 'examQuestion"', 'mp3', 'images/', 'section-head']:
    print('###', pat, len(re.findall(re.escape(pat), h)))

i = h.find('id="examContent"')
print('examContent id at', i)
if i < 0:
    m = re.search(r'class="[^"]*examContent[^"]*"', h)
    i = m.start() if m else -1
print('anchor', i)
print(h[max(0,i-500):i+6000])
