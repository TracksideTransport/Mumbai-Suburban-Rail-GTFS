#!/usr/bin/env python3
"""Build GTFS shapes from OpenStreetMap railway=rail geometry (read-only; no OSM edits).

One shape per stop pattern in data/timetables/stop_times.csv: route over the OSM rail graph
(shortest path; yard/siding/spur/crossover track costs 4x) between consecutive stops. Each stop is
tried on up to eight nearby running-line ways and the cheapest combination is kept, so that a station
served by several parallel corridors (e.g. Dadar) snaps to the right one.
Outputs data/shapes/{shapes.csv,stop_shape_dist.csv,report.md}. Shapes are a Derived Database of
OpenStreetMap and are licensed ODbL 1.0.
"""
import csv, hashlib, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm_rail import P, hav, st, segment, simplify, OSM_BASE

trips = {t['trip_id']: t for t in csv.DictReader(open(P('data', 'timetables', 'trips.csv')))}
seq = collections.defaultdict(list)
for r in csv.DictReader(open(P('data', 'timetables', 'stop_times.csv'))): seq[r['trip_id']].append(r['stop_id'])
patterns = collections.OrderedDict()
for tid, s in seq.items(): patterns.setdefault((trips[tid]['route_id'].replace('_AC', ''), tuple(s)), []).append(tid)

shape_rows, stop_rows, report, trip_shape = [], [], [], {}
problems = []
for (route, pat), tids in patterns.items():
    full, stop_idx = [], [0]
    ok = True
    for a, b in zip(pat, pat[1:]):
        r = segment(a, b)
        if r is None:
            problems.append(f'no OSM rail path {a} -> {b} (pattern of {tids[0]})'); ok = False; break
        path = r[1]
        full += path[1:] if full and full[-1] == path[0] else path  # a different snap = short jump between parallel tracks
        stop_idx.append(len(full) - 1)
        if full[stop_idx[-2]] != path[0]: stop_idx[-2] = len(full) - len(path)  # departure point of this segment
        seg_km = r[2]
        if seg_km / max(hav(st[a], st[b]), 0.3) > 1.8: problems.append(f'{a} -> {b}: OSM path {seg_km:.1f} km vs {hav(st[a], st[b]):.1f} km straight')
    if not ok: continue
    h = hashlib.sha1(('|'.join(pat)).encode()).hexdigest()[:8]
    sid = f'{route}_{pat[0]}_{pat[-1]}_{h}'
    keep = sorted(set(simplify(full)) | set(stop_idx))
    # cumulative distance along the (unsimplified) path at kept points keeps stop distances exact
    cd = [0.0]
    for x, y in zip(full, full[1:]): cd.append(cd[-1] + hav(x, y))
    stop_km = [cd[i] for i in stop_idx]
    cum = cd[-1]
    for i, k in enumerate(keep, 1):
        shape_rows.append(dict(shape_id=sid, shape_pt_sequence=i, shape_pt_lat=f'{full[k][0]:.6f}', shape_pt_lon=f'{full[k][1]:.6f}', shape_dist_traveled=f'{cd[k]:.3f}'))
    for i, (c, km) in enumerate(zip(pat, stop_km), 1):
        stop_rows.append(dict(shape_id=sid, stop_sequence=i, stop_id=c, shape_dist_traveled=f'{km:.3f}'))
    for t in tids: trip_shape[t] = sid
    report.append((sid, len(tids), len(pat), cum, len(keep)))

os.makedirs(P('data', 'shapes'), exist_ok=True)
def w(name, rows):
    with open(P('data', 'shapes', name), 'w', newline='') as f:
        dw = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); dw.writeheader(); dw.writerows(rows)
w('shapes.csv', shape_rows); w('stop_shape_dist.csv', stop_rows)
w('trip_shapes.csv', [dict(trip_id=t, shape_id=s) for t, s in trip_shape.items()])
with open(P('data', 'shapes', 'report.md'), 'w') as f:
    f.write(f'# Shapes report\n\nOSM data: Overpass, base timestamp `{OSM_BASE}`.\n\n{len(report)} shapes for {len(trip_shape)} of {len(seq)} trips.\n\n')
    f.write('## Checks\n\n' + ('\n'.join(f'- {p}' for p in sorted(set(problems))) or 'none') + '\n\n')
    f.write('| shape_id | trips | stops | km | points |\n|---|---|---|---|---|\n')
    for r in report: f.write(f'| `{r[0]}` | {r[1]} | {r[2]} | {r[3]:.1f} | {r[4]} |\n')
print(len(report), 'shapes', len(trip_shape), '/', len(seq), 'trips'); print('\n'.join(sorted(set(problems))))
