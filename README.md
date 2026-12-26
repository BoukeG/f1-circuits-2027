# F1 Circuits 2027 — 3D-Printable Track Models

All 24 circuits of the 2027 Formula One calendar as **3D-printable track ribbons**:
true-scale elevation, official F1 map orientation, each sized to fill a
**150 × 95 mm** window with a constant **4 mm** wide ribbon. Designed for the
Bambu Lab X1 Carbon (256 mm bed) but printable on any FDM machine — the STLs are
watertight single bodies with a flat bottom and vertical walls, so **no supports
are needed**.

The calendar-board concept + label typography are based on the original design
[F1 Calendar – 2024 by RaKa3D on MakerWorld](https://makerworld.com/en/models/110850-f1-calendar-2024#profileId-118490)
(CC BY-NC, personal/non-commercial use); the track ribbons themselves are
generated independently from open geodata.

This is a complete, reproducible pipeline: raw geodata in → print-ready STLs out.
Use the pre-built models in [`out/`](out/), or regenerate everything from source.

![2027 F1 circuits — official orientation, calendar order](out/overview_2027.png)

## What you get

- **24 STLs** (`out/NN_slug_track.stl`), numbered in calendar order R01–R24.
- **A calendar poster JSON** ([`out/calendar_2027.json`](out/calendar_2027.json)) —
  country, circuit, race weekend + all five session dates, sprint flag, scale,
  footprint, relief and the matching STL/flag for every round.
- **22 country flags** (`out/flags/*.svg`, public-domain via flagcdn).
- **An overview poster** ([`out/overview_2027.png`](out/overview_2027.png)) — 6 × 4
  grid, calendar order, official orientation, names above each track.
- **The full Python pipeline** to rebuild or customize everything.

### Design rules

| Property | Value |
|---|---|
| Max footprint | 150 × 95 mm (each track rotated + scaled to fill it) |
| Ribbon width | 4.0 mm, constant everywhere (no tapering) |
| Relief | **1× true-scale** — Z uses the *same* scale ratio as XY (isotropic) |
| Plinth | 2.6 mm solid base under the relief; flat bottom at Z = 0 |
| Orientation | Official F1 map orientation (not north-up, not print-fit) |
| Topology | Watertight, single body, vertical walls → support-free |
| Self-crossings | Suzuka's figure-8 gets a +1.2 mm lift so the arms stay separate |

Because relief is true-scale, flat circuits (Miami, Shanghai) are nearly flat
tiles while mountainous ones (Spa, Monaco, Red Bull Ring) show real elevation.

## The 24 tracks

| Round | Grand Prix | Circuit | Scale | Footprint (mm) | Relief (mm) |
|---|---|---|---|---|---|
| 1 | Bahrain Grand Prix | Bahrain International Circuit | 1:8549 | 143.7 × 95.0 | 2.52 |
| 2 | Saudi Arabian Grand Prix | Jeddah Corniche Circuit | 1:16590 | 150.0 × 88.4 | 0.59 |
| 3 | Australian Grand Prix | Albert Park Circuit | 1:13498 | 150.0 × 76.0 | 0.62 |
| 4 | Japanese Grand Prix | Suzuka Circuit | 1:13542 | 150.0 × 79.1 | 3.18 |
| 5 | Chinese Grand Prix | Shanghai International Circuit | 1:9416 | 144.9 × 95.0 | 0.48 |
| 6 | Miami Grand Prix | Miami International Autodrome | 1:9576 | 144.3 × 95.0 | 0.23 |
| 7 | Canadian Grand Prix | Circuit Gilles Villeneuve | 1:12372 | 150.0 × 77.7 | 0.33 |
| 8 | Monaco Grand Prix | Circuit de Monaco | 1:7688 | 150.0 × 64.3 | 6.72 |
| 9 | Portuguese Grand Prix | Algarve International Circuit | 1:7880 | 150.0 × 90.4 | 3.94 |
| 10 | British Grand Prix | Silverstone Circuit | 1:11738 | 150.0 × 91.6 | 1.06 |
| 11 | Austrian Grand Prix | Red Bull Ring | 1:9034 | 150.0 × 86.6 | 6.64 |
| 12 | Belgian Grand Prix | Circuit de Spa-Francorchamps | 1:13966 | 142.4 × 95.0 | 7.47 |
| 13 | Hungarian Grand Prix | Hungaroring | 1:10121 | 99.9 × 95.0 | 3.76 |
| 14 | Italian Grand Prix | Monza Circuit | 1:15417 | 150.0 × 76.9 | 1.11 |
| 15 | Spanish Grand Prix | Madring | 1:12417 | 150.0 × 93.9 | 2.43 |
| 16 | Azerbaijan Grand Prix | Baku City Circuit | 1:15051 | 150.0 × 90.5 | 2.22 |
| 17 | Turkish Grand Prix | Istanbul Park | 1:15124 | 94.9 × 95.0 | 2.76 |
| 18 | Singapore Grand Prix | Marina Bay Street Circuit | 1:10040 | 146.2 × 95.0 | 3.26 |
| 19 | United States Grand Prix | Circuit of the Americas | 1:12886 | 150.0 × 73.3 | 2.75 |
| 20 | Mexico City Grand Prix | Autodromo Hermanos Rodriguez | 1:10146 | 147.4 × 95.0 | 1.84 |
| 21 | Sao Paulo Grand Prix | Interlagos Circuit | 1:7274 | 147.5 × 95.0 | 5.74 |
| 22 | Las Vegas Grand Prix | Las Vegas Strip Circuit | 1:13354 | 150.0 × 93.2 | 1.17 |
| 23 | Qatar Grand Prix | Lusail International Circuit | 1:10472 | 126.6 × 95.0 | 0.70 |
| 24 | Abu Dhabi Grand Prix | Yas Marina Circuit | 1:11983 | 150.0 × 64.3 | 0.58 |

## Calendar label tiles + year plate

For a printed season board (foam board + checkered border), the repo also ships
the **country / city / date label tiles** and a **"2027" year plate**, matching the
typography of RaKa3D's F1 Calendar 2024 board:

![2027 label tiles](out/dates/montage_dates.png)

- **Label tiles** — the canonical set is [`out/dates/`](out/dates/): 24 tiles, each
  **fitted to an 80 × 35 mm window**, three colour-separated STLs (red country /
  white date+city / black ladder band at the back) plus a combined STL + preview.
  F1 Display rounded letterforms (real glyph outlines reused verbatim), 5 mm
  letters + 1 mm black band, left-aligned three-line layout, per-race sizing and
  weekend date ranges from the calendar JSON. All watertight. See
  [`out/dates/README.md`](out/dates/README.md) and `out/dates/band_check.png`.
- **"2027" year plate** — [`out/tiles2027/`](out/tiles2027/): red, slashed zero,
  cap 60 mm (~240 mm wide), rendered from the real Formula1 Display Black font, on
  a horizontal black base bar (adapted from the original "2024" base) tying the
  digits into one solid. See [`out/tiles2027/README.md`](out/tiles2027/README.md).
- Regenerate with `make tiles` (→ `out/dates/`) / `make year` (→ `out/tiles2027/`,
  needs the proprietary font supplied locally).

> The tile glyph outlines are derived from RaKa3D's **CC BY-NC** MakerWorld
> model and are for **personal, non-commercial use only** — they are *not*
> covered by the repo's MIT licence (the track ribbons are).

## Repository layout

```
src/
  circuits2027.py     # single source of truth: 24 rounds, dates, circuits, UTM zones
  fetch_data.py       # stage 1+2: centerline GeoJSON + SRTM DEM -> data/*.npz
  build_mesh.py       # geometry engine: conditioning, rotation, vector ribbon
scripts/
  official_align.py   # derive official orientation (Procrustes vs reference SVGs)
  build_official.py   # THE builder: official-oriented, re-fitted STLs + stats
  audit_official.py   # verify every STL on disk; refresh the calendar
  build_calendar.py   # assemble out/calendar_2027.json
  fetch_flags.py      # download country flag SVGs
  render_official.py  # render the overview poster PNG
  tile_text.py        # label-tile helpers (real glyph outlines + F1 Bold metrics)
  build_tiles.py      # 24 country/city/date label tiles (personal-use glyphs)
  build_year.py       # the "2027" year plate
data/                 # cached inputs (centerline/DEM/profile .npz, reference SVGs,
                      #   official_orientation.json) so builds run offline;
                      #   glyphlib.json / glyphlib_roles.json / frame.json /
                      #   font_metrics.json for tiles
out/                  # deliverables: 24 STLs, flags/, calendar JSON, poster PNG,
                      #   stats/ (per-track metadata), build_results.json,
                      #   dates/ (label tiles), tiles2027/ (year plate)
```

## Quick start — just print

1. Grab an STL from [`out/`](out/) (e.g. `out/12_spa_track.stl`).
2. Slice for your printer. Tested settings on a **Bambu X1 Carbon**:
   - 0.4 mm nozzle, 0.08–0.12 mm layers, **no supports**, brim recommended.
   - Textured PEI plate, 55 °C bed; PLA.
   - The model is already centered near the origin with a flat Z = 0 bottom;
     place it on the bed and print. Vertical walls mean it needs no support.
3. For a multi-track board, arrange several tiles on the bed (each ≤ 150 × 95 mm).

## Regenerate from source

Requires **Python 3.11+** (developed and tested on 3.14).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Cached inputs are committed in data/, so you can build immediately:
python scripts/build_official.py     # 24 STLs + out/stats/*.json
python scripts/build_calendar.py     # out/calendar_2027.json
python scripts/audit_official.py     # verify all STLs, refresh calendar fields
python scripts/verify_calendar.py    # check dates/sprints vs the official F1 calendar
python scripts/fetch_flags.py        # out/flags/*.svg (skips existing)
python scripts/render_official.py    # out/overview_2027.png

# Or re-fetch the raw geodata from the public sources first (needs network):
python src/fetch_data.py             # data/*_centerline.npz / _dem.npz / _profile.npz
python scripts/official_align.py     # re-derive data/official_orientation.json
```

`make all` runs build → calendar → audit → flags → poster. Run everything from the
**repo root** (scripts use relative `src/`, `data/`, `out/` paths).

Build a single circuit by slug: `python scripts/build_official.py spa suzuka`.

## How it works

1. **Centerline** — the circuit outline from the
   [bacinger/f1-circuits](https://github.com/bacinger/f1-circuits) GeoJSON,
   projected to local UTM and resampled to ~1 m.
2. **Elevation** — SRTM height data from AWS
   [Terrarium tiles](https://registry.opendata.aws/terrain-tiles/) (zoom 13),
   bilinearly sampled along the centerline.
3. **Conditioning** — interpolate the centerline to ~0.4 mm print spacing and
   smooth the height profile; relief is scaled by the *same* ratio as XY (1×).
4. **Official orientation** — each track is rotated (and for Suzuka, mirrored) to
   match the official F1 map, derived by Procrustes alignment against reference
   SVGs from [julesr0y/f1-circuits-svg](https://github.com/julesr0y/f1-circuits-svg).
5. **Re-fit, not rotate** — because rotating an already-fitted mesh would overflow
   the window, the builder binary-searches a fresh uniform scale so the
   *officially-oriented* ribbon maximally fills 150 × 95 with the 4 mm width fixed.
6. **Vector ribbon** — a structured quad band (left/right edge points, horizontal
   transverse cuts) extruded down to Z = 0. This gives 100 % straight cross-cuts,
   a watertight single body, and vertical walls. Suzuka's figure-8 crossing is
   lifted +1.2 mm with a smooth cosine ramp so the two arms never fuse.

## Customizing

- **Different window / ribbon width** — edit `ENVELOPE` and `RIB_W` in
  `src/build_mesh.py` (and `RIB_W` in `scripts/build_official.py`), then rebuild.
- **New circuit or season** — add an entry to `REGISTRY` in `src/circuits2027.py`
  (round, slug, country, ISO, circuit name, race date, sprint, GeoJSON file, UTM
  zone), run `fetch_data.py`, add its official orientation (run `official_align.py`
  or set it manually), then rebuild. See [`AGENTS.md`](AGENTS.md) for the full
  procedure and the invariants to preserve.

## Caveats

- **Calendar verified against the official announcement.** Race dates, weekend
  ranges and the 10 sprint flags match the FIA-approved 2027 calendar published
  by Formula 1 on 16 September 2026 (checked 22 December 2026 against
  formula1.com, RaceFans and PlanetF1). Session dates are *derived* from the
  standard weekend format, not official timetables — Las Vegas is a Saturday
  night race (Thu/Fri sessions). Press reports note contingency caveats for the
  four Middle East rounds; the dates here are the calendar as published.
- **Monaco & Baku fuse at tight pinches.** At a constant 4 mm ribbon the Monaco
  hairpin (~1.45 mm clearance) and Baku old-city pinch (~0.61 mm) self-touch and
  merge into one body. This is intentional (uniform width was chosen over tapered
  variants); the models remain watertight and printable.
- **Suzuka** is the only mirrored track and the only one with a crossing lift.

## Data sources & attribution

- Circuit centerlines: [bacinger/f1-circuits](https://github.com/bacinger/f1-circuits) (MIT).
- Elevation: AWS Open Data [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)
  (SRTM/NASADEM, public domain).
- Official map orientation reference:
  [julesr0y/f1-circuits-svg](https://github.com/julesr0y/f1-circuits-svg).
- Country flags: [flagcdn.com](https://flagcdn.com) (public domain).
- Board concept + label typography: [F1 Calendar – 2024 by RaKa3D on
  MakerWorld](https://makerworld.com/en/models/110850-f1-calendar-2024#profileId-118490)
  (CC BY-NC) — a printed-tile F1 season calendar on foam board, with photo-paper
  flags and checkered curb borders. The **track ribbons** are generated
  independently from open geodata (no model files reused). The **label tiles**
  (`out/dates/`) reuse glyph outlines extracted from that model and are therefore
  **personal, non-commercial use only** (CC BY-NC), not MIT. The **year plate**
  (`out/tiles2027/`) uses the proprietary Formula1 Display Black font (not bundled).

This project is not affiliated with or endorsed by Formula 1 or the FIA. Circuit
names and layouts belong to their respective owners; the models here are
fan-made geometric representations for personal 3D printing.

## License

[MIT](LICENSE) © 2026 Bouke Groenescheij. The generated track STLs and data are
released under the same license; please respect the upstream data licenses above.
**Exception:** the label-tile glyph assets in `out/dates/` and
`data/glyphlib.json` / `data/frame.json` derive from RaKa3D's CC BY-NC model and
are for personal, non-commercial use only (not MIT). The year plate
(`out/tiles2027/`) uses a proprietary font (not bundled), also personal-use only.

---

*For AI coding agents working on this repo, see [`AGENTS.md`](AGENTS.md).*
