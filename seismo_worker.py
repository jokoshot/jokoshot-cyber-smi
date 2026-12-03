import json
import ssl
import urllib.request
from datetime import datetime

ctx = ssl._create_unverified_context()
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*"
}

def fetch_json(url):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

data = {
    "updated": datetime.utcnow().strftime("%H:%M UTC"),
    "sukabumi": {"temp": "26°C", "wind": "15 km/j", "weather": "☁️ BERAWAN", "storm": False},
    "tsunami_count": 0,
    "points": []
}

# 1. Tarik Cuaca Sukabumi, Palabuhanratu & Jakarta (Open-Meteo)
locs = [
    {"name": "Sukabumi, Jabar (GPS)", "lat": -6.9237, "lng": 106.9287, "primary": True},
    {"name": "Palabuhanratu, Sukabumi", "lat": -7.0222, "lng": 106.5489, "primary": False},
    {"name": "Jakarta & Laut Jawa", "lat": -6.1751, "lng": 106.8650, "primary": False}
]

for loc in locs:
    try:
        url = f"https://open-meteo.com{loc['lat']}&longitude={loc['lng']}&current=temperature_2m,weather_code,cloud_cover,wind_speed_10m"
        res = fetch_json(url)
        cur = res["current"]
        code = cur["weather_code"]
        cloud = cur["cloud_cover"]
        storm = code >= 80
        w_text = "⚡ BADAI PETIR" if code >= 95 else ("🌧️ HUJAN LEBAT" if code >= 80 else f"☁️ AWAN {cloud}%")
        if loc["primary"]:
            data["sukabumi"] = {
                "temp": f"{cur['temperature_2m']}°C",
                "wind": f"{cur['wind_speed_10m']} km/j",
                "weather": w_text,
                "storm": storm
            }
        data["points"].append({
            "id": loc["name"], "type": "W", "title": loc["name"],
            "sub": f"{w_text} • Suhu {cur['temperature_2m']}°C",
            "lat": loc["lat"], "lng": loc["lng"],
            "val": f"{round(cur['temperature_2m'])}°", "lbl": "⚡PETIR" if storm else "CUACA",
            "storm": storm, "tsu": False, "mag": 0
        })
    except Exception as e:
        print("Weather error:", e)

# 2. Tarik Gempa Indonesia (BMKG)
try:
    bmkg = fetch_json("https://bmkg.go.id")
    g = bmkg["Infogempa"]["gempa"]
    lat, lng = map(float, g["Coordinates"].split(","))
    mag = float(g["Magnitude"])
    is_tsu = "berpotensi tsunami" in g["Potensi"].lower()
    if is_tsu:
        data["tsunami_count"] += 1
    data["points"].insert(0, {
        "id": f"bmkg-{g['DateTime']}", "type": "Q", "title": f"[BMKG] {g['Wilayah']}",
        "sub": f"{g['Jam']} • {g['Kedalaman']} • {g['Potensi']}",
        "lat": lat, "lng": lng, "val": f"{mag:.1f}", "lbl": "BMKG",
        "storm": False, "tsu": is_tsu, "mag": mag
    })
except Exception as e:
    print("BMKG error:", e)

# 3. Tarik Gempa Dunia & Tsunami 24 Jam (USGS M2.5+ agar selalu banyak data)
try:
    usgs = fetch_json("https://usgs.gov")
    features = usgs["features"][:20]
    for f in features:
        p = f["properties"]
        c = f["geometry"]["coordinates"]
        is_tsu = p.get("tsunami", 0) == 1
        if is_tsu:
            data["tsunami_count"] += 1
        data["points"].append({
            "id": f["id"], "type": "Q", "title": f"[DUNIA] {p['place']}",
            "sub": f"Kedalaman {round(c[2])} km" + (" • ⚠️ TSUNAMI" if is_tsu else ""),
            "lat": c[1], "lng": c[0], "val": f"{p['mag']:.1f}",
            "lbl": "TSUNAMI" if is_tsu else "USGS",
            "storm": False, "tsu": is_tsu, "mag": p["mag"]
        })
except Exception as e:
    print("USGS error:", e)

with open("seismo.json", "w", encoding="utf-8") as out:
    json.dump(data, out, indent=2, ensure_ascii=False)

