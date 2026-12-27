import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

fn = sys.argv[1]
h = open(fn, encoding='utf-8', errors='replace').read()

# find all ajax calls
for m in re.finditer(r'(ajaxurl|admin-ajax\.php|\\\$\.(?:post|get|ajax)\s*\(|fetch\s*\()', h):
    s = max(0, m.start() - 200)
    chunk = h[s:m.start() + 400]
    print('---', m.start(), m.group(0))
    print(chunk.replace('\n', ' ')[:600])
    print()
