import re, sys, io, json
import urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
BASE = 'https://testjlpt.com'
AJAX = BASE + '/wp-admin/admin-ajax.php'
REF = BASE + '/en/jlpt-n3-test-201207/'

def call(url, data=None, ref=REF, method=None):
    hd = {'User-Agent': UA, 'Accept': '*/*', 'Accept-Language': 'en-US,en;q=0.9'}
    if ref:
        hd.update({'Referer': ref, 'Origin': BASE,
                   'X-Requested-With': 'XMLHttpRequest'})
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        hd['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(url, data=body, headers=hd, method=method)
    try:
        with urllib.request.urlopen(r, timeout=45) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')

BASE_ARGS = {'examLevel': 'n3', 'examTurn': '201207', 'examTypeObj': 'mg', 'lang': 'en'}

print('=== A. candidate ajax actions (anon) ===')
cands = ['jlptExamShow_New', 'jlptExamShow', 'jlpt_exam_show', 'jlptExamShowNew',
         'jlptExamShow_New_ajax', 'jlptexamshow_new', 'jlpt-exam-show',
         'jlptExamReview', 'getJlptExam', 'jlpt_get_exam', 'jlptExamShow_New2',
         'jlptExamShow_New_public', 'jlptExamShow_Nopriv']
for a in cands:
    d = {'action': a, 'nonce': '5403734b27', '_ajax_nonce': '5403734b27'}
    d.update(BASE_ARGS)
    st, b = call(AJAX, d)
    flag = 'PUBLIC' if st == 200 else 'login-only/absent'
    print('  %-24s %s len=%-6d %-18s %r' % (a, st, len(b), flag, b[:70]))

print()
print('=== B. REST jlpt-top-show (GET) ===')
q = urllib.parse.urlencode({'examTurn': '201207', 'examLevel': 'n3', 'lang': 'en'})
st, b = call(BASE + '/wp-json/jlpt/v1/jlpt-top-show?' + q, None, ref=None)
print('  status', st, 'len', len(b))
print('  head:', b[:400])

print()
print('=== C. try examTurn values to test handler existence ===')
for turn in ['201207', '202407', '000000']:
    d = {'action': 'jlptExamShow_New', '_ajax_nonce': '5403734b27'}
    d.update({'examLevel': 'n3', 'examTurn': turn, 'examTypeObj': 'mg', 'lang': 'en'})
    st, b = call(AJAX, d)
    print('  turn=%s -> %s len=%d %r' % (turn, st, len(b), b[:60]))
