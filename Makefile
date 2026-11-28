VALIDATOR ?= gtfs-validator-cli.jar
.PHONY: all osm stations fares gtfs validate
all: stations fares gtfs
osm:      ; python3 scripts/fetch_osm.py
stations: ; python3 scripts/build_stations.py
fares:    ; python3 scripts/compute_fares.py && python3 scripts/build_fare_docs.py
gtfs:     ; python3 scripts/build_gtfs.py
validate: ; java -jar $(VALIDATOR) -i release/mumbai-suburban-rail-gtfs.zip -o release/validation --country_code in
