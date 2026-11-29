# Official Mumbai suburban fare rules used by this repository

Sources are listed with URLs in `sources.csv`. The Railway Board and zonal railway sites (`indianrailways.gov.in`,
`rb.indianrailways.gov.in`, `cr.`/`wr.indianrailways.gov.in`, `utsonmobile.indianrail.gov.in`) refused TLS connections from the build
host on 28 Nov 2026, and the Wayback Machine was offline, so circulars were read from the copies listed in `sources.csv`.

| Rule | Source |
|---|---|
| Suburban basic fares by 5 km slab, second class, first class, AC EMU (w.e.f. 26.12.2025). Suburban values are unchanged from the 01.07.2025 table (TAG 2026) and, for first class and AC, from CC 11/2022; second class is unchanged since the 24.06.2014 table | CC 24/2025, Passenger Fare Table p.5 → `suburban_basic_fare_table_2025-12-26.csv` (1–150 km transcribed) |
| First class and AC EMU single-journey basic fares rationalised w.e.f. 05.05.2022; MUTP, CIDCO and other surcharges as for first class apply to AC; GST as applicable; rounding unchanged | CC 11/2022 |
| MUTP surcharge on Mumbai suburban tickets from 01.01.2013: single journey ₹0 (1–10 km), ₹3 second / ₹6 first (11–150 km); season-ticket amounts also tabulated | CC 77/2012 → `mutp_surcharge_2013-01-01.csv` |
| Rounding: all classes except second suburban round **up** to the next ₹5 (Explanatory Note 5.1). Second suburban (after adding MUTP): last digit 1 or 6 rounds **down**; 2–4 → 5; 7–9 → 10 (5.2) | Coaching Tariff Explanatory Notes |
| GST 5% on first class and AC; none on second class | GST circular not read (host unreachable); CC 11/2022 para 5 says GST applies "as applicable". The 5% rate is confirmed by the published fares: every first-class and AC match below requires it |
| CIDCO surcharge on Navi Mumbai sections | no current official table found; amounts reconstructed from Times of India 22.03.2015 (₹5 since Feb 2013), DNA 30.03.2012 and Central Railway charts reproduced by trainweb.us/binaiks (2007/2008), and checked on published 2026 fares. See `docs/fare_method.md` §3 |

## Check

`scripts/compute_fares.py` applies the rules above and compares them with 38 published station-pair fares (28 from the Western
Railway Churchgate fare chart w.e.f. 05.05.2022, 10 from the Central/Western Railway statements of May 2022). 37 match in every
class given; `CSMT`–`PNVL` does not (CIDCO). Because the suburban tariff has not changed since those charts were issued, the
published amounts are still the amounts sold.

## What the GTFS contains

Only the 37 published pairs, in both directions, in the classes that were published (AC and first class for the `CSMT` pairs;
all three for the `CCG` pairs). The slab tariff is **not** used to add other pairs, because charged distances between
stations are not available from an official source (see README, "Decisions").
