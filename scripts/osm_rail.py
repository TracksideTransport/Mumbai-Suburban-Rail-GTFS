"""OpenStreetMap railway=rail graph (read-only extract in data/osm/rail_overpass.json.gz) and
station-to-station routing, shared by build_shapes.py and build_distances.py. ODbL 1.0."""
import csv, gzip, heapq, json, math, os, collections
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


def path_km(path):
    return sum(hav(x, y) for x, y in zip(path, path[1:]))
