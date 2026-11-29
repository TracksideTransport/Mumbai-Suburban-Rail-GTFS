# Station data notes and conflicts

For human review. This project does not edit OpenStreetMap or Wikipedia.

| Station | Issue | Used in feed |
|---|---|---|
| Seawoods–Darave–Karave | Wikipedia code `SWDK`; OSM `ref=SWDV` | `SWDV` (needs confirmation from an official station code list) |
| Uran | Wikipedia code `URAN`; the OSM station is named "Uran City" with `ref=UNCT` | `URAN`, OSM coordinates of "Uran City" (needs confirmation) |
| Wadala Road | OSM station way is named "Vadala Road" with no `ref` | `VDLR`, centre of the OSM station way |
| Mansarovar, Khandeshwar | OSM tags them `station=light_rail` (network = Mumbai Suburban Railway Network) | used as is |
| Jogeshwari | OSM has separate Harbour-line and Western-line station nodes | one stop `JOS` at the Western-line node |
| Panvel, Kharghar | OSM has both a station node and a station area way | node used |
| Chikhloli (`CHLI`), Gavan (`GAVN`) | listed by Wikipedia, but no station in OSM (Overpass, 28 Nov 2026) | **omitted** from `stops.txt`; Port line PTT times at Gavhan are dropped (no coordinates) |
| Shematikhar (`SEMK`) | no OSM station of that name; OSM station `node/7555912829` is named Ranjanpada and its stop position carries `ref=SEMK` | coordinates from that node; stop name kept as Shematikhar (the PTT name) |
| Harbour main line | the Wikipedia table starts at Masjid | `CSMT` added as the line's first station |
| Dadar | Central Railway (`DR`) and Western Railway (`DDR`) stations have different codes | two stops |
| Vasai Road–Roha, Panvel–Karjat, Matheran Hill Railway | not in v1 scope (MEMU / non-suburban fares / hill railway) | stations only where they are also on an in-scope line |
