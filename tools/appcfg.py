import re, sys, io, json, urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'

fn = sys.argv[1] if len(sys.argv) > 1 else 'recon/page.html'
h = open(fn, encoding='utf-8', errors='replace').read()

nonce = re.search(r"jlptExamShowAjax\s*=\s*\{[^}]*nonce:\s*'([0-9a-f]+)'", h)
print('ajax nonce:', nonce.group(1) if nonce else None)

# data-examtypeobj
for m in re.finditer(r'data-examtypeobj="([^"]*)"', h):
    print('examtypeobj:', repr(m.group(1)))
print('imgs:', len(re.findall(r'data-examtypeobj', h)))

# top show api config
for m in re.finditer(r'(examTopShowApi|jlptResultsViewApi_New|jlptResultsSaveApi)\s*=\s*(\{.*?\});', h, re.S):
    print(m.group(1), m.group(2)[:300])
