#!/usr/bin/env python3
"""Write docs/fare_tables.md: the official slab tariff (reference only) and the published pair fares in the feed."""
import csv, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
slabs = list(csv.DictReader(open(P('data', 'fares', 'slab_fares.csv'))))
basic = {(b['slab_from_km']): b for b in csv.DictReader(open(P('data', 'fares', 'suburban_basic_fare_table_2025-12-26.csv')))}
feed = list(csv.DictReader(open(P('data', 'fares', 'feed_fares.csv'))))
st = {s['station_code']: s['name'] for s in csv.DictReader(open(P('data', 'stations.csv')))}
L = ['# Mumbai suburban fare tables', '',
     '> **UNOFFICIAL.** Confirm fares at the booking office, ATVM or the UTS app before travelling.', '',
     '## 1. Fares in the GTFS (published station pairs)', '',
     'Single journey, adult, in ₹. Each pair is published by Western or Central Railway and reproduced exactly by the tariff in section 2',
     '(see `data/fares/fare_check.md`). The same fare applies in both directions. "—" = not published for that pair, so not in the feed.', '']
pairs = {}
for r in feed:
    if r['from_code'] in ('CCG', 'CSMT'):
        pairs.setdefault((r['from_code'], r['to_code']), {})[r['travel_class']] = r['amount']
        pairs[(r['from_code'], r['to_code'])]['slab'] = r['slab_km']
for origin in ('CCG', 'CSMT'):
    L += [f'### From `{origin}` ({st[origin]})', '', '| to | code | Second | First | AC local | tariff slab (km) |', '|---|---|---|---|---|---|']
    for (o, d), v in pairs.items():
        if o == origin:
            L.append(f"| {st[d]} | `{d}` | {v.get('second', '—')} | {v.get('first', '—')} | {v.get('ac_emu', '—')} | {v['slab']} |")
    L.append('')
L += ['## 2. Official tariff by distance slab (reference only, not used to add pairs to the GTFS)', '',
      'Sold single-journey fare = basic fare (Railway Board CC 24/2025, suburban columns; first class and AC as CC 11/2022)',
      '+ MUTP surcharge (CC 77/2012: ₹0 up to 10 km, then ₹3 second / ₹6 first and AC) + GST 5% (first and AC only), rounded per the',
      'Coaching Tariff Explanatory Notes 5.1 / 5.2. Navi Mumbai sections also carry a CIDCO surcharge, which is **not** included here.', '',
      '| km | Second basic | First basic | AC basic | Second sold | First sold | AC sold |', '|---|---|---|---|---|---|---|']
for s in slabs:
    b = basic[s['slab_from_km']]
    L.append(f"| {s['slab_from_km']}–{s['slab_to_km']} | {b['second_basic']} | {b['first_basic']} | {b['ac_emu_basic']} | {s['second']} | {s['first']} | {s['ac_emu']} |")
os.makedirs(P('docs'), exist_ok=True)
open(P('docs', 'fare_tables.md'), 'w').write('\n'.join(L) + '\n')
print('wrote docs/fare_tables.md')
