"""Validasi snippet kode di README §9: Python harus compile, JS harus lolos node --check."""
import re, sys, io, os, subprocess, tempfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

src = open('README.md', encoding='utf-8').read()
i = src.find('## 9. Bangun Bot')
j = src.find('## 10. Cakupan')
sect = src[i:j]

blocks = re.findall(r'```(python|javascript|bash|json)\n(.*?)```', sect, re.S)
print('code blocks in §9:', len(blocks))

ok = fail = 0
tmp = tempfile.mkdtemp()

for n, (lang, code) in enumerate(blocks, 1):
    head = code.strip().splitlines()[0][:60]
    if lang == 'python':
        path = os.path.join(tmp, 'b%d.py' % n)
        open(path, 'w', encoding='utf-8').write(code)
        r = subprocess.run([sys.executable, '-c',
                            'import py_compile,sys; py_compile.compile(sys.argv[1], doraise=True)',
                            path], capture_output=True, text=True)
        if r.returncode == 0:
            ok += 1
            print('  [OK]   py #%d  %s' % (n, head))
        else:
            fail += 1
            print('  [FAIL] py #%d  %s' % (n, head))
            print('        ', r.stderr.strip().splitlines()[-1][:200])
    elif lang == 'javascript':
        path = os.path.join(tmp, 'b%d.mjs' % n)
        open(path, 'w', encoding='utf-8').write(code)
        r = subprocess.run(['node', '--check', path], capture_output=True, text=True)
        if r.returncode == 0:
            ok += 1
            print('  [OK]   js #%d  %s' % (n, head))
        else:
            fail += 1
            print('  [FAIL] js #%d  %s' % (n, head))
            print('        ', r.stderr.strip()[:200])
    else:
        print('  [skip] %s #%d  %s' % (lang, n, head))

print('\nOK: %d  FAIL: %d' % (ok, fail))
sys.exit(1 if fail else 0)
