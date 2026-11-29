# How the fares are computed

> **UNOFFICIAL.** Fares are computed from the official Railway Board tariff; they are not an official fare list.
> Confirm at the booking office, an ATVM or the RailOne app before travelling.

The feed prices **every pair of the 123 stations it serves** (14694 directed pairs; pairs over 150 km, where the
transcribed tariff ends, are left out) for single journeys in second class, first class and AC local. Fare amounts are
what the tariff charges for the pair's chargeable distance; the only estimated input is the **chargeable distance**.

## 1. Tariff (official)

| Class | Sold single-journey fare |
|---|---|
| Second | basic + MUTP (₹0 up to 10 km, ₹3 beyond) + CIDCO, rounded: last digit 1 or 6 down, 2–4 → 5, 7–9 → 10 (min. chargeable fare per CC 24/2025) |
| First | (basic + MUTP ₹6 beyond 10 km + CIDCO) × 1.05 GST, rounded up to the next ₹5 |
| AC local | (AC basic + MUTP ₹6 beyond 10 km + CIDCO at the first-class amount) × 1.05 GST, rounded up to the next ₹5 |

Basic fares: Commercial Circular 24/2025 (w.e.f. 26.12.2025, suburban columns; first and AC as CC 11/2022). MUTP: CC 77/2012.
Rounding: Coaching Tariff Explanatory Notes 5.1 / 5.2. Sources: `data/fares/sources.csv`, `data/fares/fare_rules_official.md`.

## 2. Chargeable distance (estimated from OpenStreetMap)

Indian Railways charges on its own station-distance table, which could not be obtained (railway sites unreachable from the build
host; the time-table PDFs print no kilometres). So the distance is measured on OpenStreetMap track geometry:

- `scripts/build_distances.py`: a graph joining neighbouring stations of each line, each edge the OSM along-track distance between the two
  stations; the pair distance is the **shortest route** (Indian Railways generally charges by the shortest route). Western and Central
  Dadar (`DDR`, `DR`) are joined by a 0 km interchange that the router only uses when it saves more than 2 km, so journeys possible on one
  railway's lines (e.g. `CSMT`–`BA` on the Harbour line) are not routed via Dadar. Fast-line cut-offs (Parsik tunnel) are not used.
- chargeable km = OSM km + 0.3, rounded to the nearest km (= OSM km rounded up after subtracting 0.2 km).

Calibration (`data/distances/reference_km.csv`):

| Reference | pairs | same km | within 1 km |
|---|---|---|---|
| `binaiks_harbour_panvel_2007` | 23 | 19 | 23 |
| `binaiks_harbour_andheri_2007` | 19 | 16 | 19 |
| `binaiks_transharbour_2008` | 28 | 7 | 26 |
| `wikipedia_central_line_km` | 25 | 14 | 25 |

Published pair fares (`data/fares/published_fares.csv`, 41 rows: Churchgate chart, Central/Western Railway statements, press):
**41 of 41 reproduced exactly** in every published class; published amounts are used as they are for those pairs.

Among the scale / offset / rounding variants tried (scale 0.98–1.03, offset −0.5 to +0.5 km, ceil / round / floor), this one was chosen
because it reproduces all published pair fares and has the best agreement with the reference distances.

**Slab edges.** 4430 of 14694 pairs are flagged `near_slab_edge` in `data/fares/pair_fares.csv`: one km more or less would change the fare in the
listed classes. Those fares are the best estimate but may differ from the ticket by one slab.

## 3. CIDCO surcharge (Navi Mumbai)

Journeys to, from or within Navi Mumbai pay a surcharge to CIDCO (City and Industrial Development Corporation). Amounts used, added
before GST and rounding:

| Case | Second | First / AC |
|---|---|---|
| C: both ends in Navi Mumbai | ₹5 | ₹3 |
| A: across Thane creek by the Harbour line to Vashi – CBD Belapur (or a Trans-Harbour station) | ₹5 | ₹4 |
| B: across Thane creek to Kharghar – Panvel or a Port line station | ₹5 | ₹5 |
| T: across Thane creek by the Trans-Harbour line (via Thane) | ₹5 | ₹5 |

Navi Mumbai stations: Harbour `VSH`–`PNVL`, Trans-Harbour `DIGH`–`TUH`, and the Port line (assumed CIDCO area; not confirmed).
Sources: Times of India 22.03.2015 (₹5 since February 2013; Vashi–CSMT ₹10 + ₹5); DNA 30.03.2012 (surcharge on Vashi–Panvel and
Thane–Turbhe–Sanpada); Central Railway displayed charts reproduced by trainweb.us/binaiks (2007/2008, first-class amounts). The
combination was checked on the published 2026 fares `CSMT`–`PNVL` (₹20 / ₹100 / ₹110) and `PNVL`–`VSH` (₹15 / ₹65 / ₹70) and
2015 `CSMT`–`VSH` second ₹15. **No current official CIDCO table was found**, so these pairs are less certain than the rest.

| CIDCO case | pairs |
|---|---|
| A (across creek to Vashi–Belapur) | 1276 |
| B (across creek beyond Belapur) | 1394 |
| C (within Navi Mumbai) | 506 |
| T (across Thane creek, Trans-Harbour) | 1916 |
| none | 9602 |

## 4. In the GTFS

- `fare_leg_rules.txt`: one rule per directed pair and class. Network `mumbai_suburban` (ordinary trains): second and first class;
  network `mumbai_suburban_ac` (AC routes): AC fare.
- `fare_leg_join_rules.txt`: consecutive legs on the same network are one effective leg, so a journey with a change of train
  (Churchgate → Dadar → Thane) is priced as one through ticket from the first boarding to the last alighting station.
- A journey mixing AC and ordinary trains is not joined (an AC ticket is valid on ordinary trains, which GTFS cannot express here).

## 5. Not included

- Return journey tickets (2 × single) and season tickets (MST/QST): GTFS Fares v2 has no product for a return or a validity period.
- Child fares, platform tickets, the Vasai Road–Roha line (no trips).
