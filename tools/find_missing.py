import re
h = open('raw/n2/202307/choukai.html', encoding='utf-8', errors='replace').read()
srcs = sorted(set(re.findall(r'<source[^>]+src="([^"]+)"', h)))
for s in srcs:
    if 'MD4' in s or 'MD' in s:
        print(s)
