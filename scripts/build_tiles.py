#!/usr/bin/env python3
"""Generate the 24 F1-2027 calendar date tiles (country + city + date).

Each tile is three left-aligned lines in the original's per-line styles:
  red country (bold upright), white date (light italic), white city (medium).
A thin BLACK LADDER BAND (one rail through each line + vertical posts) links all
the letters at the back, exactly like the original 3MF connector frame. Every
tile is scaled to fit an 80 x 35 mm window. Outputs to out/dates:
  - <slug>_red.stl / _white.stl / _black.stl  (per-colour, for AMS)
  - <slug>.stl                                 (combined, for a geometry check)
  - <slug>_preview.png, montage_dates.png, results.json

Usage: python scripts/build_tiles.py
"""
import json
import trimesh
import tile_text as T

OUT = T.ROOT / "out" / "dates"
OUT.mkdir(parents=True, exist_ok=True)
CAL = json.load(open(T.ROOT / "out" / "calendar_2027.json"))


def tile_polys(ev):
    """Return (cp, dp, yp, band, C, slug, dk, tb) for an event — also used by verify."""
    r = ev["round"]
    country, city = T.DISP[r]
    dk = T.datestr(ev["weekend"]["start"], ev["weekend"]["end"])
    w1 = T.line_bbox(T.layout_line(country, 1.0, role="country"))
    C0 = min(T.CAP_MAX, T.WIDTH_TARGET / (w1[2] - w1[0])) * T.TILE_SCALE
    d0, y0 = C0 / T.COUNTRY_RATIO, C0 * T.CITY_RATIO
    if r == 10:                      # original UK: long country shrinks, date/city stay readable
        d0, y0 = 6.82 * T.TILE_SCALE, 7.22 * T.TILE_SCALE

    def lay(C, d, y):
        cp = T.place_line(T.layout_line(country, C, role="country"), T.MARGIN, 0.0)
        dp = T.place_line(T.layout_line(dk, d, role="date"), T.MARGIN, 0.71 * C + d / 2)
        yp = T.place_line(T.layout_line(city, y, role="city"), T.MARGIN, -(0.75 * C + y / 2))
        return cp, dp, yp

    cp, dp, yp = lay(C0, d0, y0)
    tb = T.line_bbox(cp + dp + yp)
    fit = min(1.0, (T.WIN_W - 2 * T.MARGIN) / (tb[2] - tb[0]),
              (T.WIN_H - 2 * T.MARGIN) / (tb[3] - tb[1]))
    C, d, y = C0 * fit, d0 * fit, y0 * fit
    cp, dp, yp = lay(C, d, y)
    band = T.make_band(cp, dp, yp, C)
    tb = T.line_bbox(cp + dp + yp)
    slug = f"{r:02d}_{country.lower().replace(' ', '_')}_{city.lower().replace(' ', '_')}"
    return cp, dp, yp, band, C, slug, dk, tb


def build_tile(ev):
    cp, dp, yp, band, C, slug, dk, tb = tile_polys(ev)
    red = T.extrude(cp, 0, T.LETTER_H)
    white = T.extrude(dp + yp, 0, T.LETTER_H)
    # fuse the band's bars into ONE watertight body (the ladder cells are enclosed
    # holes; extruding the holey 2D union directly is non-manifold, but a 3D boolean
    # union of the separate bar solids handles the holes -> 1 body, like the original
    # frame). The band sits at the BACK (z 0..FRAME_H), behind the letters which rise
    # 0..LETTER_H above it — NOT on top of the letters. Guarantees one connected piece.
    black = trimesh.boolean.union(
        [T.extrude([p], 0, T.FRAME_H) for p in band])
    red.export(OUT / f"{slug}_red.stl")
    white.export(OUT / f"{slug}_white.stl")
    black.export(OUT / f"{slug}_black.stl")
    trimesh.util.concatenate([red, white, black]).export(OUT / f"{slug}.stl")
    T.preview([(band, T.BLACK), (cp, T.RED), (dp + yp, T.WHITE)],
              OUT / f"{ev['round']:02d}_preview.png",
              f"{ev['round']:02d} {T.DISP[ev['round']][0]} / {T.DISP[ev['round']][1]} / {dk}  "
              f"({tb[2]-tb[0]+2*T.MARGIN:.1f}x{tb[3]-tb[1]+2*T.MARGIN:.1f}mm)")
    return {"round": ev["round"], "country": T.DISP[ev["round"]][0], "city": T.DISP[ev["round"]][1],
            "date": dk, "country_cap": round(C, 2),
            "tile_w": round(tb[2] - tb[0] + 2 * T.MARGIN, 2),
            "tile_h": round(tb[3] - tb[1] + 2 * T.MARGIN, 2), "slug": slug}


def montage():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg
    fig, axs = plt.subplots(4, 6, figsize=(18, 10), facecolor="#0a0a0a")
    for i, ax in enumerate(axs.flat):
        ax.axis("off")
        if i < 24:
            ax.imshow(mpimg.imread(OUT / f"{i+1:02d}_preview.png"))
    fig.suptitle("F1 2027 calendar date tiles — fit 80x35mm, black ladder band links each tile",
                 color="white", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(OUT / "montage_dates.png", dpi=110, facecolor="#0a0a0a")
    plt.close(fig)


def main():
    res = sorted([build_tile(ev) for ev in CAL["events"]], key=lambda x: x["round"])
    json.dump(res, open(OUT / "results.json", "w"), indent=1)
    montage()
    over = [x["slug"] for x in res if x["tile_w"] > T.WIN_W or x["tile_h"] > T.WIN_H]
    for x in res:
        print(f"R{x['round']:02d} {x['country']:14s} {x['date']:13s} cap={x['country_cap']:5.2f} "
              f"tile={x['tile_w']}x{x['tile_h']}")
    print("OVER 80x35:", over if over else "NONE — all fit")
    print("saved montage_dates.png + results.json ->", OUT)


if __name__ == "__main__":
    main()
