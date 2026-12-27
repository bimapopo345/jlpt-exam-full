import re

def url_candidates(url):
    yield url
    fixed = re.sub(r'MD([sS])((?:\s|%20)*\(\d+\))?\.', r'MD1\2.', url)
    if fixed != url:
        yield fixed
        yield fixed.replace('%20', ' ')

tests = [
    'https://testjlpt.com/wp-content/uploads/jlptn1aud/u201012/JLPTN1-201012-MDs%20(1).m4a',
    'https://testjlpt.com/wp-content/uploads/jlptn2aud/u202512/JLPTN2-202512-MDs%20(1).m4a',
    'https://testjlpt.com/wp-content/uploads/jlptn1aud/u201207/JLPTN1-201207-MD1%20(1).m4a',
]
for t in tests:
    print('IN :', t)
    for c in url_candidates(t):
        print('   ->', c)
    print()
