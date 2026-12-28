import json, re, hashlib, pathlib, sys, urllib.request

items = json.loads(pathlib.Path('scholarships.json').read_text(encoding='utf-8'))['items']
store = pathlib.Path('hashes.json')
old = json.loads(store.read_text()) if store.exists() else {}
new, changed, failed = dict(old), [], []

for o in items:
    try:
        req = urllib.request.Request(o['url'], headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore')
        text = re.sub(r'(?is)<(script|style).*?</\1>|<[^>]+>', ' ', html)
        digest = hashlib.sha256(' '.join(text.split()).encode()).hexdigest()
        if o['id'] in old and old[o['id']] != digest:
            changed.append(o)
        new[o['id']] = digest
    except Exception as e:
        failed.append(f"{o['name']}: {e}")

store.write_text(json.dumps(new, indent=2))
for o in changed:
    print(f"CHANGED: {o['name']} {o['url']}")
for f in failed:
    print('COULD NOT CHECK:', f)
pathlib.Path('changed.flag').write_text('1') if changed else None
