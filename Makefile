PY ?= python

.PHONY: all fetch align build audit calendar verify flags poster tiles year clean

all: build calendar audit verify flags poster

fetch:            ## re-download centerlines + DEMs from public sources (network)
	$(PY) src/fetch_data.py

align:            ## re-derive official orientation (network for reference SVGs)
	$(PY) scripts/official_align.py

build:            ## build all 24 official-oriented STLs + stats
	$(PY) scripts/build_official.py

audit:            ## verify every STL on disk; refresh calendar fields
	$(PY) scripts/audit_official.py

verify:           ## check calendar dates/sprints vs the official F1 announcement
	$(PY) scripts/verify_calendar.py

calendar:         ## assemble out/calendar_2027.json
	$(PY) scripts/build_calendar.py

flags:            ## download country flag SVGs
	$(PY) scripts/fetch_flags.py

poster:           ## render out/overview_2027.png
	$(PY) scripts/render_official.py

tiles:            ## build 24 country/city/date label tiles (personal-use glyphs)
	$(PY) scripts/build_tiles.py

year:             ## build the "2027" year plate
	$(PY) scripts/build_year.py

clean:            ## remove generated deliverables (keeps cached data/)
	rm -f out/*.stl out/build_results.json out/calendar_2027.json out/overview_2027.png
	rm -rf out/stats out/flags out/tiles2027
