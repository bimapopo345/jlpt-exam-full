import re, sys, io, json, os
import urllib.request, urllib.parse, http.cookiejar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
BASE = 'https://testjlpt.com'
EMAIL = 'bimapopo345@gmail.com'
PASS = 'Bima1234'

CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
OP.addheaders = [('User-Agent', UA), ('Accept-Language', 'en-US,en;q=0.9')]

def go(url, data=None):
    body = None
    hd = {}
    if data is not None:
        body = urllib.parse.urlencode(data).encode()
        hd['Content-Type'] = 'application/x-www-form-urlencoded'
    r = urllib.request.Request(url, data=body, headers=hd)
    try:
        with OP.open(r, timeout=60) as resp:
            return resp.status, resp.geturl(), resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, url, e.read().decode('utf-8', 'replace')

def cookies():
    return {c.name: c.value for c in CJ}

os.makedirs('recon', exist_ok=True)

# --- 1. login page
st, final, html = go(BASE + '/wp-login.php')
print('login page:', st, final, len(html))
open('recon/login_form.html', 'w', encoding='utf-8').write(html)
print('cookies:', list(cookies().keys()))

# --- 2. submit
st, final, html = go(BASE + '/wp-login.php', {
    'log': EMAIL, 'pwd': PASS, 'wp-submit': 'Log In',
    'redirect_to': BASE + '/en/jlpt-n3-test-201207/',
    'testcookie': '1',
})
print('after login:', st, final, len(html))
logged = any(c.name.startswith('wordpress_logged_in') for c in CJ)
print('logged_in cookie:', logged)
print('cookies:', list(cookies().keys()))
open('recon/after_login.html', 'w', encoding='utf-8').write(html)

err = re.search(r'<div id="login_error"[^>]*>(.*?)</div>', html, re.S)
if err:
    print('LOGIN ERROR:', re.sub(r'<[^>]+>', ' ', err.group(1))[:300])

json.dump(cookies(), open('recon/cookies.json', 'w'), indent=1)
