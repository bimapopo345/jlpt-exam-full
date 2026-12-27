import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

fn = sys.argv[1]
h = open(fn, encoding='utf-8', errors='replace').read()
print('LEN', len(h))
print(h[:7000])
