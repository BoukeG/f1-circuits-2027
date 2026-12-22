"""Overview in OFFICIAL F1 orientation: 6 rows x 4 cols, R01..R24 row-major,
names above each track, thin cell grid. Rotation per data/official_orientation.json."""
import sys, json
import numpy as np
sys.path.insert(0, "src")
import build_mesh as bm, circuits2027 as c27
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle

cal = json.load(open("out/calendar_2027.json"))
ori = json.load(open("data/official_orientation.json"))
slug_by_round = {r["round"]: r["slug"] for r in c27.REGISTRY}
def rotmat(d):
    t = np.radians(d); c, s = np.cos(t), np.sin(t); return np.array([[c,-s],[s,c]])

fig, axes = plt.subplots(6, 4, figsize=(16, 23))
fig.patch.set_facecolor("#0d0d0d")
fig.suptitle("F1 2027 — 24 circuits · calendar order · official track orientation",
             color="w", fontsize=20, y=0.995)
for i, e in enumerate(cal["events"]):
    NN = e["round"]; slug = slug_by_round[NN]
    cl,interp,zmin,s,rot,fp,clp,C,hh,w = bm.condition(slug, fit=bm.ENVELOPE, margin=0.0)
    M = (rotmat(-rot) @ C.T).T                 # geographic north-up
    o = ori[slug]
    if o["reflect"]: M[:,1] *= -1
    M = (rotmat(o["rot_deg"]) @ M.T).T         # -> official F1 orientation
    rib = bm.make_ribbon(M, hh, np.full(len(M),4.0), np.zeros(len(M)))
    nz = rib.face_normals[:,2]; top = rib.faces[nz>0.5]; v = rib.vertices
    ax = axes[i//4, i%4]; ax.set_facecolor("#0d0d0d")
    ax.add_collection(PolyCollection(v[top][:,:,:2], array=v[top][:,:,2].mean(1),
                                     cmap="viridis", edgecolors="none"))
    ax.autoscale_view(); ax.margins(0.10); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0,0),1,1, transform=ax.transAxes, fill=False,
                           edgecolor="#5a5a5a", linewidth=0.9))
    ax.set_title(f"R{NN:02d}  {e['circuit']}", color="w", fontsize=11, pad=6)
plt.tight_layout(rect=[0,0,1,0.985], h_pad=2.2, w_pad=1.5)
plt.savefig("out/overview_2027.png", dpi=85, facecolor="#0d0d0d")
print("saved out/overview_2027.png (official orientation, names above, thin grid)")