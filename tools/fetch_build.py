import base64, re, sys, urllib.parse, urllib.request

def get(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def as_gzip(data):
    if data[:2] == b'\x1f\x8b':
        return data
    try:
        cand = base64.b64decode(data.strip(), validate=False)
        if cand[:2] == b'\x1f\x8b':
            return cand
    except Exception:
        pass
    return None

url = open('site.url').read().strip()
data = get(url)
out = as_gzip(data)
if out is None:
    html = data.decode('utf-8', 'ignore')
    action = re.search(r'<form[^>]+action="([^"]+)"', html)
    inputs = dict(re.findall(r'<input[^>]+name="([^"]+)"[^>]+value="([^"]*)"', html))
    print('interstitial page, form:', bool(action), 'inputs:', list(inputs)[:6])
    if action and inputs:
        sep = '&' if '?' in action.group(1) else '?'
        out = as_gzip(get(action.group(1) + sep + urllib.parse.urlencode(inputs)))
if out is None:
    sys.stderr.write('not a gzip payload, first bytes: ' + repr(data[:120]) + '\n')
    sys.exit(1)
open('site.tar.gz', 'wb').write(out)
print('staged build downloaded:', len(out), 'bytes')
