import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print('=== N2 202307: audio refs around MD4 (11) ===')
h = open('raw/n2/202307/choukai.html', encoding='utf-8', errors='replace').read()
i = h.find('MD4%20(11)')
while i != -1:
    print('--- at', i)
    print(h[max(0,i-700):i+300].replace('\n', ' ')[:1000])
    print()
    i = h.find('MD4%20(11)', i + 1)

print('\n=== N5 shin4: dk32 image refs ===')
h2 = open('raw/n5/shin4/bunpou_dokkai.html', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'ShinN5D4dk32', h2):
    i = m.start()
    print('--- at', i)
    print(h2[max(0,i-900):i+200].replace('\n', ' ')[:1100])
    print()
