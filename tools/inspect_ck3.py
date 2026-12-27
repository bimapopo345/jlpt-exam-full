import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

h = open('raw/n1/201007/choukai.html', encoding='utf-8', errors='replace').read()
blocks = re.split(r'<li class="examListItem[^"]*">', h)[1:]
print('total blocks:', len(blocks))
for i, b in enumerate(blocks, 1):
    n = len(re.findall(r'class="examQuestionListItem"', b))
    print('block', i, 'options:', n, 'mondai:', re.findall(r'jlpt_ques_tit">([^<]{0,40})', b)[:1])

# show the first 3-option block in full
for b in blocks:
    if len(re.findall(r'class="examQuestionListItem"', b)) == 3:
        print('\n=== FULL 3-OPTION BLOCK ===')
        print(b[:3500])
        break
