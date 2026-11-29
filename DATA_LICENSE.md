# Data licensing

The **code** in `scripts/` is MIT (see `LICENSE`). The **data** is not MIT.

| Path | Derived from | Licence / terms |
|---|---|---|
| `data/osm/*.json.gz`; `lat`/`lon` in `data/stations.csv`; `gtfs/stops.txt` coordinates; `data/shapes/*`, `gtfs/shapes.txt`, `shape_dist_traveled` | OpenStreetMap via Overpass API (read-only) | **ODbL 1.0** — © OpenStreetMap contributors |
| `data/timetables/*` (parsed train numbers, times, notes); `gtfs/trips.txt`, `stop_times.txt`, `calendar.txt` | Central Railway and Western Railway suburban Public Time Tables (PDF; see `docs/timetables.md`), copies fetched from the Rush Hour repository (MIT) | Factual timetable data from public railway time tables, parsed and cited; the PDFs themselves are not redistributed here. The zonal websites' terms could not be checked (unreachable from the build host). |
| `data/sources/wikipedia/*`; names, codes and line order in `data/stations.csv`, `data/line_stations.csv`, `gtfs/stops.txt` | English Wikipedia (revision ids stored in the JSON files) | **CC BY-SA 4.0** — Wikipedia contributors |
| `data/fares/suburban_basic_fare_table_2025-12-26.csv`, `mutp_surcharge_2013-01-01.csv`, `slab_fares.csv`, `fare_rules_official.md`, `docs/fare_tables.md` §2 | Railway Board commercial circulars and Coaching Tariff (Government of India), see `data/fares/sources.csv` | Government of India tariff facts, transcribed and cited; not an official copy; may contain transcription errors |
| `data/fares/published_fares.csv`, `feed_fares.csv`, `fare_check.md`; amounts in `gtfs/fare_products.txt`, `gtfs/fare_leg_rules.txt`; `docs/fare_tables.md` §1 | Western Railway Churchgate fare chart (05.05.2022, as reproduced by a third party) and Central/Western Railway statements (May 2022, as reported by the press) | Factual prices, cited; only 38 pair facts, no page copies stored |
| `gtfs/` and `release/*.zip` as a whole | All of the above | **ODbL 1.0** as a database (it contains OSM-derived stop locations and shapes), with CC BY-SA 4.0 attribution to Wikipedia contributors |

## Share-alike (ODbL)

Stop coordinates and shapes are a **Derived Database** of OpenStreetMap. If you publicly use or redistribute this feed, or a database
derived from it, keep the attribution "© OpenStreetMap contributors, ODbL 1.0" (also in `feed_info.txt` and `attributions.txt`)
and offer the derived database under ODbL 1.0. Produced Works (a rendered map, trip-planner results) only need attribution.
See https://www.openstreetmap.org/copyright. To avoid share-alike, drop `shapes.txt` and the coordinates in `stops.txt` and supply your own.

## No OpenStreetMap edits, no OSM ids in GTFS

This project only **reads** OpenStreetMap. GTFS ids are Indian Railways station codes; OSM element ids are kept only in
`data/stations.csv` for provenance and are not written to the feed.
