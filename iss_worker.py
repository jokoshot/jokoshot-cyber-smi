import json
import urllib.request
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
waktu_sekarang = datetime.now(WIB).strftime("%H:%M:%S WIB")

url_iss = (
    "https://wheretheiss.at"
    "/v1/satellites/25544"
)

try:
    req = urllib.request.Request(url_iss, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as response:
        data_api = json.loads(response.read().decode())

    lat = round(data_api["latitude"], 2)
    lon = round(data_api["longitude"], 2)
    alt = round(data_api["altitude"], 1)
    vel = round(data_api["velocity"])

    try:
        with open("iss.json", "r") as f:
            old_data = json.load(f)
            trail = old_data.get("trail", [])
    except Exception:
        trail = []

    trail.append([lat, lon])
    if len(trail) > 30:
        trail = trail[-30:]

    output_data = {
        "lat": lat,
        "lon": lon,
        "alt": alt,
        "vel": vel,
        "vis": "ORBIT-CALC",
        "trail": trail,
        "modul_raw": f"NORAD 25544 TLE-LIVE | Lat: {lat}, Lon: {lon} | Alt: {alt} km",
        "updated": waktu_sekarang
    }

    with open("iss.json", "w") as f:
        json.dump(output_data, f, indent=2)

    print("SUKSES UPDATE ISS")

except Exception as e:
    print("GAGAL:", e)

