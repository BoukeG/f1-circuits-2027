"""Shared helpers for the 2027 calendar label tiles + year plate.

Self-contained: uses data/glyphlib.json (real F1 Display rounded glyph outlines
extracted from RaKa3D's MakerWorld 3MF), data/frame.json (black connector frame)
and data/font_metrics.json (F1 Bold advance widths / bboxes). No proprietary font
binary and no source 3MF are required to regenerate the STLs.

Glyph outlines are derived from RaKa3D's CC BY-NC model -- personal use only.
"""
from pathlib import Path
import json
import numpy as np
import trimesh
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry import Polygon, box

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
GL = json.load(open(DATA / "glyphlib.json"))
ROLE_LIB = json.load(open(DATA / "glyphlib_roles.json"))  # per-line-style glyphs
FRAME = json.load(open(DATA / "frame.json"))
METRICS = json.load(open(DATA / "font_metrics.json"))["glyphs"]

RED = "#F72323"      # country line   (filament 1)
WHITE = "#FFFFFF"    # date + city    (filament 4)
BLACK = "#000000"    # connector frame(filament 3)

WIDTH_TARGET = 79.0  # country name fit width (mm)
CAP_MAX = 12.0       # country cap-height clamp (mm)
MARGIN = 0.2         # tile side margin (mm)
LETTER_H = 5.0       # letter thickness (mm)
FRAME_H = 1.0        # black frame thickness (mm)
COUNTRY_RATIO = 1.43 # country_cap / date_cap
CITY_RATIO = 0.74    # city_cap / country_cap
TILE_SCALE = 0.90    # overall size trim (Bouke: "a bit too big in total")
WIN_W = 80.0         # tile must fit this window (mm)
WIN_H = 35.0
BAND_W_FRAC = 0.18   # black ladder bar width as fraction of country cap
BAND_MIN = 1.2       # min bar width (mm) so small tiles stay sturdy
BAND_INSET = 1.0     # inset vertical posts this far from the text edge (mm);
                     # must stay below the narrowest first/last letter (~1.66 mm)
                     # so the posts still touch them

# 2027 display names (match the original board's naming conventions)
DISP = {1: ("BAHRAIN", "SAKHIR"), 2: ("SAUDI ARABIA", "JEDDAH"), 3: ("AUSTRALIA", "MELBOURNE"),
        4: ("JAPAN", "SUZUKA"), 5: ("CHINA", "SHANGHAI"), 6: ("USA", "MIAMI"), 7: ("CANADA", "MONTREAL"),
        8: ("MONACO", "MONACO"), 9: ("PORTUGAL", "PORTIMAO"), 10: ("UNITED KINGDOM", "SILVERSTONE"),
        11: ("AUSTRIA", "SPIELBERG"), 12: ("BELGIUM", "SPA"), 13: ("HUNGARY", "BUDAPEST"), 14: ("ITALY", "MONZA"),
        15: ("SPAIN", "MADRID"), 16: ("AZERBAIJAN", "BAKU"), 17: ("TURKEY", "ISTANBUL"), 18: ("SINGAPORE", "SINGAPORE"),
        19: ("USA", "AUSTIN"), 20: ("MEXICO", "MEXICO CITY"), 21: ("BRAZIL", "SAO PAULO"), 22: ("USA", "LAS VEGAS"),
        23: ("QATAR", "LUSAIL"), 24: ("ABU DHABI", "YAS MARINA")}
MON = {1: "JAN", 2: "FEB", 3: "MAR", 4: "APR", 5: "MAY", 6: "JUN",
       7: "JUL", 8: "AUG", 9: "SEP", 10: "OCT", 11: "NOV", 12: "DEC"}


def datestr(start, end):
    sm, sd = int(start[5:7]), int(start[8:10])
    em, ed = int(end[5:7]), int(end[8:10])
    if sm == em:
        return f"{sd:02d}-{ed:02d} {MON[sm]}"
    return f"{sd:02d} {MON[sm]}-{ed:02d} {MON[em]}"


def real_poly(ch, cap, role="country"):
    lib = ROLE_LIB.get(role, {})
    if ch not in lib:                       # fallback: any role that has the glyph
        for r in ("country", "city", "date"):
            if ch in ROLE_LIB.get(r, {}):
                lib = ROLE_LIB[r]
                break
    p = unary_union([Polygon(g["ext"], g["holes"]) for g in lib[ch]])
    return affinity.scale(p, xfact=cap, yfact=cap, origin=(0, 0))


def frame_poly():
    return unary_union([Polygon(g["ext"], g["holes"]) for g in FRAME])


def make_band(cp, dp, yp, C):
    """Thin black stepped ladder linking the three text lines, like the original.

    Each line's horizontal rail stops HALFWAY through that line's LAST letter (not
    the full line width); at that point a vertical post runs up/down to the next
    rail. The posts span ONLY between the rails they tie -- they do not extend above
    the top rail or below the bottom rail (no grid where there is no text). The left
    post is inset BAND_INSET from the left edge so it still touches the first letters
    (the date "1" via its stem/base). Returns a LIST of simple rectangles (each
    extrudes watertight); the bars overlap so they print as one connected band at
    z = LETTER_H-FRAME_H..LETTER_H.
    """
    xmin, ymin, xmax, ymax = line_bbox(cp + dp + yp)
    bw = max(BAND_MIN, BAND_W_FRAC * C)
    lines = (dp, cp, yp)                       # date (top), country, city (bottom)
    bb = [line_bbox(L) for L in lines]
    cy = [(b[1] + b[3]) / 2 for b in bb]
    hx = [(L[-1].bounds[0] + L[-1].bounds[2]) / 2 for L in lines]  # halfway last letter
    lx = xmin + BAND_INSET
    ov = bw / 2   # overlap posts past the rail edges so no faces coincide between
                  # separate solids (coincident faces go non-manifold on STL merge)
    # left post: top rail .. bottom rail only (no extension above/below the letters)
    parts = [box(lx, cy[0] - bw / 2 - ov, lx + bw, cy[2] + bw / 2 + ov)]
    for i, c in enumerate(cy):
        # rail stops halfway through this line's last letter
        rail = box(lx, c - bw / 2, hx[i], c + bw / 2)
        # vertical post at the rail end (RIGHT edge at the halfway point so the black
        # stops exactly halfway through the last letter). It runs up/down ONLY toward
        # an adjacent rail that actually reaches this x (i.e. is at least as wide) --
        # so a post never hangs in empty space beside a shorter line. The wider rail
        # simply ends behind its own last letter (no hanging post).
        top = c - bw / 2
        bot = c + bw / 2
        if i > 0 and hx[i - 1] >= hx[i]:
            top = cy[i - 1] - bw / 2 - ov
        if i < 2 and hx[i + 1] >= hx[i]:
            bot = cy[i + 1] + bw / 2 + ov
        post = box(hx[i] - bw, top, hx[i], bot)
        # union rail+post into ONE T-shaped solid (no enclosed hole). Separate boxes
        # whose faces coincide go non-manifold once the STL merges vertices; a single
        # unioned polygon extrudes watertight. The left post overlaps each rail's left
        # end mid-section (rail continues past it), which stays watertight.
        parts.append(unary_union([rail, post]))
    return parts


def layout_line(text, cap, role="country"):
    """Lay out real rounded glyphs left-to-right using F1 Bold advances.

    role selects the per-line glyph style: 'country' (bold upright),
    'date' (light italic), 'city' (medium upright). Returns shapely
    (Multi)Polygons, baseline at y=0, starting x=0; each real glyph is
    bbox-centre aligned to where the F1 Bold glyph sits (spacing/kerning).
    """
    x = 0.0
    out = []
    for ch in text:
        m = METRICS[ch]
        if ch == " ":
            x += m["adv_norm"] * cap
            continue
        fb = [v * cap for v in m["bbox_norm"]]
        fb = [fb[0] + x, fb[1], fb[2] + x, fb[3]]
        rp = real_poly(ch, cap, role)
        rb = rp.bounds
        dx = (fb[0] + fb[2]) / 2 - (rb[0] + rb[2]) / 2
        dy = (fb[1] + fb[3]) / 2 - (rb[1] + rb[3]) / 2
        out.append(affinity.translate(rp, xoff=dx, yoff=dy))
        x += m["adv_norm"] * cap
    return out


def line_bbox(polys):
    return unary_union(polys).bounds


def place_line(polys, left_x, center_y):
    b = line_bbox(polys)
    dx = left_x - b[0]
    dy = center_y - (b[1] + b[3]) / 2
    return [affinity.translate(p, xoff=dx, yoff=dy) for p in polys]


def extrude(polys, z0, z1):
    ms = []
    for p in polys:
        for g in ([p] if p.geom_type == "Polygon" else list(p.geoms)):
            if g.area < 1e-4:
                continue
            m = trimesh.creation.extrude_polygon(g, height=z1 - z0)
            m.apply_translation([0, 0, z0])
            ms.append(m)
    return trimesh.util.concatenate(ms) if ms else None


def slash_zero(zero, cap):
    """Add a contained diagonal slash (lower-left -> upper-right) to a zero."""
    import math
    holes = list(zero.interiors)
    if not holes:
        return zero
    hb = holes[0].bounds
    cx, cy = (hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2
    hw, hh = (hb[2] - hb[0]) / 2, (hb[3] - hb[1]) / 2
    width = cap * 0.16
    length = math.hypot(hw, hh) * 2.2
    bar = Polygon([(-length / 2, -width / 2), (length / 2, -width / 2),
                   (length / 2, width / 2), (-length / 2, width / 2)])
    bar = affinity.rotate(bar, 45, origin=(0, 0))
    bar = affinity.translate(bar, xoff=cx, yoff=cy)
    bar = bar.intersection(Polygon(zero.exterior.coords))
    return zero.union(bar)


def preview(polys_by_color, path, title, bg="#2b2b2b", figsize=(8, 3)):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=figsize, facecolor=bg)
    ax.set_facecolor(bg)
    for polys, col in polys_by_color:
        for p in polys:
            for g in ([p] if p.geom_type == "Polygon" else list(p.geoms)):
                xs, ys = g.exterior.xy
                ax.fill(xs, ys, facecolor=col, edgecolor="none")
                for h in g.interiors:
                    hx, hy = h.xy
                    ax.fill(hx, hy, facecolor=bg, edgecolor="none")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, color="white", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110, facecolor=bg)
    plt.close(fig)
