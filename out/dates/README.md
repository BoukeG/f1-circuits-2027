# F1 2027 — calendar date tiles (final check)

The 24 country / city / date label tiles for the 2027 calendar board, matched to
the original MakerWorld F1 Calendar typography and construction.

## Fit
Every tile fits an **80 × 35 mm** window (verified). Two long tiles are auto-scaled
to fit the width: **R06 USA** (cross-month date `30 APR-02 MAY`, ×0.86) and
**R20 Mexico** (×0.99); the other 22 are unchanged. Tallest tile ≈ 31.8 mm.

## Files (per round `NN_country_city`)
- `…_red.stl` — country line (bold upright)
- `…_white.stl` — date + city lines (date light *italic*, city medium upright)
- `…_black.stl` — the thin connector **ladder band**
- `….stl` — **combined** (all three colours) for a single-file geometry check
- `NN_preview.png`, `montage_dates.png` — visual checks
- `band_check.png` — the black ladder shown solid on gray, behind the letters
- `results.json` — per-tile cap height and footprint

96 STLs total (24 × 4). All watertight, flat bottom at Z=0 (band at Z=0–1, the back).

## Construction (like the original)
- Letters **5 mm** thick (Z 0–5). Black band **1 mm** thick at the **back**
  (Z 0–1), behind the letters, so it bridges every letter without showing on the
  front face (the letter tops at Z=5). It is NOT a cap on top of the letters.
- The band is a **thin stepped ladder that stops where the text stops**: one
  horizontal rail per line that ends **halfway through that line's last letter**
  (the right half of the last letter overhangs), plus a full-height **left post
  inset 1 mm** from the left edge (it still touches the first letters — the date "1"
  grabs it via its stem/base). At a line's end a short vertical post runs up/down
  **only toward an adjacent rail that reaches that x**, so posts tie the rails together
  without hanging in empty space beside a shorter line; a wider rail simply ends
  behind its own last letter. The posts span rail-to-rail, not the full letter height.
  The left post ties all three rails and the bars sit **flush** (touching edge-to-edge,
  no overlap) and are **fused into a single connected body** (3D boolean union), so the
  black backing is one clean piece with no gaps and no double-thick corners. All 530
  letters across the 24 tiles are touched by the band (verified).
- Colours: **red `#F72323`** country, **white `#FFFFFF`** date+city, **black `#000000`** band.

## Printing
Print face-down (letter fronts on the bed). For AMS, load the three per-colour STLs
of a tile and assign red / white / black; the band overlaps the letter backs so the
tile prints as one linked piece. The combined `….stl` is for a quick geometry check
(single colour). 0.4 mm nozzle, no supports needed.

## Typography
Per-line glyph styles extracted from the original 3MF: date = light italic,
country = bold upright, city = medium upright. Overall size ×0.90 of the original.
Regenerate with `python scripts/build_tiles.py` (reads `out/calendar_2027.json`).

> Glyph outlines + band design derived from the MakerWorld "F1 Calendar 2024" 3MF
> (CC BY-NC). Personal printing only; not covered by the repo's MIT licence.
