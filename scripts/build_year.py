#!/usr/bin/env python3
"""Generate the "2027" year plate (F1 Display rounded, slashed zero, red).

Exports the three unique digits (2, 0, 7) as individual STLs plus a combined
"2027" STL (four upright digits at the original spacing, no backing bar -- the
original year digits are separate). Cap-height 60 mm ~ the original "2024"
(~240 mm wide). 5 mm thick, flat z=0, print facedown on textured PEI.

Usage: python scripts/build_year.py
"""
import trimesh
import tile_text as T

OUT = T.ROOT / "out" / "tiles2027"
OUT.mkdir(parents=True, exist_ok=True)
CAP = 60.0
TH = 5.0


def main():
    polys = T.layout_line("2027", CAP)
    polys[1] = T.slash_zero(polys[1], CAP)
    for idx, ch in [(0, "2"), (1, "0"), (3, "7")]:
        T.extrude([polys[idx]], 0, TH).export(OUT / f"year_2027_digit_{ch}.stl")
    combined = T.extrude(polys, 0, TH)
    combined.export(OUT / "year_2027_combined.stl")
    b = T.line_bbox(polys)
    print(f"YEAR 2027: cap={CAP} width={b[2]-b[0]:.2f} height={b[3]-b[1]:.2f} "
          f"aspect={(b[2]-b[0])/(b[3]-b[1]):.2f} thick={TH}")
    T.preview([(polys, T.RED)], OUT / "year_2027_preview.png",
              "2027 year plate - F1 Display rounded, slashed zero, cap 60mm",
              bg="#111111", figsize=(10, 3))
    print("saved year_2027_preview.png")


if __name__ == "__main__":
    main()
