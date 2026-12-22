"""Build all 24 circuits as 3D-printable track ribbons in OFFICIAL F1 map
orientation, each re-fitted to maximally fill the 150 x 95 mm window.

Technique: a structured vector ribbon (build_mesh.make_ribbon) -> 100% straight
transverse cuts, constant 4 mm width, true-scale 1x relief, watertight single
body, flat z=0 bottom, vertical walls (no supports). Each track is rotated to
its official map angle (data/official_orientation.json) and RE-SCALED to fill
150x95 (rotating an already-fitted mesh would overflow the window). Suzuka keeps
a +1.2 mm lift at its figure-8 crossing. Uniform 4 mm ribbon everywhere; there
are no tapered variants.

Run from the repo root:  python scripts/build_official.py [slug ...]
Outputs: out/NN_slug_track.stl + out/stats/NN_slug.json + out/build_results.json
"""
import sys, os, json
import numpy as np
import trimesh
from shapely.geometry import LineString
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, "src")
import build_mesh as bm
import circuits2027 as c27

RIB_W = 4.0
ENVELOPE = bm.ENVELOPE
ori = json.load(open("data/official_orientation.json"))
os.makedirs("out/stats", exist_ok=True)


def rm(d):
    t = np.radians(d); c, s = np.cos(t), np.sin(t)
    return np.array([[c, -s], [s, c]])


def official_fit(slug):
    """Return official-oriented centerline+relief maximally fitted to 150x95."""
    o = ori[slug]
    cl, interp, zmin, s, rot, fp, clp, C, hh, w = bm.condition(slug, fit=ENVELOPE, margin=0.0)
    centroid = C.mean(0)
    M = (rm(-rot) @ (C - centroid).T).T          # north-up, mm at print-fit scale s
    if o["reflect"]:
        M[:, 1] *= -1
    M = (rm(o["rot_deg"]) @ M.T).T               # official orientation, scale s
    n = len(M); w4 = np.full(n, RIB_W); zb = np.zeros(n)
    lo, hi = 0.0, 3.0
    for _ in range(30):                          # binary-search max scale k
        k = (lo + hi) / 2
        ext = bm.make_ribbon(M * k, hh * k, w4, zb).extents
        if ext[0] <= ENVELOPE[0] and ext[1] <= ENVELOPE[1]:
            lo = k
        else:
            hi = k
    k = lo
    return M * k, hh * k, s * k, k, rot, o, centroid


def finish(rib):
    rib.merge_vertices(); rib.fix_normals()
    rib.vertices[:, 2] = np.where(rib.vertices[:, 2] < 1e-6, 0.0, rib.vertices[:, 2])
    return rib


def metrics(rib):
    nz = rib.face_normals[:, 2]; top = rib.faces[nz > 0.5]
    zz = rib.vertices[top, 2]; dz = np.abs(zz - np.roll(zz, 1, axis=1))
    horiz = 100 * (dz.min(axis=1) < 1e-4).mean()
    slope = np.degrees(np.arccos(np.clip(nz[nz > 0.5], 0, 1)))
    return horiz, slope


def suzuka_lift(M, hh):
    """Detect the figure-8 crossing dynamically; lift the upper arm +1.2 mm."""
    n = len(M); idx = np.arange(n)
    tree = cKDTree(M)
    pair = None
    for i in range(n):
        d, j = tree.query(M[i], k=10)
        for dd, kk in zip(d, j):
            sep = min(abs(i - kk), n - abs(i - kk))
            if sep > 100 and dd < 0.6:
                pair = (i, int(kk)); break
        if pair:
            break
    assert pair, "Suzuka crossing not found"
    i, j = pair
    up, lo = (i, j) if hh[i] >= hh[j] else (j, i)
    pt = (M[i] + M[j]) / 2
    RAISE = 1.2; RAMP = 25.0
    need = hh[lo] + RAISE
    dist = np.linalg.norm(M - pt, axis=1)
    dup = np.abs((idx - up + n // 2) % n - n // 2)
    zone = (dist < RAMP) & (dup < 130)
    ramp = 0.5 * (1 + np.cos(np.pi * np.clip(dist[zone] / RAMP, 0, 1)))
    hh[zone] = np.maximum(hh[zone], need * ramp + hh[zone] * (1 - ramp))
    hh = gaussian_filter1d(hh, 3, mode="wrap")
    return hh, pt, up, lo


def build_one(r):
    slug = r["slug"]; NN = r["round"]
    M, hh, s_off, k, rot, o, centroid = official_fit(slug)
    n = len(M); w = np.full(n, RIB_W)
    real_mm = float(np.load(f"data/{slug}_centerline.npz")["length_m"]) * 1000
    crossing = None
    if slug == "suzuka":
        hh, pt, up, lo = suzuka_lift(M, hh)
        crossing = (pt, up, lo)
    rib = finish(bm.make_ribbon(M, hh, w, np.zeros(n)))
    horiz, slope = metrics(rib)
    model_len = float(np.linalg.norm(np.diff(M, axis=0), axis=1).sum())
    scale_ratio = real_mm / model_len
    crosses = not LineString(M).is_simple
    out = f"out/{NN:02d}_{slug}_track.stl"
    assert rib.is_watertight and rib.body_count == 1, f"{slug} not watertight single body"
    assert rib.extents[0] <= ENVELOPE[0] + 0.01 and rib.extents[1] <= ENVELOPE[1] + 0.01, f"{slug} overflow"
    rib.export(out)
    st = {
        "round": NN, "circuit": slug, "country": r["country"], "grand_prix": r["grand_prix"],
        "mode": "track-skyline-vector-ribbon", "orientation": "official-f1-map",
        "official_rot_deg": o["rot_deg"], "official_reflect": bool(o["reflect"]),
        "scale": "1:%d" % round(scale_ratio),
        "footprint_mm": [round(float(rib.extents[0]), 2), round(float(rib.extents[1]), 2)],
        "height_mm": [round(float(rib.vertices[:, 2].min()), 3), round(float(rib.vertices[:, 2].max()), 3)],
        "track_relief_mm": round(float(hh.max() - hh.min()), 3),
        "ribbon_width_mm": [RIB_W, RIB_W],
        "top_slope_deg_p50_p95_max": [round(float(x), 1) for x in np.percentile(slope, [50, 95, 100])],
        "watertight": bool(rib.is_watertight), "bodies": int(rib.body_count),
        "euler": int(rib.euler_number), "volume_cm3": round(float(rib.volume / 1000), 3),
        "triangles": len(rib.faces), "exaggeration": 1.0,
        "horizontal_edge_fraction_pct": round(float(horiz), 1),
        "self_crossing": bool(crosses), "stl": out,
        "real_length_km": round(real_mm / 1e6, 3),
    }
    if crossing:
        pt, up, lo = crossing
        loc, _, _ = rib.ray.intersects_location(np.array([[pt[0], pt[1], 50.]]), np.array([[0, 0, -1.]]))
        zs = np.sort(loc[:, 2])[::-1]
        st["crossing"] = {"upper_lift_mm": 1.2, "ramp_mm": 25.0,
                          "ray_z_levels": [round(float(z), 3) for z in zs[:4]]}
    json.dump(st, open(f"out/stats/{NN:02d}_{slug}.json", "w"), indent=2)
    print(f"[{NN:02d} {slug:14s}] 1:{round(scale_ratio):<6d} {rib.extents[0]:6.2f}x{rib.extents[1]:5.2f}x{rib.extents[2]:5.2f} "
          f"relief {hh.max()-hh.min():5.2f} horiz {horiz:5.1f}% wt {rib.is_watertight} bodies {rib.body_count} "
          f"rot {o['rot_deg']:6.1f} refl {o['reflect']}", flush=True)
    return st


if __name__ == "__main__":
    only = sys.argv[1:]
    results = []
    for r in c27.REGISTRY:
        if only and r["slug"] not in only:
            continue
        results.append(build_one(r))
    json.dump(results, open("out/build_results.json", "w"), indent=2)
    ok = sum(1 for x in results if x.get("watertight"))
    print(f"\nOFFICIAL BUILD COMPLETE: {ok}/{len(results)} watertight single-body", flush=True)
