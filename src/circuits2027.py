"""Canonical 2027 F1 calendar registry (24 rounds).
Source: official FIA/F1 2027 calendar (WMSC-approved, announced 2026-09-16,
formula1.com/en/racing/2027). Race dates, weekend ranges and sprint flags
verified against it on 2026-12-22. Bahrain 14 Mar -> Abu Dhabi 12 Dec 2027;
Las Vegas is a Saturday night race (20 Nov). Sprint rounds (10): 1,3,4,7,8,
10,14,21,23,24.
GeoJSON mapping verified by centroid against bacinger/f1-circuits.
south=True -> EPSG:327xx (southern hemisphere UTM): Melbourne, Interlagos.
"""
# round, slug, country, iso, grand_prix, circuit, location, geojson, utm, south, race_date (local), sprint
ROUNDS = [
    (1,  "bahrain",      "Bahrain",              "bh", "Bahrain Grand Prix",        "Bahrain International Circuit",   "Sakhir",            "bh-2002", 39, False, "2027-03-14", True),
    (2,  "jeddah",       "Saudi Arabia",         "sa", "Saudi Arabian Grand Prix",  "Jeddah Corniche Circuit",         "Jeddah",            "sa-2021", 37, False, "2027-03-21", False),
    (3,  "albert_park",  "Australia",            "au", "Australian Grand Prix",     "Albert Park Circuit",             "Melbourne",         "au-1953", 55, True,  "2027-04-04", True),
    (4,  "suzuka",       "Japan",                "jp", "Japanese Grand Prix",       "Suzuka Circuit",                  "Suzuka",            "jp-1962", 53, False, "2027-04-11", True),
    (5,  "shanghai",     "China",                "cn", "Chinese Grand Prix",        "Shanghai International Circuit",  "Shanghai",          "cn-2004", 51, False, "2027-04-18", False),
    (6,  "miami",        "United States",        "us", "Miami Grand Prix",          "Miami International Autodrome",   "Miami Gardens, FL", "us-2022", 17, False, "2027-05-02", False),
    (7,  "montreal",     "Canada",               "ca", "Canadian Grand Prix",       "Circuit Gilles Villeneuve",       "Montreal",          "ca-1978", 18, False, "2027-05-23", True),
    (8,  "monaco",       "Monaco",               "mc", "Monaco Grand Prix",         "Circuit de Monaco",               "Monaco",            "mc-1929", 32, False, "2027-06-06", True),
    (9,  "portimao",     "Portugal",             "pt", "Portuguese Grand Prix",     "Algarve International Circuit",   "Portimao",          "pt-2008", 29, False, "2027-06-20", False),
    (10, "silverstone",  "United Kingdom",       "gb", "British Grand Prix",        "Silverstone Circuit",             "Silverstone",       "gb-1948", 30, False, "2027-07-04", True),
    (11, "red_bull_ring","Austria",              "at", "Austrian Grand Prix",       "Red Bull Ring",                   "Spielberg",         "at-1969", 33, False, "2027-07-11", False),
    (12, "spa",          "Belgium",              "be", "Belgian Grand Prix",        "Circuit de Spa-Francorchamps",    "Stavelot",          "be-1925", 31, False, "2027-07-25", False),
    (13, "hungaroring",  "Hungary",              "hu", "Hungarian Grand Prix",      "Hungaroring",                     "Mogyorod",          "hu-1986", 34, False, "2027-08-01", False),
    (14, "monza",        "Italy",                "it", "Italian Grand Prix",        "Monza Circuit",                   "Monza",             "it-1922", 32, False, "2027-09-05", True),
    (15, "madrid",       "Spain",                "es", "Spanish Grand Prix",        "Madring",                         "Madrid",            "es-2026", 30, False, "2027-09-12", False),
    (16, "baku",         "Azerbaijan",           "az", "Azerbaijan Grand Prix",     "Baku City Circuit",               "Baku",              "az-2016", 39, False, "2027-09-26", False),
    (17, "istanbul",     "Turkey",               "tr", "Turkish Grand Prix",        "Istanbul Park",                   "Istanbul",          "tr-2005", 35, False, "2027-10-03", False),
    (18, "marina_bay",   "Singapore",            "sg", "Singapore Grand Prix",      "Marina Bay Street Circuit",       "Singapore",         "sg-2008", 48, False, "2027-10-10", False),
    (19, "cota",         "United States",        "us", "United States Grand Prix",  "Circuit of the Americas",         "Austin, TX",        "us-2012", 14, False, "2027-10-24", False),
    (20, "mexico_city",  "Mexico",               "mx", "Mexico City Grand Prix",    "Autodromo Hermanos Rodriguez",    "Mexico City",       "mx-1962", 14, False, "2027-10-31", False),
    (21, "interlagos",   "Brazil",               "br", "Sao Paulo Grand Prix",      "Interlagos Circuit",              "Sao Paulo",         "br-1940", 23, True,  "2027-11-07", True),
    (22, "las_vegas",    "United States",        "us", "Las Vegas Grand Prix",      "Las Vegas Strip Circuit",         "Paradise, NV",      "us-2023", 11, False, "2027-11-20", False),
    (23, "lusail",       "Qatar",                "qa", "Qatar Grand Prix",          "Lusail International Circuit",    "Lusail",            "qa-2004", 39, False, "2027-12-05", True),
    (24, "yas_marina",   "United Arab Emirates", "ae", "Abu Dhabi Grand Prix",      "Yas Marina Circuit",              "Abu Dhabi",         "ae-2009", 40, False, "2027-12-12", True),
]
KEYS = ["round", "slug", "country", "iso", "grand_prix", "circuit", "location",
        "geojson", "utm", "south", "race_date", "sprint"]
REGISTRY = [dict(zip(KEYS, r)) for r in ROUNDS]
BY_SLUG = {r["slug"]: r for r in REGISTRY}
# fetch_data.py circuit map (slug -> geojson file / utm zone / hemisphere)
CIRCUITS = {r["slug"]: {"file": r["geojson"] + ".geojson", "utm": r["utm"], "south": r["south"]}
            for r in REGISTRY}

def epsg(slug):
    c = CIRCUITS[slug]
    return f"EPSG:{327 if c['south'] else 326}{c['utm']}"