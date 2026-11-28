# Mumbai-Suburban-Rail-GTFS

> **UNOFFICIAL.** This project is not produced, endorsed, verified or supported by Indian Railways, Central Railway, Western Railway, CRIS, MRVC or IRCTC. Fares may be wrong or out of date. **Always confirm fares at the booking office, an ATVM or the UTS app before travelling.**

A community GTFS feed for the **Mumbai Suburban Railway** (Western Railway's Western line; Central Railway's Central, Harbour, Trans-Harbour and Port lines) with **GTFS Fares v2**. It contains **only fares that are actually sold**: station-pair fares published by Western or Central Railway that the official Railway Board tariff reproduces exactly. No estimated or model-only fares are published. It does not scrape IRCTC, NTES, UTS or any third-party app.

## Scope (feed version `msr-20261128`)

- **Feed:** `release/mumbai-suburban-rail-gtfs.zip`; unzipped copy in `gtfs/`.
- **Type:** fares-and-stops feed. **There is no timetable** (see "Missing").
- **Agencies:** `CR` Central Railway, `WR` Western Railway (`Asia/Kolkata`).
- **Routes:** `WR_WESTERN` (Churchgate – Dahanu Road), `CR_CENTRAL` (CSMT – Kasara / Khopoli), `CR_HARBOUR` (CSMT – Panvel; CSMT – Bandra – Goregaon), `CR_TRANSHARBOUR` (Thane – Vashi / Nerul / Panvel), `CR_PORT` (Nerul / CBD Belapur – Uran). `route_type` `2`.
- **Stops:** 122 stations; `stop_id` = Indian Railways station code (e.g. `CSMT`, `DR`, `DDR`, `CCG`). Names, codes and line order from Wikipedia; coordinates from OpenStreetMap. Three listed stations with no OSM station (`CHLI`, `GAVN`, `SEMK`) are omitted. See `data/station_conflicts.md`.
- **Fares v2:**
  - `networks.txt` / `route_networks.txt`: one network `mumbai_suburban` (one tariff across CR and WR).
  - `areas.txt` / `stop_areas.txt`: one area per fared station (`area_<code>`).
  - `rider_categories.txt`: `adult` (default).
  - `fare_media.txt`: `paper_ticket` (booking office / ATVM journey ticket) and `uts_app` (UTS mobile ticket), same price.
  - `fare_products.txt`: single-journey products per class and amount, e.g. `sj_second_10`, `sj_first_85`, `sj_ac_emu_95`.
  - `fare_leg_rules.txt`: 204 rules = 37 station pairs × both directions × published classes. `CCG` to 28 Western-line stations (second, first, AC); `CSMT` to `DR`, `CLA`, `GC`, `TNA`, `DIVA`, `DI`, `KYN`, `TLA`, `BUD` (first, AC).
- **Fare tables:** `docs/fare_tables.md` (published pairs, plus the official slab tariff for reference). Checks: `data/fares/fare_check.md`.
- **Validation:** MobilityData gtfs-validator 8.0.1, `--country_code in`: **3 errors, 0 warnings**, all caused by the missing timetable: `missing_required_file` (`trips.txt`, `stop_times.txt`) and `missing_calendar_and_calendar_date_files`. Report: `release/validation/`.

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
| Timetable (`trips.txt`, `stop_times.txt`, `calendar.txt`), `shapes.txt` | Central and Western Railway publish suburban timetables on `cr.`/`wr.indianrailways.gov.in`, which refuse connections from the build host; the Wayback Machine was offline. No other lawful source was found (m-Indicator and similar apps are proprietary; NTES/IRCTC/RailRadar are excluded). No placeholder service has been invented. Shapes are pointless without trips. |
| Fares for other station pairs | The tariff is official, but which slab a pair falls in depends on Indian Railways' **charged distance**. No official station-distance table was reachable (Wikipedia gives whole-km distances only for the Central main line and none for Western; `CSMT`–`CLA` is 15 km on Wikipedia but is charged in the 16–20 km slab). |
| Second class for `CSMT` pairs | the May 2022 Central Railway statements gave first class and AC only. |
| Navi Mumbai pairs (Harbour beyond Mankhurd, Trans-Harbour, Port) | CIDCO surcharge not found. |
| Season tickets (MST/QST), child fares, platform tickets | Season-ticket basic fares exist (CC 24/2025 pp. 60–61) and MUTP season amounts are known (CC 77/2012), but no published pair amounts were found, and GTFS Fares v2 has no field for a validity period. Not in v1. |
| Vasai Road–Roha and Panvel–Karjat lines | out of v1 scope. |

## Build

```sh
make osm        # read-only Overpass download (skip: data is committed)
make all        # stations → fares → GTFS
make validate VALIDATOR=/path/to/gtfs-validator-8.0.1-cli.jar
```

Scripts: `scripts/fetch_osm.py`, `scripts/build_stations.py`, `scripts/compute_fares.py`, `scripts/build_fare_docs.py`, `scripts/build_gtfs.py`. Python 3 standard library only.

## Licence

Code: MIT (`LICENSE`). Data: ODbL 1.0 for the feed as a whole (OSM-derived coordinates), with CC BY-SA 4.0 attribution to Wikipedia contributors and cited Government of India tariff facts. See `DATA_LICENSE.md` and `attributions.txt`.

Related: [TracksideTransport/Indian-Railways-GTFS](https://github.com/TracksideTransport/Indian-Railways-GTFS) (Vande Bharat pilot).
