import sys, os, requests
sys.path.insert(0, "src")
import circuits2027 as c27
os.makedirs("out/flags", exist_ok=True)
isos = sorted({r["iso"] for r in c27.REGISTRY})
ok = []
for iso in isos:
    dst = f"out/flags/{iso}.svg"
    if os.path.exists(dst) and os.path.getsize(dst) > 100:
        ok.append(iso); continue
    url = f"https://flagcdn.com/{iso}.svg"
    r = requests.get(url, timeout=30)
    if r.status_code == 200 and r.text.lstrip().startswith("<svg"):
        open(dst, "w").write(r.text)
        ok.append(iso)
        print(f"{iso}: {len(r.text)} bytes ok", flush=True)
    else:
        print(f"{iso}: FAIL {r.status_code}", flush=True)
print(f"FLAGS COMPLETE: {len(ok)}/{len(isos)} -> {ok}", flush=True)