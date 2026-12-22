"""Verify out/calendar_2027.json against the OFFICIAL 2027 F1 calendar.
Reference: formula1.com/en/racing/2027 (F1/FIA, WMSC-approved, announced 2026-09-16),
cross-checked with racefans.net and planetf1.com (all three agree).
Run from the repo root:  python scripts/verify_calendar.py
Columns: round, slug, race_date, weekend_start (official Fri..Sun / Vegas Thu..Sat), sprint.
"""
import json, datetime as dt

OFFICIAL = [
    (1,  "bahrain",       "2027-03-14", "2027-03-12", True),
    (2,  "jeddah",        "2027-03-21", "2027-03-19", False),
    (3,  "albert_park",   "2027-04-04", "2027-04-02", True),
    (4,  "suzuka",        "2027-04-11", "2027-04-09", True),
    (5,  "shanghai",      "2027-04-18", "2027-04-16", False),
    (6,  "miami",         "2027-05-02", "2027-04-30", False),
    (7,  "montreal",      "2027-05-23", "2027-05-21", True),
    (8,  "monaco",        "2027-06-06", "2027-06-04", True),
    (9,  "portimao",      "2027-06-20", "2027-06-18", False),
    (10, "silverstone",   "2027-07-04", "2027-07-02", True),
    (11, "red_bull_ring", "2027-07-11", "2027-07-09", False),
    (12, "spa",           "2027-07-25", "2027-07-23", False),
    (13, "hungaroring",   "2027-08-01", "2027-07-30", False),
    (14, "monza",         "2027-09-05", "2027-09-03", True),
    (15, "madrid",        "2027-09-12", "2027-09-10", False),
    (16, "baku",          "2027-09-26", "2027-09-24", False),
    (17, "istanbul",      "2027-10-03", "2027-10-01", False),
    (18, "marina_bay",    "2027-10-10", "2027-10-08", False),
    (19, "cota",          "2027-10-24", "2027-10-22", False),
    (20, "mexico_city",   "2027-10-31", "2027-10-29", False),
    (21, "interlagos",    "2027-11-07", "2027-11-05", True),
    (22, "las_vegas",     "2027-11-20", "2027-11-18", False),
    (23, "lusail",        "2027-12-05", "2027-12-03", True),
    (24, "yas_marina",    "2027-12-12", "2027-12-10", True),
]
OFFICIAL_GP = {  # official grand prix titles (formula1.com)
    1: "Bahrain Grand Prix", 2: "Saudi Arabian Grand Prix", 3: "Australian Grand Prix",
    4: "Japanese Grand Prix", 5: "Chinese Grand Prix", 6: "Miami Grand Prix",
    7: "Canadian Grand Prix", 8: "Monaco Grand Prix", 9: "Portuguese Grand Prix",
    10: "British Grand Prix", 11: "Austrian Grand Prix", 12: "Belgian Grand Prix",
    13: "Hungarian Grand Prix", 14: "Italian Grand Prix", 15: "Spanish Grand Prix",
    16: "Azerbaijan Grand Prix", 17: "Turkish Grand Prix", 18: "Singapore Grand Prix",
    19: "United States Grand Prix", 20: "Mexico City Grand Prix", 21: "Sao Paulo Grand Prix",
    22: "Las Vegas Grand Prix", 23: "Qatar Grand Prix", 24: "Abu Dhabi Grand Prix",
}

cal = json.load(open("out/calendar_2027.json"))
ev = {e["round"]: e for e in cal["events"]}
assert len(ev) == 24, f"expected 24 events, got {len(ev)}"

fails = []
for rnd, slug, race, start, sprint in OFFICIAL:
    e = ev[rnd]
    checks = {
        "race_date": e["race_date"] == race,
        "weekend_start": e["weekend"]["start"] == start,
        "weekend_end": e["weekend"]["end"] == race,
        "sprint": e["sprint"] == sprint,
        "gp_name": e["grand_prix"] == OFFICIAL_GP[rnd],
        "sessions_5": len(e["sessions"]) == 5,
        "race_session": e["sessions"][-1]["name"] == "Race" and e["sessions"][-1]["date"] == race,
        "fp1_date": e["sessions"][0]["date"] == start,
    }
    wd = dt.date.fromisoformat(race).strftime("%a")
    bad = [k for k, ok in checks.items() if not ok]
    status = "PASS" if not bad else "FAIL " + ",".join(bad)
    if bad:
        fails.append((rnd, slug, bad))
    print(f"R{rnd:02d} {slug:14s} race {race} ({wd}) sprint={str(sprint):5s} {status}")

# weekday sanity: every race Sunday except Las Vegas (Saturday night race)
for rnd, slug, race, start, sprint in OFFICIAL:
    wd = dt.date.fromisoformat(race).weekday()
    expect = 5 if slug == "las_vegas" else 6
    assert wd == expect, f"{slug}: race weekday {wd} != expected {expect}"

countries = {e["country"] for e in ev.values()}
print(f"\ncountries: {len(countries)} (official: 24 GPs across 22 countries)")
assert len(countries) == 22
print(f"RESULT: {'ALL 24 ROUNDS MATCH THE OFFICIAL CALENDAR' if not fails else 'MISMATCHES: ' + str(fails)}")
assert not fails
