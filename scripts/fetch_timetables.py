#!/usr/bin/env python3
"""Download the official PTT PDFs (SHA-256 checked) into data/timetables/pdf/ (not committed).

Official CR/WR sites first (set MSR_PROXY to an Indian-exit HTTP proxy; they refuse other connections),
then the pinned Rush Hour mirror for files it keeps. One request at a time, with a pause between files.
"""
import hashlib, os, urllib.parse, urllib.request, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timetable_sources import SOURCES, MIRROR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'timetables', 'pdf'); os.makedirs(OUT, exist_ok=True)
proxy = os.environ.get('MSR_PROXY')
opener = urllib.request.build_opener(*([urllib.request.ProxyHandler({'http': proxy, 'https': proxy})] if proxy else []))
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mumbai-Suburban-Rail-GTFS/0.3 (+https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS)'})
    return opener.open(req, timeout=120).read()
for s in SOURCES:
    p = os.path.join(OUT, s['local'])
    if not os.path.exists(p):
        urls = [s['base'] + urllib.parse.quote(s['file'])] + ([MIRROR + urllib.parse.quote(s['local'])] if s.get('mirror') else [])
        for u in urls:
            try:
                data = get(u)
            except Exception as e:
                print('failed', u, e); continue
            if hashlib.sha256(data).hexdigest() == s['sha256']:
                open(p, 'wb').write(data); break
            print('SHA-256 mismatch', u)
        time.sleep(3)
    if not os.path.exists(p): raise SystemExit(f"could not fetch {s['file']}")
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if h != s['sha256']: raise SystemExit(f"SHA-256 mismatch for {s['file']}: {h}")
    print('ok', s['id'], s['file'])
