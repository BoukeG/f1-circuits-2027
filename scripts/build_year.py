#!/usr/bin/env python3
"""Generate the "2027" year plate (F1 Display rounded, slashed zero, red).

The original year digits are UPRIGHT BOLD (country weight). The only real digit
outlines in the source 3MF are the date line's LIGHT ITALIC digits, so we
de-italicize them (undo the shear) and thicken to country weight to approximate
the bold upright year. Exports the three unique digits (2,0,7) + combined "2027".
Cap-height 60 mm ~ original "2024" (~240 mm wide). 5 mm thick, flat z=0.

Usage: python scripts/build_year.py
"""
import math
import trimesh
from shapely import affinity
import tile_text as T

OUT = T.ROOT / "out" / "tiles2027"
OUT.mkdir(parents=True, exist_ok=True)
CAP = 60.0
TH = 5.0
THICKEN = 0.07 * CAP    # dilate light date digits to the original year's BLACK weight
                        # (orig "2024" stroke ~1/4 cap, bars heavier; 0.07 -> bars 0.258,
                        #  zero ring 0.281 cap, counter still open. 0.055 ran light at 0.230)


def deitalic(poly):
    """Undo the date-font italic shear, estimated from the digit's own edges."""
    b = poly.bounds
    h = b[3] - b[1]
    ext = list(poly.exterior.coords)
    bot = [p[0] for p in ext if p[1] < b[1] + 0.12 * h]
    top = [p[0] for p in ext if p[1] > b[3] - 0.12 * h]
    k = ((sum(top) / len(top)) - (sum(bot) / len(bot))) / h if bot and top else 0.0
    return affinity.skew(poly, xs=-math.degrees(math.atan(k)), origin=(0, 0))


def year_digit(ch):
    p = T.real_poly(ch, CAP, role="date")   # light italic digit
    p = deitalic(p)
    p = p.buffer(THICKEN, join_style=1)     # thicken toward bold
    return p


def main():
    polys = [year_digit(c) for c in "2027"]
    x = 0.0
    placed = []
    for ch, p in zip("2027", polys):
        b = p.bounds
        p = affinity.translate(p, xoff=x - b[0], yoff=-b[1])
        placed.append(p)
        x += (b[2] - b[0]) + 0.23 * CAP
    placed[1] = T.slash_zero(placed[1], CAP)
    bh = T.line_bbox(placed)
    f = CAP / (bh[3] - bh[1])           # normalize to exact cap-height (thickening grew it)
    placed = [affinity.scale(p, xfact=f, yfact=f, origin=(0, 0)) for p in placed]
    for idx, ch in [(0, "2"), (1, "0"), (3, "7")]:
        T.extrude([placed[idx]], 0, TH).export(OUT / f"year_2027_digit_{ch}.stl")
    T.extrude(placed, 0, TH).export(OUT / "year_2027_combined.stl")
    b = T.line_bbox(placed)
    print(f"YEAR 2027: cap={CAP} width={b[2]-b[0]:.2f} height={b[3]-b[1]:.2f} "
          f"aspect={(b[2]-b[0])/(b[3]-b[1]):.2f} thick={TH}")
    T.preview([(placed, T.RED)], OUT / "year_2027_preview.png",
              "2027 year plate - F1 Display rounded bold, slashed zero, cap 60mm",
              bg="#111111", figsize=(10, 3))
    print("saved year_2027_preview.png")


if __name__ == "__main__":
    main()
