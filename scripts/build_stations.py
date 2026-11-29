#!/usr/bin/env python3
"""Build data/stations.csv and data/line_stations.csv.

Station names, codes and line order: English Wikipedia line articles (revisions in
data/sources/wikipedia/*.json, CC BY-SA 4.0). Coordinates: OpenStreetMap (read-only Overpass
extract data/osm/stations_overpass.json.gz, ODbL 1.0). No OSM edits; GTFS ids are station codes,
not OSM ids.
"""
import csv, gzip, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

# Code fixes where the Wikipedia cell holds "suburban/mainline" codes or conflicts with OSM.
CODE_FIX = {('Panvel', 'PL/PNVL'): 'PNVL'}
# Wikipedia SWDK vs OSM railway ref SWDV; Wikipedia URAN vs OSM "Uran City" UNCT. Kept as listed in
# data/station_conflicts.md; chosen code below.
CHOSEN = {'SWDK': 'SWDV', 'URAN': 'URAN'}
OSM_PICK = {  # station_code -> OSM element (ambiguous or untagged matches)
    'PNVL': 'node/2630075009', 'JOS': 'node/12189363305', 'KHAG': 'node/12189351682',
    'MANR': 'node/1435294693', 'KNDS': 'node/1645802025', 'VDLR': 'way/1343435452',
    'SWDV': 'node/12189351683', 'URAN': 'node/5442005137',
    # OSM station node named "Ranjanpada"; its stop_position carries ref=SEMK (Shematikhar in the Port line PTT).
    'SEMK': 'node/7555912829',
}

def norm(s):
    return re.sub(r'[^a-z]', '', s.lower().replace('junction', '').replace('road', 'rd'))

els = json.load(gzip.open(P('data', 'osm', 'stations_overpass.json.gz')))['elements']
osm = {}
for e in els:
    t = e.get('tags', {})
    lat = e.get('lat') or e.get('center', {}).get('lat'); lon = e.get('lon') or e.get('center', {}).get('lon')
    osm[f"{e['type']}/{e['id']}"] = dict(lat=lat, lon=lon, tags=t)

def is_rail(t):
    if t.get('station') in ('subway', 'monorail', 'funicular'): return False
    if t.get('station') == 'light_rail' and 'suburban' not in t.get('network', '').lower(): return False
    return 'metro' not in (t.get('network', '') + t.get('operator', '')).lower()

line_rows = list(csv.DictReader(open(P('data', 'sources', 'wikipedia', 'line_stations_wiki.csv'))))
# Harbour main line table in the article starts at Masjid; the line starts at CSMT.
out_lines = []
for r in line_rows:
    if r['line'] == 'Harbour' and r['section'].startswith('Harbour Main') and r['seq'] == '1':
        out_lines.append(dict(r, seq='0', name='Chhatrapati Shivaji Maharaj Terminus', codes='ST / CSMT', km_wiki='0'))
    out_lines.append(r)

stations = {}
line_out = []
for r in out_lines:
    raw = r['codes']
    code = CODE_FIX.get((r['name'], raw), raw.split('/')[-1].strip())
    code = CHOSEN.get(code, code)
    line_out.append(dict(line=r['line'], section=r['section'], seq=r['seq'], station_code=code, km_from_origin_wiki=r['km_wiki']))
    if code in stations:
        stations[code]['lines'].add(r['line']); continue
    stations[code] = dict(station_code=code, name=r['name'], lines={r['line']}, wiki_codes=raw)

missing = []
for code, s in stations.items():
    pick = OSM_PICK.get(code)
    if pick:
        cand = [pick]
    else:
        cand = [k for k, v in osm.items() if is_rail(v['tags']) and (v['tags'].get('railway:ref') or v['tags'].get('ref') or '').upper() == code]
        if not cand:
            cand = [k for k, v in osm.items() if is_rail(v['tags']) and norm(s['name']) in (norm(v['tags'].get('name', '')), norm(v['tags'].get('name:en', '')))]
        cand = sorted(cand, key=lambda k: (not k.startswith('node'), k))
    if not cand:
        missing.append(code); s.update(lat='', lon='', osm_element=''); continue
    o = osm[cand[0]]
    s.update(lat=f"{o['lat']:.6f}", lon=f"{o['lon']:.6f}", osm_element=cand[0])

with open(P('data', 'stations.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['station_code', 'name', 'lines', 'lat', 'lon', 'osm_element', 'wiki_codes'])
    w.writeheader()
    for s in sorted(stations.values(), key=lambda s: s['station_code']):
        w.writerow(dict(s, lines=';'.join(sorted(s['lines']))))
with open(P('data', 'line_stations.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(line_out[0])); w.writeheader(); w.writerows(line_out)
print(len(stations), 'stations;', 'no OSM coordinates:', missing)
