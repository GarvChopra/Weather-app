"""
Delhi Fire Service station directory.
Source: user-provided Delhi_Fire_Service_Directory.docx
Coordinates are approximate locality centroids for nearest-station mapping.
All phone numbers are AS PROVIDED in the user's directory document.
"""

FIRE_CONTROL_ROOM = "101"
FIRE_EPABX        = "+91-11-23412222"

FIRE_STATIONS = [
    # ── South Division ──
    {"name":"Okhla",                "div":"South",     "phone":"+91-11-26847511", "lat":28.5355,"lng":77.2728},
    {"name":"Nehru Place",          "div":"South",     "phone":"+91-11-26445230", "lat":28.5491,"lng":77.2533},
    {"name":"Mathura Road",         "div":"South",     "phone":"+91-11-26341301", "lat":28.5700,"lng":77.2500},
    {"name":"Bhikaji Cama Place",   "div":"South",     "phone":"+91-11-26173583", "lat":28.5680,"lng":77.1880},
    {"name":"Chanakya Puri",        "div":"South",     "phone":"+91-11-26112226", "lat":28.5900,"lng":77.1880},
    {"name":"Safdarjung",           "div":"South",     "phone":"+91-11-24611111", "lat":28.5730,"lng":77.2050},
    {"name":"Okhla Phase-I",        "div":"South",     "phone":"+91-11-26371344", "lat":28.5300,"lng":77.2650},
    # ── West Division ──
    {"name":"Janakpuri",            "div":"West",      "phone":"+91-11-25522000", "lat":28.6219,"lng":77.0878},
    {"name":"Najaf Garh",           "div":"West",      "phone":"+91-11-25012214", "lat":28.6090,"lng":76.9800},
    {"name":"Kirti Nagar",          "div":"West",      "phone":"+91-11-25934846", "lat":28.6550,"lng":77.1400},
    {"name":"Shanker Road",         "div":"West",      "phone":"+91-11-28742222", "lat":28.6380,"lng":77.1900},
    {"name":"Prasad Nagar",         "div":"West",      "phone":"+91-11-25751999", "lat":28.6480,"lng":77.1780},
    {"name":"Naraina",              "div":"West",      "phone":"+91-11-25798798", "lat":28.6300,"lng":77.1400},
    {"name":"Dwarka",               "div":"West",      "phone":"+91-11-28082565", "lat":28.5823,"lng":77.0500},
    # ── Central Division ──
    {"name":"Connaught Circus",     "div":"Central",   "phone":"+91-11-23414444", "lat":28.6315,"lng":77.2167},
    {"name":"Headquarters",         "div":"Central",   "phone":"+91-11-23412222", "lat":28.6280,"lng":77.2200},
    {"name":"Rakab Ganj",           "div":"Central",   "phone":"+91-11-23719479", "lat":28.6180,"lng":77.2050},
    {"name":"Rashtrapati Bhawan",   "div":"Central",   "phone":"+91-11-23015321", "lat":28.6143,"lng":77.1994},
    {"name":"Shyama Prasad Mukherjee Marg","div":"Central","phone":"+91-11-23975553","lat":28.6560,"lng":77.2200},
    {"name":"Telewara",             "div":"Central",   "phone":"+91-11-23612755", "lat":28.6660,"lng":77.2100},
    {"name":"J.R. Road",            "div":"Central",   "phone":"+91-11-23672229", "lat":28.6550,"lng":77.2300},
    {"name":"Roop Nagar",           "div":"Central",   "phone":"+91-11-23842505", "lat":28.6820,"lng":77.2020},
    {"name":"Jahangir Puri",        "div":"Central",   "phone":"+91-11-27636006", "lat":28.7280,"lng":77.1650},
    # ── East Division ──
    {"name":"Shahadara",            "div":"East",      "phone":"+91-11-22323322", "lat":28.6695,"lng":77.2993},
    {"name":"Laxmi Nagar",          "div":"East",      "phone":"+91-11-22417747", "lat":28.6330,"lng":77.2780},
    {"name":"Geeta Colony",         "div":"East",      "phone":"+91-11-22513330", "lat":28.6530,"lng":77.2780},
    {"name":"Mandavali Mayur Vihar","div":"East",      "phone":"+91-11-22721190", "lat":28.6096,"lng":77.2946},
    {"name":"Darya Ganj",           "div":"East",      "phone":"+91-11-23268219", "lat":28.6420,"lng":77.2440},
    {"name":"Shastri Park",         "div":"East",      "phone":"+91-11-22853933", "lat":28.6680,"lng":77.2550},
    {"name":"Gokul Puri",           "div":"East",      "phone":"+91-11-24928400", "lat":28.7050,"lng":77.2850},
    {"name":"Pai Walan",            "div":"East",      "phone":"+91-11-23244101", "lat":28.6480,"lng":77.2350},
    # ── North West Division ──
    {"name":"Moti Nagar",           "div":"North West","phone":"+91-11-25101151", "lat":28.6580,"lng":77.1420},
    {"name":"Keshavpuram",          "div":"North West","phone":"+91-11-27189090", "lat":28.6900,"lng":77.1580},
    {"name":"Bawana",               "div":"North West","phone":"+91-11-27752222", "lat":28.7990,"lng":77.0380},
    {"name":"Narela",               "div":"North West","phone":"+91-11-27785311", "lat":28.8510,"lng":77.0940},
    {"name":"Wazirpur",             "div":"North West","phone":"+91-11-27372621", "lat":28.6900,"lng":77.1600},
    {"name":"Jawalapuri",           "div":"North West","phone":"+91-11-25286717", "lat":28.6750,"lng":77.1050},
    {"name":"Bhorgarh",             "div":"North West","phone":"+91-11-27784996", "lat":28.8250,"lng":77.0700},
    {"name":"Badli",                "div":"North West","phone":"+91-11-27854357", "lat":28.7350,"lng":77.1450},
    {"name":"Rohini",               "div":"North West","phone":"+91-11-27561777", "lat":28.7493,"lng":77.1000},
    {"name":"Paschim Vihar",        "div":"North West","phone":"+91-11-25262095", "lat":28.6710,"lng":77.0900},
    {"name":"FSMA Rohini",          "div":"North West","phone":"+91-11-27562535", "lat":28.7400,"lng":77.1100},
]

def _hav(lat1,lng1,lat2,lng2):
    import math
    R=6371;dla=math.radians(lat2-lat1);dlo=math.radians(lng2-lng1)
    a=math.sin(dla/2)**2+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlo/2)**2
    return R*2*math.atan2(math.sqrt(a),math.sqrt(1-a))

def nearest_stations(lat, lng, n=3):
    """Return the n nearest fire stations to a point, with distance_km."""
    scored=[]
    for s in FIRE_STATIONS:
        d=_hav(lat,lng,s["lat"],s["lng"])
        scored.append({**s,"distance_km":round(d,2)})
    scored.sort(key=lambda x:x["distance_km"])
    return scored[:n]