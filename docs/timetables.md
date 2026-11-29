# Timetables: sources and how they were turned into GTFS

## Sources

The service in this feed comes **only** from the railways' own suburban Public Time Tables (PTT, PDF), as linked from
Central Railway's *Time Table → Mumbai Suburban* page (`https://cr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,5,2360`) and
Western Railway's *Mumbai Suburban → Suburban Time Table* page (`https://wr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,458`);
the link targets are served from the `oldcr.` / `oldwr.indianrailways.gov.in` hosts. Both sites refuse connections from outside India:
`scripts/fetch_timetables.py` fetches through an Indian-exit proxy when `MSR_PROXY` is set (one file at a time, with a pause), and otherwise
falls back, for the files it keeps, to the MIT-licensed [Rush Hour](https://git.sr.ht/~sphericalkat/rush-hour) repository (`parser/data/`,
pinned commit `17c36a3c10181672cd00d63a60a41d57c5791bf6`). Every file is checked by SHA-256. The PDFs are not committed here
(`data/timetables/pdf/` is git-ignored). Nothing comes from m-Indicator, NTES, IRCTC, RailRadar, RailYatri or other apps (Rush Hour's own
timetable database is not used).

Sheets checked on 28.11.2026 (the newest each railway links):

| id | Timetable | role | Effective | File (as uploaded) | SHA-256 |
|---|---|---|---|---|---|
| `wr_dn` | Western Railway suburban PTT 79, DN (Churchgate → Virar / Dahanu Road), w.e.f. 01.09.2026 | `trips` | 2026-09-01 | `1788159627721-DN TRAINS PTT 79 W.E.F. 01.09.2026.pdf` | `3cfcb598a5b83b1cffd960db4e8b79d9f57f7c167f88069ea325a5541dca867d` |
| `wr_up` | Western Railway suburban PTT 79, UP (Virar / Dahanu Road → Churchgate), w.e.f. 01.09.2026 | `trips` | 2026-09-01 | `1788159720525-UP TRAINS PTT 79 W.E.F. 01.09.2026.pdf` | `0d2d8d63517630eb0e9890901945577090a236f04ddc85f77e0fec9d4896be78` |
| `wr_drd` | Western Railway PTT, Dahanu Road EMU services (DN and UP), w.e.f. 01.09.2026 | `drd_ext` | 2026-09-01 | `1788159851897-DAHANU ROAD SERVICES PTT W.E.F. 01.09.2026.pdf` | `4cdbac7d8f2755230f6f9bbc7e07bd8138597fb57005505847e75dd44487dedf` |
| `wr_ac_dn` | Western Railway PTT 79, DN AC EMU trains, w.e.f. 01.09.2026 | `ac_overlay` | 2026-09-01 | `1788159762760-DN AC TRAINS PTT 79 W.E.F. 01.09.2026.pdf` | `155dc2bd5fa0979517ddab31bab706b52e5521822fd7415e5129754c98ca8f8e` |
| `wr_ac_up` | Western Railway PTT 79, UP AC EMU trains, w.e.f. 01.09.2026 | `ac_overlay` | 2026-09-01 | `1788159808195-UP AC TRAINS PTT 79 W.E.F. 01.09.2026.pdf` | `ecf5dec773953745764c7080bc0ac6aad627db5759d9fd9c835f69b892282089` |
| `cr_ml_dn` | Central Railway suburban PTT, Main Line DN (CSMT → Kalyan → Khopoli / Kasara), w.e.f. 05.10.2024 | `trips` | 2024-10-05 | `1728294831372-SUB PTT DN ML'24.pdf` | `b5d8d8648af1c828b35d20920dc72ffb70f911b85585b9db711fd01a52b63c95` |
| `cr_ml_up` | Central Railway suburban PTT, Main Line UP (Khopoli / Kasara → CSMT), w.e.f. 05.10.2024 | `trips` | 2024-10-05 | `1728294891897-SUB PTT UP ML'24.pdf` | `68f5236a46352675c5f5067ac8c05614f982fa1c86b224eedb3af5e1c64ede2f` |
| `cr_ml_ac` | Central Railway, AC services on the Main line (CSMT – Kalyan – Khopoli – Kasara), w.e.f. 16.04.2025 | `ac_overlay` | 2025-04-16 | `1770378640224-Suburban AC Services wef 16.04.2025.pdf` | `405440ab710ba8ceffe4f0ff6fc0dc2142c51da2921dbfc9c0058efe4e8f0074` |
| `cr_ml_15car` | Central Railway, PTT of 15-car services on the Main line, w.e.f. 15.08.2026 | `check` | 2026-08-15 | `1786691264142-PTT OF 15 CAR TT ON MAINLINE WEF 15 AUG 26.pdf` | `15e93c4a214063a0e95275a91b43db78d8ff1beb316b109ffaffbcd1d48cd81c` |
| `cr_hb_dn` | Central Railway Harbour line revised PTT DN (CSMT → Panvel / Goregaon), w.e.f. 01.05.2026 | `trips` | 2026-05-01 | `1777550323377-DN HB REVISED PTT WEF 01.05.2026.pdf` | `7774ae4aacc1d0ccf5d07ce10f557c37fdcac0550385f7e856d6c934d97a8a78` |
| `cr_hb_up` | Central Railway Harbour line revised PTT UP (Panvel / Goregaon → CSMT), w.e.f. 01.05.2026 | `trips` | 2026-05-01 | `1777550366723-UP HB REVISED PTT WEF 01.05.2026.pdf` | `a06d17e7c3173e1bebe51f9601a82abef427b8ba34b171ad9e86b577269e3664` |
| `cr_hb_ac` | Central Railway, AC services on the Harbour line, w.e.f. 01.05.2026 | `check` | 2026-05-01 | `1777550442158-HB AC PTT WEF 01.05.2026 (1).pdf` | `f8148949f167838c6c46933dbdf6a8913a9e64e45f844ec80411d6191d15fc4c` |
| `cr_thl` | Central Railway Trans-Harbour line PTT (Thane → Vashi / Panvel and Vashi / Panvel → Thane), w.e.f. 13.01.2024 | `trips` | 2024-01-13 | `1781174782507-THB PTT wef   13.01.2024.pdf` | `e7aee5f9d2cfc55f09e9fc22f5e8ebb3f0fad08473e87b175db81d6789f89fee` |
| `cr_port` | Central Railway Port line PTT (Nerul / Belapur ↔ Uran), w.e.f. 15.12.2025 | `trips` | 2025-12-15 | `1781160975368-PORT LINE PTT WEF 15.12.2025.pdf` | `b58b2d3f56881fef164b7bcba15e827af4d7ea16130fef52e88ce1beba8f31e8` |
| `cr_holidays` | Central Railway, list of holidays on which trains run as per the Sunday schedule | `holidays` | — | `1763721416458-list of holidays for website.pdf` | `22f2220419573626930e8591808a693bd9f240f018be95bc8a1044690c946958` |

Roles: `trips` columns become trips; `ac_overlay` marks AC trains; `drd_ext` adds the Virar – Dahanu Road part of WR trains; `check` is
parsed for cross-checks only; `holidays` sets `calendar_dates.txt`.

**What is newer than the previous build.** Western Railway: PTT 79 w.e.f. 01.09.2026 (was 19.02.2026), with a separate Dahanu Road services
sheet. Central Railway: Harbour revised PTT w.e.f. 01.05.2026 (was 05.10.2024; it adds the 28 Harbour AC locals, other times are unchanged),
Main line AC services list w.e.f. 16.04.2025, and a re-uploaded Trans-Harbour PTT (still w.e.f. 13.01.2024) that now has **both directions**.
The Main line full sheets are still the 05.10.2024 ones (the site's newest), and the Port line sheet is unchanged (15.12.2025).
The 15-car Main line sheet (w.e.f. 15.08.2026) lists 54 trains; 48 match the 2024 sheet to the minute, 3 differ at CSMT only and 3 are not in
it. It is not used for trips (`check`).

**Not found.** No time table for the Vasai Road – Diva – Panvel – Roha MEMU/DEMU services is published on the Central or Western Railway
sites (checked: CR *Mumbai Suburban*, *Pune Suburban*, *Trains at a Glance* pages and the Mumbai division pages; WR *Suburban Time Table*),
so that line is still not in the feed.

**Staleness.** The CR Main line sheets date from October 2024 (AC services from April 2025) and the Trans-Harbour sheet from January 2024.

## Parsing

`scripts/parse_timetables.py` reads the PDFs by word coordinates (pdfplumber): each train is a column headed by its five-digit
number; station labels are on the left (or in the middle for side-by-side tables, or carried over from the previous page when a page
prints none); times are matched to the nearest column. Where a sheet prints a row's times a few points above its station label (Trans-Harbour), the two lines are joined. Times after midnight roll over past `24:00:00`. Text printed in a column is kept
as notes; text below the last time row is kept as page footnotes, tied to trains by the marker (`#`, `*`) in their header. Output:
`data/timetables/parsed/<id>.json`.

## Rules (`scripts/build_trips.py`)

- **Days.** As printed: `NOT ON SUN` (also `NOT ON SUN & HOLIDAY`) → `MON_SAT`; `ON SUN` / `SUN ONLY` → `SUN`; `ON SAT & SUN` → `SAT_SUN`;
  `NOT ON SAT & SUN` → `MON_FRI`; `ON SAT & SUN NON AC` (also `*NON AC SA & SU`) → an AC trip `MON_FRI` plus an ordinary trip `SAT_SUN`;
  no note → `DAILY`. Central Railway sheets print no day notes, so CR trains are `DAILY`, except the Main line `AC#` trains below.
- **Holidays.** Central Railway's *list of holidays on which trains will run as per Sunday schedule* (`cr_holidays`) is used for the one
  difference the sheets show: `AC#` trains run non-AC on nominated holidays. Their trips use service ids `CR_MON_FRI` / `CR_SAT_SUN`, and
  `calendar_dates.txt` swaps them on the listed weekday holidays in the feed period: 25.12.2026, 26.01.2027, 26.03.2027 (Good Friday),
  07.04.2027 (Gudi Padwa), 14.04.2027 (1 May 2027 is a Saturday). Holi (second day) and Ramzan-Id are left out: their 2027 dates were not
  settled when the feed was built. Western Railway holidays are not modelled.
- **AC locals.** Western: `Air Condition` / `AC` note or footnote, and every train in the WR AC sheets (`wr_ac_dn`, `wr_ac_up`; 5 trains whose
  note is printed off their column). Central: `AC` in the column header, and every train in the Main line AC services list (w.e.f.
  16.04.2025; 14 trains that the 2024 sheet shows as ordinary, all marked `AC#`: *AC on Monday–Friday, non-AC on Saturday, Sunday and
  nominated holidays*). The Harbour sheet's 28 AC trains match the Harbour AC list exactly. AC trips use the `*_AC` routes (`WR_WESTERN_AC`,
  `CR_CENTRAL_AC`, `CR_HARBOUR_AC`) and the `mumbai_suburban_ac` fare network. Three WR AC trains (`94058`, `94120`, `94148`) are printed
  "Air Condition ON SAT & SUN" with no "NON AC", and are kept as printed (AC, Saturday and Sunday only); in the 19.02.2026 sheet they were
  daily AC trains. The CR header flag `X` (meaning not stated) is ignored.
- **Ladies specials** are left out (not open to all riders). Where the sheet says "Ladies spl, On Sun General", only the Sunday run is kept.
- **Trans-Harbour trains in the Harbour sheets** (`TPL`/`TNU`/`TV`) repeat the Trans-Harbour sheet and are dropped; the Trans-Harbour sheet
  (both directions) is used. Its direction comes from the train number (even = towards Thane).
- **Panvel ↔ Goregaon trains** are printed in two halves (one in each Harbour sheet); the halves are joined at Wadala Road.
- **Western trains to/from Dahanu Road** end at Virar in the main sheets; the Virar – Dahanu Road stops come from the Dahanu Road services
  sheet (same train numbers; 42 trains). Headsigns use the destination code in DN headers only (UP headers print the origin).
- **Checks.** Stops at stations without coordinates are dropped (`GAVN` Gavhan, Port line). A time out of order with its neighbours is dropped;
  a jump between stations not on one line truncates the trip. Each stop has one printed time, so `arrival_time` = `departure_time`
  (except at the Wadala Road join); `timepoint` = 1.
- **ids.** `trip_id` = `<route_id>_<train number>_<MON_FRI|SAT_SUN|DAILY|…>`; `trip_short_name` = train number; `shape_id` =
  `<route>_<first stop>_<last stop>_<hash of the stop pattern>`.

## Result

| route_id | service_id | trips |
|---|---|---|
| `CR_CENTRAL` | `CR_SAT_SUN` | 14 |
| `CR_CENTRAL` | `DAILY` | 810 |
| `CR_CENTRAL_AC` | `CR_MON_FRI` | 14 |
| `CR_CENTRAL_AC` | `DAILY` | 66 |
| `CR_HARBOUR` | `DAILY` | 584 |
| `CR_HARBOUR_AC` | `DAILY` | 28 |
| `CR_PORT` | `DAILY` | 50 |
| `CR_TRANSHARBOUR` | `DAILY` | 262 |
| `WR_WESTERN` | `DAILY` | 1053 |
| `WR_WESTERN` | `MON_SAT` | 191 |
| `WR_WESTERN` | `SAT_SUN` | 26 |
| `WR_WESTERN` | `SUN` | 10 |
| `WR_WESTERN_AC` | `DAILY` | 118 |
| `WR_WESTERN_AC` | `MON_FRI` | 26 |
| `WR_WESTERN_AC` | `SAT_SUN` | 3 |

3255 trips. Exceptions (`data/timetables/exceptions.csv`):

| action | reason | count |
|---|---|---|
| dropped | Trans-Harbour train repeated in Harbour sheet | 74 |
| dropped | ladies special | 7 |
| extended | Virar-Dahanu Road stops from the Dahanu Road sheet | 42 |
| joined | halves from both Harbour sheets joined at VDLR | 18 |
| made AC | in the AC services list | 5 |
| made AC | in the AC services list as AC# | 14 |
| stop dropped | GAVN has no coordinates | 50 |
| truncated | GMN->TKNG not on one line; trip cut after GMN | 1 |

## Shapes

`scripts/build_shapes.py`: one shape per stop pattern, routed over OpenStreetMap `railway=rail` ways (Overpass, read-only; service track costs 4×),
trying each stop on up to eight nearby running lines and keeping the cheapest. `shape_dist_traveled` is in kilometres, in `shapes.txt` and
`stop_times.txt`. Report: `data/shapes/report.md`. Shapes are OSM-derived (ODbL 1.0).
