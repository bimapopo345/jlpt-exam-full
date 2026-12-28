"""Post-process: add kanji/kotoba sub-classification + missing_media flags + index files."""
import json, os, sys, io, re, collections

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

MEDIA = 'media'


def url_to_rel(url):
    import urllib.parse
    p = urllib.parse.urlparse(url)
    path = urllib.parse.unquote(p.path)
    m = re.search(r'/wp-content/uploads/(.+)$', path)
    rel = (m.group(1) if m else path.strip('/')).replace(':', '_')
    return os.path.join(MEDIA, rel)


def resolve_audio(url):
    """The source publishes some audio with a broken 'MDs (n).m4a' name while the
    real file on disk is 'MD1 (n).m4a'. Keep the original URL untouched and
    return the resolved variant + which local path satisfied it."""
    direct = url_to_rel(url)
    if os.path.exists(direct):
        return None, direct
    fixed = re.sub(r'MD([sS])((?:\s|%20)*\(\d+\))?\.', r'MD1\2.', url)
    if fixed != url:
        alt = url_to_rel(fixed)
        if os.path.exists(alt):
            return fixed, alt
    return None, direct


def classify(section_key, mondai, title, subgroup=None):
    """Map 問題N -> fine-grained JLPT category.

    Official JLPT structure:
      N1/N2  : 文字・語彙 (kanji reading, kanji writing, goi) / 文法・読解 / 聴解
      N3-N5  : 文字・語彙 (kanji reading, kanji writing, goi) / 文法・読解 / 聴解

    The 問題 title alone is not reliable: 問題13 is "下を読んで…" (no 文章 /
    パッセージ keyword) yet is a dokkai block. The per-question subgroup scraped
    from data-examtype is the authoritative signal.
    """
    t = title or ''
    if section_key == 'moji_goi':
        if '読み方' in t:
            return 'kanji_reading'          # 漢字読み
        if '漢字' in t and ('書' in t or '入る' in t):
            return 'kanji_writing'          # 表記
        if '同じ' in t and '使' in t:
            return 'goi_usage'              # 文脈規定/言い換え
        if '意味' in t:
            return 'goi_meaning'
        return 'goi'
    if section_key == 'bunpou_dokkai':
        # dkType blocks are reading comprehension regardless of the wording of
        # the 問題 heading (問題13 uses "下を読んで…" with no 文章/パッセージ).
        if subgroup == 'dokkai':
            return 'dokkai_passage'
        if '★' in t:
            return 'bunpou_ordering'        # 文の組み立て
        if '文章' in t or 'パッセージ' in t:
            return 'dokkai_passage'
        if '（' in t and '入れる' in t:
            return 'bunpou_fill'
        if '意味' in t or '近い' in t:
            return 'bunpou_paraphrase'
        # fall back on examtype captured per question
        return 'bunpou'
    if section_key == 'choukai':
        if '課題' in t:
            return 'choukai_task'
        if 'ポイント' in t:
            return 'choukai_point'
        if '概要' in t:
            return 'choukai_summary'
        if '発話表現' in t:
            return 'choukai_expression'
        return 'choukai'
    return section_key


def main():
    levels = collections.defaultdict(dict)
    grand = collections.Counter()
    missing_total = 0

    for lv in sorted(os.listdir('json')):
        d = os.path.join('json', lv)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith('.json') or fn.startswith('_'):
                continue
            p = os.path.join(d, fn)
            e = json.load(open(p, encoding='utf-8'))
            turn = e['turn']
            counts = collections.Counter()
            for s in e['sections']:
                for q in s['questions']:
                    cat = classify(s['key'], q['mondai'], q['mondai_title'],
                                   q.get('subgroup'))
                    q['category'] = cat
                    counts[cat] += 1
                    grand[cat] += 1

                    # media presence
                    imgs = []
                    for u in q['images']:
                        # idempotent: a re-run sees the already-expanded dict
                        url = u['url'] if isinstance(u, dict) else u
                        rel = url_to_rel(url)
                        imgs.append({'url': url, 'local': rel.replace('\\', '/'),
                                     'available': os.path.exists(rel)})
                    q['images'] = imgs
                    auds = []
                    for a in q['audio']:
                        if not a.get('src'):
                            continue
                        resolved, rel = resolve_audio(a['src'])
                        a2 = dict(a)
                        a2['local'] = rel.replace('\\', '/')
                        a2['available'] = os.path.exists(rel)
                        if resolved:
                            a2['resolved_src'] = resolved
                        auds.append(a2)
                    q['audio'] = auds
                    miss = sum(1 for i in imgs if not i['available']) + \
                           sum(1 for a in auds if not a['available'])
                    if miss:
                        missing_total += miss
                        q['missing_media'] = miss
                s['categories'] = dict(collections.Counter(
                    classify(s['key'], q['mondai'], q['mondai_title'], q.get('subgroup'))
                    for q in s['questions']))
            e['category_counts'] = dict(counts)
            e['media_missing'] = sum(q.get('missing_media', 0) for s in e['sections'] for q in s['questions'])
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(e, f, ensure_ascii=False, indent=1)
            levels[lv][turn] = {
                'questions': e['total_questions'],
                'answered': e['answered'],
                'year': e['year'], 'month': e['month'],
                'categories': e['category_counts'],
                'media_missing': e['media_missing'],
            }

    # per-level + root indexes
    for lv, turns in levels.items():
        idx = {'level': lv.upper(), 'exams': len(turns),
               'questions': sum(v['questions'] for v in turns.values()),
               'turns': dict(sorted(turns.items()))}
        json.dump(idx, open('json/%s/_index.json' % lv, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)

    root = {'generated_from': 'https://testjlpt.com',
            'levels': {}, 'total_questions': 0, 'total_exams': 0}
    for lv, turns in sorted(levels.items()):
        root['levels'][lv.upper()] = {
            'exams': len(turns),
            'questions': sum(v['questions'] for v in turns.values()),
            'years': sorted({v['year'] for v in turns.values() if v['year']}),
            'turns': sorted(turns),
        }
        root['total_questions'] += sum(v['questions'] for v in turns.values())
        root['total_exams'] += len(turns)
    json.dump(root, open('json/index.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    print('categories:', dict(grand))
    print('total questions:', root['total_questions'], '| exams:', root['total_exams'])
    print('media files missing:', missing_total)


if __name__ == '__main__':
    main()
