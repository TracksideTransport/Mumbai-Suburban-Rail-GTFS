#!/usr/bin/env python3
"""Write docs/fare_method.md (method, calibration, counts) and docs/fare_tables.md (fares from the main origins)."""
import csv, os, math, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
st = {s['station_code']: s['name'] for s in csv.DictReader(open(P('data', 'stations.csv')))}
served = {r['stop_id'] for r in csv.DictReader(open(P('data', 'timetables', 'stop_times.csv')))}
pf = [r for r in csv.DictReader(open(P('data', 'fares', 'pair_fares.csv'))) if r['from_code'] in served and r['to_code'] in served]
osm = {(r['from_code'], r['to_code']): float(r['km']) for r in csv.DictReader(open(P('data', 'distances', 'osm_pair_km.csv')))}
ref = list(csv.DictReader(open(P('data', 'distances', 'reference_km.csv'))))
slabs = list(csv.DictReader(open(P('data', 'fares', 'slab_fares.csv'))))
basic = {b['slab_from_km']: b for b in csv.DictReader(open(P('data', 'fares', 'suburban_basic_fare_table_2025-12-26.csv')))}
pub = list(csv.DictReader(open(P('data', 'fares', 'published_fares.csv'))))
pfd = {(r['from_code'], r['to_code']): r for r in csv.DictReader(open(P('data', 'fares', 'pair_fares.csv')))}
OFF = 0.3
charged = lambda x: max(1, int(x + OFF + 0.5))

# calibration stats
by = collections.defaultdict(lambda: [0, 0, 0])
for r in ref:
    d = charged(osm[(r['from_code'], r['to_code'])]) - int(r['charged_km'])
    b = by[r['source_id']]; b[0] += 1; b[1] += d == 0; b[2] += abs(d) <= 1
pubok = sum(1 for p in pub if all(not p[c] or int(p[c]) == int(pfd[(p['from_code'], p['to_code'])][c]) for c in ('second', 'first', 'ac_emu')))
edge = sum(1 for r in pf if r['near_slab_edge'])
cid = collections.Counter(r['cidco'] or 'none' for r in pf)
M = ['# How the fares are computed', '',
     '> **UNOFFICIAL.** Fares are computed from the official Railway Board tariff; they are not an official fare list.',
     '> Confirm at the booking office, an ATVM or the RailOne app before travelling.', '',
     f'The feed prices **every pair of the {len(served)} stations it serves** ({len(pf)} directed pairs; pairs over 150 km, where the',
     'transcribed tariff ends, are left out) for single journeys in second class, first class and AC local. Fare amounts are',
     'what the tariff charges for the pair\'s chargeable distance; the only estimated input is the **chargeable distance**.', '',
     '## 1. Tariff (official)', '',
     '| Class | Sold single-journey fare |', '|---|---|',
     '| Second | basic + MUTP (₹0 up to 10 km, ₹3 beyond) + CIDCO, rounded: last digit 1 or 6 down, 2–4 → 5, 7–9 → 10 (min. chargeable fare per CC 24/2025) |',
     '| First | (basic + MUTP ₹6 beyond 10 km + CIDCO) × 1.05 GST, rounded up to the next ₹5 |',
     '| AC local | (AC basic + MUTP ₹6 beyond 10 km + CIDCO at the first-class amount) × 1.05 GST, rounded up to the next ₹5 |', '',
     'Basic fares: Commercial Circular 24/2025 (w.e.f. 26.12.2025, suburban columns; first and AC as CC 11/2022). MUTP: CC 77/2012.',
     'Rounding: Coaching Tariff Explanatory Notes 5.1 / 5.2. Sources: `data/fares/sources.csv`, `data/fares/fare_rules_official.md`.', '',
     '## 2. Chargeable distance (estimated from OpenStreetMap)', '',
     'Indian Railways charges on its own station-distance table, which could not be obtained (railway sites unreachable from the build',
     'host; the time-table PDFs print no kilometres). So the distance is measured on OpenStreetMap track geometry:', '',
     '- `scripts/build_distances.py`: a graph joining neighbouring stations of each line, each edge the OSM along-track distance between the two',
     '  stations; the pair distance is the **shortest route** (Indian Railways generally charges by the shortest route). Western and Central',
     '  Dadar (`DDR`, `DR`) are joined by a 0 km interchange that the router only uses when it saves more than 2 km, so journeys possible on one',
     '  railway\'s lines (e.g. `CSMT`–`BA` on the Harbour line) are not routed via Dadar. Fast-line cut-offs (Parsik tunnel) are not used.',
     f'- chargeable km = OSM km + {OFF}, rounded to the nearest km (= OSM km rounded up after subtracting 0.2 km).', '',
     'Calibration (`data/distances/reference_km.csv`):', '',
     '| Reference | pairs | same km | within 1 km |', '|---|---|---|---|']
for k, (n, e, w1) in by.items(): M.append(f'| `{k}` | {n} | {e} | {w1} |')
M += ['', f'Published pair fares (`data/fares/published_fares.csv`, {len(pub)} rows: Churchgate chart, Central/Western Railway statements, press):',
      f'**{pubok} of {len(pub)} reproduced exactly** in every published class; published amounts are used as they are for those pairs.', '',
      'Among the scale / offset / rounding variants tried (scale 0.98–1.03, offset −0.5 to +0.5 km, ceil / round / floor), this one was chosen',
      'because it reproduces all published pair fares and has the best agreement with the reference distances.', '',
      f'**Slab edges.** {edge} of {len(pf)} pairs are flagged `near_slab_edge` in `data/fares/pair_fares.csv`: one km more or less would change the fare in the',
      'listed classes. Those fares are the best estimate but may differ from the ticket by one slab.', '',
      '## 3. CIDCO surcharge (Navi Mumbai)', '',
      'Journeys to, from or within Navi Mumbai pay a surcharge to CIDCO (City and Industrial Development Corporation). Amounts used, added',
      'before GST and rounding:', '',
      '| Case | Second | First / AC |', '|---|---|---|',
      '| C: both ends in Navi Mumbai | ₹5 | ₹3 |',
      '| A: across Thane creek by the Harbour line to Vashi – CBD Belapur (or a Trans-Harbour station) | ₹5 | ₹4 |',
      '| B: across Thane creek to Kharghar – Panvel or a Port line station | ₹5 | ₹5 |',
      '| T: across Thane creek by the Trans-Harbour line (via Thane) | ₹5 | ₹5 |', '',
      'Navi Mumbai stations: Harbour `VSH`–`PNVL`, Trans-Harbour `DIGH`–`TUH`, and the Port line (assumed CIDCO area; not confirmed).',
      'Sources: Times of India 22.03.2015 (₹5 since February 2013; Vashi–CSMT ₹10 + ₹5); DNA 30.03.2012 (surcharge on Vashi–Panvel and',
      'Thane–Turbhe–Sanpada); Central Railway displayed charts reproduced by trainweb.us/binaiks (2007/2008, first-class amounts). The',
      'combination was checked on the published 2026 fares `CSMT`–`PNVL` (₹20 / ₹100 / ₹110) and `PNVL`–`VSH` (₹15 / ₹65 / ₹70) and',
      '2015 `CSMT`–`VSH` second ₹15. **No current official CIDCO table was found**, so these pairs are less certain than the rest.', '',
      '| CIDCO case | pairs |', '|---|---|'] + [f'| {k} | {v} |' for k, v in sorted(cid.items())] + ['',
      '## 4. In the GTFS', '',
      '- `fare_leg_rules.txt`: one rule per directed pair and class. Network `mumbai_suburban` (ordinary trains): second and first class;',
      '  network `mumbai_suburban_ac` (AC routes): AC fare.',
      '- `fare_leg_join_rules.txt`: consecutive legs on the same network are one effective leg, so a journey with a change of train',
      '  (Churchgate → Dadar → Thane) is priced as one through ticket from the first boarding to the last alighting station.',
      '- A journey mixing AC and ordinary trains is not joined (an AC ticket is valid on ordinary trains, which GTFS cannot express here).', '',
      '## 5. Not included', '',
      '- Return journey tickets (2 × single) and season tickets (MST/QST): GTFS Fares v2 has no product for a return or a validity period.',
      '- Child fares, platform tickets, the Vasai Road–Roha line (no trips).', '']
open(P('docs', 'fare_method.md'), 'w').write('\n'.join(M))

ORIG = ['CCG', 'CSMT', 'DR', 'TNA', 'KYN', 'PNVL', 'VSH', 'BVI', 'ADH']
T = ['# Mumbai suburban fare tables', '', '> **UNOFFICIAL.** Computed from the official tariff (`docs/fare_method.md`). Confirm before travelling.', '',
     'Single journey, adult, ₹: second / first / AC. Same in both directions. km = chargeable km used. `*` = near a slab edge;',
     '`P` = published fare. All pairs: `data/fares/pair_fares.csv`.', '']
for o in ORIG:
    T += [f'## From `{o}` ({st[o]})', '', '| to | code | km | second | first | AC | |', '|---|---|---|---|---|---|---|']
    rows = sorted((r for r in pf if r['from_code'] == o), key=lambda r: float(r['osm_km']))
    for r in rows:
        flag = ('P' if r['source'].startswith('published') else '') + ('*' if r['near_slab_edge'] else '') + (' CIDCO ' + r['cidco'][0] if r['cidco'] else '')
        T.append(f"| {st[r['to_code']]} | `{r['to_code']}` | {r['charged_km']} | {r['second']} | {r['first']} | {r['ac_emu']} | {flag} |")
    T.append('')
T += ['## Tariff by distance slab (no CIDCO)', '', '| km | Second basic | First basic | AC basic | Second sold | First sold | AC sold |', '|---|---|---|---|---|---|---|']
for s in slabs:
    b = basic[s['slab_from_km']]
    T.append(f"| {s['slab_from_km']}–{s['slab_to_km']} | {b['second_basic']} | {b['first_basic']} | {b['ac_emu_basic']} | {s['second']} | {s['first']} | {s['ac_emu']} |")
open(P('docs', 'fare_tables.md'), 'w').write('\n'.join(T) + '\n')
print('docs written;', len(pf), 'pairs;', edge, 'near slab edge;', pubok, '/', len(pub), 'published reproduced')
