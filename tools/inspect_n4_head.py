import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

h = open('raw/n4/201107/moji_goi.html', encoding='utf-8', errors='replace').read()
print('LEN', len(h))
print(h[:1800])
print()
print('--- classes with ques/mondai ---')
print(sorted(set(re.findall(r'class="([^"]*(?:ques|mondai)[^"]*)"', h))))
print()
print('--- first li block ---')
b = re.split(r'<li class="examListItem[^"]*">', h)[1]
print(b[:1200])
