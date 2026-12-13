import re, sys, urllib.request, urllib.parse

def get(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

url = open('site.url').read().strip()
data = get(url)
if data[:2] != b'\x1f\x8b':
    html = data.decode('utf-8', 'ignore')
    action = re.search(r'<form[^>]+action="([^"]+)"', html)
    inputs = dict(re.findall(r'<input[^>]+name="([^"]+)"[^>]+value="([^"]*)"', html))
    print('interstitial page, form:', bool(action), 'inputs:', list(inputs)[:6])
    if action and inputs:
        sep = '&' if '?' in action.group(1) else '?'
        data = get(action.group(1) + sep + urllib.parse.urlencode(inputs))
if data[:2] != b'\x1f\x8b':
    sys.stderr.write('not a gzip payload, first bytes: ' + repr(data[:300]) + '\n')
    sys.exit(1)
open('site.tar.gz', 'wb').write(data)
print('staged build downloaded:', len(data), 'bytes')
