#!/usr/bin/env python3
"""Single-journey fares for EVERY station pair, computed from the official tariff.

  charged km  = round(OSM shortest-route km + 0.3)   (data/distances/osm_pair_km.csv; calibration in
                docs/fare_method.md: reproduces all 37 published pair fares, and is within 1 km of
                93 of 95 reference chargeable distances)
  second      = round_second(basic + MUTP + CIDCO)                      (Explanatory Note 5.2)
  first / AC  = ceil5((basic + MUTP + CIDCO) x 1.05 GST)                 (Explanatory Note 5.1)
  basic: CC 24/2025 suburban columns (first/AC = CC 11/2022); MUTP: CC 77/2012 (AC at first-class rate).
  CIDCO surcharge (Navi Mumbai), see CIDCO below.
Published pair fares (data/fares/published_fares.csv) are used as they are; the script checks that the
model gives the same amounts. Pairs over 150 km are left out (the transcribed tariff ends at 150 km).
Output: data/fares/pair_fares.csv.
"""
import csv, math, os, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

OFFSET = 0.3
basic = list(csv.DictReader(open(P('data', 'fares', 'suburban_basic_fare_table_2025-12-26.csv'))))
mutp = list(csv.DictReader(open(P('data', 'fares', 'mutp_surcharge_2013-01-01.csv'))))
def row(tab, km):
    for b in tab:
        if int(b['slab_from_km']) <= km <= int(b['slab_to_km']): return b
    return None
def round_second(x):
    q, r = divmod(x, 5)
    return q * 5 if r <= 1 else (q + 1) * 5
ceil5 = lambda x: int(math.ceil(x / 5)) * 5

# CIDCO surcharge (City and Industrial Development Corporation, Navi Mumbai). Sources: Times of India,
# 22.03.2015 (₹5 since Feb 2013 on journeys in and out of Navi Mumbai, e.g. Vashi–CSMT ₹10 + ₹5); Central
# Railway displayed Harbour fare chart as reproduced by trainweb.us/binaiks (2007: across Thane creek to
# Vashi–CBD Belapur ₹4 first; beyond Belapur ₹5 first; within Navi Mumbai ₹3 first) and Trans-Harbour
# chart (2008: ₹5 first). Calibrated on the 2026 published fares CSMT–PNVL (20/100/110) and PNVL–VSH
# (15/65/70); see docs/fare_method.md. Added before GST and rounding; AC at the first-class amount.
NM_A = {'VSH', 'SNCR', 'JNJ', 'NEU', 'SWDV', 'BEPR'}           # Vashi – CBD Belapur
NM_B = {'KHAG', 'MANR', 'KNDS', 'PNVL'}                       # beyond Belapur – Panvel
NM_THL = {'DIGH', 'AIRL', 'RABE', 'GNSL', 'KPHN', 'TUH'}       # Trans-Harbour, Navi Mumbai side
NM_PORT = {'TRGR', 'BMDR', 'KARP', 'SEMK', 'NESA', 'DRGI', 'URAN'}  # Port line (assumed CIDCO area)
NM = NM_A | NM_B | NM_THL | NM_PORT
def cidco(a, b, via_thl):
    ina, inb = a in NM, b in NM
    if not (ina or inb): return None, 0, 0
    if ina and inb: return 'C (within Navi Mumbai)', 5, 3
    n = a if ina else b
    if via_thl: return 'T (across Thane creek, Trans-Harbour)', 5, 5
    if n in NM_A or n in NM_THL: return 'A (across creek to Vashi–Belapur)', 5, 4
    return 'B (across creek beyond Belapur)', 5, 5

def fares(km, cid2, cid1):
    b = row(basic, km); m = row(mutp, km)
    if b is None: return None
    s = round_second(int(b['second_basic']) + int(m['single_second']) + cid2)
    s = max(s, int(b['second_min_chargeable']))
    f = ceil5(F(int(b['first_basic']) + int(m['single_first']) + cid1) * F(105, 100))
    ac = ceil5(F(int(b['ac_emu_basic']) + int(m['single_first']) + cid1) * F(105, 100))
    return dict(second=s, first=f, ac_emu=ac)

stops = {s['station_code'] for s in csv.DictReader(open(P('data', 'stations.csv'))) if s['lat']}
osm = {(r['from_code'], r['to_code']): r for r in csv.DictReader(open(P('data', 'distances', 'osm_pair_km.csv')))}
pub = {(p['from_code'], p['to_code']): p for p in csv.DictReader(open(P('data', 'fares', 'published_fares.csv')))}
pub.update({(b, a): p for (a, b), p in list(pub.items())})
EDGES = [int(b['slab_to_km']) for b in basic]

def thl_route(a, b):
    # crossing to Navi Mumbai by Trans-Harbour: the outside end reaches the NM end through Thane–Digha
    return osm[(a, b)].get('via_thl') == '1'

out, mism, over = [], [], 0
for (a, b), r in sorted(osm.items()):
    km_osm = float(r['km'])
    km = max(1, int(km_osm + OFFSET + 0.5))
    if km > 150: over += 1; continue
    cat, c2, c1 = cidco(a, b, thl_route(a, b))
    fr = fares(km, c2, c1)
    # near a slab edge: would 1 km less or more give a different fare in any class?
    alt = [fares(k, c2, c1) for k in (km - 1, km + 1) if 1 <= k <= 150]
    edge = sorted({c for x in alt for c in fr if x[c] != fr[c]})
    src = 'tariff'
    if (a, b) in pub:
        p = pub[(a, b)]
        for c in fr:
            if p[c]:
                if int(p[c]) != fr[c]: mism.append((a, b, c, p[c], fr[c]))
                fr[c] = int(p[c])
        src = 'published+tariff'
    out.append(dict(from_code=a, to_code=b, osm_km=f'{km_osm:.2f}', charged_km=km, via=r['via'], cidco=cat or '',
                    second=fr['second'], first=fr['first'], ac_emu=fr['ac_emu'], near_slab_edge=' '.join(edge), source=src))
with open(P('data', 'fares', 'pair_fares.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out), 'directed pairs;', over, 'over 150 km left out; published mismatches:', mism)
