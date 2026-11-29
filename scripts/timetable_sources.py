"""Official Central/Western Railway suburban Public Time Table (PTT) PDFs used by this repo.

All files are the railways' own public time tables, as linked from
  Central Railway: https://cr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,5,2360  (Time Table > Mumbai Suburban)
  Western Railway: https://wr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,458   (Mumbai Suburban > Suburban Time Table)
(the link targets are served from the oldcr./oldwr. hosts). Both sites refuse connections from outside India: set
MSR_PROXY (e.g. http://127.0.0.1:8080) to fetch through an Indian exit. Every file is checked by SHA-256.
Files that the Rush Hour project (MIT, https://git.sr.ht/~sphericalkat/rush-hour) also keeps are fetched from
there when the official site is unreachable (only the PDFs; Rush Hour's timetable.db is NOT used).

role: trips      columns become GTFS trips
      ac_overlay train numbers and AC marks only: every train in an AC list is an AC trip (CR Main line: the AC list
                 is newer than the full sheet; WR: some "Air Condition" notes in the full sheet are misplaced)
      drd_ext    Virar <-> Dahanu Road part of WR trains (the main WR sheets stop at Virar)
      check      parsed and compared, not used for trips (scripts/check_timetables.py)
      holidays   CR list of holidays run to the Sunday schedule (scripts/build_gtfs.py)
"""
RUSH_HOUR_COMMIT = '17c36a3c10181672cd00d63a60a41d57c5791bf6'
MIRROR = f'https://git.sr.ht/~sphericalkat/rush-hour/blob/{RUSH_HOUR_COMMIT}/parser/data/'
CR_FILES = 'https://oldcr.indianrailways.gov.in/cris//uploads/files/'
WR_FILES = 'https://oldwr.indianrailways.gov.in/cris//uploads/files/'

# direction: 0 = away from CSMT/Churchgate/Thane/Nerul; None = from the train number (even = UP = 1) or the sheet
SOURCES = [
    dict(id='wr_dn', base=WR_FILES, file='1788159627721-DN TRAINS PTT 79 W.E.F. 01.09.2026.pdf', agency='WR', line='WR', direction=0,
         effective='2026-09-01', title='Western Railway suburban PTT 79, DN (Churchgate → Virar / Dahanu Road), w.e.f. 01.09.2026',
         sha256='3cfcb598a5b83b1cffd960db4e8b79d9f57f7c167f88069ea325a5541dca867d'),
    dict(id='wr_up', base=WR_FILES, file='1788159720525-UP TRAINS PTT 79 W.E.F. 01.09.2026.pdf', agency='WR', line='WR', direction=1,
         effective='2026-09-01', title='Western Railway suburban PTT 79, UP (Virar / Dahanu Road → Churchgate), w.e.f. 01.09.2026',
         sha256='0d2d8d63517630eb0e9890901945577090a236f04ddc85f77e0fec9d4896be78'),
    dict(id='wr_drd', base=WR_FILES, file='1788159851897-DAHANU ROAD SERVICES PTT W.E.F. 01.09.2026.pdf', agency='WR', line='WR', direction=None,
         role='drd_ext', effective='2026-09-01', title='Western Railway PTT, Dahanu Road EMU services (DN and UP), w.e.f. 01.09.2026',
         sha256='4cdbac7d8f2755230f6f9bbc7e07bd8138597fb57005505847e75dd44487dedf'),
    dict(id='wr_ac_dn', base=WR_FILES, file='1788159762760-DN AC TRAINS PTT 79 W.E.F. 01.09.2026.pdf', agency='WR', line='WR', direction=0,
         role='ac_overlay', effective='2026-09-01', title='Western Railway PTT 79, DN AC EMU trains, w.e.f. 01.09.2026',
         sha256='155dc2bd5fa0979517ddab31bab706b52e5521822fd7415e5129754c98ca8f8e'),
    dict(id='wr_ac_up', base=WR_FILES, file='1788159808195-UP AC TRAINS PTT 79 W.E.F. 01.09.2026.pdf', agency='WR', line='WR', direction=1,
         role='ac_overlay', effective='2026-09-01', title='Western Railway PTT 79, UP AC EMU trains, w.e.f. 01.09.2026',
         sha256='ecf5dec773953745764c7080bc0ac6aad627db5759d9fd9c835f69b892282089'),
    dict(id='cr_ml_dn', base=CR_FILES, file="1728294831372-SUB PTT DN ML'24.pdf", mirror=True, agency='CR', line='CR_MAIN', direction=0,
         effective='2024-10-05', title="Central Railway suburban PTT, Main Line DN (CSMT → Kalyan → Khopoli / Kasara), w.e.f. 05.10.2024",
         sha256='b5d8d8648af1c828b35d20920dc72ffb70f911b85585b9db711fd01a52b63c95'),
    dict(id='cr_ml_up', base=CR_FILES, file="1728294891897-SUB PTT UP ML'24.pdf", mirror=True, agency='CR', line='CR_MAIN', direction=1,
         effective='2024-10-05', title="Central Railway suburban PTT, Main Line UP (Khopoli / Kasara → CSMT), w.e.f. 05.10.2024",
         sha256='68f5236a46352675c5f5067ac8c05614f982fa1c86b224eedb3af5e1c64ede2f'),
    dict(id='cr_ml_ac', base=CR_FILES, file='1770378640224-Suburban AC Services wef 16.04.2025.pdf', agency='CR', line='CR_MAIN', direction=None,
         role='ac_overlay', effective='2025-04-16', title='Central Railway, AC services on the Main line (CSMT – Kalyan – Khopoli – Kasara), w.e.f. 16.04.2025',
         sha256='405440ab710ba8ceffe4f0ff6fc0dc2142c51da2921dbfc9c0058efe4e8f0074'),
    dict(id='cr_ml_15car', base=CR_FILES, file='1786691264142-PTT OF 15 CAR TT ON MAINLINE WEF 15 AUG 26.pdf', agency='CR', line='CR_MAIN', direction=None,
         role='check', effective='2026-08-15', title='Central Railway, PTT of 15-car services on the Main line, w.e.f. 15.08.2026',
         sha256='15e93c4a214063a0e95275a91b43db78d8ff1beb316b109ffaffbcd1d48cd81c'),
    dict(id='cr_hb_dn', base=CR_FILES, file='1777550323377-DN HB REVISED PTT WEF 01.05.2026.pdf', agency='CR', line='CR_HB', direction=0,
         effective='2026-05-01', title='Central Railway Harbour line revised PTT DN (CSMT → Panvel / Goregaon), w.e.f. 01.05.2026',
         sha256='7774ae4aacc1d0ccf5d07ce10f557c37fdcac0550385f7e856d6c934d97a8a78'),
    dict(id='cr_hb_up', base=CR_FILES, file='1777550366723-UP HB REVISED PTT WEF 01.05.2026.pdf', agency='CR', line='CR_HB', direction=1,
         effective='2026-05-01', title='Central Railway Harbour line revised PTT UP (Panvel / Goregaon → CSMT), w.e.f. 01.05.2026',
         sha256='a06d17e7c3173e1bebe51f9601a82abef427b8ba34b171ad9e86b577269e3664'),
    dict(id='cr_hb_ac', base=CR_FILES, file='1777550442158-HB AC PTT WEF 01.05.2026 (1).pdf', agency='CR', line='CR_HB', direction=None,
         role='check', effective='2026-05-01', title='Central Railway, AC services on the Harbour line, w.e.f. 01.05.2026',
         sha256='f8148949f167838c6c46933dbdf6a8913a9e64e45f844ec80411d6191d15fc4c'),
    dict(id='cr_thl', base=CR_FILES, file='1781174782507-THB PTT wef   13.01.2024.pdf', agency='CR', line='CR_THL', direction=None,
         effective='2024-01-13', title='Central Railway Trans-Harbour line PTT (Thane → Vashi / Panvel and Vashi / Panvel → Thane), w.e.f. 13.01.2024',
         sha256='e7aee5f9d2cfc55f09e9fc22f5e8ebb3f0fad08473e87b175db81d6789f89fee'),
    dict(id='cr_port', base=CR_FILES, file='1781160975368-PORT LINE PTT WEF 15.12.2025.pdf', local='1770378300167-PORT LINE PTT WEF 15.12.2025.pdf',
         mirror=True, agency='CR', line='CR_PORT', direction=None,
         effective='2025-12-15', title='Central Railway Port line PTT (Nerul / Belapur ↔ Uran), w.e.f. 15.12.2025',
         sha256='b58b2d3f56881fef164b7bcba15e827af4d7ea16130fef52e88ce1beba8f31e8'),
    dict(id='cr_holidays', base=CR_FILES, file='1763721416458-list of holidays for website.pdf', agency='CR', line=None, direction=None,
         role='holidays', effective='', title='Central Railway, list of holidays on which trains run as per the Sunday schedule',
         sha256='22f2220419573626930e8591808a693bd9f240f018be95bc8a1044690c946958'),
]
for s in SOURCES:
    s.setdefault('role', 'trips'); s.setdefault('local', s['file'])
