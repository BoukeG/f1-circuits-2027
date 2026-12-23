# 2027 calendar label tiles + year plate

Country / city / date label tiles and the "2027" year header for the printed
F1 season calendar board, matching the typography of RaKa3D's
[F1 Calendar – 2024](https://makerworld.com/en/models/110850-f1-calendar-2024#profileId-118490).

> **Provenance / licence.** The glyph outlines in `data/glyphlib.json` and the
> connector frame in `data/frame.json` were extracted from RaKa3D's MakerWorld
> 3MF, which is licensed **CC BY-NC**. These derived assets are for **personal,
> non-commercial use only** and are **not** covered by the repo's MIT licence.
> The track ribbons elsewhere in this repo are generated independently from open
> geodata and are MIT. Credit: RaKa3D (MakerWorld).

## What's here

- `NN_country_city_red.stl` — country name (middle, largest line) → **red** `#F72323`
- `NN_country_city_white.stl` — date (top) + city (bottom) lines → **white** `#FFFFFF`
- `NN_country_city_black.stl` — thin connector frame at the back → **black** `#000000`
- `NN_preview.png` — front view of each tile
- `year_2027_digit_{2,0,7}.stl` — the three unique year digits (the `0` is slashed)
- `year_2027_combined.stl` — the full "2027" (four upright digits, original spacing)
- `year_2027_preview.png`, `montage_2027.png` (all 24 tiles + year),
  `compare_bahrain2.png` (generated vs the original 3MF, letterforms identical)

## Design (measured from the original 3MF)

- Typeface: **F1 Display rounded**, with a *different style per line* (as in the
  original): country = **bold upright**, date = **light italic** (digits *and*
  month), city = **medium upright**. The real glyph outlines are extracted
  per-line-style and reused verbatim, so letterforms/weights match the original.
- Three left-aligned lines: white date (top), red country (middle, biggest),
  white city (bottom). Multi-word names keep a word gap.
- Country cap-height = `min(12 mm, 79 mm / country-name-width)`; date cap =
  country / 1.43; city cap ≈ country × 0.74; whole tile trimmed ×0.90
  (`TILE_SCALE`). Tile width follows the longest line.
- Letters **5 mm** thick; black frame **1 mm** thick at the back, bridging the
  letter bottoms. Whole tile ≈ 79 × 27 mm (varies per race, as in the original).
- Date format: same-month weekend `DD-DD MON`, cross-month `DD MON-DD MON`
  (FP1 day → race day, from `out/calendar_2027.json`).
- Year: cap **60 mm**, "2027" ≈ 246 mm wide, red, slashed zero, separate upright
  bold digits (no backing bar, like the original "2024"). The source 3MF only
  carries light-italic date digits, so the year digits are de-italicized and
  thickened to country bold weight.

## Printing & assembly (Bambu X1 Carbon, AMS, 0.4 nozzle)

Each tile is three colour-separated STLs. In Bambu Studio:

1. Import the three STLs (`*_red`, `*_white`, `*_black`) for a round and
   **merge them into one object** (they already share the same coordinate
   origin, so they align automatically). Or import `*_combined.stl` and assign
   filament per body.
2. Assign filaments: red part → red, white part → white, black part → black
   (eSun PLA+ Black / Red / White works).
3. Print **facedown** on textured PEI (the flat letter-top face is at z=0):
   0.08–0.12 mm layers, 55 °C bed, no supports, brim. The 1 mm frame bridges the
   letter backs at the top; short bridges, support-free.
4. The black frame is hidden behind the letters from the front; it just holds
   the tile together. Glue tiles to the foam board; overlap is absorbed by the
   checkered red/white border.

The year prints as four separate digits (or the combined STL); arrange them with
~14 mm gaps (≈ 0.23 × cap) to the right of the F1 logo.

## Regenerate

Self-contained — no proprietary font binary and no source 3MF needed (the glyph
outlines and F1 Bold metrics are committed as JSON in `data/`):

```bash
python scripts/build_tiles.py   # 24 tiles -> out/tiles2027/
python scripts/build_year.py    # year plate
```

Requires `trimesh`, `shapely`, `numpy`, `matplotlib` (see `requirements.txt`).
