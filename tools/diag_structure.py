import re, glob, os, sys, io, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 1. Are radio "name" attrs always present and unique per question?
no_name = 0
name_dupes_in_section = 0
samples = []

# 2. Paragraph class distribution inside examQuestionText
pcls = collections.Counter()
dk_without_indent = 0
total_blocks = 0

for path in sorted(glob.glob('raw/*/*/*.html')):
    h = open(path, encoding='utf-8', errors='replace').read()
    blocks = [b for b in re.split(r'<li class="examListItem[^"]*">', h)[1:] if b.strip()]
    names = []
    for b in blocks:
        total_blocks += 1
        qt = re.search(r'<div class="examQuestionText">(.*?)</div>\s*<ol', b, re.S)
        body = qt.group(1) if qt else ''
        for m in re.finditer(r'<p([^>]*)>', body):
            attrs = m.group(1)
            c = re.search(r'class="([^"]*)"', attrs)
            pcls[c.group(1) if c else '(none)'] += 1
        ex = re.search(r'data-examtype="(\w+)"', b)
        if ex and ex.group(1) == 'dkType' and 'jlpt-dk-indent' not in body:
            dk_without_indent += 1
        nm = re.search(r'class="examQuestionInput"[^>]*name="([^"]+)"', b)
        if nm:
            names.append(nm.group(1))
        else:
            no_name += 1
    if len(names) != len(set(names)):
        name_dupes_in_section += 1
        if len(samples) < 3:
            samples.append((path, [n for n, c in collections.Counter(names).items() if c > 1][:5]))

print('total blocks scanned:', total_blocks)
print('blocks with no radio name attr:', no_name)
print('sections with duplicate radio names:', name_dupes_in_section)
for s in samples:
    print('   ', s)
print()
print('paragraph classes inside examQuestionText:')
for k, v in pcls.most_common(20):
    print('  %-24s %d' % (k, v))
print()
print('dkType blocks WITHOUT jlpt-dk-indent:', dk_without_indent)
