"""Compute each circuit's OFFICIAL F1 orientation by rotation-aligning our
geographic centerline to the official julesr0y/f1-circuits-svg outline.
Output: data/official_orientation.json  {slug: {rot_deg, reflect, residual, svg}}."""
import sys, os, re, json, urllib.request
import numpy as np
sys.path.insert(0, "src")
import build_mesh as bm, circuits2027 as c27
from svgpathtools import parse_path

BASE = "https://raw.githubusercontent.com/julesr0y/f1-circuits-svg/HEAD/circuits"
CACHE = "data/official_svg"; os.makedirs(CACHE, exist_ok=True)
F1 = "f1-orientation/minimal/black-outline"; MIN = "minimal/black-outline"

# slug -> list of candidate (relpath) official SVGs; first best-fit wins
CAND = {
 "bahrain":      [f"{MIN}/bahrain-3.svg", f"{MIN}/bahrain-1.svg", f"{MIN}/bahrain-2.svg"],
 "jeddah":       [f"{MIN}/jeddah-1.svg"],
 "albert_park":  [f"{F1}/melbourne-2.svg", f"{MIN}/melbourne-1.svg"],
 "suzuka":       [f"{F1}/suzuka-2.svg", f"{MIN}/suzuka-1.svg", f"{MIN}/suzuka-2.svg"],
 "shanghai":     [f"{F1}/shanghai-1.svg"],
 "miami":        [f"{F1}/miami-1.svg"],
 "montreal":     [f"{F1}/montreal-6.svg"],
 "monaco":       [f"{F1}/monaco-6.svg"],
 "portimao":     [f"{MIN}/portimao-1.svg"],
 "silverstone":  [f"{F1}/silverstone-8.svg"],
 "red_bull_ring":[f"{F1}/spielberg-3.svg"],
 "spa":          [f"{F1}/spa-francorchamps-4.svg"],
 "hungaroring":  [f"{F1}/hungaroring-3.svg"],
 "monza":        [f"{F1}/monza-7.svg"],
 "madrid":       [f"{F1}/madring-1.svg"],
 "baku":         [f"{F1}/baku-1.svg"],
 "istanbul":     [f"{MIN}/istanbul-1.svg"],
 "marina_bay":   [f"{F1}/marina-bay-4.svg"],
 "cota":         [f"{F1}/austin-1.svg"],
 "mexico_city":  [f"{F1}/mexico-city-3.svg"],
 "interlagos":   [f"{F1}/interlagos-2.svg"],
 "las_vegas":    [f"{F1}/las-vegas-1.svg"],
 "lusail":       [f"{F1}/lusail-1.svg"],
 "yas_marina":   [f"{F1}/yas-marina-2.svg"],
}

def fetch(rel):
    fn = os.path.join(CACHE, rel.replace("/", "__"))
    if not os.path.exists(fn):
        urllib.request.urlretrieve(f"{BASE}/{rel}", fn)
    return open(fn).read()

def transform_matrix(svg):
    m = re.search(r'<g[^>]*transform="([^"]+)"', svg)
    T = np.eye(3)
    if not m: return T
    for op in re.finditer(r'(translate|rotate|scale)\(([^)]+)\)', m.group(1)):
        kind, args = op.group(1), [float(x) for x in re.split(r'[ ,]+', op.group(2).strip())]
        M = np.eye(3)
        if kind == "translate": M[0,2], M[1,2] = args[0], args[1]
        elif kind == "scale":   M[0,0], M[1,1] = args[0], args[1] if len(args)>1 else args[0]
        elif kind == "rotate":
            a = np.radians(args[0]); c, s = np.cos(a), np.sin(a)
            M[:2,:2] = [[c,-s],[s,c]]
            if len(args) == 3:
                cx, cy = args[1], args[2]
                M = np.array([[1,0,cx],[0,1,cy],[0,0,1]]) @ M @ np.array([[1,0,-cx],[0,1,-cy],[0,0,1]])
        T = T @ M
    return T

def official_points(svg, n=2000):
    d = re.search(r'<path[^>]*\bd="([^"]+)"', svg).group(1)
    path = parse_path(d)
    pts = []
    for seg in path:
        L = seg.length()
        k = max(2, int(n * L / path.length()))
        pts += [seg.point(t) for t in np.linspace(0, 1, k)]
    P = np.array([[p.real, p.imag] for p in pts])
    T = transform_matrix(svg)
    P = (T[:2,:2] @ P.T).T + T[:2,2]
    P[:,1] *= -1                      # SVG y-down -> y-up
    return P

def resample_closed(P, N):
    P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, cum[-1], N, endpoint=False)
    return np.stack([np.interp(t, cum, P[:,0]), np.interp(t, cum, P[:,1])], axis=1)

def norm(P):
    P = P - P.mean(0)
    return P / np.sqrt((P**2).sum(1).mean())

def align(M, O, N=360):
    M = norm(resample_closed(M, N)); O0 = norm(resample_closed(O, N))
    best = (1e9, 0, False)
    for reflect in (False, True):
        Ob = O0.copy()
        if reflect: Ob[:,1] *= -1
        for direction in (1, -1):
            Od = Ob[::direction]
            for s in range(N):
                Os = np.roll(Od, s, axis=0)
                H = M.T @ Os
                U, _, Vt = np.linalg.svd(H)
                R = Vt.T @ U.T
                if np.linalg.det(R) < 0: Vt[-1] *= -1; R = Vt.T @ U.T
                res = np.sqrt(((M @ R.T - Os)**2).sum(1).mean())
                if res < best[0]:
                    best = (res, np.degrees(np.arctan2(R[1,0], R[0,0])), reflect)
    return best

def main():
    out = {}
    for r in c27.REGISTRY:
        slug = r["slug"]
        if slug == "suzuka":
            # Official Suzuka map = geographic north-up MIRRORED (verified vs Wikipedia
            # map: main straight bottom, SW-NE "/" crossover, first-sector loop lower-left).
            # 2-subpath figure-8 breaks single-loop Procrustes; set explicitly.
            out[slug] = {"rot_deg": 0.0, "reflect": True, "residual": 0.0,
                         "svg": "f1-orientation/minimal/black-outline/suzuka-2.svg"}
            print(f"R{r['round']:02d} {slug:14s} rot=   0.00 refl=True  (official = north-up mirrored)")
            continue
        _,_,_,_,rot,_,_,C,_,_ = bm.condition(slug, fit=bm.ENVELOPE, margin=0.0)
        t = np.radians(-rot); c,s = np.cos(t), np.sin(t)
        M = (np.array([[c,-s],[s,c]]) @ C.T).T        # geographic north-up centerline
        best = (1e9, 0, False, None)
        for rel in CAND[slug]:
            try:
                O = official_points(fetch(rel))
                res, ang, refl = align(M, O)
                if res < best[0]: best = (res, ang, refl, rel)
            except Exception as e:
                print(f"  {slug} {rel} ERR {e}")
        res, ang, refl, rel = best
        out[slug] = {"rot_deg": round(float(ang),2), "reflect": bool(refl),
                     "residual": round(float(res),4), "svg": rel}
        print(f"R{r['round']:02d} {slug:14s} rot={ang:7.2f} refl={refl} res={res:.4f}  {rel.split('/')[-1]}")
    json.dump(out, open("data/official_orientation.json", "w"), indent=2)
    print("saved data/official_orientation.json")

if __name__ == "__main__":
    main()