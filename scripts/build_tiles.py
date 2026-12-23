#!/usr/bin/env python3
"""Generate the 24 country/city/date label tiles for the 2027 board.

Each tile -> three colour-separated STLs (load as 3 parts in Bambu Studio and
assign one filament each):
  *_red.stl    country name        -> red   (#F72323)
  *_white.stl  date + city lines   -> white (#FFFFFF)
  *_black.stl  connector frame     -> black (#000000)
plus a *_combined.stl (all bodies) and a front-view preview PNG.

Print facedown on textured PEI: the flat letter-top face is at z=0, letters rise
to z=5, the 1 mm black frame bridges the letter backs at z=4..5. Support-free.

Usage: python scripts/build_tiles.py
"""
import json
from pathlib import Path
import trimesh
import tile_text as T

OUT = T.ROOT / "out" / "tiles2027"
OUT.mkdir(parents=True, exist_ok=True)
CAL = json.load(open(T.ROOT / "out" / "calendar_2027.json"))


def build_tile(ev):
    r = ev["round"]
    country, city = T.DISP[r]
    dk = T.datestr(ev["weekend"]["start"], ev["weekend"]["end"])
    w1 = T.line_bbox(T.layout_line(country, 1.0, role="country"))
    C = min(T.CAP_MAX, T.WIDTH_TARGET / (w1[2] - w1[0])) * T.TILE_SCALE
    dcap = C / T.COUNTRY_RATIO
    ycap = C * T.CITY_RATIO
    if r == 10:                      # original UK: long country shrinks, date/city stay readable
        dcap, ycap = 6.82 * T.TILE_SCALE, 7.22 * T.TILE_SCALE
    cp = T.place_line(T.layout_line(country, C, role="country"), T.MARGIN, 0.0)
    dp = T.place_line(T.layout_line(dk, dcap, role="date"), T.MARGIN, 0.71 * C + dcap / 2)
    yp = T.place_line(T.layout_line(city, ycap, role="city"), T.MARGIN, -(0.75 * C + ycap / 2))
    tb = T.line_bbox(cp + dp + yp)
    txt_w, txt_h = tb[2] - tb[0], tb[3] - tb[1]
    fp = T.frame_poly()
    fp = T.affinity.scale(fp, xfact=txt_w * 0.964, yfact=txt_h * 0.797, origin=(0, 0))
    fp = T.affinity.translate(fp, xoff=(tb[0] + tb[2]) / 2, yoff=(tb[1] + tb[3]) / 2)
    red = T.extrude(cp, 0, T.LETTER_H)
    white = T.extrude(dp + yp, 0, T.LETTER_H)
    black = T.extrude([fp], T.LETTER_H - T.FRAME_H, T.LETTER_H)
    slug = f"{r:02d}_{country.lower().replace(' ', '_')}_{city.lower().replace(' ', '_')}"
    for mesh, suffix in [(red, "red"), (white, "white"), (black, "black")]:
        if mesh is not None:
            mesh.export(OUT / f"{slug}_{suffix}.stl")
    trimesh.util.concatenate([m for m in (red, white, black) if m is not None]).export(
        OUT / f"{slug}_combined.stl")
    T.preview([(cp, T.RED), (dp + yp, T.WHITE)], OUT / f"{r:02d}_preview.png",
              f"R{r} {country} / {city} / {dk}  (C={C:.2f})")
    return r, country, dk, round(C, 2), round(txt_w + 2 * T.MARGIN, 2), round(txt_h + 2 * T.MARGIN, 2)


def main():
    rows = [build_tile(ev) for ev in CAL["events"]]
    for r, country, dk, C, w, h in rows:
        print(f"R{r:02d} {country:14s} {dk:13s} C={C:5.2f} tile={w:6.2f}x{h:5.2f}")
    json.dump(rows, open(OUT / "results.json", "w"))
    print(f"done {len(rows)} tiles -> {OUT}")


if __name__ == "__main__":
    main()
