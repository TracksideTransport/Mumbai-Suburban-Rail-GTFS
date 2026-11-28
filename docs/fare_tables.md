# Mumbai suburban fare tables

> **UNOFFICIAL.** Confirm fares at the booking office, ATVM or the UTS app before travelling.

## 1. Fares in the GTFS (published station pairs)

Single journey, adult, in ₹. Each pair is published by Western or Central Railway and reproduced exactly by the tariff in section 2
(see `data/fares/fare_check.md`). The same fare applies in both directions. "—" = not published for that pair, so not in the feed.

### From `CCG` (Churchgate)

| to | code | Second | First | AC local | tariff slab (km) |
|---|---|---|---|---|---|
| Marine Lines | `MEL` | 5 | 25 | 35 | 1–10 |
| Charni Road | `CYR` | 5 | 25 | 35 | 1–10 |
| Grant Road | `GTR` | 5 | 25 | 35 | 1–10 |
| Mumbai Central | `MMCT` | 5 | 25 | 35 | 1–10 |
| Mahalaxmi | `MX` | 5 | 25 | 35 | 1–10 |
| Lower Parel | `PL` | 5 | 25 | 35 | 1–10 |
| Prabhadevi | `PBHD` | 5 | 25 | 35 | 1–10 |
| Dadar | `DDR` | 10 | 40 | 50 | 11–15 |
| Matunga Road | `MRU` | 10 | 40 | 50 | 11–15 |
| Mahim Junction | `MM` | 10 | 40 | 50 | 11–15 |
| Bandra | `BA` | 10 | 40 | 50 | 11–15 |
| Khar Road | `KHAR` | 10 | 60 | 70 | 16–25 |
| Santacruz | `STC` | 10 | 60 | 70 | 16–25 |
| Vile Parle | `VLP` | 10 | 60 | 70 | 16–25 |
| Andheri | `ADH` | 10 | 60 | 70 | 16–25 |
| Jogeshwari | `JOS` | 10 | 60 | 70 | 16–25 |
| Ram Mandir | `RMAR` | 10 | 85 | 95 | 26–30 |
| Goregaon | `GMN` | 10 | 85 | 95 | 26–30 |
| Malad | `MDD` | 10 | 85 | 95 | 26–30 |
| Kandivli | `KILE` | 15 | 85 | 95 | 31–35 |
| Borivali | `BVI` | 15 | 85 | 95 | 31–35 |
| Dahisar | `DIC` | 15 | 90 | 100 | 36–45 |
| Mira Road | `MIRA` | 15 | 90 | 100 | 36–45 |
| Bhayandar | `BYR` | 15 | 90 | 100 | 36–45 |
| Naigaon | `NIG` | 15 | 95 | 105 | 46–50 |
| Vasai Road | `BSR` | 15 | 100 | 105 | 51–55 |
| Nallasopara | `NSP` | 20 | 100 | 115 | 56–60 |
| Virar | `VR` | 20 | 100 | 115 | 56–60 |

### From `CSMT` (Chhatrapati Shivaji Maharaj Terminus)

| to | code | Second | First | AC local | tariff slab (km) |
|---|---|---|---|---|---|
| Dadar | `DR` | — | 25 | 35 | 1–10 |
| Kurla | `CLA` | — | 60 | 70 | 16–25 |
| Ghatkopar | `GC` | — | 60 | 70 | 16–25 |
| Thane | `TNA` | — | 85 | 95 | 26–35 |
| Diva Junction | `DIVA` | — | 90 | 100 | 36–45 |
| Dombivli | `DI` | — | 95 | 105 | 46–50 |
| Kalyan Junction | `KYN` | — | 100 | 105 | 51–55 |
| Titwala | `TLA` | — | 105 | 115 | 61–65 |
| Badlapur | `BUD` | — | 105 | 120 | 66–70 |

## 2. Official tariff by distance slab (reference only, not used to add pairs to the GTFS)

Sold single-journey fare = basic fare (Railway Board CC 24/2025, suburban columns; first class and AC as CC 11/2022)
+ MUTP surcharge (CC 77/2012: ₹0 up to 10 km, then ₹3 second / ₹6 first and AC) + GST 5% (first and AC only), rounded per the
Coaching Tariff Explanatory Notes 5.1 / 5.2. Navi Mumbai sections also carry a CIDCO surcharge, which is **not** included here.

| km | Second basic | First basic | AC basic | Second sold | First sold | AC sold |
|---|---|---|---|---|---|---|
| 1–5 | 4 | 23 | 29 | 5 | 25 | 35 |
| 6–10 | 4 | 23 | 29 | 5 | 25 | 35 |
| 11–15 | 5 | 32 | 37 | 10 | 40 | 50 |
| 16–20 | 6 | 50 | 56 | 10 | 60 | 70 |
| 21–25 | 8 | 50 | 56 | 10 | 60 | 70 |
| 26–30 | 8 | 72 | 80 | 10 | 85 | 95 |
| 31–35 | 9 | 72 | 80 | 15 | 85 | 95 |
| 36–40 | 10 | 77 | 85 | 15 | 90 | 100 |
| 41–45 | 11 | 77 | 85 | 15 | 90 | 100 |
| 46–50 | 12 | 81 | 90 | 15 | 95 | 105 |
| 51–55 | 13 | 85 | 94 | 15 | 100 | 105 |
| 56–60 | 14 | 89 | 99 | 20 | 100 | 115 |
| 61–65 | 14 | 90 | 99 | 20 | 105 | 115 |
| 66–70 | 15 | 94 | 104 | 20 | 105 | 120 |
| 71–75 | 17 | 102 | 113 | 20 | 115 | 125 |
| 76–80 | 18 | 104 | 113 | 20 | 120 | 125 |
| 81–85 | 22 | 111 | 123 | 25 | 125 | 140 |
| 86–90 | 23 | 111 | 123 | 25 | 125 | 140 |
| 91–95 | 23 | 114 | 123 | 25 | 130 | 140 |
| 96–100 | 24 | 119 | 132 | 30 | 135 | 145 |
| 101–105 | 25 | 119 | 132 | 30 | 135 | 145 |
| 106–110 | 25 | 127 | 142 | 30 | 140 | 160 |
| 111–115 | 26 | 128 | 142 | 30 | 145 | 160 |
| 116–120 | 27 | 128 | 142 | 30 | 145 | 160 |
| 121–125 | 29 | 132 | 147 | 35 | 145 | 165 |
| 126–130 | 30 | 136 | 151 | 35 | 150 | 165 |
| 131–135 | 30 | 140 | 156 | 35 | 155 | 175 |
| 136–140 | 31 | 145 | 161 | 35 | 160 | 180 |
| 141–145 | 32 | 147 | 161 | 35 | 165 | 180 |
| 146–150 | 32 | 153 | 170 | 35 | 170 | 185 |
