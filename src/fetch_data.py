"""Stage 1+2: centerline (bacinger GeoJSON) + SRTM DEM (AWS Terrarium tiles).
Saves data/<name>_centerline.npz (UTM coords, 1 m resample) and
data/<name>_dem.npz (local UTM grid, ~10 m spacing, bbox + 1 km margin).
"""
import io, json, math, sys
import numpy as np
import requests
from pyproj import Transformer
from PIL import Image
from scipy.interpolate import splprep, splev
import circuits2027 as c27

CIRCUITS = c27.CIRCUITS  # all 24 rounds of 2027 (slug -> file/utm/south)
Z = 13  # terrarium zoom (~3-5 km/tile)

def fetch_centerline(name, cfg):
    url = f"https://raw.githubusercontent.com/bacinger/f1-circuits/master/circuits/{cfg['file']}"
    r = requests.get(url, timeout=30); r.raise_for_status()
    gj = r.json()
    # collect all LineString coords (circuit file = one track)
    lines = []
    for feat in gj.get("features", [gj]):
        g = feat.get("geometry", feat)
        if g["type"] == "LineString":
            lines.append(np.array(g["coordinates"]))
        elif g["type"] == "MultiLineString":
            lines.extend(np.array(c) for c in g["coordinates"])
    assert lines, f"no linestring in {name}"
    lonlat = max(lines, key=len)  # longest = main circuit
    tr = Transformer.from_crs("EPSG:4326", c27.epsg(name), always_xy=True)
    x, y = tr.transform(lonlat[:, 0], lonlat[:, 1])
    pts = np.column_stack([x, y])
    # close the loop if open
    if np.linalg.norm(pts[0] - pts[-1]) > 1.0:
        pts = np.vstack([pts, pts[0]])
    # resample ~1 m by cumulative distance
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = int(d[-1])
    tck, _ = splprep(pts.T, s=0, per=True)
    u = np.linspace(0, 1, n)
    xs, ys = splev(u, tck)
    cl = np.column_stack([xs, ys])
    np.savez(f"data/{name}_centerline.npz", xy=cl, utm_zone=cfg["utm"], length_m=d[-1])
    return cl, tr

def tile_bounds(x, y, z):
    n = 2 ** z
    lon0 = x / n * 360 - 180; lon1 = (x + 1) / n * 360 - 180
    lat1 = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    lat0 = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 1) / n))))
    return lon0, lat0, lon1, lat1

def fetch_dem(name, cl, tr):
    inv = Transformer.from_crs(c27.epsg(name), "EPSG:4326", always_xy=True)
    xmin, ymin = cl.min(axis=0); xmax, ymax = cl.max(axis=0)
    # bbox + 1 km margin in UTM -> lonlat corners
    lons, lats = inv.transform([xmin - 1000, xmax + 1000], [ymin - 1000, ymax + 1000])
    lonmin, lonmax = min(lons), max(lons); latmin, latmax = min(lats), max(lats)
    n = 2 ** Z
    tx0 = int((lonmin + 180) / 360 * n); tx1 = int((lonmax + 180) / 360 * n)
    ty0 = int((1 - math.log(math.tan(math.radians(latmax)) + 1 / math.cos(math.radians(latmax))) / math.pi) / 2 * n)
    ty1 = int((1 - math.log(math.tan(math.radians(latmin)) + 1 / math.cos(math.radians(latmin))) / math.pi) / 2 * n)
    tiles = {}
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png"
            r = requests.get(url, timeout=60); r.raise_for_status()
            a = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"), dtype=np.float64)
            tiles[(tx, ty)] = (a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256) - 32768
            print(f"  tile {Z}/{tx}/{ty} ok")
    def elev_lonlat(lon, lat):
        lon = np.atleast_1d(lon); lat = np.atleast_1d(lat)
        fx = (lon + 180) / 360 * n
        fy = (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / np.pi) / 2 * n
        tx = np.floor(fx).astype(int); ty = np.floor(fy).astype(int)
        px = (fx - tx) * 256; py = (fy - ty) * 256
        out = np.empty(len(lon))
        for key in np.unique(np.column_stack([tx, ty]), axis=0):
            m = (tx == key[0]) & (ty == key[1])
            t = tiles[tuple(key)]
            x0 = np.clip(px[m].astype(int), 0, 255); y0 = np.clip(py[m].astype(int), 0, 255)
            x1 = np.minimum(x0 + 1, 255); y1 = np.minimum(y0 + 1, 255)
            wx = px[m] - x0; wy = py[m] - y0
            out[m] = (t[y0, x0] * (1 - wx) * (1 - wy) + t[y0, x1] * wx * (1 - wy)
                      + t[y1, x0] * (1 - wx) * wy + t[y1, x1] * wx * wy)
        return out
    # local UTM grid ~10 m
    gx = np.arange(xmin - 1000, xmax + 1000, 10.0)
    gy = np.arange(ymin - 1000, ymax + 1000, 10.0)
    GX, GY = np.meshgrid(gx, gy)
    lo, la = inv.transform(GX.ravel(), GY.ravel())
    zz = elev_lonlat(lo, la).reshape(GX.shape)
    np.savez(f"data/{name}_dem.npz", x=gx, y=gy, z=zz, utm_zone=CIRCUITS[name]["utm"])
    # centerline heights
    clo, cla = inv.transform(cl[:, 0], cl[:, 1])
    ch = elev_lonlat(clo, cla)
    np.savez(f"data/{name}_profile.npz", h=ch)
    return zz

if __name__ == "__main__":
    for name, cfg in CIRCUITS.items():
        print(f"[{name}] centerline...")
        cl, tr = fetch_centerline(name, cfg)
        bb = cl.max(axis=0) - cl.min(axis=0)
        print(f"  {len(cl)} pts, length {np.linalg.norm(np.diff(cl,axis=0),axis=1).sum():.0f} m, bbox {bb[0]:.0f} x {bb[1]:.0f} m")
        print(f"[{name}] DEM...")
        zz = fetch_dem(name, cl, tr)
        print(f"  DEM relief raw: {zz.max()-zz.min():.1f} m, range {zz.min():.0f}..{zz.max():.0f} m")
