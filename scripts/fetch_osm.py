#!/usr/bin/env python3
"""Read-only OpenStreetMap download of railway stations around the Mumbai Metropolitan Region
via the Overpass API. No OSM edits. Writes data/osm/stations_overpass.json.gz.
Usage: python3 scripts/fetch_osm.py   (FORCE=1 to refetch). Data © OpenStreetMap contributors, ODbL 1.0.
"""
import gzip, json, os, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'osm', 'stations_overpass.json.gz')
ENDPOINT = os.environ.get('OVERPASS_URL', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter')
UA = 'Mumbai-Suburban-Rail-GTFS/0.1 (read-only; github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS)'
BBOX = '18.70,72.65,20.10,73.55'
Q = (f'[out:json][timeout:120];(node["railway"~"station|halt"]({BBOX});way["railway"~"station|halt"]({BBOX});'
     f'node["public_transport"="station"]["train"="yes"]({BBOX}););out center tags;')
if os.path.exists(OUT) and not os.environ.get('FORCE'):
    raise SystemExit('exists; set FORCE=1 to refetch')
req = urllib.request.Request(ENDPOINT, data=urllib.parse.urlencode({'data': Q}).encode(), headers={'User-Agent': UA})
for attempt in range(3):
    try:
        body = urllib.request.urlopen(req, timeout=300).read(); json.loads(body)
        gzip.open(OUT, 'wb').write(body); print('wrote', OUT); break
    except Exception as e:
        print('retry', attempt, e); time.sleep(10)
else:
    raise SystemExit('Overpass failed')
