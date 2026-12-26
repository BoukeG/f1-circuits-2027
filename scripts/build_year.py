#!/usr/bin/env python3
"""Generate the "2027" year plate in the REAL Formula1 Display Black font.

The original board year ("2024") is the Formula1 Display BLACK weight: flat-top
angular "2", slashed zero, ultra-heavy strokes, angular "7". Earlier versions
approximated it by de-italicizing + thickening the date line's LIGHT ITALIC digits
-- the wrong skeleton (soft rounded terminals, wrong proportions), never bold
enough however far it was dilated. Now we render the actual Black-font glyph
outlines (fontTools), which match the original's letterforms AND weight. The
Black font's zero is already slashed, so no synthetic slash is added.

Cap-height 60 mm (~246 mm wide), 5 mm thick, flat z=0, watertight, 4 separate
digits (AMS red). Exports the three unique digits (2,0,7) + combined "2027".

Font: Formula1 Display Black (c) Marc Rouault / W+K -- PROPRIETARY, not bundled.
Supply it locally via F1_YEAR_FONT or the default path below. Only the generated
STLs/preview are committed (personal print).

Usage: python scripts/build_year.py
"""
import os
import math
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import tile_text as T

OUT = T.ROOT / "out" / "tiles2027"
OUT.mkdir(parents=True, exist_ok=True)
CAP = 60.0
TH = 3.2               # mm, digit thickness (original digits are 3.2 mm high)
SPACING = 0.10 * CAP   # gap between digits
# Black base bar behind the LEVEL digits, tying them into one solid. The original
# "2024" bar was slanted -11.47deg, but its average height is the digit vertical
# centre -- so the horizontal version is a straight level bar centred on the digit
# band. Same 24 mm thickness as the original; length spans the 2027 width. Sits at
# the BACK (z 0..2); the 3.2 mm digits rise 3 mm above it so they "float" on it.
BASE_ANGLE = 0.0       # deg, horizontal (level bar behind the digits)
BASE_W = 24.0          # mm, bar thickness (original bar thickness)
BASE_TH = 2.0          # mm, base thickness in Z (original base was 2 mm)
RECESS = 0.2           # mm, pocket DEPTH cut into the base top; digits glue into it
CLEARANCE = 0.1        # mm, pocket made this much WIDER than the digit (glue room, not snug)
FONT_PATH = os.environ.get(
    "F1_YEAR_FONT", "/root/projects/f1-circuits/fonts/Formula1-Display-Black.otf")


class _FlattenPen(BasePen):
    """Record a glyph outline, flattening bezier segments to polylines."""

    def __init__(self, glyphSet, n=14):
        super().__init__(glyphSet)
        self.contours = []
        self._cur = []
        self._n = n

    def _moveTo(self, p):
        self._cur = [p]

    def _lineTo(self, p):
        self._cur.append(p)

    def _curveToOne(self, b1, b2, p):
        p0 = self._getCurrentPoint()
        for i in range(1, self._n + 1):
            t = i / self._n
            m = 1 - t
            self._cur.append((
                m**3 * p0[0] + 3 * m**2 * t * b1[0] + 3 * m * t**2 * b2[0] + t**3 * p[0],
                m**3 * p0[1] + 3 * m**2 * t * b1[1] + 3 * m * t**2 * b2[1] + t**3 * p[1]))

    def _qCurveToOne(self, b1, p):
        p0 = self._getCurrentPoint()
        for i in range(1, self._n + 1):
            t = i / self._n
            m = 1 - t
            self._cur.append((
                m**2 * p0[0] + 2 * m * t * b1[0] + t**2 * p[0],
                m**2 * p0[1] + 2 * m * t * b1[1] + t**2 * p[1]))

    def _closePath(self):
        if len(self._cur) >= 3:
            self.contours.append(self._cur)
        self._cur = []

    def _endPath(self):
        self._closePath()


def glyph_poly(gs, gname):
    """Glyph outline -> shapely geom. Nesting depth decides fill (even) vs hole
    (odd), so a slashed zero (oval / counter / slash) resolves correctly."""
    pen = _FlattenPen(gs)
    gs[gname].draw(pen)
    polys = [Polygon(c) for c in pen.contours if len(c) >= 3]
    polys = [p.buffer(0) for p in polys if p.area > 1e-6]
    polys = [p for p in polys if not p.is_empty and p.area > 1e-6]
    if not polys:
        return None
    fills, holes = [], []
    for p in polys:
        rp = p.representative_point()
        depth = sum(1 for q in polys if q is not p and q.contains(rp))
        (holes if depth % 2 else fills).append(p)
    geom = unary_union(fills)
    if holes:
        geom = geom.difference(unary_union(holes))
    return geom


def year_word(text="2027"):
    font = TTFont(FONT_PATH)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    cap_units = getattr(font["OS/2"], "sCapHeight", 0) or 750
    sc = CAP / cap_units
    x = 0.0
    placed = []
    for ch in text:
        gn = cmap[ord(ch)]
        g = glyph_poly(gs, gn)
        g = affinity.scale(g, xfact=sc, yfact=sc, origin=(0, 0))
        b = g.bounds
        g = affinity.translate(g, xoff=x - b[0], yoff=-b[1])
        placed.append(g)
        x += gs[gn].width * sc + SPACING
    bh = T.line_bbox(placed)
    f = CAP / (bh[3] - bh[1])           # normalize to exact cap-height
    return [affinity.scale(p, xfact=f, yfact=f, origin=(0, 0)) for p in placed]


def make_base(placed):
    """Horizontal black bar behind the level digits (original base, de-slanted).

    A straight level bar of thickness BASE_W centred on the digit band, spanning
    the year width, overlapping every digit and tying them into one solid. (The
    original bar was slanted -11.47deg about this same centre; BASE_ANGLE=0 makes
    it horizontal.)"""
    b = T.line_bbox(placed)
    # Bar runs from halfway through the FIRST digit to halfway through the LAST
    # (like the original), not the full outer width of the year.
    b0, b1 = placed[0].bounds, placed[-1].bounds
    x_start = (b0[0] + b0[2]) / 2          # centre of first digit
    x_end = (b1[0] + b1[2]) / 2            # centre of last digit
    cx, cy = (x_start + x_end) / 2, (b[1] + b[3]) / 2
    th = math.radians(BASE_ANGLE)
    length = (x_end - x_start) / math.cos(th)
    box = Polygon([(-length / 2, -BASE_W / 2), (length / 2, -BASE_W / 2),
                   (length / 2, BASE_W / 2), (-length / 2, BASE_W / 2)])
    bar = affinity.rotate(box, BASE_ANGLE, origin=(0, 0))
    return affinity.translate(bar, xoff=cx, yoff=cy)


def main():
    placed = year_word("2027")
    base = make_base(placed)
    for idx, ch in [(0, "2"), (1, "0"), (3, "7")]:
        T.extrude([placed[idx]], 0, TH).export(OUT / f"year_2027_digit_{ch}.stl")
    red = T.extrude(placed, 0, TH)                 # digits, flat bottom for printing
    bar = T.extrude([base], 0, BASE_TH)            # full 2 mm bar
    # 0.2 mm-deep recess in the base top, 0.1 mm WIDER than the digit (glue room)
    pocket_fp = unary_union([p.intersection(base) for p in placed])
    pocket_fp = pocket_fp.buffer(CLEARANCE).intersection(base)
    pocket = T.extrude([pocket_fp], BASE_TH - RECESS, BASE_TH)
    blk = trimesh.boolean.difference([bar, pocket])
    red.export(OUT / "year_2027_red.stl")
    blk.export(OUT / "year_2027_black_base.stl")
    # assembled: digits seated 0.2 mm into the recess (glued), tops at 5.0 mm
    seated = red.copy()
    seated.apply_translation([0, 0, BASE_TH - RECESS])
    comb = trimesh.boolean.union([blk, seated])
    comb.export(OUT / "year_2027_combined.stl")
    b = T.line_bbox(placed)
    bb = base.bounds
    print(f"YEAR 2027: cap={CAP} width={b[2]-b[0]:.2f} height={b[3]-b[1]:.2f} "
          f"thick={TH} font=Formula1-Display-Black")
    print(f"BASE: angle={BASE_ANGLE}deg width={BASE_W}mm thick(Z)={BASE_TH}mm "
          f"len={math.hypot(bb[2]-bb[0], bb[3]-bb[1]):.1f}mm "
          f"bbox=({bb[2]-bb[0]:.1f} x {bb[3]-bb[1]:.1f})")
    print(f"COMBINED: bodies={len(comb.split())} watertight={comb.is_watertight} "
          f"z={comb.bounds[0][2]:.2f}..{comb.bounds[1][2]:.2f}")
    # per-digit overlap with the bar (must all be > 0 to be tied together)
    for idx, ch in enumerate("2027"):
        ov = placed[idx].intersection(base).area
        print(f"  digit '{ch}' base overlap = {ov:.1f} mm^2")
    T.preview([([base], T.BLACK), (placed, T.RED)], OUT / "year_2027_preview.png",
              "2027 - Formula1 Display Black on horizontal black base (24mm bar, centred)",
              bg="#3d3d3d", figsize=(10, 4))
    print("saved year_2027_preview.png")


if __name__ == "__main__":
    main()