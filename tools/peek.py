import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

fn = sys.argv[1]
h = open(fn, encoding='utf-8', errors='replace').read()

i = h.find('examContent')
print('first examContent at', i)
seg = h[i-2000:i+12000]
print(seg)
