#!/usr/bin/env python3
"""Station-to-station rail distances for fares, from OpenStreetMap track geometry (read-only).

Graph: an edge between every two neighbouring stations of each line section (data/line_stations.csv;
Trans-Harbour and Port junctions as built: Turbhe–Sanpada, Turbhe–Juinagar, Seawoods–Targhar, Belapur–Targhar),
weighted by the OSM along-track distance between the two stations (osm_rail.segment), plus a 0 km
interchange edge between Western Railway Dadar (DDR) and Central Railway Dadar (DR). Only neighbouring
stations are joined, so distances follow the historical (slow-line) route, not fast-line cut-offs such
as the Parsik tunnel. The distance of a
pair is the shortest path, i.e. the shortest route, which is how Indian Railways charges through journeys.
Output: data/distances/osm_pair_km.csv (from, to, km, via = interchanges on the route).
"""
import csv, heapq, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm_rail import P, st, segment, path_km

edges = collections.defaultdict(dict)
sec = collections.defaultdict(list)
for r in csv.DictReader(open(P('data', 'line_stations.csv'))):
    if r['station_code'] in st: sec[r['section']].append((int(r['seq']), r['station_code']))
pairs = set()
for name, v in sec.items():
    seq = [c for _, c in sorted(v)]
    if name.startswith('Trans-Harbour'): seq = seq[:seq.index('TUH') + 1]
    pairs |= {tuple(sorted(p)) for p in zip(seq, seq[1:])}
pairs |= {('SNCR', 'TUH'), ('JNJ', 'TUH'), ('SWDV', 'TRGR'), ('BEPR', 'TRGR')}
for a, b in sorted(pairs):
    r = segment(a, b)
    if r is None: raise SystemExit(f'no OSM path {a}-{b}')
    km = path_km(r[1]); edges[a][b] = edges[b][a] = km
# Dadar WR <-> Dadar CR: 0 km, but the router adds DADAR_PENALTY km so that a journey possible on one
# railway's lines (e.g. CSMT–Bandra by the Harbour line) is not routed through the Dadar change unless it
# is clearly shorter (Churchgate–Thane).
INTERCHANGE = [('DDR', 'DR')]
DADAR_PENALTY = 2.0
for a, b in INTERCHANGE: edges[a][b] = edges[b][a] = 0.0

def sssp(src):
    dist, prev, pq = {src: 0.0}, {}, [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]: continue
        for v, w in edges[u].items():
            c = w + (DADAR_PENALTY if {u, v} == {'DDR', 'DR'} else 0)
            if d + c < dist.get(v, 1e18) - 1e-9: dist[v] = d + c; prev[v] = u; heapq.heappush(pq, (d + c, v))
    return dist, prev

rows = []
for a in sorted(edges):
    dist, prev = sssp(a)
    for b in sorted(dist):
        if b == a or {a, b} <= {'DDR', 'DR'}: continue
        path = [b]
        while path[-1] != a: path.append(prev[path[-1]])
        real = sum(edges[x][y] for x, y in zip(path, path[1:]))
        via = 'Dadar' if 'DDR' in path and 'DR' in path else ''
        thl = int(any({x, y} == {'TNA', 'DIGH'} for x, y in zip(path, path[1:])))
        rows.append(dict(from_code=a, to_code=b, km=f'{real:.3f}', via=via, via_thl=thl))
with open(P('data', 'distances', 'osm_pair_km.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
with open(P('data', 'distances', 'osm_edges_km.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['a', 'b', 'km'])
    for a in sorted(edges):
        for b in sorted(edges[a]):
            if a < b: w.writerow([a, b, f'{edges[a][b]:.3f}'])
print(len(edges), 'stations', sum(len(v) for v in edges.values()) // 2, 'edges', len(rows), 'pairs')
