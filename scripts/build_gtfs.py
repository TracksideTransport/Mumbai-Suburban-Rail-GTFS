#!/usr/bin/env python3
"""Write gtfs/*.txt and release/mumbai-suburban-rail-gtfs.zip.

Inputs: data/stations.csv (stops), data/timetables/{trips,stop_times}.csv (from the official CR/WR
public time tables, scripts/build_trips.py), data/shapes/*.csv (OSM geometry, scripts/build_shapes.py)
and data/fares/pair_fares.csv (every station pair, computed from the official tariff; published pair fares
where they exist). AC fares sit on a separate AC network.
"""
import csv, os, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
VERSION = 'msr-20261128.6'
START, END = '20261128', '20270531'
OUT = P('gtfs')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.txt'): os.remove(os.path.join(OUT, f))

def write(name, fields, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n'); w.writeheader(); w.writerows(rows)

served = {r['stop_id'] for r in csv.DictReader(open(P('data', 'timetables', 'stop_times.csv')))}
# stations with coordinates that a trip serves
stations = [s for s in csv.DictReader(open(P('data', 'stations.csv'))) if s['lat'] and s['station_code'] in served]
codes = {s['station_code'] for s in stations}

write('agency.txt', ['agency_id', 'agency_name', 'agency_url', 'agency_timezone', 'agency_lang', 'agency_fare_url'], [
    dict(agency_id='CR', agency_name='Central Railway', agency_url='https://cr.indianrailways.gov.in/',
         agency_timezone='Asia/Kolkata', agency_lang='en', agency_fare_url='https://railone.indianrailways.gov.in/'),
    dict(agency_id='WR', agency_name='Western Railway', agency_url='https://wr.indianrailways.gov.in/',
         agency_timezone='Asia/Kolkata', agency_lang='en', agency_fare_url='https://railone.indianrailways.gov.in/'),
])
write('stops.txt', ['stop_id', 'stop_code', 'stop_name', 'stop_lat', 'stop_lon', 'location_type'], [
    dict(stop_id=s['station_code'], stop_code=s['station_code'], stop_name=s['name'], stop_lat=s['lat'], stop_lon=s['lon'], location_type=0)
    for s in stations])
# Colours: Wikipedia, Module:Adjacent stations/Mumbai Suburban Railway (revision 1387272086,
# data/sources/wikipedia/module_adjacent_stations_msr.json). AC routes use their line's colour.
ROUTES = [
    ('WR_WESTERN', 'WR', 'Western line', 'Churchgate – Virar (– Dahanu Road)', 'EF4A27', 'FFFFFF', 'mumbai_suburban'),
    ('WR_WESTERN_AC', 'WR', 'Western line AC local', 'Churchgate – Virar, air-conditioned EMU (AC fares)', 'EF4A27', 'FFFFFF', 'mumbai_suburban_ac'),
    ('CR_CENTRAL', 'CR', 'Central line', 'CSMT – Kalyan – Kasara / Khopoli', '34B556', 'FFFFFF', 'mumbai_suburban'),
    ('CR_CENTRAL_AC', 'CR', 'Central line AC local', 'CSMT – Kalyan – Kasara / Khopoli, air-conditioned EMU (AC fares)', '34B556', 'FFFFFF', 'mumbai_suburban_ac'),
    ('CR_HARBOUR', 'CR', 'Harbour line', 'CSMT – Panvel; CSMT / Panvel – Bandra – Goregaon', '5664AE', 'FFFFFF', 'mumbai_suburban'),
    ('CR_HARBOUR_AC', 'CR', 'Harbour line AC local', 'CSMT – Panvel, air-conditioned EMU (AC fares)', '5664AE', 'FFFFFF', 'mumbai_suburban_ac'),
    ('CR_TRANSHARBOUR', 'CR', 'Trans-Harbour line', 'Thane – Vashi / Nerul / Panvel', 'EBAB27', '000000', 'mumbai_suburban'),
    ('CR_PORT', 'CR', 'Port line', 'Nerul / CBD Belapur – Uran', 'F06291', '000000', 'mumbai_suburban'),
]
write('routes.txt', ['route_id', 'agency_id', 'route_short_name', 'route_long_name', 'route_desc', 'route_type', 'route_color', 'route_text_color'], [
    dict(route_id=r[0], agency_id=r[1], route_short_name='', route_long_name=r[2], route_desc=r[3], route_type=2,
         route_color=r[4], route_text_color=r[5]) for r in ROUTES])
write('networks.txt', ['network_id', 'network_name'], [dict(network_id='mumbai_suburban', network_name='Mumbai Suburban Railway'),
                                                      dict(network_id='mumbai_suburban_ac', network_name='Mumbai Suburban Railway – AC locals')])
write('route_networks.txt', ['network_id', 'route_id'], [dict(network_id=r[6], route_id=r[0]) for r in ROUTES])

# --- service ---
SERVICES = {'DAILY': '1111111', 'MON_SAT': '1111110', 'MON_FRI': '1111100', 'SAT_SUN': '0000011', 'SUN': '0000001',
            'CR_MON_FRI': '1111100', 'CR_SAT_SUN': '0000011'}
DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
trips = list(csv.DictReader(open(P('data', 'timetables', 'trips.csv'))))
used = sorted({t['service_id'] for t in trips}, key=list(SERVICES).index)
write('calendar.txt', ['service_id'] + DAYS + ['start_date', 'end_date'], [
    dict(service_id=k, **{d: SERVICES[k][i] for i, d in enumerate(DAYS)}, start_date=START, end_date=END) for k in used])
# Central Railway "List of holidays on which trains will run as per Sunday schedule" (cr_holidays): on these days the
# AC# Main line trains run non-AC (AC services list w.e.f. 16.04.2025). Fixed dates from the list; movable ones only
# where the date is settled (Good Friday by the church calendar; Gudi Padwa 7 April 2027). Left out: Holi second day
# and Ramzan-Id (date not settled when this feed was built). Only weekday holidays change anything.
CR_HOLIDAYS = ['20261225', '20270126', '20270326', '20270407', '20270414', '20270501']
import datetime
cd = []
for h in CR_HOLIDAYS:
    if not (START <= h <= END) or datetime.datetime.strptime(h, '%Y%m%d').weekday() >= 5: continue
    if 'CR_MON_FRI' in used: cd.append(dict(service_id='CR_MON_FRI', date=h, exception_type=2))
    if 'CR_SAT_SUN' in used: cd.append(dict(service_id='CR_SAT_SUN', date=h, exception_type=1))
write('calendar_dates.txt', ['service_id', 'date', 'exception_type'], cd)
trip_shape = {r['trip_id']: r['shape_id'] for r in csv.DictReader(open(P('data', 'shapes', 'trip_shapes.csv')))}
write('trips.txt', ['route_id', 'service_id', 'trip_id', 'trip_headsign', 'trip_short_name', 'direction_id', 'shape_id'], [
    dict(route_id=t['route_id'], service_id=t['service_id'], trip_id=t['trip_id'], trip_headsign=t['trip_headsign'],
         trip_short_name=t['trip_short_name'], direction_id=t['direction_id'], shape_id=trip_shape.get(t['trip_id'], '')) for t in trips])
sdist = {(r['shape_id'], r['stop_sequence']): r['shape_dist_traveled'] for r in csv.DictReader(open(P('data', 'shapes', 'stop_shape_dist.csv')))}
st_rows = []
for r in csv.DictReader(open(P('data', 'timetables', 'stop_times.csv'))):
    assert r['stop_id'] in codes, r
    sh = trip_shape.get(r['trip_id'])
    st_rows.append(dict(r, timepoint=1, shape_dist_traveled=sdist.get((sh, r['stop_sequence']), '') if sh else ''))
write('stop_times.txt', ['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence', 'timepoint', 'shape_dist_traveled'], st_rows)
write('shapes.txt', ['shape_id', 'shape_pt_lat', 'shape_pt_lon', 'shape_pt_sequence', 'shape_dist_traveled'],
      list(csv.DictReader(open(P('data', 'shapes', 'shapes.csv')))))

# --- fares: every station pair, official tariff (scripts/compute_pair_fares.py, docs/fare_method.md) ---
pf = [r for r in csv.DictReader(open(P('data', 'fares', 'pair_fares.csv'))) if r['from_code'] in codes and r['to_code'] in codes]
fare_codes = sorted({r['from_code'] for r in pf} | {r['to_code'] for r in pf})
name = {s['station_code']: s['name'] for s in stations}
write('areas.txt', ['area_id', 'area_name'], [dict(area_id=f'area_{c}', area_name=name[c]) for c in fare_codes])
write('stop_areas.txt', ['area_id', 'stop_id'], [dict(area_id=f'area_{c}', stop_id=c) for c in fare_codes])
write('rider_categories.txt', ['rider_category_id', 'rider_category_name', 'is_default_fare_category', 'eligibility_url'], [
    dict(rider_category_id='adult', rider_category_name='Adult', is_default_fare_category=1, eligibility_url='')])
MEDIA = [('paper_ticket', 'Journey ticket (booking office or ATVM)', 1), ('railone_app', 'RailOne app', 4)]  # RailOne replaced UTS on Mobile on 1 Mar 2026
write('fare_media.txt', ['fare_media_id', 'fare_media_name', 'fare_media_type'], [
    dict(fare_media_id=m, fare_media_name=n, fare_media_type=t) for m, n, t in MEDIA])
CLS = {'second': 'Second class', 'first': 'First class', 'ac_emu': 'AC local'}
NETWORK_CLASSES = [('mumbai_suburban', ('second', 'first')), ('mumbai_suburban_ac', ('ac_emu',))]
products = sorted({(c, int(r[c])) for r in pf for c in CLS}, key=lambda x: (list(CLS).index(x[0]), x[1]))
pid = lambda c, a: f'sj_{c}_{a}'
write('fare_products.txt', ['fare_product_id', 'fare_product_name', 'rider_category_id', 'fare_media_id', 'amount', 'currency'], [
    dict(fare_product_id=pid(c, a), fare_product_name=f'{CLS[c]} single journey ₹{a}', rider_category_id='adult',
         fare_media_id=m, amount=f'{a:.2f}', currency='INR') for c, a in products for m, _, _ in MEDIA])
leg_rules = [dict(network_id=net, from_area_id=f"area_{r['from_code']}", to_area_id=f"area_{r['to_code']}", fare_product_id=pid(c, int(r[c])))
             for net, cls in NETWORK_CLASSES for r in pf for c in cls]
write('fare_leg_rules.txt', ['network_id', 'from_area_id', 'to_area_id', 'fare_product_id'], leg_rules)
# A journey that changes trains (e.g. Churchgate – Dadar – Thane) is one ticket priced on the whole route:
# join consecutive legs on the same network into one effective fare leg.
write('fare_leg_join_rules.txt', ['from_network_id', 'to_network_id'], [
    dict(from_network_id=n, to_network_id=n) for n, _ in NETWORK_CLASSES])
feed = pf
write('feed_info.txt', ['feed_publisher_name', 'feed_publisher_url', 'feed_lang', 'feed_version', 'feed_start_date', 'feed_end_date', 'feed_contact_url'], [
    dict(feed_publisher_name='TracksideTransport (community-maintained, unofficial)',
         feed_publisher_url='https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS', feed_lang='en',
         feed_version=VERSION, feed_start_date=START, feed_end_date=END, feed_contact_url='https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS/issues')])
write('attributions.txt', ['attribution_id', 'organization_name', 'is_producer', 'is_operator', 'is_authority', 'attribution_url'], [
    dict(attribution_id='trackside', organization_name='TracksideTransport (community-maintained, unofficial)', is_producer=1, is_operator=0, is_authority=0,
         attribution_url='https://github.com/TracksideTransport/Mumbai-Suburban-Rail-GTFS'),
    dict(attribution_id='osm', organization_name='© OpenStreetMap contributors (stop coordinates and shapes; ODbL 1.0)', is_producer=1, is_operator=0, is_authority=0,
         attribution_url='https://www.openstreetmap.org/copyright'),
    dict(attribution_id='railwayboard', organization_name='Ministry of Railways (Railway Board) – suburban fare tariff and MUTP surcharge', is_producer=0, is_operator=0, is_authority=1,
         attribution_url='https://indianrailways.gov.in/railwayboard/'),
    dict(attribution_id='cr', organization_name='Central Railway (public time tables: Main line 05.10.2024 with AC services 16.04.2025, Harbour 01.05.2026, Trans-Harbour 13.01.2024, Port 15.12.2025)', is_producer=0, is_operator=1, is_authority=0,
         attribution_url='https://cr.indianrailways.gov.in/'),
    dict(attribution_id='wr', organization_name='Western Railway (public time table 79 and Dahanu Road services, w.e.f. 01.09.2026)', is_producer=0, is_operator=1, is_authority=0,
         attribution_url='https://wr.indianrailways.gov.in/'),
])
os.makedirs(P('release'), exist_ok=True)
zp = P('release', 'mumbai-suburban-rail-gtfs.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.txt'): z.write(os.path.join(OUT, f), f)
print('wrote', zp, len(stations), 'stops', len(trips), 'trips', len(st_rows), 'stop_times', len(products), 'products', len(pf), 'pairs', len(leg_rules), 'leg rules')
