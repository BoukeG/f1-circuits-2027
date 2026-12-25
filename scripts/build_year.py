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
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import tile_text as T

OUT = T.ROOT / "out" / "tiles2027"
OUT.mkdir(parents=True, exist_ok=True)
CAP = 60.0
TH = 5.0
SPACING = 0.10 * CAP   # gap between digits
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


def main():
    placed = year_word("2027")
    for idx, ch in [(0, "2"), (1, "0"), (3, "7")]:
        T.extrude([placed[idx]], 0, TH).export(OUT / f"year_2027_digit_{ch}.stl")
    T.extrude(placed, 0, TH).export(OUT / "year_2027_combined.stl")
    b = T.line_bbox(placed)
    print(f"YEAR 2027: cap={CAP} width={b[2]-b[0]:.2f} height={b[3]-b[1]:.2f} "
          f"aspect={(b[2]-b[0])/(b[3]-b[1]):.2f} thick={TH} font=Formula1-Display-Black")
    T.preview([(placed, T.RED)], OUT / "year_2027_preview.png",
              "2027 year plate - Formula1 Display Black (real font), slashed zero, cap 60mm",
              bg="#111111", figsize=(10, 3))
    print("saved year_2027_preview.png")


if __name__ == "__main__":
    main()