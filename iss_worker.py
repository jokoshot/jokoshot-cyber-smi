import json, os, ssl, urllib.request
from datetime import datetime, timezone, timedelta

OUT_FILE = "iss.json"
CTX = ssl._create_unverified_context()

def waktu_wib():
    wib = timezone(timedelta(hours=7))
    return datetime.now(wib).strftime("%H:%M:%S WIB")

if __name__ == "__main__":
    # Muat riwayat lintasan (trail) sebelumnya agar garis orbit di peta tetap nyambung
    trail = []
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                old_data = json.load(f)
                trail = old_data.get("trail", [])
        except Exception:
            pass

    lat, lon, alt, vel, vis = -6.92, 106.92, 418.5, 27580, "ORBIT-SYNC"

    try:
        url = "https://wheretheiss.at"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10, context=CTX) as res:
            d = json.loads(res.read().decode("utf-8"))
            lat = round(float(d["latitude"]), 4)
            lon = round(float(d["longitude"]), 4)
            alt = round(float(d["altitude"]), 1)
            vel = round(float(d["velocity"]), 0)
            vis = d.get("visibility", "DAYLIGHT").upper()
    except Exception as e:
        print("Gagal ambil API ISS:", e)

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
        "modul_raw": f"NASA ISS 25544 LIVE | Lat: {lat}, Lon: {lon} | Alt: {alt} km",
        "updated": waktu_wib()
    }

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(hasil, f, indent=2)
    print("Berhasil update iss.json:", lat, lon)

