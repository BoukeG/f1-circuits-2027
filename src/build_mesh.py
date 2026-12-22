"""Stages 3-5: condition DEM, scale to 150x95 tile envelope (1x relief),
build watertight heightfield + tapered ribbon (+ true-scale bridge at
self-crossings), union, export STLs + stats + preview.

TRACK_ONLY=1 (Bouke 2026-12-18): skip the terrain entirely -> "track skyline":
the ribbon top keeps its true-scale elevation, walls extend straight down to
a flat bottom at z=0. Top view = track map, side view = elevation profile.
No supports needed (vertical walls). Self-crossings would fuse in this mode
(bridge logic is terrain-mode only); Spa has none.
"""
import json, os, sys
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import median_filter, gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import LineString
import trimesh

MARGIN = 5.0          # mm terrain margin around track bbox
ENVELOPE = (150.0, 95.0)
FIT = (ENVELOPE[0] - 2 * MARGIN, ENVELOPE[1] - 2 * MARGIN)  # 140 x 85
GRID = 0.4            # mm heightfield spacing
BASE = 2.0            # mm solid base
RIB_W = float(os.environ.get("RIB_W", "4.0"))  # mm ribbon width on straights (Bouke approved 4.0, 2026-12-07)
SUF = os.environ.get("OUT_SUFFIX", "")         # output filename suffix for variants
RIB_MIN = 1.5         # mm min width at hairpins
RIB_RAISE = 0.6       # mm ribbon top above track ground line
RIB_EMBED = 0.3       # mm ribbon bottom sunk into terrain
BRIDGE_GAP = 0.3      # mm ESTIMATED true-scale clearance (trial & error)
BRIDGE_RAMP = 8.0     # mm ramp length each side of crossing

def load(name):
    cl = np.load(f"data/{name}_centerline.npz")["xy"]
    dem = np.load(f"data/{name}_dem.npz")
    return cl, dem

def best_fit(cl, fit=FIT):
    bb = cl.max(axis=0) - cl.min(axis=0)
    cands = []
    for rot in (0, 90):
        b = bb if rot == 0 else bb[::-1]
        s = min(fit[0] / b[0], fit[1] / b[1])
        cands.append((s, rot))
    s, rot = max(cands)
    return s, rot

def make_transform(cl, s, rot, margin=MARGIN):
    origin = cl.min(axis=0)
    a = cl - origin
    if rot == 90:
        b = np.column_stack([-a[:, 1], a[:, 0]])
        shift = b.min(axis=0)
    else:
        shift = np.zeros(2)
    def to_print(pts):
        a = pts - origin
        b = np.column_stack([-a[:, 1], a[:, 0]]) if rot == 90 else a
        return (b - shift) * s + margin
    def from_print(p):
        b = (p - margin) / s + shift
        a = np.column_stack([b[:, 1], -b[:, 0]]) if rot == 90 else b
        return a + origin
    return to_print, from_print

def condition(name, fit=FIT, margin=MARGIN):
    """Stages 3-4 shared by terrain tiles and track-only skyline:
    condition DEM, fit scale, smooth track ground line, taper width."""
    cl, dem = load(name)
    gx, gy, gz = dem["x"], dem["y"], dem["z"]
    # --- condition DEM: median (canopy spikes) + gentle gaussian ---
    zc = median_filter(gz, size=3)
    zc = gaussian_filter(zc, sigma=3.0)  # 30 m real ~ 2 mm print
    interp = RegularGridInterpolator((gy, gx), zc, bounds_error=False, fill_value=None)
    s, rot = best_fit(cl, fit)
    to_print, from_print = make_transform(cl, s, rot, margin)
    clp = to_print(cl)
    # --- zmin over the full model bbox grid (same grid as terrain mode) ---
    bb = clp.max(axis=0) - clp.min(axis=0)
    foot = bb + 2 * margin
    nx = int(np.ceil(foot[0] / GRID)) + 1
    ny = int(np.ceil(foot[1] / GRID)) + 1
    xs = np.linspace(0, foot[0], nx); ys = np.linspace(0, foot[1], ny)
    PX, PY = np.meshgrid(xs, ys)
    U = from_print(np.column_stack([PX.ravel(), PY.ravel()]))
    zmin = np.nanmin(interp((U[:, 1], U[:, 0])))
    # --- centerline ground line on the SMOOTHED terrain (UTM coords!) ---
    h = interp((cl[:, 1], cl[:, 0]))
    h = (h - zmin) * s
    # resample centerline to ~0.25 mm print spacing
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(clp, axis=0), axis=1))])
    n = max(int(d[-1] / 0.25), 100)
    u = np.linspace(0, d[-1], n)
    cx = np.interp(u, d, clp[:, 0]); cy = np.interp(u, d, clp[:, 1])
    hh = np.interp(u, d, h)
    hh = gaussian_filter1d(hh, sigma=8, mode="wrap")   # ~2 mm print smoothing
    C = np.column_stack([cx, cy])
    # --- curvature -> tapered width ---
    t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    dt = np.gradient(t, axis=0)
    curv = np.abs(t[:, 0] * dt[:, 1] - t[:, 1] * dt[:, 0]) / np.maximum(np.linalg.norm(t, axis=1)**3, 1e-12)
    curv = gaussian_filter1d(curv, sigma=10, mode="wrap")
    rad = 1.0 / np.maximum(curv, 1e-9)
    w = np.clip(rad, RIB_MIN, RIB_W)
    w = gaussian_filter1d(w, sigma=10, mode="wrap")
    return cl, interp, zmin, s, rot, from_print, clp, C, hh, w

def make_ribbon(C, hh, w, zb):
    """Closed ribbon band, rectangular section. zb = bottom height array
    (terrain mode: BASE+hh-RIB_EMBED; skyline mode: zeros)."""
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    nm = np.column_stack([-tg[:, 1], tg[:, 0]])
    L = C + nm * (w / 2)[:, None]; R = C - nm * (w / 2)[:, None]
    zt = BASE + hh + RIB_RAISE
    RV = []; RF = []
    m = len(C)
    for k in range(m):
        RV += [[L[k, 0], L[k, 1], zt[k]], [R[k, 0], R[k, 1], zt[k]],
               [L[k, 0], L[k, 1], zb[k]], [R[k, 0], R[k, 1], zb[k]]]
    for k in range(m):
        k2 = (k + 1) % m
        a, b = 4 * k, 4 * k2
        # top (L,R order), bottom, left wall, right wall
        RF += [[a, b, b + 1], [a, b + 1, a + 1]]          # top
        RF += [[a + 2, a + 3, b + 3], [a + 2, b + 3, b + 2]]  # bottom
        RF += [[a, a + 2, b + 2], [a, b + 2, b]]          # left wall
        RF += [[a + 1, b + 1, b + 3], [a + 1, b + 3, a + 3]]  # right wall
    ribbon = trimesh.Trimesh(vertices=np.array(RV), faces=np.array(RF), process=True)
    ribbon.merge_vertices(); ribbon.fix_normals()
    return ribbon

def build(name):
    cl, interp, zmin, s, rot, from_print, clp, C, hh, w = condition(name)
    n = len(C)
    bb = clp.max(axis=0) - clp.min(axis=0)
    foot = bb + 2 * MARGIN
    # --- heightfield grid ---
    nx = int(np.ceil(foot[0] / GRID)) + 1
    ny = int(np.ceil(foot[1] / GRID)) + 1
    xs = np.linspace(0, foot[0], nx); ys = np.linspace(0, foot[1], ny)
    PX, PY = np.meshgrid(xs, ys)
    P = np.column_stack([PX.ravel(), PY.ravel()])
    U = from_print(P)
    Z = interp((U[:, 1], U[:, 0]))
    relief = (Z - zmin) * s                      # 1x, no exaggeration
    # --- self-crossing detection (Suzuka figure-eight) ---
    crossings = []
    ls = LineString(C)
    if not ls.is_simple:
        seg = np.stack([C[:-1], C[1:]], axis=1)
        # brute-force non-adjacent segment intersection (n~2000 -> 2M pairs, vectorized chunks)
        from shapely import STRtree
        tree = STRtree([LineString(sg) for sg in seg])
        for i, sg in enumerate(seg):
            for j in tree.query(LineString(sg)):
                j = int(j)
                if abs(i - j) <= 4 or abs(i - j) >= len(seg) - 4:
                    continue
                inter = LineString(sg).intersection(LineString(seg[j]))
                if inter.is_empty or inter.geom_type != "Point":
                    continue
                crossings.append((i, j, np.array([inter.x, inter.y])))
        # dedupe crossings within 2 mm
        ded = []
        for c in crossings:
            if not any(np.linalg.norm(c[2] - d2[2]) < 2.0 for d2 in ded):
                ded.append(c)
        crossings = ded
    bridge_info = []
    for (i, j, pt) in crossings:
        # upper = segment with higher mean ground over +-30 samples window
        win = 30
        hi = np.mean(hh[np.arange(i - win, i + win) % n])
        hj = np.mean(hh[np.arange(j - win, j + win) % n])
        up, lo = (i, j) if hi >= hj else (j, i)
        h_lo = hh[lo]
        # raise upper ground line across crossing zone so deck BOTTOM clears
        # lower ribbon TOP by BRIDGE_GAP (true-scale estimate, trial & error)
        need = h_lo + RIB_RAISE + BRIDGE_GAP + RIB_EMBED
        dist = np.linalg.norm(C - pt, axis=1)
        zone = dist < BRIDGE_RAMP
        ramp = 0.5 * (1 + np.cos(np.pi * np.clip(dist[zone] / BRIDGE_RAMP, 0, 1)))
        hh[zone] = np.maximum(hh[zone], need * ramp + hh[zone] * (1 - ramp))
        bridge_info.append({"xy_mm": pt.tolist(), "upper_idx": int(up),
                            "gap_mm_estimate": BRIDGE_GAP,
                            "deck_top_above_lower_top_mm": round(float(BRIDGE_GAP + RIB_EMBED + RIB_RAISE), 3)})
    hh = gaussian_filter1d(hh, sigma=3, mode="wrap")
    # --- clamp terrain under ribbon (no canopy poke-through) ---
    tree = cKDTree(C)
    dist, idx = tree.query(P)
    ribbon_mask = dist < (w[idx] / 2 + 0.4)
    chan = BASE + hh[idx] - RIB_EMBED - 0.15   # strictly below ribbon bottom: no coplanar boolean faces
    relief_top = BASE + relief
    relief_top[ribbon_mask] = np.minimum(relief_top[ribbon_mask], chan[ribbon_mask])
    # --- heightfield mesh (top + skirt + bottom) ---
    top = np.column_stack([P, relief_top])
    V = list(top)
    F = []
    def vid(i, j): return j * nx + i
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, dd = vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)
            F += [[a, b, c], [a, c, dd]]
    # perimeter loop (CCW in xy)
    per = []
    for i in range(nx): per.append(vid(i, 0))
    for j in range(1, ny): per.append(vid(nx - 1, j))
    for i in range(nx - 2, -1, -1): per.append(vid(i, ny - 1))
    for j in range(ny - 2, 0, -1): per.append(vid(0, j))
    bot_start = len(V)
    for k in per:
        V.append([top[k, 0], top[k, 1], 0.0])
    for k in range(len(per)):
        k2 = (k + 1) % len(per)
        F += [[per[k], bot_start + k, bot_start + k2], [per[k], bot_start + k2, per[k2]]]
    cb = len(V); V.append([foot[0] / 2, foot[1] / 2, 0.0])
    for k in range(len(per)):
        k2 = (k + 1) % len(per)
        F += [[cb, bot_start + k2, bot_start + k]]
    terrain = trimesh.Trimesh(vertices=np.array(V), faces=np.array(F), process=True)
    terrain.merge_vertices(); terrain.fix_normals()
    # --- ribbon band (closed ring, rectangular section) ---
    ribbon = make_ribbon(C, hh, w, BASE + hh - RIB_EMBED)
    # --- union ---
    combined = trimesh.boolean.union([terrain, ribbon], engine="manifold")
    combined.merge_vertices(); combined.fix_normals()
    # --- exports ---
    terrain.export(f"out/{name}{SUF}_terrain.stl")
    ribbon.export(f"out/{name}{SUF}_ribbon.stl")
    combined.export(f"out/{name}{SUF}.stl")
    # --- stats ---
    slopes = []
    zz = relief_top.reshape(ny, nx)
    dx = np.gradient(zz, GRID, axis=1); dy = np.gradient(zz, GRID, axis=0)
    sl = np.degrees(np.arctan(np.hypot(dx, dy)))
    track_relief = float((hh.max() - hh.min()))
    stats = {
        "circuit": name, "scale": f"1:{1000/s:,.0f}", "rotation_deg": rot,
        "footprint_mm": [round(float(foot[0]), 2), round(float(foot[1]), 2)],
        "envelope_ok": bool(foot[0] <= ENVELOPE[0] + 1e-6 and foot[1] <= ENVELOPE[1] + 1e-6),
        "tile_relief_mm": round(float(relief.max()), 3),
        "track_relief_mm": round(track_relief, 3),
        "base_mm": BASE, "ribbon_width_mm": [RIB_MIN, RIB_W],
        "terrain_slope_deg_p50_p95_max": [round(float(np.percentile(sl, 50)), 1),
                                           round(float(np.percentile(sl, 95)), 1),
                                           round(float(sl.max()), 1)],
        "watertight": bool(combined.is_watertight),
        "volume_cm3": round(float(combined.volume) / 1000, 1),
        "triangles": len(combined.faces),
        "bridges": bridge_info,
        "exaggeration": 1.0,
    }
    json.dump(stats, open(f"out/{name}{SUF}_stats.json", "w"), indent=2)
    print(json.dumps(stats, indent=2))
    return combined, C, hh, w, foot, relief_top.reshape(ny, nx), xs, ys

def build_track(name):
    """Track-only skyline (Bouke 2026-12-18): ribbon top at true-scale
    elevation, walls straight down to flat bottom z=0. No terrain.
    Sizing (Bouke 2026-12-20): ribbon footprint maximally fills the full
    ENVELOPE (150x95), no wasted terrain margin; ribbon width stays absolute."""
    fit = ENVELOPE
    for _ in range(12):
        cl, interp, zmin, s, rot, from_print, clp, C, hh, w = condition(name, fit=fit, margin=0.0)
        ribbon = make_ribbon(C, hh, w, np.zeros(len(C)))
        ext = ribbon.extents
        factor = min(ENVELOPE[0] / ext[0], ENVELOPE[1] / ext[1])
        if factor >= 1.0:          # ribbon within envelope, maximised
            break
        fit = (fit[0] * factor, fit[1] * factor)
    assert ribbon.is_watertight and ribbon.body_count == 1, "skyline ribbon not a single watertight body"
    ribbon.export(f"out/{name}{SUF}.stl")
    # top-edge slope along arc length (ZAA window check)
    zt = BASE + hh + RIB_RAISE
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    dzds = np.gradient(zt, d)
    sl = np.degrees(np.arctan(np.abs(dzds)))
    ext = ribbon.extents
    track_relief = float(hh.max() - hh.min())
    stats = {
        "circuit": name, "mode": "track-skyline",
        "scale": f"1:{1000/s:,.0f}", "rotation_deg": rot,
        "footprint_mm": [round(float(ext[0]), 2), round(float(ext[1]), 2)],
        "envelope_ok": bool(ext[0] <= ENVELOPE[0] + 1e-6 and ext[1] <= ENVELOPE[1] + 1e-6),
        "height_mm": [round(float(ribbon.bounds[0][2]), 3), round(float(ribbon.bounds[1][2]), 3)],
        "track_relief_mm": round(track_relief, 3),
        "ribbon_width_mm": [RIB_MIN, RIB_W],
        "top_slope_deg_p50_p95_max": [round(float(np.percentile(sl, 50)), 1),
                                       round(float(np.percentile(sl, 95)), 1),
                                       round(float(sl.max()), 1)],
        "watertight": bool(ribbon.is_watertight), "bodies": int(ribbon.body_count),
        "volume_cm3": round(float(ribbon.volume) / 1000, 2),
        "triangles": len(ribbon.faces),
        "exaggeration": 1.0,
    }
    json.dump(stats, open(f"out/{name}{SUF}_stats.json", "w"), indent=2)
    print(json.dumps(stats, indent=2))
    preview_track(name, ribbon, C, hh, w)
    return ribbon

def preview(name, mesh, C, hh, w, foot, zz, xs, ys):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    nm = np.column_stack([-tg[:, 1], tg[:, 0]])
    L = C + nm * (w / 2)[:, None]; R = C - nm * (w / 2)[:, None]
    zt = BASE + hh + RIB_RAISE
    # ONE depth-sorted collection: terrain tris (shaded gray) + ribbon quads (white)
    step = 4
    X, Y = np.meshgrid(xs[::step], ys[::step])
    Zs = zz[::step, ::step]
    polys = []; colors = []
    light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
    ny2, nx2 = Zs.shape
    for j in range(ny2 - 1):
        for i in range(nx2 - 1):
            p00 = [X[j,i],Y[j,i],Zs[j,i]]; p10 = [X[j,i+1],Y[j,i+1],Zs[j,i+1]]
            p11 = [X[j+1,i+1],Y[j+1,i+1],Zs[j+1,i+1]]; p01 = [X[j+1,i],Y[j+1,i],Zs[j+1,i]]
            for tri in ([p00,p10,p11],[p00,p11,p01]):
                n = np.cross(np.array(tri[1])-tri[0], np.array(tri[2])-tri[0])
                ln = np.linalg.norm(n)
                sh = 0.35 + 0.65*max(0.0, float(np.dot(n/ln, light))) if ln>0 else 0.5
                polys.append(tri); colors.append((sh,sh,sh,1.0))
    for k in range(len(C) - 1):
        polys.append([[L[k,0],L[k,1],zt[k]],[R[k,0],R[k,1],zt[k]],
                      [R[k+1,0],R[k+1,1],zt[k+1]],[L[k+1,0],L[k+1,1],zt[k+1]]])
        colors.append((1.0,1.0,1.0,1.0))
    fig = plt.figure(figsize=(15, 6.5))
    ax = fig.add_subplot(121, projection="3d")
    pc = Poly3DCollection(polys, facecolors=colors, edgecolor="none")
    ax.add_collection3d(pc)
    ax.set_xlim(0, foot[0]); ax.set_ylim(0, foot[1]); ax.set_zlim(0, BASE+12)
    ax.set_box_aspect((foot[0], foot[1], 22))
    ax.set_title(f"{name} — terrain (gray) + track ribbon (white), {RIB_W:g} mm wide, 1x relief")
    ax.view_init(elev=38, azim=-65); ax.set_xlabel("mm"); ax.set_ylabel("mm")
    ax2 = fig.add_subplot(122)
    im = ax2.imshow(zz, origin="lower", extent=[0, foot[0], 0, foot[1]], cmap="gray")
    band = np.vstack([L, R[::-1]])
    ax2.fill(band[:, 0], band[:, 1], color="white", edgecolor="red", lw=0.4)
    ax2.set_title("top view (elevation hillshade, ribbon white/red)")
    ax2.set_aspect("equal"); ax2.set_xlim(0, foot[0]); ax2.set_ylim(0, foot[1])
    fig.colorbar(im, ax=ax2, label="mm above base", shrink=0.8)
    fig.tight_layout()
    fig.savefig(f"out/{name}{SUF}_preview.png", dpi=130)
    print(f"preview -> out/{name}{SUF}_preview.png")

def preview_track(name, ribbon, C, hh, w):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    # ONE depth-sorted collection from the actual mesh: top faces white,
    # walls shaded by normal.light, bottom dark.
    V, F = ribbon.vertices, ribbon.faces
    N = ribbon.face_normals
    light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
    polys = V[F]
    colors = []
    for n in N:
        if n[2] > 0.9:        # top skin
            colors.append((1.0, 1.0, 1.0, 1.0))
        elif n[2] < -0.9:     # bottom
            colors.append((0.25, 0.25, 0.25, 1.0))
        else:                 # walls
            sh = 0.35 + 0.65 * max(0.0, float(np.dot(n, light)))
            colors.append((sh, sh, sh, 1.0))
    ext = ribbon.extents
    fig = plt.figure(figsize=(15, 6.5))
    ax = fig.add_subplot(121, projection="3d")
    ax.add_collection3d(Poly3DCollection(polys, facecolors=colors, edgecolor="none"))
    b = ribbon.bounds
    ax.set_xlim(b[0][0], b[1][0]); ax.set_ylim(b[0][1], b[1][1]); ax.set_zlim(0, b[1][2] + 2)
    ax.set_box_aspect((ext[0], ext[1], 22))
    ax.set_title(f"{name} — track skyline, {RIB_W:g} mm wide, true-scale elevation, flat bottom")
    ax.view_init(elev=25, azim=-65); ax.set_xlabel("mm"); ax.set_ylabel("mm")
    ax2 = fig.add_subplot(122)
    tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    nm = np.column_stack([-tg[:, 1], tg[:, 0]])
    L = C + nm * (w / 2)[:, None]; R = C - nm * (w / 2)[:, None]
    band = np.vstack([L, R[::-1]])
    ax2.fill(band[:, 0], band[:, 1], color="black")
    ax2.set_title("top view (track footprint)")
    ax2.set_aspect("equal")
    ax2.set_xlim(b[0][0] - 3, b[1][0] + 3); ax2.set_ylim(b[0][1] - 3, b[1][1] + 3)
    fig.tight_layout()
    fig.savefig(f"out/{name}{SUF}_preview.png", dpi=130)
    print(f"preview -> out/{name}{SUF}_preview.png")

if __name__ == "__main__":
    track_only = os.environ.get("TRACK_ONLY") == "1"
    for name in sys.argv[1:] or ["spa"]:
        print(f"=== {name} ({'track-skyline' if track_only else 'terrain tile'}) ===")
        if track_only:
            build_track(name)
        else:
            mesh, C, hh, w, foot, zz, xs, ys = build(name)
            preview(name, mesh, C, hh, w, foot, zz, xs, ys)
