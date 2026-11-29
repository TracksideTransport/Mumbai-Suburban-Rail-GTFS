VALIDATOR ?= gtfs-validator-cli.jar
PY ?= python3
.PHONY: all osm stations fares timetables trips shapes gtfs validate
all: stations fares trips shapes gtfs
osm:        ; $(PY) scripts/fetch_osm.py
stations:   ; $(PY) scripts/build_stations.py
fares:      ; $(PY) scripts/compute_fares.py && $(PY) scripts/build_fare_docs.py
timetables: ; $(PY) scripts/fetch_timetables.py && $(PY) scripts/parse_timetables.py
trips:      ; $(PY) scripts/build_trips.py
shapes:     ; $(PY) scripts/build_shapes.py
gtfs:       ; $(PY) scripts/build_gtfs.py
validate:   ; java -jar $(VALIDATOR) -i release/mumbai-suburban-rail-gtfs.zip -o release/validation --country_code in
