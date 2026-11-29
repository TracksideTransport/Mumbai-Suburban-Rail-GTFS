# Timetables: sources and how they were turned into GTFS

## Sources

The service in this feed comes **only** from the railways' own suburban Public Time Tables (PTT, PDF). The zonal railway
websites (`cr.indianrailways.gov.in`, `wr.indianrailways.gov.in`) refuse connections from the build host, so copies are fetched
from the MIT-licensed [Rush Hour](https://git.sr.ht/~sphericalkat/rush-hour) repository (`parser/data/`, pinned commit
`17c36a3c10181672cd00d63a60a41d57c5791bf6`, © 2026 Amogh Lele), which keeps the PDFs under their original upload names, and are
checked by SHA-256 (`scripts/fetch_timetables.py`). The PDFs are not committed here (`data/timetables/pdf/` is git-ignored).
Rush Hour's own timetable database is **not** used: it is built from the m-Indicator app. Nothing comes from m-Indicator,
NTES, IRCTC, RailRadar or other apps.

| id | Timetable | Effective | File | SHA-256 |
|---|---|---|---|---|
| `wr_dn` | Western Railway suburban PTT, DN (Churchgate → Virar), w.e.f. 19.02.2026 | 2026-02-19 | `1772027210607-DN PTT W.E.F 19.02.2026.pdf` | `348da04daad4ba48baffe0754c5167fac7e3a3ddb5d3847474a8a64a4afc2fdc` |
| `wr_up` | Western Railway suburban PTT, UP (Virar → Churchgate), w.e.f. 19.02.2026 | 2026-02-19 | `1772027329822-UP PTT W.E.F 19.02.2026.pdf` | `235166e0f89a8d6fb8df45005f800a9b1bb6ccb2e309772e19b4a0826e1ed50f` |
| `cr_ml_dn` | Central Railway suburban PTT, Main Line DN (CSMT → Kalyan → Khopoli / Kasara), ML'24 | 2024-10 (upload; no w.e.f. printed) | `1728294831372-SUB PTT DN ML'24.pdf` | `b5d8d8648af1c828b35d20920dc72ffb70f911b85585b9db711fd01a52b63c95` |
| `cr_ml_up` | Central Railway suburban PTT, Main Line UP (Khopoli / Kasara → CSMT), ML'24 | 2024-10 (upload; no w.e.f. printed) | `1728294891897-SUB PTT UP ML'24.pdf` | `68f5236a46352675c5f5067ac8c05614f982fa1c86b224eedb3af5e1c64ede2f` |
| `cr_hb_dn` | Central Railway Harbour line PTT DN (CSMT → Panvel / Goregaon), 05.10.2024 | 2024-10-05 | `1728295099358-HB PTT 05102024-DN.pdf` | `dcfa7603003974598fbf1dbc6fef5a2bba3a80716c9623f827774ce3edc27df9` |
| `cr_hb_up` | Central Railway Harbour line PTT UP (Panvel / Goregaon → CSMT), 05.10.2024 | 2024-10-05 | `1728295133534-HB PTT 05102024-UP.pdf` | `f6f11397598fd808c6604ceb18af05d44dbda6b7c1a0dc5776a71c4441c98551` |
| `cr_thl_dn` | Central Railway Trans-Harbour line PTT (Thane → Vashi / Panvel), w.e.f. 13.01.2024 | 2024-01-13 | `1707135434187-TRANS HB PTT WEF 13 JAN 2024.pdf` | `6cef79a691633b9ff0b6886f3b4becda284db142974d98b6614ff8f9264bb014` |
| `cr_port` | Central Railway Port line PTT (Nerul / Belapur ↔ Uran), w.e.f. 15.12.2025 | 2025-12-15 | `1770378300167-PORT LINE PTT WEF 15.12.2025.pdf` | `b58b2d3f56881fef164b7bcba15e827af4d7ea16130fef52e88ce1beba8f31e8` |

**Staleness.** The Central Railway Main line and Harbour sheets date from October 2024 and the Trans-Harbour sheet from January 2024.
Central Railway has changed some services since (e.g. new AC locals), so CR trips may be out of date. Western (Feb 2026) and Port (Dec 2025) are recent.

## Parsing

`scripts/parse_timetables.py` reads the PDFs by word coordinates (pdfplumber): each train is a column headed by its five-digit
number; station labels are on the left (or in the middle for side-by-side tables, or carried over from the previous page when a page
prints none); times are matched to the nearest column. Where a sheet prints a row's times a few points above its station label (Trans-Harbour), the two lines are joined. Times after midnight roll over past `24:00:00`. Text printed in a column is kept
as notes; text below the last time row is kept as page footnotes, tied to trains by the marker (`#`, `*`) in their header. Output:
`data/timetables/parsed/<id>.json`.

## Rules (`scripts/build_trips.py`)

- **Days.** As printed: `NOT ON SUN` (also `NOT ON SUN & HOLIDAY`) → `MON_SAT`; `ON SUN` / `SUN ONLY` → `SUN`; `NOT ON SAT & SUN` →
  `MON_FRI`; `ON SAT & SUN NON AC` → an AC trip `MON_FRI` plus an ordinary trip `SAT_SUN`; no note → `DAILY`. Public holidays are not
  modelled (`calendar_dates.txt` is not used). Central Railway sheets print no day notes, so every CR train is `DAILY`.
- **AC locals.** Western: `Air Condition` / `AC` note or footnote. Central: `AC` in the column header. AC trips use the `*_AC` routes and the
  `mumbai_suburban_ac` fare network. The CR header flag `X` (meaning not stated in the sheets) is ignored.
- **Ladies specials** are left out (not open to all riders). Where the sheet says "Ladies spl, On Sun General", only the Sunday run is kept.
- **Trans-Harbour trains in the Harbour sheets** (`TPL`/`TNU`/`TV`): DN columns repeat the Trans-Harbour sheet and are dropped. The
  Trans-Harbour sheet covers only Thane → Vashi / Panvel, so Panvel → Thane trains appear only as their Panvel → Nerul part (from the Harbour UP
  sheet), with headsign "Thane".
- **Panvel ↔ Goregaon trains** are printed in two halves (one in each Harbour sheet); the halves are joined at Wadala Road.
- **Western trains to Dahanu Road** end at Virar in the sheets (no times are printed beyond Virar); they are kept to Virar with headsign "Dahanu Road".
  Virar–Dahanu shuttles printed with only a Virar time are dropped.
- **Checks.** Stops at stations without coordinates are dropped (`GAVN` Gavhan, Port line). A time out of order with its neighbours is dropped;
  a jump between stations not on one line truncates the trip. Each stop has one printed time, so `arrival_time` = `departure_time`
  (except at the Wadala Road join); `timepoint` = 1.
- **ids.** `trip_id` = `<route_id>_<train number>_<service_id>`; `trip_short_name` = train number; `shape_id` =
  `<route>_<first stop>_<last stop>_<hash of the stop pattern>`.

## Result

| route_id | service_id | trips |
|---|---|---|
| `CR_CENTRAL` | `DAILY` | 824 |
| `CR_CENTRAL_AC` | `DAILY` | 66 |
| `CR_HARBOUR` | `DAILY` | 612 |
| `CR_PORT` | `DAILY` | 50 |
| `CR_TRANSHARBOUR` | `DAILY` | 168 |
| `WR_WESTERN` | `DAILY` | 997 |
| `WR_WESTERN` | `MON_SAT` | 138 |
| `WR_WESTERN` | `SAT_SUN` | 43 |
| `WR_WESTERN` | `SUN` | 10 |
| `WR_WESTERN_AC` | `DAILY` | 88 |
| `WR_WESTERN_AC` | `MON_FRI` | 44 |

Exceptions (`data/timetables/exceptions.csv`):

| action | reason | count |
|---|---|---|
| dropped | Trans-Harbour train repeated in Harbour DN sheet | 37 |
| dropped | fewer than two usable stops | 22 |
| dropped | ladies special | 5 |
| joined | halves from both Harbour sheets joined at VDLR | 18 |
| stop dropped | GAVN has no coordinates | 50 |
| stop dropped | time at MIRA | 1 |
| truncated | GMN->TKNG not on one line; trip cut after GMN | 1 |

## Shapes

`scripts/build_shapes.py`: one shape per stop pattern, routed over OpenStreetMap `railway=rail` ways (Overpass, read-only; service track costs 4×),
trying each stop on up to eight nearby running lines and keeping the cheapest. `shape_dist_traveled` is in kilometres, in `shapes.txt` and
`stop_times.txt`. Report: `data/shapes/report.md`. Shapes are OSM-derived (ODbL 1.0).
