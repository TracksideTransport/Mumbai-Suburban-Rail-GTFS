# Data licensing

The **code** in `scripts/` is MIT (see `LICENSE`). The **data** is not MIT.

| Path | Derived from | Licence / terms |
|---|---|---|
| `data/osm/*.json.gz`; `lat`/`lon` in `data/stations.csv`; `gtfs/stops.txt` coordinates; `data/shapes/*`, `gtfs/shapes.txt`, `shape_dist_traveled` | OpenStreetMap via Overpass API (read-only) | **ODbL 1.0** — © OpenStreetMap contributors |
| `data/timetables/*` (parsed train numbers, times, notes); `gtfs/trips.txt`, `stop_times.txt`, `calendar.txt` | Central Railway and Western Railway suburban Public Time Tables (PDF; see `docs/timetables.md`), fetched from the zonal railway sites (some also from the Rush Hour repository, MIT) | Factual timetable data from public railway time tables, parsed and cited; the PDFs themselves are not redistributed here. This is a **community-generated, community-maintained, unofficial** compilation. It is not affiliated with or endorsed by Indian Railways, Central Railway or Western Railway, and it is not an official copy of their time tables. Sources are cited in `docs/timetables.md` and `attributions.txt`. |
| `data/sources/wikipedia/*`; names, codes and line order in `data/stations.csv`, `data/line_stations.csv`, `gtfs/stops.txt` | English Wikipedia (revision ids stored in the JSON files) | **CC BY-SA 4.0** — Wikipedia contributors |
| `data/fares/suburban_basic_fare_table_2025-12-26.csv`, `mutp_surcharge_2013-01-01.csv`, `slab_fares.csv`, `fare_rules_official.md`, `docs/fare_tables.md` (slab table) | Railway Board commercial circulars and Coaching Tariff (Government of India), see `data/fares/sources.csv` | Government of India tariff facts, transcribed and cited; not an official copy; may contain transcription errors |
| `data/fares/published_fares.csv`, `feed_fares.csv`, `fare_check.md` | Western Railway Churchgate fare chart (05.05.2022, as reproduced by a third party), Central/Western Railway statements (May 2022) and press reports (2015, 2026) | Factual prices, cited; 41 pair facts, no page copies stored |
| `data/fares/pair_fares.csv`; amounts in `gtfs/fare_products.txt`, `gtfs/fare_leg_rules.txt`; `docs/fare_tables.md`, `docs/fare_method.md` | Computed: official tariff (above) applied to chargeable distances estimated from OSM (`data/distances/`) | Derived from OSM, so part of the ODbL database |
| `data/distances/osm_pair_km.csv`, `osm_edges_km.csv` | OpenStreetMap track geometry | **ODbL 1.0** |
| `data/distances/reference_km.csv` | Central Railway chargeable distances as reproduced by trainweb.us/binaiks (2007/2008) and Wikipedia km (CC BY-SA 4.0) | 95 distance facts, cited, used for calibration only |
| route colours in `gtfs/routes.txt`; `data/sources/wikipedia/module_adjacent_stations_msr.json` | Wikipedia `Module:Adjacent stations/Mumbai Suburban Railway` | **CC BY-SA 4.0** (hex colour values; no artwork) |
| `data/vasai_roha_stations.csv` | Wikipedia (names, codes, order) and OpenStreetMap (coordinates) | CC BY-SA 4.0 / **ODbL 1.0** |
| `gtfs/` and `release/*.zip` as a whole | All of the above | **ODbL 1.0** as a database (it contains OSM-derived stop locations and shapes), with CC BY-SA 4.0 attribution to Wikipedia contributors |

## Community-generated, unofficial

The whole feed and every derived file here is **community-generated and community-maintained**. It is not produced, endorsed or verified by, and not affiliated with, Indian Railways, the Railway Board, Central Railway or Western Railway. The railways are credited as the **sources** of the timetable and tariff facts (see the table above, `attributions.txt` and `gtfs/attributions.txt`). That credit does not mean they authored or endorse this feed. Corrections are made through GitHub issues and pull requests.

## Share-alike (ODbL)

Stop coordinates and shapes are a **Derived Database** of OpenStreetMap. If you publicly use or redistribute this feed, or a database
derived from it, keep the attribution "© OpenStreetMap contributors, ODbL 1.0" (also in `feed_info.txt` and `attributions.txt`)
and offer the derived database under ODbL 1.0. Produced Works (a rendered map, trip-planner results) only need attribution.
See https://www.openstreetmap.org/copyright. To avoid share-alike, drop `shapes.txt` and the coordinates in `stops.txt` and supply your own.

## No OpenStreetMap edits, no OSM ids in GTFS

This project only **reads** OpenStreetMap. GTFS ids are Indian Railways station codes; OSM element ids are kept only in
`data/stations.csv` for provenance and are not written to the feed.
