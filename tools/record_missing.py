"""Record the media files that genuinely 404 on the source (not the MDs->MD1 aliases)."""
import json, glob, os, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

missing = []
for f in sorted(glob.glob('json/*/*.json')):
    if '_index' in f or '_missing' in f:
        continue
    e = json.load(open(f, encoding='utf-8'))
    for s in e['sections']:
        for q in s['questions']:
            for img in q['images']:
                if not img['available']:
                    missing.append({
                        'type': 'image', 'level': e['level'], 'turn': e['turn'],
                        'section': s['key'], 'q_no': q['q_no'],
                        'url': img['url'], 'reason': 'http404'})
            for a in q['audio']:
                if not a['available']:
                    missing.append({
                        'type': 'audio', 'level': e['level'], 'turn': e['turn'],
                        'section': s['key'], 'q_no': q['q_no'],
                        'url': a['src'], 'reason': 'http404',
                        'note': 'source-side missing; verified no MDs/MD1/MP3 variant exists'})

with open('json/_missing_media.json', 'w', encoding='utf-8') as fh:
    json.dump({'count': len(missing), 'items': missing}, fh,
              ensure_ascii=False, indent=1)

print('recorded missing media:', len(missing))
for m in missing:
    print(' ', m['type'], m['level'], m['turn'], m['url'])
