# 2027 year plate

The "2027" year header for the printed F1 season calendar board, matching the
typography of RaKa3D's
[F1 Calendar – 2024](https://makerworld.com/en/models/110850-f1-calendar-2024#profileId-118490).

> **The 24 country/city/date label tiles live in [`out/dates/`](../dates/)** — that
> is the single canonical set (red/white/black + combined per round, black band at
> the back). This folder holds only the year plate.

> **Provenance / licence.** The year is rendered from the *Formula1 Display Black*
> font (© Marc Rouault / W+K), which is **proprietary and not bundled** — supply it
> locally to regenerate (see below); only the generated STLs are committed, for
> **personal, non-commercial use**. The label-tile glyph outlines in
> `data/glyphlib.json` / `data/frame.json` were extracted from RaKa3D's MakerWorld
> 3MF (**CC BY-NC**, personal/non-commercial, not covered by the repo MIT licence;
> credit RaKa3D). The track ribbons elsewhere in this repo are generated
> independently from open geodata and are MIT.

## What's here

- `year_2027_digit_{2,0,7}.stl` — the three unique year digits (the `0` is slashed)
- `year_2027_red.stl` — the four level red digits (3.2 mm thick)
- `year_2027_black_base.stl` — the diagonal black base bar (2 mm thick)
- `year_2027_combined.stl` — digits + base fused into **one** watertight solid
- `year_2027_preview.png` — front view (red digits on the black diagonal base)

## Design

- Rendered from the **real Formula1 Display Black** font (the original year
  weight): flat-top angular "2", slashed zero, ultra-heavy strokes, angular "7" —
  vision-matched against the original board "2024".
- Cap-height **60 mm**, "2027" ≈ **240 mm** wide, **3.2 mm** thick, red `#F72323`,
  flat bottom at z=0, watertight. The zero's slash is native to the Black font
  (fused to the ring).
- **Horizontal black base** (adapted from the original "2024" base STL): a straight
  level bar **24 mm** thick, **2 mm** thick in Z, sitting at the **back** (z 0–2)
  behind the level digits, centred on the digit band. It runs from **halfway through
  the first digit to halfway through the last** (like the original), overlapping
  every digit and tying them into **one** solid; the digits rise 3 mm above it so
  they "float" on the base. (The original bar was slanted −11.47° about this same
  centre; here it is horizontal.) Base bbox ≈ 190 × 24 mm.
- **Glue recess:** a **0.2 mm-deep** pocket is cut into the base top in the digit
  shape (where they overlap the bar), made **0.1 mm wider** than the digit all
  round so the printed letters drop in with glue room — not a snug fit. The digits
  are printed separately (flat bottom, 3.2 mm) and **glued into the recess**,
  seating 0.2 mm into the base; assembled height ≈ **5.0 mm**.
  `year_2027_combined.stl` shows the seated assembly.

## Printing (Bambu X1 Carbon, AMS, 0.4 nozzle)

Print the two parts separately and glue: `year_2027_black_base.stl` in black
(recess face up) and `year_2027_red.stl` in red, both facedown on textured PEI,
0.08–0.12 mm layers, 55 °C bed, no supports, brim. Then glue the digits into the
0.2 mm recess in the base — the pocket locates them at the right spacing, so no
jig is needed. (`year_2027_combined.stl` is the seated assembly for reference /
single-color printing.) Sit it to the right of the F1 logo.

## Regenerate

The year needs the proprietary *Formula1 Display Black* font supplied locally (not
bundled): set `F1_YEAR_FONT` or place it at
`/root/projects/f1-circuits/fonts/Formula1-Display-Black.otf`.

```bash
python scripts/build_year.py    # year plate -> out/tiles2027/ (needs the font)
python scripts/build_tiles.py   # 24 label tiles -> out/dates/ (self-contained JSON)
```

Requires `trimesh`, `shapely`, `numpy`, `matplotlib`, `fonttools` (see `requirements.txt`).