import json, glob, os
import numpy as np, trimesh
import sys
sys.path.insert(0, "src")
import circuits2027 as c27

cal = json.load(open("out/calendar_2027.json"))
events = {e["round"]: e for e in cal["events"]}
rows = []
for r in c27.REGISTRY:
    NN, slug = r["round"], r["slug"]
    st = json.load(open(f"out/stats/{NN:02d}_{slug}.json"))
    path = f"out/{NN:02d}_{slug}_track.stl"
    m = trimesh.load(path)  # default process=True merges STL vertices (as slicers do)
    ex, ey, ez = m.extents
    ok_fit = ex <= 150.01 and ey <= 95.01
    ok_wt = bool(m.is_watertight) and m.body_count == 1
    ok_flat = abs(float(m.vertices[:, 2].min())) < 1e-6
    assert ok_fit and ok_wt and ok_flat, f"{slug} FAIL fit={ok_fit} wt={ok_wt} flat={ok_flat}"
    # refresh calendar event
    e = events[NN]
    e["scale"] = st["scale"]
    e["footprint_mm"] = st["footprint_mm"]
    e["height_mm"] = st["height_mm"]
    e["orientation"] = "official-f1-map"
    e["official_rot_deg"] = st["official_rot_deg"]
    e["official_reflect"] = st["official_reflect"]
    e.pop("stl_tapered", None)
    e.pop("tight_section_note", None)
    extra = ""
    if slug == "suzuka":
        import build_official as bo
        M, hh, s_off, k, rot, o, centroid = bo.official_fit(slug)
        _, pt, up, lo = bo.suzuka_lift(M, hh.copy())
        loc, _, _ = m.ray.intersects_location(np.array([[pt[0], pt[1], 50.]]), np.array([[0, 0, -1.]]))
        zs = np.sort(loc[:, 2])[::-1]
        gap = float(zs[0] - zs[1]) if len(zs) >= 2 else 0.0
        assert gap > 1.0, f"Suzuka crossing clearance too small: {gap}"
        extra = f" crossing top-z {zs[0]:.2f}/{zs[1]:.2f} gap={gap:.2f}mm"
    rows.append((NN, slug, ex, ey, ez, st["scale"], st["horizontal_edge_fraction_pct"], extra))

json.dump(cal, open("out/calendar_2027.json", "w"), indent=2)
print(f"{'R':>2} {'slug':14s} {'X':>7} {'Y':>6} {'Z':>6} {'scale':>9} {'horiz':>6}")
for NN, slug, ex, ey, ez, sc, h, extra in rows:
    print(f"{NN:2d} {slug:14s} {ex:7.2f} {ey:6.2f} {ez:6.2f} {sc:>9} {h:5.1f}%{extra}")
print(f"\nAUDIT PASS: {len(rows)}/24 fit<=150x95, watertight, 1 body, flat z=0")
print("tapered fields removed:", all("stl_tapered" not in e for e in cal["events"]))
print("STL count in out/:", len(glob.glob("out/*.stl")))
