#!/usr/bin/env python3
"""Build GTFS shapes from OpenStreetMap railway=rail geometry (read-only; no OSM edits).

One shape per stop pattern in data/timetables/stop_times.csv: route over the OSM rail graph
(shortest path; yard/siding/spur/crossover track costs 4x) between consecutive stops. Each stop is
tried on up to eight nearby running-line ways and the cheapest combination is kept, so that a station
served by several parallel corridors (e.g. Dadar) snaps to the right one.
Outputs data/shapes/{shapes.csv,stop_shape_dist.csv,report.md}. Shapes are a Derived Database of
OpenStreetMap and are licensed ODbL 1.0.
"""
import csv, gzip, hashlib, heapq, json, math, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*6371.0088*math.asin(math.sqrt(h))

d = json.load(gzip.open(P('data', 'osm', 'rail_overpass.json.gz')))
OSM_BASE = d.get('osm3s', {}).get('timestamp_osm_base', '')
adj = collections.defaultdict(list); main = {}
for wi, w in enumerate(d['elements']):
    g = [(round(p['lat'], 7), round(p['lon'], 7)) for p in w.get('geometry', []) if p]
    pen = 4.0 if w.get('tags', {}).get('service') else 1.0
    for a, b in zip(g, g[1:]):
        dd = hav(a, b); adj[a].append((b, dd*pen)); adj[b].append((a, dd*pen))
    if not w.get('tags', {}).get('service'):
        for n in g: main.setdefault(n, wi)

# grid index for nearest-node lookups
GRID = 0.01
grid = collections.defaultdict(list)
for n in main: grid[(int(n[0]/GRID), int(n[1]/GRID))].append(n)
def near(p, k=8, r_km=0.6):
    """nearest node on each of the k nearest running-line ways (parallel tracks)"""
    gx, gy = int(p[0]/GRID), int(p[1]/GRID); c = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): c += grid.get((gx+i, gy+j), [])
    out, ways = [], set()
    for dd, n in sorted((hav(n, p), n) for n in c):
        if dd > r_km: break
        if main[n] in ways: continue
        ways.add(main[n]); out.append((dd, n))
        if len(out) == k: break
    return out

def dijkstra(s, t, limit):
    dist, prev, pq = {s: 0.0}, {}, [(0.0, s)]
    while pq:
        du, u = heapq.heappop(pq)
        if u == t: break
        if du > limit: return None, None
        if du > dist.get(u, 1e18): continue
        for v, w in adj[u]:
            nd = du + w
            if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if t not in dist: return None, None
    path = [t]
    while path[-1] != s: path.append(prev[path[-1]])
    return dist[t], path[::-1]

def simplify(pts, tol_km=0.008):
    if len(pts) < 3: return list(range(len(pts)))
    keep = [False]*len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts)-1)]
    while stack:
        i, j = stack.pop(); a, b = pts[i], pts[j]; idx, md = None, 0
        cx = 111.32*math.cos(math.radians(a[0]))
        bx, by = (b[1]-a[1])*cx, (b[0]-a[0])*110.57; L = math.hypot(bx, by)
        for k in range(i+1, j):
            px, py = (pts[k][1]-a[1])*cx, (pts[k][0]-a[0])*110.57
            dd = abs(bx*py - by*px)/L if L else math.hypot(px, py)
            if dd > md: idx, md = k, dd
        if idx is not None and md > tol_km: keep[idx] = True; stack += [(i, idx), (idx, j)]
    return [i for i, k in enumerate(keep) if k]

st = {r['station_code']: (float(r['lat']), float(r['lon'])) for r in csv.DictReader(open(P('data', 'stations.csv'))) if r['lat']}
trips = {t['trip_id']: t for t in csv.DictReader(open(P('data', 'timetables', 'trips.csv')))}
seq = collections.defaultdict(list)
for r in csv.DictReader(open(P('data', 'timetables', 'stop_times.csv'))): seq[r['trip_id']].append(r['stop_id'])
patterns = collections.OrderedDict()
for tid, s in seq.items(): patterns.setdefault((trips[tid]['route_id'].replace('_AC', ''), tuple(s)), []).append(tid)

cand = {c: near(p, r_km=0.3) or near(p) for c, p in st.items()}  # tight radius first: keeps e.g. Kalwa off the fast-line tunnel route
seg_cache = {}
def segment(a, b):
    """best (cost, path, snap_a, snap_b) between stations a and b"""
    if (a, b) in seg_cache: return seg_cache[(a, b)]
    best = None; straight = hav(st[a], st[b])
    for da, na in cand[a]:
        for db, nb in cand[b]:
            c, path = dijkstra(na, nb, 2.5*straight + 3)
            if path is None: continue
            tot = c + 3*(da + db)
            if best is None or tot < best[0]: best = (tot, path, c)
    seg_cache[(a, b)] = best
    return best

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
