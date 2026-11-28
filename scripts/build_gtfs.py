#!/usr/bin/env python3
"""Write gtfs/*.txt and release/mumbai-suburban-rail-gtfs.zip.

v1 is a FARES-AND-STOPS feed: agency, stops, routes and GTFS Fares v2 files. There is no lawful,
reachable timetable source yet, so trips.txt, stop_times.txt and calendar.txt are deliberately
absent (no invented service). Only fares that a railway published for a station pair AND that the
official tariff reproduces exactly are included (data/fares/feed_fares.csv).
"""
import csv, os, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
VERSION = 'msr-20261128'
OUT = P('gtfs')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.txt'): os.remove(os.path.join(OUT, f))

def write(name, fields, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n'); w.writeheader(); w.writerows(rows)

stations = [s for s in csv.DictReader(open(P('data', 'stations.csv'))) if s['lat']]
codes = {s['station_code'] for s in stations}

write('agency.txt', ['agency_id', 'agency_name', 'agency_url', 'agency_timezone', 'agency_lang', 'agency_fare_url'], [
    dict(agency_id='CR', agency_name='Central Railway', agency_url='https://cr.indianrailways.gov.in/',
         agency_timezone='Asia/Kolkata', agency_lang='en', agency_fare_url='https://www.utsonmobile.indianrail.gov.in/'),
    dict(agency_id='WR', agency_name='Western Railway', agency_url='https://wr.indianrailways.gov.in/',
         agency_timezone='Asia/Kolkata', agency_lang='en', agency_fare_url='https://www.utsonmobile.indianrail.gov.in/'),
])
write('stops.txt', ['stop_id', 'stop_code', 'stop_name', 'stop_lat', 'stop_lon', 'location_type'], [
    dict(stop_id=s['station_code'], stop_code=s['station_code'], stop_name=s['name'], stop_lat=s['lat'], stop_lon=s['lon'], location_type=0)
    for s in stations])
ROUTES = [
    ('WR_WESTERN', 'WR', 'Western', 'Western line', 'Churchgate – Virar – Dahanu Road', '1E5AA8'),
    ('CR_CENTRAL', 'CR', 'Central', 'Central line', 'CSMT – Kalyan – Kasara / Khopoli', 'D32F2F'),
    ('CR_HARBOUR', 'CR', 'Harbour', 'Harbour line', 'CSMT – Panvel; CSMT – Bandra – Goregaon', '6A1B9A'),
    ('CR_TRANSHARBOUR', 'CR', 'Trans-Harbour', 'Trans-Harbour line', 'Thane – Vashi / Nerul / Panvel', '00897B'),
    ('CR_PORT', 'CR', 'Port', 'Port line', 'Nerul / CBD Belapur – Uran', 'F9A825'),
]
write('routes.txt', ['route_id', 'agency_id', 'route_short_name', 'route_long_name', 'route_desc', 'route_type', 'route_color', 'route_text_color'], [
    dict(route_id=r[0], agency_id=r[1], route_short_name='', route_long_name=r[3], route_desc=r[4], route_type=2,
         route_color=r[5], route_text_color='FFFFFF') for r in ROUTES])
write('networks.txt', ['network_id', 'network_name'], [dict(network_id='mumbai_suburban', network_name='Mumbai Suburban Railway')])
write('route_networks.txt', ['network_id', 'route_id'], [dict(network_id='mumbai_suburban', route_id=r[0]) for r in ROUTES])

feed = list(csv.DictReader(open(P('data', 'fares', 'feed_fares.csv'))))
fare_codes = sorted({r['from_code'] for r in feed} | {r['to_code'] for r in feed})
assert set(fare_codes) <= codes, set(fare_codes) - codes
name = {s['station_code']: s['name'] for s in stations}
write('areas.txt', ['area_id', 'area_name'], [dict(area_id=f'area_{c}', area_name=name[c]) for c in fare_codes])
write('stop_areas.txt', ['area_id', 'stop_id'], [dict(area_id=f'area_{c}', stop_id=c) for c in fare_codes])
write('rider_categories.txt', ['rider_category_id', 'rider_category_name', 'is_default_fare_category', 'eligibility_url'], [
    dict(rider_category_id='adult', rider_category_name='Adult', is_default_fare_category=1, eligibility_url='')])
MEDIA = [('paper_ticket', 'Journey ticket (booking office or ATVM)', 1), ('uts_app', 'UTS', 4)]
write('fare_media.txt', ['fare_media_id', 'fare_media_name', 'fare_media_type'], [
    dict(fare_media_id=m, fare_media_name=n, fare_media_type=t) for m, n, t in MEDIA])
CLS = {'second': 'Second class', 'first': 'First class', 'ac_emu': 'AC local'}
products = sorted({(r['travel_class'], int(r['amount'])) for r in feed}, key=lambda x: (list(CLS).index(x[0]), x[1]))
pid = lambda c, a: f'sj_{c}_{a}'
write('fare_products.txt', ['fare_product_id', 'fare_product_name', 'rider_category_id', 'fare_media_id', 'amount', 'currency'], [
    dict(fare_product_id=pid(c, a), fare_product_name=f'{CLS[c]} single journey ₹{a}', rider_category_id='adult',
         fare_media_id=m, amount=f'{a:.2f}', currency='INR') for c, a in products for m, _, _ in MEDIA])
write('fare_leg_rules.txt', ['leg_group_id', 'network_id', 'from_area_id', 'to_area_id', 'fare_product_id'], [
    dict(leg_group_id=f"{r['from_code']}-{r['to_code']}", network_id='mumbai_suburban', from_area_id=f"area_{r['from_code']}",
         to_area_id=f"area_{r['to_code']}", fare_product_id=pid(r['travel_class'], int(r['amount']))) for r in feed])
write('feed_info.txt', ['feed_publisher_name', 'feed_publisher_url', 'feed_lang', 'feed_version', 'feed_start_date', 'feed_end_date', 'feed_contact_url'], [
    dict(feed_publisher_name='TracksideTransport (unofficial; data © OpenStreetMap contributors, ODbL 1.0)',
         feed_publisher_url='https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS', feed_lang='en',
         feed_version=VERSION, feed_start_date='20261128', feed_end_date='20271127', feed_contact_url='https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS/issues')])
write('attributions.txt', ['attribution_id', 'organization_name', 'is_producer', 'is_operator', 'is_authority', 'attribution_url'], [
    dict(attribution_id='trackside', organization_name='TracksideTransport (unofficial)', is_producer=1, is_operator=0, is_authority=0,
         attribution_url='https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS'),
    dict(attribution_id='railwayboard', organization_name='Ministry of Railways (Railway Board) – suburban fare tariff and MUTP surcharge', is_producer=0, is_operator=0, is_authority=1,
         attribution_url='https://indianrailways.gov.in/railwayboard/'),
    dict(attribution_id='cr', organization_name='Central Railway', is_producer=0, is_operator=1, is_authority=0,
         attribution_url='https://cr.indianrailways.gov.in/'),
    dict(attribution_id='wr', organization_name='Western Railway', is_producer=0, is_operator=1, is_authority=0,
         attribution_url='https://wr.indianrailways.gov.in/'),
])
os.makedirs(P('release'), exist_ok=True)
zp = P('release', 'mumbai-suburban-rail-gtfs.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.txt'): z.write(os.path.join(OUT, f), f)
print('wrote', zp, len(stations), 'stops', len(products), 'products', len(feed), 'leg rules')
