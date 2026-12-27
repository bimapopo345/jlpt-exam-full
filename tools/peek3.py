import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

fn = sys.argv[1]
h = open(fn, encoding='utf-8', errors='replace').read()

seg = h[120818:126500]
print(seg)
print('\n\n==== jlptTopShowApi / nonce declarations ====')
for m in re.finditer(r'(jlptResultsViewApi_New|jlptResultsSaveApi|examTopShowApi|jlptExamShowAjax)\s*=\s*\{[^}]*\}', h):
    print(m.start(), m.group(0))
