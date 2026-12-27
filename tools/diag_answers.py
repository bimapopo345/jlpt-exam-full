import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

h = open('raw/n3/201207/bunpou_dokkai.html', encoding='utf-8', errors='replace').read()
blocks = re.split(r'<li class="examListItem[^"]*">', h)[1:]
print('blocks:', len(blocks))

# Find blocks that have options but no data-point=1
for i, b in enumerate(blocks, 1):
    pts = re.findall(r'data-point="(\d+)"', b)
    if not pts:
        continue
    if '1' not in pts:
        print('=== block', i, 'data-points:', pts)
        print(b[:1500])
        print()
        if i > 12:
            break
