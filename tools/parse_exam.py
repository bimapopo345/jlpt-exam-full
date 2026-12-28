"""
testjlpt.com JLPT exam parser  (v2)
----------------------------------
Raw HTML source: admin-ajax.php -> action=jlptExamShow_New -> data.htmlData

Verified markup contract
------------------------
<li class="examListItem">
  <div class="examQuestion">
    <div class="examQuestionText">
       <p class="jlpt_ques_tit">問題N <instruction></p>
       <p><span class="j-waku-q">NUM</span><span class="j-tool">stem</span></p>
       <img src="...">                       # dokkai / choukai figures
       <div class="jlpt-dk-passage">...      # reading passage (dokkai)
    </div>
    <ol class="examQuestionList" data-examtype="mgType|bpType|dkType|ckType">
      <li class="examQuestionListItem" data-point="0|1|2|3">
        <label><input class="examQuestionInput" type="radio" value="N">option</label>
      </li>
    </ol>
    <div class="jlpt-scr-cont">...            # choukai transcript
  </div>
</li>

Answer key rule
---------------
data-point is NOT boolean:
   0        -> wrong
   >=1      -> correct (2/3 appear on ordering questions where several
               points are awarded in sequence)
So "correct" = int(data-point) > 0.
"""
import re, json, os, sys, io
from html import unescape

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

RUBY = re.compile(r'<ruby>(.*?)<rt>(.*?)</rt></ruby>', re.S)
TAG = re.compile(r'<[^>]+>')
# Vietnamese/other translation blocks that plugin injects
TRANSLATION = re.compile(
    r'<p class="j_tttext[^"]*">(.*?)</p>|<p class="j-hide-3[^"]*">(.*?)</p>|'
    r'<p class="j_tttext_off[^"]*">(.*?)</p>', re.S)


def clean(html, keep_translation=False):
    if html is None:
        return ''
    s = html
    if not keep_translation:
        s = re.sub(r'<p class="j_tttext[^"]*">.*?</p>', '', s, flags=re.S)
        s = re.sub(r'<p class="j-hide-3[^"]*">.*?</p>', '', s, flags=re.S)
        s = re.sub(r'<span class="j_tttext_off[^"]*"></span>', '', s)
        s = re.sub(r'<span class="j_tttext_off[^"]*">.*?</span>', '', s, flags=re.S)
    s = RUBY.sub(lambda m: '%s(%s)' % (TAG.sub('', m.group(1)).strip(),
                                       TAG.sub('', m.group(2)).strip()), s)
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>', '\n', s)
    s = TAG.sub('', s)
    s = unescape(s)
    s = re.sub(r'[ \t\u3000]+', ' ', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


def translations(html):
    out = []
    for m in TRANSLATION.finditer(html or ''):
        raw = next((g for g in m.groups() if g), None)
        if not raw:
            continue
        t = clean(raw, keep_translation=True)
        if t:
            out.append(t)
    return out


def images(html):
    return sorted(set(re.findall(r'<img[^>]+src="([^"]+)"', html)))


def audios(html):
    out = []
    for m in re.finditer(r'<audio([^>]*)>(.*?)</audio>', html, re.S):
        attrs, inner = m.group(1), m.group(2)
        aid = re.search(r'id="([^"]+)"', attrs)
        src = re.search(r'<source[^>]+src="([^"]+)"', inner)
        md = re.search(r'data-mdnumber="(\d+)"', attrs)
        qt = re.search(r'data-qtnumber="(\d+)"', attrs)
        out.append({
            'id': aid.group(1) if aid else None,
            'md': int(md.group(1)) if md else None,
            'question': int(qt.group(1)) if qt else None,
            'src': src.group(1) if src else None,
        })
    # audio container carries data-mdnumber on the wrapper div
    for m in re.finditer(r'<div class="jlpt_aud_div" data-mdnumber="(\d+)" data-qtnumber="(\d+)"', html):
        pass
    return out


def blocks(html):
    return [b for b in re.split(r'<li class="examListItem[^"]*">', html)[1:] if b.strip()]


def mondai_header(block):
    """N1-N3 label sections 問題N; N4-N5 use the hiragana form もんだいN."""
    tits = re.findall(r'<p class="jlpt_ques_tit">(.*?)</p>', block, re.S)
    nums = re.findall(r'<p class="jlpt_quest_num">(.*?)</p>', block, re.S)
    cands = [clean(t) for t in tits] + [clean(n) for n in nums]
    for head in cands:
        m = re.match(r'(?:問題|もんだい)\s*(\d+)', head)
        if m:
            return '問題%s' % m.group(1), head[m.end():].strip()
    return None, ''


def options_of(block):
    opts = []
    for m in re.finditer(
            r'<li class="examQuestionListItem"[^>]*data-point="(\d+)"[^>]*>\s*<span></span>\s*'
            r'<label>\s*<input[^>]*value="(\d+)"[^>]*>(.*?)</label>', block, re.S):
        point, value, body = m.groups()
        opts.append({
            'value': int(value),
            'text': clean(body),
            'translations': translations(body),
            'correct': int(point) > 0,
            'points': int(point),
        })
    return opts


# Paragraph classes that are metadata, not question content.
HEADER_PARAS = ('jlpt_ques_tit', 'jlpt_quest_num', 'jlpt_renshuu')
# Paragraph classes that carry the dokkai reading body.
PASSAGE_CLASSES = ('jlpt-dk-indent', 'jlpt-dk-khung')


def _split_paras(body):
    """Yield (outer_html, inner_html, class_attr) for every top-level <p>/<div>.

    The source nests paragraphs inside <div class="jlpt-dk-khung">, so this walks
    the markup instead of assuming a flat <p> list.
    """
    for m in re.finditer(
            r'<(p|div)\b([^>]*)>(.*?)</\1>', body, re.S):
        attrs = m.group(2)
        cm = re.search(r'class="([^"]*)"', attrs)
        yield m.group(0), m.group(3), (cm.group(1) if cm else '')


def split_stem_passage(body, section_key, is_dokkai=False):
    """Separate the reading passage from the question stem.

    Rules derived from the source markup:
      * 問題/もんだい titles       -> dropped (kept in mondai_title)
      * class jlpt-dk-indent/khung -> passage (even when split over many <p>)
      * plain <p> before the first 問題-badge paragraph, ONLY inside a dkType
        block                     -> passage (older papers skip the class)
      * everything else           -> stem

    The plain-paragraph rule must stay scoped to dkType blocks: bunpou 会話
    questions also start with unclassed dialogue paragraphs, and treating those
    as a passage would strip the conversation out of the question stem.
    """
    stem_parts, pass_parts, pass_tr = [], [], []
    seen_badge = False
    for outer, inner, cls in _split_paras(body):
        if any(h in cls for h in HEADER_PARAS):
            continue
        # jlpt-dk-indent is also used for 会話 dialogue inside bunpou questions
        # (verified on bp_5_31 / bp_6_37 of N1 201007), so the class alone does
        # not mean "reading passage" - the block has to be a dkType block.
        is_passage = is_dokkai and any(p in cls for p in PASSAGE_CLASSES)
        has_badge = 'j-waku-q' in inner or 'j-ck-bango' in inner

        if is_passage:
            pass_parts.append(inner)
            pass_tr.extend(translations(inner))
            continue
        if has_badge:
            seen_badge = True
            stem_parts.append(outer)
            continue
        # plain paragraph: only inside a dkType block, before the badge
        if is_dokkai and not seen_badge and 'j-tool' in inner:
            pass_parts.append(inner)
            pass_tr.extend(translations(inner))
            continue
        stem_parts.append(outer)

    passage = clean('\n'.join(pass_parts)) if pass_parts else None
    return '\n'.join(stem_parts), passage, pass_tr


def script_of(block):
    m = re.search(r'<div class="jlpt-scr-cont">(.*?)</div>\s*</div>', block, re.S)
    if m:
        return clean(m.group(1)), translations(m.group(1))
    return None, []


def parse_section(html, section_key):
    qs = []
    mondai, mondai_title = None, ''
    for idx, b in enumerate(blocks(html), 1):
        num, title = mondai_header(b)
        if num:
            mondai, mondai_title = num, title

        qt = re.search(r'<div class="examQuestionText">(.*?)</div>\s*<ol', b, re.S)
        body_html = qt.group(1) if qt else ''

        opts = options_of(b)
        if not opts:
            continue

        badge = re.search(r'<span class="j-waku-q">(\d+)</span>', b)
        qno = int(badge.group(1)) if badge else None
        if qno is None:
            b2 = re.search(r'class="j-ck-bango">(\d+)番', b)
            qno = int(b2.group(1)) if b2 else idx

        subgroup = None
        sg = re.search(r'data-examtype="(\w+)"', b)
        if sg:
            subgroup = {'mgType': 'moji_goi', 'bpType': 'bunpou',
                        'dkType': 'dokkai', 'ckType': 'choukai'}.get(sg.group(1), sg.group(1))

        # Stable unique identifier within the exam. The source names each radio
        # group "<section>_<mondai>_<qno>" (mg_1_1, bp_2_18, ck_4_11) and the
        # diagnostic pass found 0 blocks without it and 0 duplicates.
        nm = re.search(r'class="examQuestionInput"[^>]*\bname="([^"]+)"', b)
        if nm:
            q_id = nm.group(1)
        else:
            mondai_no = re.sub(r'\D', '', mondai or '') or '0'
            q_id = '%s_%s_%s' % (section_key, mondai_no, qno)

        answer = next((o['value'] for o in opts if o['correct']), None)
        stem_html, passage, passage_tr = split_stem_passage(
            body_html, section_key, is_dokkai=(subgroup == 'dokkai'))
        script, script_tr = script_of(b)

        qs.append({
            'q_id': q_id,
            'q_no': qno,
            'mondai': mondai,
            'mondai_title': mondai_title,
            'subgroup': subgroup,
            'stem': clean(stem_html),
            'stem_translations': translations(stem_html),
            'passage': passage,
            'passage_translations': passage_tr,
            'options': opts,
            'answer': answer,
            'images': images(body_html),
            'audio': audios(b),
            'script': script,
            'script_translations': script_tr,
        })
    return qs


SECTION_MAP = [('moji_goi.html', 'moji_goi', '文字・語彙', 'Vocabulary'),
               ('bunpou_dokkai.html', 'bunpou_dokkai', '文法・読解', 'Grammar & Reading'),
               ('choukai.html', 'choukai', '聴解', 'Listening')]


SLUG_KIND = {'shin': 'textbook', 'zet': 'mock'}


def load_titles():
    """Titles harvested from the exam pages (recon/special_harvest.json)."""
    p = 'recon/special_harvest.json'
    if not os.path.exists(p):
        return {}
    try:
        return {(m['level'], m['slug']): m.get('title', '')
                for m in json.load(open(p, encoding='utf-8'))}
    except Exception:
        return {}


def turn_meta(turn):
    """Date turns are YYYYMM; the extra exams use slugs (shin1-8, zet1-3).

    Slug exams are textbook/mock volumes (新日本語N4_1, 完全模試N4_1). The source
    publishes no exam date for them, so year/month stay null while date_known
    records that this is absent-by-design rather than a parsing gap.
    """
    t = str(turn)
    if t.isdigit() and len(t) == 6:
        return {'turn': t, 'year': int(t[:4]), 'month': int(t[4:]),
                'date_known': True, 'exam_type': 'official_past_paper'}
    base = t.rstrip('0123456789') or t
    num = t[len(base):]
    return {'turn': t, 'year': None, 'month': None, 'date_known': False,
            'exam_type': SLUG_KIND.get(base, 'supplementary'),
            'series': base, 'series_no': int(num) if num.isdigit() else None}


def build_exam(level, turn, raw_dir):
    exam = {
        'level': level.upper(),
        'source': 'https://testjlpt.com/en/jlpt-%s-test-%s/' % (level, turn),
        'sections': [],
    }
    exam.update(turn_meta(turn))
    title = load_titles().get((level, str(turn)))
    if title:
        exam['title'] = title
    total = 0
    answered = 0
    for fname, key, label_jp, label_en in SECTION_MAP:
        p = os.path.join(raw_dir, fname)
        if not os.path.exists(p):
            continue
        html = open(p, encoding='utf-8', errors='replace').read()
        qs = parse_section(html, key)
        # group by mondai for a friendlier structure
        groups = []
        for q in qs:
            if groups and groups[-1]['mondai'] == q['mondai']:
                groups[-1]['questions'].append(q)
            else:
                groups.append({'mondai': q['mondai'],
                               'title': q['mondai_title'],
                               'questions': [q]})
        exam['sections'].append({
            'key': key,
            'label_jp': label_jp,
            'label_en': label_en,
            'count': len(qs),
            'mondai_groups': groups,
            'questions': qs,
        })
        total += len(qs)
        answered += sum(1 for q in qs if q['answer'] is not None)
    exam['total_questions'] = total
    exam['answered'] = answered
    exam['answer_coverage'] = round(answered / total, 4) if total else 0
    return exam


def main():
    made = skipped = 0
    stats = {'questions': 0, 'answered': 0}
    for lv in sorted(os.listdir('raw')):
        lvdir = os.path.join('raw', lv)
        if not os.path.isdir(lvdir):
            continue
        outdir = os.path.join('json', lv)
        os.makedirs(outdir, exist_ok=True)
        for turn in sorted(os.listdir(lvdir)):
            tdir = os.path.join(lvdir, turn)
            if not os.path.isdir(tdir):
                continue
            exam = build_exam(lv, turn, tdir)
            if exam['total_questions'] == 0:
                skipped += 1
                continue
            with open(os.path.join(outdir, '%s.json' % turn), 'w', encoding='utf-8') as f:
                json.dump(exam, f, ensure_ascii=False, indent=1)
            made += 1
            stats['questions'] += exam['total_questions']
            stats['answered'] += exam['answered']
            print('%-3s %s  q=%-4d answered=%-4d (%5.1f%%)'
                  % (lv, turn, exam['total_questions'], exam['answered'],
                     exam['answer_coverage'] * 100))
    print('\nJSON written: %d   skipped: %d' % (made, skipped))
    print('questions: %d   answered: %d (%.1f%%)'
          % (stats['questions'], stats['answered'],
             100.0 * stats['answered'] / max(stats['questions'], 1)))


if __name__ == '__main__':
    main()
