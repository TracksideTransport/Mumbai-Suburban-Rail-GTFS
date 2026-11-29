#!/usr/bin/env python3
"""Read-only OpenStreetMap downloads via the Overpass API (no OSM edits):
  data/osm/stations_overpass.json.gz  railway stations/halts (stop coordinates)
  data/osm/stations_south_overpass.json.gz  stations south of 18.70° N (Vasai Road–Roha line)
  data/osm/rail_overpass.json.gz      railway=rail ways with geometry (shapes)
Usage: python3 scripts/fetch_osm.py [stations|stations_south|rail]  (FORCE=1 to refetch).
Data © OpenStreetMap contributors, ODbL 1.0.
"""
import gzip, json, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENDPOINT = os.environ.get('OVERPASS_URL', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter')
UA = 'Mumbai-Suburban-Rail-GTFS/0.2 (read-only; github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS)'
BBOX = '18.70,72.65,20.10,73.55'
QUERIES = {
    'stations': (f'[out:json][timeout:120];(node["railway"~"station|halt"]({BBOX});way["railway"~"station|halt"]({BBOX});'
                 f'node["public_transport"="station"]["train"="yes"]({BBOX}););out center tags;'),
    # south of the main extract: Vasai Road–Roha line stations (Pen – Roha)
    'stations_south': ('[out:json][timeout:120];(node["railway"~"station|halt"](18.35,72.65,18.70,73.55);'
                       'way["railway"~"station|halt"](18.35,72.65,18.70,73.55););out center tags;'),
    'rail': (f'[out:json][timeout:300];way["railway"="rail"]({BBOX});out tags geom;'),
}
for name in (sys.argv[1:] or QUERIES):
    out = os.path.join(ROOT, 'data', 'osm', f'{name}_overpass.json.gz')
    if os.path.exists(out) and not os.environ.get('FORCE'):
        print('exists (FORCE=1 to refetch):', out); continue
    req = urllib.request.Request(ENDPOINT, data=urllib.parse.urlencode({'data': QUERIES[name]}).encode(), headers={'User-Agent': UA})
    for attempt in range(3):
        try:
            body = urllib.request.urlopen(req, timeout=600).read(); json.loads(body)
            gzip.open(out, 'wb').write(body); print('wrote', out); break
        except Exception as e:
            print('retry', attempt, e); time.sleep(15)
    else:
        raise SystemExit('Overpass failed')
