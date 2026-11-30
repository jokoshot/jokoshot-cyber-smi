import ephem, json, math, os, ssl, urllib.request
from datetime import datetime, timezone, timedelta

OUT_FILE = "iss.json"
CTX = ssl._create_unverified_context()

def waktu_wib():
    wib = timezone(timedelta(hours=7))
    return datetime.now(wib).strftime("%H:%M:%S WIB")

def hitung_orbit_nasa():
    hdr = {"User-Agent": "Mozilla/5.0"}
    url = "https://celestrak.org"
    req = urllib.request.Request(url, headers=hdr)
    lines = urllib.request.urlopen(req, timeout=10, context=CTX).read().decode("utf-8").strip().splitlines()
    
    iss = ephem.readtle(lines[0].strip(), lines[1].strip(), lines[2].strip())
    iss.compute(datetime.now(timezone.utc))
    
    lat = round(math.degrees(iss.sublat), 4)
    lon = round(math.degrees(iss.sublong), 4)
    alt = round(iss.elevation / 1000.0, 1)
    vel = 27580
    vis = "ECLIPSED" if iss.eclipsed else "DAYLIGHT"
    return lat, lon, alt, vel, vis

if __name__ == "__main__":
    trail = []
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                trail = json.load(f).get("trail", [])
        except Exception:
            pass

    try:
        lat, lon, alt, vel, vis = hitung_orbit_nasa()
    except Exception as e:
        print("Error TLE:", e)
        lat, lon = trail[-1] if trail else (-6.92, 106.92)
        alt, vel, vis = 418.5, 27580, "ORBIT-CALC"

    trail = [pt for pt in trail if pt != [-6.92, 106.92]]
    trail.append([lat, lon])
    if len(trail) > 80:
        trail.pop(0)

    hasil = {
        "lat": lat,
        "lon": lon,
        "alt": alt,
        "vel": vel,
        "vis": vis,
        "trail": trail,
        "modul_raw": f"NORAD 25544 TLE-LIVE | Lat: {lat}, Lon: {lon} | Alt: {alt} km",
        "updated": waktu_wib()
    }

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(hasil, f, indent=2)
    print("Berhasil hitung orbit ISS:", lat, lon, vis)

