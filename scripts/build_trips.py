#!/usr/bin/env python3
"""Turn parsed PTT columns (data/timetables/parsed/*.json) into data/timetables/{trips,stop_times}.csv.

Rules (documented in docs/timetables.md):
* Days: column notes as printed. "NOT ON SUN" (incl. "& HOLIDAY") -> MON_SAT; "SUN ONLY"/"ON SUN" -> SUN;
  "ON SAT & SUN" -> SAT_SUN; "NOT ON SAT & SUN" -> MON_FRI; "ON SAT & SUN NON AC" -> AC trip MON_FRI plus
  non-AC trip SAT_SUN; no note -> DAILY. CR holidays: scripts/build_gtfs.py (calendar_dates).
* AC: WR "Air Condition"/"AC" note; CR "AC" in the column header. Page footnotes are applied to the
  trains whose header carries their marker (#, *).
* Ladies specials are left out (not open to all riders); where printed "On Sun General" only the Sunday
  general run is kept.
* Trans-Harbour trains (codes TPL/TNU/TV) printed in the Harbour sheets duplicate the Trans-Harbour PTT
  (which has both directions) and are dropped.
* CR Main line AC: the AC services list (w.e.f. 16.04.2025) is newer than the Main line sheets; a train in
  it is AC, and one marked "AC#" runs AC on Monday-Friday and non-AC on Saturday/Sunday/nominated holidays.
* WR trains to/from Dahanu Road: the main WR sheets stop at Virar; the Virar-Dahanu Road part comes from
  the Dahanu Road services sheet (same train numbers).
* Stops whose station has no coordinates are dropped; a stop whose time runs backwards, or a jump
  between stations not adjacent on any line (topology check), truncates/drops as logged in
  data/timetables/exceptions.csv.
"""
import csv, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from station_names import code as label_code
from timetable_sources import SOURCES
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

stations = {s['station_code']: s for s in csv.DictReader(open(P('data', 'stations.csv')))}
has_xy = {c for c, s in stations.items() if s['lat']}
pairs = set()
sec = collections.defaultdict(list)
for r in csv.DictReader(open(P('data', 'line_stations.csv'))):
    sec[r['section']].append((int(r['seq']), r['station_code']))
for k, v in sec.items():
    seq = [c for _, c in sorted(v)]
    for i in range(len(seq)):
        for j in range(len(seq)):
            if i != j: pairs.add((seq[i], seq[j]))

THL_CODES = {'TPL', 'TNU', 'TV'}
ROUTE = {'WR': 'WR_WESTERN', 'CR_MAIN': 'CR_CENTRAL', 'CR_HB': 'CR_HARBOUR', 'CR_THL': 'CR_TRANSHARBOUR', 'CR_PORT': 'CR_PORT'}
AC_ROUTE = {'WR_WESTERN': 'WR_WESTERN_AC', 'CR_CENTRAL': 'CR_CENTRAL_AC', 'CR_HARBOUR': 'CR_HARBOUR_AC'}

def columns(sid):
    d = json.load(open(P('data', 'timetables', 'parsed', sid + '.json')))
    return {tr['number']: tr for tb in d['tables'] for tr in tb['trains']}
# AC services lists: (line, number) -> True if "AC#" (CR: AC Mon-Fri only)
AC_LIST = {}
for s in SOURCES:
    if s['role'] == 'ac_overlay':
        for n, tr in columns(s['id']).items(): AC_LIST[(s['line'], n)] = s['line'] == 'CR_MAIN' and any('#' in h for h in tr['head'] + tr['notes'])
# WR Dahanu Road sheet: number -> [(label, minutes)]
DRD_EXT = {}
for s in SOURCES:
    if s['role'] == 'drd_ext':
        for n, tr in columns(s['id']).items(): DRD_EXT[n] = tr['stops']
DEST = {'DRD': 'Dahanu Road'}

def services(text, ac):
    """-> list of (service_id, is_ac)"""
    t = re.sub(r'[^A-Z& ]', ' ', text.upper()); t = re.sub(r'\s+', ' ', t)
    w = t.split()
    weekend = 'SUN' in w or 'SU' in w
    # "ON SAT & SUN NON AC" / "*NON AC SA & SU" (also printed without "ON SAT"): AC Mon-Fri, ordinary at weekends
    if ac and 'NON AC' in t and weekend:
        return [('MON_FRI', True), ('SAT_SUN', False)]
    if 'NOT ON SAT & SUN' in t: return [('MON_FRI', ac)]
    if 'NOT' in w and weekend: return [('MON_SAT', ac)]
    if 'SAT & SUN' in t or 'SA & SU' in t: return [('SAT_SUN', ac)]
    if weekend: return [('SUN', ac)]
    return [('DAILY', ac)]

trips, stop_times, exc = [], [], []
seen_ids = collections.Counter()
for s in SOURCES:
    if s['role'] != 'trips': continue
    d = json.load(open(P('data', 'timetables', 'parsed', s['id'] + '.json')))
    western = s['agency'] == 'WR'
    cols = collections.OrderedDict()
    for tb in d['tables']:
        foot = {}
        for f in tb.get('footnotes', []):
            for mk, txt in re.findall(r'([#*])\s*([^#*]+)', f): foot.setdefault(mk, txt.strip())
        for tr in tb['trains']:
            tr = dict(tr, foot=[foot[m] for m in '#*' if foot.get(m) and any(m in h for h in tr['head'] + tr['notes'])])
            cols.setdefault(tr['number'], []).append(tr)
    for num, parts in cols.items():
        # same train printed on two pages (continuation): merge stops in order
        tr = dict(parts[0]); stops = []
        for p in parts:
            if len(parts) > 1: tr['head'] = tr['head'] + [h for h in p['head'] if h not in tr['head']]; tr['notes'] = tr['notes'] + p['notes']
            stops += [x for x in p['stops'] if x[0] not in {y[0] for y in stops}]
        head = [h for h in tr['head'] if not h.isdigit()]
        text = ' '.join(head + tr['notes'] + tr['foot'])
        up = text.upper()
        route = ROUTE[s['line']]
        thl = bool(THL_CODES & set(head)) and s['line'] == 'CR_HB'
        if thl:
            exc.append(dict(source=s['id'], train=num, action='dropped', reason='Trans-Harbour train repeated in Harbour sheet (taken from Trans-Harbour PTT)')); continue
        if 'LADIES' in up or 'L/SPL' in up or ('SPL' in head and 'L' in head):
            if 'GEN' in up:
                svc = [('SUN', False)]
            else:
                exc.append(dict(source=s['id'], train=num, action='dropped', reason='ladies special')); continue
        else:
            words = re.findall(r'[A-Z]+', up)
            ac = ('AIR' in words) or ('AC' in words and 'NON' not in words) or ('AC' in head) or any(f.upper() == 'AC' for f in tr['foot'])
            svc = services(text, ac)
            hashed = AC_LIST.get((s['line'], num))
            if hashed is not None and not ac:
                svc = services(text, True)
                if hashed and svc == [('DAILY', True)]: svc = [('MON_FRI', True), ('SAT_SUN', False)]
                exc.append(dict(source=s['id'], train=num, action='made AC', reason='in the AC services list' + (' as AC# (AC Mon-Fri, non-AC Sat/Sun/holidays)' if hashed else '')))
            elif hashed is None and ac and any(k[0] == s['line'] for k in AC_LIST):
                exc.append(dict(source=s['id'], train=num, action='note', reason='AC in the full sheet but not in the AC services list (kept AC)'))
        if western and num in DRD_EXT:
            have = {label_code(l, True) for l, _ in stops}
            extra = [(l, m) for l, m in DRD_EXT[num] if label_code(l, True) not in have]
            if extra:
                stops = sorted(stops + extra, key=lambda x: x[1])
                exc.append(dict(source='wr_drd', train=num, action='extended', reason=f'{len(extra)} Virar-Dahanu Road stops from the Dahanu Road sheet'))
        cand = []
        for lab, m in stops:
            c = label_code(lab, western) or (lab.strip().upper() if lab.strip().upper() in stations else None)  # THL sheet prints codes
            if c is None: raise SystemExit(f'unmapped label {lab!r} in {s["id"]}')
            if c not in has_xy:
                exc.append(dict(source=s['id'], train=num, action='stop dropped', reason=f'{c} has no coordinates')); continue
            cand.append((c, m))
        # a time that runs backwards: drop whichever of the two stops is the outlier
        i = 0
        while i + 1 < len(cand):
            if cand[i + 1][1] < cand[i][1]:
                k = i if (i > 0 and cand[i - 1][1] <= cand[i + 1][1]) else i + 1
                exc.append(dict(source=s['id'], train=num, action='stop dropped', reason=f'time at {cand[k][0]} ({cand[k][1]} min) out of order with neighbours'))
                del cand[k]; i = max(i - 1, 0); continue
            i += 1
        st = []
        for c, m in cand:
            if st and (st[-1][0], c) not in pairs:
                exc.append(dict(source=s['id'], train=num, action='truncated', reason=f'{st[-1][0]}->{c} not on one line; trip cut after {st[-1][0]}')); break
            st.append((c, m))
        if len(st) < 2:
            exc.append(dict(source=s['id'], train=num, action='dropped', reason='fewer than two usable stops')); continue
        direction = s['direction']
        if direction is None:
            direction = (1 if st[0][0] == 'URAN' else 0) if s['line'] == 'CR_PORT' else (1 if int(num[:5]) % 2 == 0 else 0)
        # the header code is the destination in DN sheets (the origin in UP sheets)
        dest = next((DEST[h] for h in head if h in DEST), None) if direction == 0 else None
        headsign = dest or stations[st[-1][0]]['name']
        for sid, is_ac in svc:
            r = AC_ROUTE[route] if is_ac and route in AC_ROUTE else route
            tid = f'{r}_{num}_{sid}'
            seen_ids[tid] += 1
            if seen_ids[tid] > 1: tid += f'_{seen_ids[tid]}'
            # CR AC# trains run non-AC on nominated holidays too: own service ids, with holiday exceptions (build_gtfs.py)
            svc_id = f'CR_{sid}' if s['agency'] == 'CR' and sid in ('MON_FRI', 'SAT_SUN') else sid
            trips.append(dict(route_id=r, service_id=svc_id, trip_id=tid, trip_headsign=headsign, trip_short_name=num,
                              direction_id=direction, source=s['id'], ac=int(is_ac)))
            for i, (c, m) in enumerate(st, 1):
                t = f'{m // 60:02d}:{m % 60:02d}:00'
                stop_times.append(dict(trip_id=tid, stop_sequence=i, stop_id=c, arrival_time=t, departure_time=t))

# Panvel <-> Goregaon trains (989xx) are printed in two halves: Panvel -> Wadala Road in one Harbour
# sheet and Wadala Road -> Goregaon in the other (and the reverse). Join the halves into one trip.
by_num = collections.defaultdict(list)
for t in trips:
    if t['source'] in ('cr_hb_dn', 'cr_hb_up') and t['route_id'] == 'CR_HARBOUR': by_num[(t['trip_short_name'], t['service_id'])].append(t)
sts = collections.defaultdict(list)
for r in stop_times: sts[r['trip_id']].append(r)
drop = set()
for (num, sid), ts in by_num.items():
    if len(ts) != 2: continue
    a, b = sorted(ts, key=lambda t: sts[t['trip_id']][0]['departure_time'])
    sa, sb = sts[a['trip_id']], sts[b['trip_id']]
    if sa[-1]['stop_id'] != sb[0]['stop_id'] or sb[0]['departure_time'] < sa[-1]['arrival_time']:
        exc.append(dict(source='cr_hb', train=num, action='kept separate', reason='two Harbour columns with this number do not join')); continue
    sa[-1]['departure_time'] = sb[0]['departure_time']
    for i, r in enumerate(sb[1:], len(sa) + 1): r.update(trip_id=a['trip_id'], stop_sequence=i)
    del sts[a['trip_id']], sts[b['trip_id']]
    a.update(trip_id=f"CR_HARBOUR_{num}_{sid}", trip_headsign=b['trip_headsign'], direction_id=1 if int(num[:5]) % 2 == 0 else 0, source='cr_hb_dn+cr_hb_up')
    for r in sa + sb[1:]: r['trip_id'] = a['trip_id']
    sts[a['trip_id']] = sa + sb[1:]
    drop.add(id(b))
    exc.append(dict(source='cr_hb', train=num, action='joined', reason=f"halves from both Harbour sheets joined at {sb[0]['stop_id']}"))
trips = [t for t in trips if id(t) not in drop]
stop_times = [r for t in trips for r in sts[t['trip_id']]]
assert all(sts[t['trip_id']] for t in trips)
assert len({t['trip_id'] for t in trips}) == len(trips)

def w(name, rows):
    with open(P('data', 'timetables', name), 'w', newline='') as f:
        dw = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); dw.writeheader(); dw.writerows(rows)
w('trips.csv', trips); w('stop_times.csv', stop_times); w('exceptions.csv', exc)
c = collections.Counter((t['route_id'], t['service_id']) for t in trips)
for k in sorted(c): print(*k, c[k])
print(len(trips), 'trips', len(stop_times), 'stop_times', collections.Counter(e['action'] for e in exc))
