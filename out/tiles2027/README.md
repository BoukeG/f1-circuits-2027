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
- `year_2027_combined.stl` — the full "2027" (four upright digits, original spacing)
- `year_2027_preview.png` — front view

## Design

- Rendered from the **real Formula1 Display Black** font (the original year
  weight): flat-top angular "2", slashed zero, ultra-heavy strokes, angular "7" —
  vision-matched against the original board "2024".
- Cap-height **60 mm**, "2027" ≈ **240 mm** wide, **5 mm** thick, red `#F72323`,
  flat bottom at z=0, watertight, four separate digits (no backing bar, like the
  original). The zero's slash is native to the Black font (fused to the ring).

## Printing (Bambu X1 Carbon, AMS, 0.4 nozzle)

Print the four separate digits (or the combined STL) in red. Arrange them with
~14 mm gaps (≈ 0.23 × cap) to the right of the F1 logo. Facedown on textured PEI,
0.08–0.12 mm layers, 55 °C bed, no supports, brim.

## Regenerate

The year needs the proprietary *Formula1 Display Black* font supplied locally (not
bundled): set `F1_YEAR_FONT` or place it at
`/root/projects/f1-circuits/fonts/Formula1-Display-Black.otf`.

```bash
python scripts/build_year.py    # year plate -> out/tiles2027/ (needs the font)
python scripts/build_tiles.py   # 24 label tiles -> out/dates/ (self-contained JSON)
```

Requires `trimesh`, `shapely`, `numpy`, `matplotlib`, `fonttools` (see `requirements.txt`).