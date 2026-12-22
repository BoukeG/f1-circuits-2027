"""Build out/calendar_2027.json: country, circuit, race + training dates, flag,
STL, scale per round. Session dates derived from each race weekend (Sunday race):
  standard: FP1+FP2 Fri, FP3+Qualifying Sat, Race Sun
  sprint:   FP1+SprintQualifying Fri, Sprint+Qualifying Sat, Race Sun
"""
import sys, os, json, datetime as dt
sys.path.insert(0, "src")
import circuits2027 as c27

def stats_for(r):
    p = f"out/stats/{r['round']:02d}_{r['slug']}.json"
    return json.load(open(p)) if os.path.exists(p) else {}

def sessions(race_iso, sprint):
    race = dt.date.fromisoformat(race_iso)
    fri = race - dt.timedelta(days=2)
    sat = race - dt.timedelta(days=1)
    f = lambda d: d.isoformat()
    if sprint:
        return [
            {"name": "Practice 1", "date": f(fri)},
            {"name": "Sprint Qualifying", "date": f(fri)},
            {"name": "Sprint", "date": f(sat)},
            {"name": "Qualifying", "date": f(sat)},
            {"name": "Race", "date": f(race)},
        ]
    return [
        {"name": "Practice 1", "date": f(fri)},
        {"name": "Practice 2", "date": f(fri)},
        {"name": "Practice 3", "date": f(sat)},
        {"name": "Qualifying", "date": f(sat)},
        {"name": "Race", "date": f(race)},
    ]

events = []
for r in c27.REGISTRY:
    st = stats_for(r)
    NN, slug = r["round"], r["slug"]
    sess = sessions(r["race_date"], r["sprint"])
    race = dt.date.fromisoformat(r["race_date"])
    ev = {
        "round": NN,
        "country": r["country"],
        "country_code": r["iso"],
        "grand_prix": r["grand_prix"],
        "circuit": r["circuit"],
        "location": r["location"],
        "flag_svg": f"flags/{r['iso']}.svg",
        "stl": f"{NN:02d}_{slug}_track.stl",
        "scale": st.get("scale"),
        "footprint_mm": st.get("footprint_mm"),
        "height_mm": st.get("height_mm"),
        "track_relief_mm": st.get("track_relief_mm"),
        "orientation": "official-f1-map",
        "official_rot_deg": st.get("official_rot_deg"),
        "official_reflect": st.get("official_reflect", False),
        "z_scale": "1x true-scale (isotropic, identical to XY)",
        "race_date": r["race_date"],
        "weekend": {"start": (race - dt.timedelta(days=2)).isoformat(), "end": r["race_date"]},
        "sprint": r["sprint"],
        "sessions": sess,
    }
    events.append(ev)

cal = {
    "season": 2027,
    "rounds": len(events),
    "source": "Official 2027 FIA Formula One World Championship calendar (24 rounds, WMSC-approved, "
              "announced 2026-09-16 via formula1.com/en/racing/2027). Race dates, weekend ranges and "
              "sprint flags verified against it on 2026-12-22; session dates derived from the standard "
              "weekend format (see notes).",
    "generated": dt.date.today().isoformat(),
    "envelope_mm": [150, 95],
    "ribbon_width_mm": 4.0,
    "z_scale": "1x true-scale, isotropic (same ratio as XY); a 2.6 mm plinth sits under the relief",
    "notes": "All tracks in official F1 map orientation, uniform 4 mm ribbon, true-scale 1x relief. "
             "Suzuka keeps a +1.2 mm figure-8 crossing lift. Session dates are DERIVED, not official "
             "timetables: standard weekends Fri FP1/FP2, Sat FP3/Qualifying, Sun Race; sprint weekends "
             "Fri FP1/Sprint Qualifying, Sat Sprint/Qualifying, Sun Race. Las Vegas is a Saturday night "
             "race (Thu FP1/FP2, Fri FP3/Qualifying, Sat Race). All dates local. Press reports note "
             "contingency caveats for the four Middle East rounds (Bahrain, Saudi Arabia, Qatar, Abu Dhabi) "
             "due to the regional situation; dates here are the calendar as officially published.",
    "events": events,
}
os.makedirs("out", exist_ok=True)
json.dump(cal, open("out/calendar_2027.json", "w"), indent=2)
print(f"calendar_2027.json: {len(events)} events")
for e in events:
    print(f"  R{e['round']:02d} {e['country']:20s} {e['circuit']:32s} race {e['race_date']} "
          f"sprint {str(e['sprint']):5s} scale {e['scale']} stl {e['stl']}")