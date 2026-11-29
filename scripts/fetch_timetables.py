#!/usr/bin/env python3
"""Download the official PTT PDFs (pinned commit, SHA-256 checked) into data/timetables/pdf/ (not committed)."""
import hashlib, os, urllib.parse, urllib.request, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timetable_sources import SOURCES, BASE
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'timetables', 'pdf'); os.makedirs(OUT, exist_ok=True)
for s in SOURCES:
    p = os.path.join(OUT, s['file'])
    if not os.path.exists(p):
        url = BASE + urllib.parse.quote(s['file'])
        req = urllib.request.Request(url, headers={'User-Agent': 'Mumbai-Suburban-Rail-GTFS/0.2'})
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
    h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if h != s['sha256']: raise SystemExit(f"SHA-256 mismatch for {s['file']}: {h}")
    print('ok', s['id'], s['file'])
