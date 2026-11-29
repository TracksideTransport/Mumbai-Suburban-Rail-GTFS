"""Official Central/Western Railway suburban Public Time Table (PTT) PDFs used by this repo.

The PDFs are the railways' own public timetables (file names as uploaded to the zonal railway
websites, which refuse connections from the build host). Copies are fetched, by pinned commit and
checked by SHA-256, from the Rush Hour project (MIT), which keeps them in its repository:
https://git.sr.ht/~sphericalkat/rush-hour (parser/data/). Only the PDFs are used; Rush Hour's
timetable.db is NOT used (it is built from the m-Indicator app).
"""
RUSH_HOUR_COMMIT = '17c36a3c10181672cd00d63a60a41d57c5791bf6'
BASE = f'https://git.sr.ht/~sphericalkat/rush-hour/blob/{RUSH_HOUR_COMMIT}/parser/data/'

# id, file, agency, route, direction_id (0 = away from CSMT/Churchgate/Thane/Nerul), effective, sha256
SOURCES = [
    dict(id='wr_dn', file='1772027210607-DN PTT W.E.F 19.02.2026.pdf', agency='WR', line='WR', direction=0,
         effective='2026-02-19', title='Western Railway suburban PTT, DN (Churchgate → Virar), w.e.f. 19.02.2026',
         sha256='348da04daad4ba48baffe0754c5167fac7e3a3ddb5d3847474a8a64a4afc2fdc'),
    dict(id='wr_up', file='1772027329822-UP PTT W.E.F 19.02.2026.pdf', agency='WR', line='WR', direction=1,
         effective='2026-02-19', title='Western Railway suburban PTT, UP (Virar → Churchgate), w.e.f. 19.02.2026',
         sha256='235166e0f89a8d6fb8df45005f800a9b1bb6ccb2e309772e19b4a0826e1ed50f'),
    dict(id='cr_ml_dn', file="1728294831372-SUB PTT DN ML'24.pdf", agency='CR', line='CR_MAIN', direction=0,
         effective='2024-10 (upload; no w.e.f. printed)', title="Central Railway suburban PTT, Main Line DN (CSMT → Kalyan → Khopoli / Kasara), ML'24",
         sha256='b5d8d8648af1c828b35d20920dc72ffb70f911b85585b9db711fd01a52b63c95'),
    dict(id='cr_ml_up', file="1728294891897-SUB PTT UP ML'24.pdf", agency='CR', line='CR_MAIN', direction=1,
         effective='2024-10 (upload; no w.e.f. printed)', title="Central Railway suburban PTT, Main Line UP (Khopoli / Kasara → CSMT), ML'24",
         sha256='68f5236a46352675c5f5067ac8c05614f982fa1c86b224eedb3af5e1c64ede2f'),
    dict(id='cr_hb_dn', file='1728295099358-HB PTT 05102024-DN.pdf', agency='CR', line='CR_HB', direction=0,
         effective='2024-10-05', title='Central Railway Harbour line PTT DN (CSMT → Panvel / Goregaon), 05.10.2024',
         sha256='dcfa7603003974598fbf1dbc6fef5a2bba3a80716c9623f827774ce3edc27df9'),
    dict(id='cr_hb_up', file='1728295133534-HB PTT 05102024-UP.pdf', agency='CR', line='CR_HB', direction=1,
         effective='2024-10-05', title='Central Railway Harbour line PTT UP (Panvel / Goregaon → CSMT), 05.10.2024',
         sha256='f6f11397598fd808c6604ceb18af05d44dbda6b7c1a0dc5776a71c4441c98551'),
    dict(id='cr_thl_dn', file='1707135434187-TRANS HB PTT WEF 13 JAN 2024.pdf', agency='CR', line='CR_THL', direction=0,
         effective='2024-01-13', title='Central Railway Trans-Harbour line PTT (Thane → Vashi / Panvel), w.e.f. 13.01.2024',
         sha256='6cef79a691633b9ff0b6886f3b4becda284db142974d98b6614ff8f9264bb014'),
    dict(id='cr_port', file='1770378300167-PORT LINE PTT WEF 15.12.2025.pdf', agency='CR', line='CR_PORT', direction=None,
         effective='2025-12-15', title='Central Railway Port line PTT (Nerul / Belapur ↔ Uran), w.e.f. 15.12.2025',
         sha256='b58b2d3f56881fef164b7bcba15e827af4d7ea16130fef52e88ce1beba8f31e8'),
]
