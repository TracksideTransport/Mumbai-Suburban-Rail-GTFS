# Mumbai-Suburban-Rail-GTFS

> **UNOFFICIAL.** This project is not produced, endorsed, verified or supported by Indian Railways, Central Railway, Western Railway, CRIS, MRVC or IRCTC. Fares are computed from the official tariff and may be wrong or out of date. **Always confirm fares at the booking office, an ATVM or the UTS app before travelling.**

A community GTFS feed for the **Mumbai Suburban Railway** (Western Railway's Western line; Central Railway's Central, Harbour, Trans-Harbour and Port lines): **timetable, OSM shapes and GTFS Fares v2 for every station pair**, meant for trip planners such as Transit and Citymapper. Service comes only from the railways' own public time tables. **Fares are computed from the official Railway Board tariff** (basic fare + MUTP surcharge + CIDCO surcharge + GST, official rounding) on a chargeable distance estimated from OpenStreetMap track geometry and calibrated against published fares; where a railway has published a pair's fare, that fare is used (all 41 published fares are reproduced by the model). Nothing is scraped from IRCTC, NTES, UTS, RailRadar, m-Indicator or other apps.

## Scope (feed version `msr-20261128.4`)

- **Feed:** `release/mumbai-suburban-rail-gtfs.zip`; unzipped copy in `gtfs/`. Calendar and `feed_info.txt` run `20261128`–`20270531`.
- **Agencies:** `CR` Central Railway, `WR` Western Railway (`Asia/Kolkata`; `agency_url` = zonal railway sites, `agency_fare_url` = UTS).
- **Routes** (`route_type` `2`); colours are the line colours used on Wikipedia (`Module:Adjacent stations/Mumbai Suburban Railway`, revision 1387272086, copy in `data/sources/wikipedia/`). Only the hex values are used; no map artwork is copied.

  | route_id | Line | `route_color` | `route_text_color` |
  |---|---|---|---|
  | `WR_WESTERN`, `WR_WESTERN_AC` | Western (AC locals as a separate route, same colour) | `EF4A27` | `FFFFFF` |
  | `CR_CENTRAL`, `CR_CENTRAL_AC` | Central (main line) | `34B556` | `FFFFFF` |
  | `CR_HARBOUR`, `CR_HARBOUR_AC` | Harbour (AC locals as a separate route, same colour) | `5664AE` | `FFFFFF` |
  | `CR_TRANSHARBOUR` | Trans-Harbour | `EBAB27` | `000000` |
  | `CR_PORT` | Port | `F06291` | `000000` |
  | (not in feed: no official time table) | Vasai Road–Roha | `B82880` | — |

- **Trips:** 3,255 trips, 53,992 stop times; services `DAILY`, `MON_SAT`, `MON_FRI`, `SAT_SUN`, `SUN` (Western) and `DAILY`, `CR_MON_FRI`, `CR_SAT_SUN` (Central; `calendar_dates.txt` applies CR's holiday list to the `CR_*` services). `trip_id` = `<route_id>_<train number>_<service_id>`, `trip_short_name` = train number. Sources, parsing rules and counts: `docs/timetables.md`.

  | Line | Timetable (official PTT) | Trips |
  |---|---|---|
  | Western (Churchgate – Virar – Dahanu Road) | WR PTT 79 and Dahanu Road services, w.e.f. 01.09.2026 | 1,427 trip rows (147 AC; AC-on-weekdays trains count twice) |
  | Central main (CSMT – Kasara / Khopoli) | CR Main line, w.e.f. 05.10.2024, with the AC services list w.e.f. 16.04.2025 | 904 trip rows (80 AC; 14 AC-on-weekdays trains count twice) |
  | Harbour (CSMT – Panvel / Goregaon; Panvel – Goregaon) | CR revised PTT, w.e.f. 01.05.2026 | 612 (incl. 28 AC) |
  | Trans-Harbour (Thane – Vashi / Nerul / Panvel) | CR, w.e.f. 13.01.2024 (both directions) | 262 |
  | Port (Nerul / Belapur – Uran) | CR, w.e.f. 15.12.2025 | 50 |

- **Shapes:** 367 (one per stop pattern), routed on OpenStreetMap `railway=rail`; `shape_dist_traveled` in km.
- **Stops:** 123 stations (now including Vaitarna – Dahanu Road); `stop_id` = Indian Railways station code (e.g. `CSMT`, `DR`, `DDR`, `CCG`). Names, codes and line order from Wikipedia; coordinates from OpenStreetMap. See `data/station_conflicts.md`.
- **Fares v2** (method, calibration and uncertainty: `docs/fare_method.md`; tables from the main stations: `docs/fare_tables.md`; every pair: `data/fares/pair_fares.csv`):
  - `networks.txt` / `route_networks.txt`: `mumbai_suburban` (ordinary trains: second and first class) and `mumbai_suburban_ac` (AC routes: AC fares).
  - `areas.txt` / `stop_areas.txt`: one area per station (`area_<code>`), 123 areas.
  - `fare_leg_rules.txt`: **44,082 rules = 14,694 directed station pairs × 3 classes** (14,694 second, 14,694 first, 14,694 AC). Every pair of served stations except 310 directed pairs over 150 km (where the transcribed tariff ends), e.g. Dahanu Road – Kasara.
  - `fare_leg_join_rules.txt`: consecutive legs on the same network are joined, so a journey with a change (e.g. Churchgate → Dadar → Thane) is priced as one through ticket.
  - `fare_products.txt`: 60 single-journey products (class × amount) on two media, e.g. `sj_second_10`, `sj_first_85`, `sj_ac_emu_95`.
  - `fare_media.txt`: `paper_ticket` (booking office / ATVM journey ticket) and `uts_app` (UTS mobile ticket), same price. `rider_categories.txt`: `adult`.
  - **Uncertainty:** the tariff is official but the chargeable distance is estimated; 4,430 of 14,694 pairs are within 1 km of a slab edge where the fare could be one slab off (flagged in `pair_fares.csv`). The CIDCO surcharge amounts are reconstructed from press reports and old railway charts and fit the published 2026 Navi Mumbai fares, but no current official table was found.
- **Validation:** MobilityData gtfs-validator 8.0.1, `--country_code in`: **0 errors**, 1 warning type: `stop_too_far_from_shape_using_user_distance` (148 stop times at `BVI`, `KYN`, `PNVL`, `PLG`, whose OSM station points lie 108–146 m from the outer tracks some trains use). Report: `release/validation/`.

## How fares are sold (official rules)

| Class | Sold single-journey fare |
|---|---|
| Second | basic fare + MUTP surcharge (₹0 up to 10 km, ₹3 beyond) + CIDCO (Navi Mumbai), rounded: last digit 1 or 6 down, 2–4 → 5, 7–9 → 10 |
| First | (basic + MUTP ₹6 beyond 10 km + CIDCO) × 1.05 GST, rounded up to the next ₹5 |
| AC local | (AC EMU basic + MUTP ₹6 beyond 10 km + CIDCO) × 1.05 GST, rounded up to the next ₹5 |

Basic fares: Commercial Circular 24/2025 (Passenger Fare Table w.e.f. 26.12.2025, suburban columns; unchanged for suburban since CC 11/2022 for first/AC and since June 2014 for second class). MUTP: CC 77/2012. Rounding: Coaching Tariff Explanatory Notes 5.1/5.2. CIDCO: see `docs/fare_method.md`. Details: `data/fares/fare_rules_official.md`, `data/fares/sources.csv`.

## Vasai Road–Roha line

Stations (23, Wikipedia revision 1388029569) with OpenStreetMap coordinates are in `data/vasai_roha_stations.csv`, but the line is **not in the feed**: neither Central nor Western Railway publishes a time table for the Vasai Road – Diva – Panvel – Roha MEMU/DEMU services on its website (checked through an Indian connection on 28.11.2026: CR *Time Table* pages for Mumbai Suburban, Pune Suburban and Trains at a Glance, the CR Mumbai division pages, and WR's *Suburban Time Table* page). Schedule sites and apps (NTES-derived, Moovit, RailMitra etc.) are excluded. With no trips there are no shapes; fares are also left out, as these services are not confirmed to be sold at the suburban tariff (Panvel–Roha is outside it). Route colour `B82880` is ready for it.

## Missing, and why

| Missing | Why |
|---|---|
| Public holidays, day-to-day changes, blocks | The time tables give the standard pattern only. CR's holiday list is applied only to the `AC#` trains (non-AC on holidays); Holi and Ramzan-Id 2027 are left out (dates not settled), and WR holidays are not modelled. Central Railway sheets print no day notes, so CR trains are otherwise `DAILY` (Sunday CR services may differ). No realtime. |
| Up-to-date Central Railway Main line | The newest full Main line sheets on the CR site are still those of 05.10.2024 (AC services updated to 16.04.2025); Trans-Harbour is from 13.01.2024. The 15-car Main line sheet (15.08.2026) is a partial list and is only used as a check. |
| Vasai Road – Roha | See above. |
| Gavhan (`GAVN`), Chikhloli (`CHLI`) | No OSM station to locate them; Port line times at Gavhan are dropped. |
| Ladies specials | Not open to all riders; left out (Sunday "general" runs kept). |
| Return and season tickets, child fares | Return = 2 × single and seasons need a validity period: GTFS Fares v2 has no product type for either. Season basic fares (CC 24/2025 pp. 60–61) are not transcribed. |
| Pairs over 150 km | 18 directed pairs (e.g. Virar – Kasara); the transcribed tariff ends at 150 km. |
| Journeys mixing AC and ordinary trains | Not joined into one fare leg. |

## Build

```sh
pip install -r requirements.txt        # pdfplumber (timetable parsing only)
python3 scripts/fetch_osm.py           # read-only Overpass downloads (committed; FORCE=1 to refetch)
python3 scripts/build_stations.py
MSR_PROXY=http://<indian-exit-proxy> python3 scripts/fetch_timetables.py   # official PTT PDFs (CR/WR sites need an Indian connection), SHA-256 checked, into data/timetables/pdf/ (not committed)
python3 scripts/parse_timetables.py    # -> data/timetables/parsed/*.json (committed)
python3 scripts/build_trips.py         # -> data/timetables/{trips,stop_times,exceptions}.csv
python3 scripts/build_shapes.py        # -> data/shapes/
python3 scripts/build_distances.py     # -> data/distances/osm_pair_km.csv
python3 scripts/compute_fares.py       # tariff slabs + published-fare check
python3 scripts/compute_pair_fares.py  # -> data/fares/pair_fares.csv (every pair)
python3 scripts/build_fare_docs.py     # -> docs/fare_method.md, docs/fare_tables.md
python3 scripts/build_gtfs.py          # -> gtfs/, release/mumbai-suburban-rail-gtfs.zip
java -jar gtfs-validator-8.0.1-cli.jar -i release/mumbai-suburban-rail-gtfs.zip -o release/validation --country_code in
```

The same steps are in the `Makefile` (`make all`, `make validate`). Everything except `parse_timetables.py` uses the Python 3 standard library only.

## Licence

Code: MIT (`LICENSE`). Data: ODbL 1.0 for the feed as a whole (OSM-derived coordinates and shapes), with CC BY-SA 4.0 attribution to Wikipedia contributors, timetable facts from Central and Western Railway public time tables, and cited Government of India tariff facts. Thanks to [Rush Hour](https://git.sr.ht/~sphericalkat/rush-hour) (MIT) for keeping copies of the time-table PDFs. See `DATA_LICENSE.md` and `attributions.txt`.

Related: [TracksideTransport/Indian-Railways-GTFS](https://github.com/TracksideTransport/Indian-Railways-GTFS) (Vande Bharat pilot).
