# Mumbai-Suburban-Rail-GTFS

> **UNOFFICIAL.** This project is not produced, endorsed, verified or supported by Indian Railways, Central Railway, Western Railway, CRIS, MRVC or IRCTC. Fares may be wrong or out of date. **Always confirm fares at the booking office, an ATVM or the UTS app before travelling.**

A community GTFS feed for the **Mumbai Suburban Railway** (Western Railway's Western line; Central Railway's Central, Harbour, Trans-Harbour and Port lines): **timetable, OSM shapes and GTFS Fares v2**, meant for trip planners such as Transit and Citymapper. Service comes only from the railways' own public time tables. Fares are **only fares that are actually sold**: station-pair fares published by Western or Central Railway that the official Railway Board tariff reproduces exactly. No estimated or model-only fares. Nothing is scraped from IRCTC, NTES, UTS, RailRadar, m-Indicator or other apps.

## Scope (feed version `msr-20261128.2`)

- **Feed:** `release/mumbai-suburban-rail-gtfs.zip`; unzipped copy in `gtfs/`. Calendar and `feed_info.txt` run `20261128`–`20270531`.
- **Agencies:** `CR` Central Railway, `WR` Western Railway (`Asia/Kolkata`; `agency_url` = zonal railway sites, `agency_fare_url` = UTS).
- **Routes** (`route_type` `2`): `WR_WESTERN`, `WR_WESTERN_AC`, `CR_CENTRAL`, `CR_CENTRAL_AC`, `CR_HARBOUR`, `CR_TRANSHARBOUR`, `CR_PORT`. AC locals are separate routes because they need AC tickets.
- **Trips:** 3,040 trips, 51,680 stop times; services `DAILY`, `MON_SAT`, `MON_FRI`, `SAT_SUN`, `SUN`. `trip_id` = `<route_id>_<train number>_<service_id>`, `trip_short_name` = train number. Sources, parsing rules and counts: `docs/timetables.md`.

  | Line | Timetable (official PTT) | Trips |
  |---|---|---|
  | Western (Churchgate – Virar) | WR, w.e.f. 19.02.2026 | 1,320 trip rows (132 AC; AC-on-weekdays trains count twice) |
  | Central main (CSMT – Kasara / Khopoli) | CR, Main line, Oct 2024 | 890 (incl. 66 AC) |
  | Harbour (CSMT – Panvel / Goregaon; Panvel – Goregaon) | CR, 05.10.2024 | 612 |
  | Trans-Harbour (Thane – Vashi / Nerul / Panvel) | CR, w.e.f. 13.01.2024 | 168 (Thane → Navi Mumbai complete; Panvel → Thane partial) |
  | Port (Nerul / Belapur – Uran) | CR, w.e.f. 15.12.2025 | 50 |

- **Shapes:** 350 (one per stop pattern), routed on OpenStreetMap `railway=rail`; `shape_dist_traveled` in km.
- **Stops:** 115 stations; `stop_id` = Indian Railways station code (e.g. `CSMT`, `DR`, `DDR`, `CCG`). Names, codes and line order from Wikipedia; coordinates from OpenStreetMap. See `data/station_conflicts.md`.
- **Fares v2:**
  - `networks.txt` / `route_networks.txt`: `mumbai_suburban` (ordinary trains: second and first class) and `mumbai_suburban_ac` (AC routes: AC fares).
  - `areas.txt` / `stop_areas.txt`: one area per fared station (`area_<code>`).
  - `rider_categories.txt`: `adult` (default).
  - `fare_media.txt`: `paper_ticket` (booking office / ATVM journey ticket) and `uts_app` (UTS mobile ticket), same price.
  - `fare_products.txt`: single-journey products per class and amount, e.g. `sj_second_10`, `sj_first_85`, `sj_ac_emu_95`.
  - `fare_leg_rules.txt`: 204 rules = 37 station pairs × both directions × published classes. `CCG` to 28 Western-line stations (second, first, AC); `CSMT` to `DR`, `CLA`, `GC`, `TNA`, `DIVA`, `DI`, `KYN`, `TLA`, `BUD` (first, AC).
- **Fare tables:** `docs/fare_tables.md`. Checks: `data/fares/fare_check.md`.
- **Validation:** MobilityData gtfs-validator 8.0.1, `--country_code in`: **0 errors**, 1 warning type: `stop_too_far_from_shape_using_user_distance` (131 stop times at `BVI`, `KYN`, `PNVL`, whose OSM station points lie 108–146 m from the outer tracks some trains use). Report: `release/validation/`.

## How fares are sold (official rules)

Mumbai suburban fares are distance-slab fares (Railway Board):

| Class | Sold single-journey fare |
|---|---|
| Second | basic fare + MUTP surcharge (₹0 up to 10 km, ₹3 beyond), rounded: last digit 1 or 6 down, 2–4 → 5, 7–9 → 10 |
| First | (basic + MUTP ₹6 beyond 10 km) × 1.05 GST, rounded up to the next ₹5 |
| AC local | (AC EMU basic + MUTP ₹6 beyond 10 km) × 1.05 GST, rounded up to the next ₹5 |

Basic fares: Commercial Circular 24/2025 (Passenger Fare Table w.e.f. 26.12.2025, suburban columns; unchanged for suburban since CC 11/2022 for first/AC and since June 2014 for second class). MUTP: CC 77/2012. Rounding: Coaching Tariff Explanatory Notes 5.1/5.2. Navi Mumbai sections also add a **CIDCO surcharge** whose amounts were not found, so `CSMT`–`PNVL` is excluded. Details and source URLs: `data/fares/fare_rules_official.md`, `data/fares/sources.csv`.

These rules reproduce all 37 other published pair fares exactly (`data/fares/fare_check.md`), which also shows the May 2022 published fares are still current.

## Missing, and why

| Missing | Why |
|---|---|
| Public holidays, day-to-day changes, blocks | The time tables give the standard pattern only; no `calendar_dates.txt`. Central Railway sheets print no day notes, so all CR trains are `DAILY` (Sunday CR services may differ). No realtime. |
| Up-to-date Central Railway service | The newest CR Main line / Harbour sheets available are from Oct 2024, Trans-Harbour from Jan 2024. |
| Panvel / Vashi → Thane (Trans-Harbour UP) | No UP Trans-Harbour sheet was available. Only the Panvel → Nerul part of those trains (printed in the Harbour UP sheet) is in the feed. |
| Virar – Dahanu Road | Not printed in the Western sheets; Dahanu trains run to Virar in the feed. Virar–Dahanu stations are not in `stops.txt`. |
| Gavhan (`GAVN`), Chikhloli (`CHLI`) | No OSM station to locate them; Port line times at Gavhan are dropped. |
| Ladies specials | Not open to all riders; left out (Sunday "general" runs kept). |
| Fares for other station pairs | The tariff is official, but which slab a pair falls in depends on Indian Railways' **charged distance**. No official station-distance table was reachable (Wikipedia gives whole-km distances only for the Central main line and none for Western; `CSMT`–`CLA` is 15 km on Wikipedia but is charged in the 16–20 km slab). So most trips have no fare. |
| Second class for `CSMT` pairs | the May 2022 Central Railway statements gave first class and AC only. |
| Navi Mumbai pairs (Harbour beyond Mankhurd, Trans-Harbour, Port) | CIDCO surcharge not found. |
| Season tickets (MST/QST), child fares, platform tickets | Season-ticket basic fares exist (CC 24/2025 pp. 60–61) and MUTP season amounts are known (CC 77/2012), but no published pair amounts were found, and GTFS Fares v2 has no field for a validity period. |
| Vasai Road–Roha and Panvel–Karjat lines | out of scope. |

## Build

```sh
pip install -r requirements.txt        # pdfplumber (timetable parsing only)
python3 scripts/fetch_osm.py           # read-only Overpass downloads (committed; FORCE=1 to refetch)
python3 scripts/build_stations.py
python3 scripts/compute_fares.py && python3 scripts/build_fare_docs.py
python3 scripts/fetch_timetables.py    # official PTT PDFs, SHA-256 checked, into data/timetables/pdf/ (not committed)
python3 scripts/parse_timetables.py    # -> data/timetables/parsed/*.json (committed)
python3 scripts/build_trips.py         # -> data/timetables/{trips,stop_times,exceptions}.csv
python3 scripts/build_shapes.py        # -> data/shapes/
python3 scripts/build_gtfs.py          # -> gtfs/, release/mumbai-suburban-rail-gtfs.zip
java -jar gtfs-validator-8.0.1-cli.jar -i release/mumbai-suburban-rail-gtfs.zip -o release/validation --country_code in
```

The same steps are in the `Makefile` (`make all`, `make validate`). Everything except `parse_timetables.py` uses the Python 3 standard library only.

## Licence

Code: MIT (`LICENSE`). Data: ODbL 1.0 for the feed as a whole (OSM-derived coordinates and shapes), with CC BY-SA 4.0 attribution to Wikipedia contributors, timetable facts from Central and Western Railway public time tables, and cited Government of India tariff facts. Thanks to [Rush Hour](https://git.sr.ht/~sphericalkat/rush-hour) (MIT) for keeping copies of the time-table PDFs. See `DATA_LICENSE.md` and `attributions.txt`.

Related: [TracksideTransport/Indian-Railways-GTFS](https://github.com/TracksideTransport/Indian-Railways-GTFS) (Vande Bharat pilot).
