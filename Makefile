VALIDATOR ?= gtfs-validator-cli.jar
PY ?= python3
.PHONY: all osm stations fares timetables trips shapes distances gtfs validate
all: stations trips shapes distances fares gtfs
osm:        ; $(PY) scripts/fetch_osm.py
stations:   ; $(PY) scripts/build_stations.py
distances:  ; $(PY) scripts/build_distances.py
fares:      ; $(PY) scripts/compute_fares.py && $(PY) scripts/compute_pair_fares.py && $(PY) scripts/build_fare_docs.py
timetables: ; $(PY) scripts/fetch_timetables.py && $(PY) scripts/parse_timetables.py
trips:      ; $(PY) scripts/build_trips.py
shapes:     ; $(PY) scripts/build_shapes.py
gtfs:       ; $(PY) scripts/build_gtfs.py
validate:   ; java -jar $(VALIDATOR) -i release/mumbai-suburban-rail-gtfs.zip -o release/validation --country_code in
