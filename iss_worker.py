
import json, os, ssl, urllib.request
from datetime import datetime, timezone, timedelta

OUT_FILE = "iss.json"
CTX = ssl._create_unverified_context()

def waktu_wib():
    wib = timezone(timedelta(hours=7))
    return datetime.now(wib).strftime("%H:%M:%S WIB")

def ambil_posisi_iss():
    hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    # Sumber 1: WhereTheISS
    try:
        req = urllib.request.Request("https://wheretheiss.at", headers=hdr)
        with urllib.request.urlopen(req, timeout=8, context=CTX) as res:
            d = json.loads(res.read().decode("utf-8"))
            return (
                round(float(d["latitude"]), 4),
                round(float(d["longitude"]), 4),
                round(float(d["altitude"]), 1),
                round(float(d["velocity"]), 0),
                d.get("visibility", "ORBIT-LIVE").upper()
            )
    except Exception as e:
        print("Sumber 1 gagal:", e)

    # Sumber 2 (Cadangan Resmi): Open-Notify NASA
    try:
        req = urllib.request.Request("http://open-notify.org", headers=hdr)
        with urllib.request.urlopen(req, timeout=8) as res:
            d = json.loads(res.read().decode("utf-8"))
            pos = d["iss_position"]
            return (
                round(float(pos["latitude"]), 4),
                round(float(pos["longitude"]), 4),
                418.5,
                27580,
                "NASA-LIVE"
            )
    except Exception as e:
        print("Sumber 2 gagal:", e)

    return None

if __name__ == "__main__":
    trail = []
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                trail = json.load(f).get("trail", [])
        except Exception:
            pass

    data_iss = ambil_posisi_iss()
    if data_iss:
        lat, lon, alt, vel, vis = data_iss
    else:
        # Pertahankan posisi terakhir jika kedua API sedang gangguan
        lat, lon = trail[-1] if trail else (-6.92, 106.92)
        alt, vel, vis = 418.5, 27580, "RECONNECTING"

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
    print("Update ISS:", lat, lon, vis)
