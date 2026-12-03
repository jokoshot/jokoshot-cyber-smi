import json
import urllib.request
from datetime import datetime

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
        req = urllib.request.urlopen(url, timeout=10)
        cur = json.loads(req.read().decode())["current"]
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
    except Exception:
        pass

# 2. Tarik Gempa Indonesia (BMKG)
try:
    req = urllib.request.Request("https://bmkg.go.id", headers={"User-Agent": "Mozilla/5.0"})
    g = json.loads(urllib.request.urlopen(req, timeout=10).read().decode())["Infogempa"]["gempa"]
    lat, lng = map(float, g["Coordinates"].split(","))
    mag = float(g["Magnitude"])
    is_tsu = "berpotensi tsunami" in g["Potensi"].lower()
    if is_tsu:
        data["tsunami_count"] += 1
    data["points"].insert(0, {
        "id": "bmkg", "type": "Q", "title": f"[BMKG] {g['Wilayah']}",
        "sub": f"{g['Jam']} • {g['Kedalaman']} • {g['Potensi']}",
        "lat": lat, "lng": lng, "val": f"{mag:.1f}", "lbl": "BMKG",
        "storm": False, "tsu": is_tsu, "mag": mag
    })
except Exception:
    pass

# 3. Tarik Gempa Dunia & Tsunami 24 Jam (USGS)
try:
    req = urllib.request.urlopen("https://usgs.gov", timeout=10)
    features = json.loads(req.read().decode())["features"][:15]
    for f in features:
        p = f["properties"]
        c = f["geometry"]["coordinates"]
        is_tsu = p["tsunami"] == 1
        if is_tsu:
            data["tsunami_count"] += 1
        data["points"].append({
            "id": f["id"], "type": "Q", "title": f"[DUNIA] {p['place']}",
            "sub": f"Kedalaman {round(c[2])} km" + (" • ⚠️ TSUNAMI" if is_tsu else ""),
            "lat": c[1], "lng": c[0], "val": f"{p['mag']:.1f}",
            "lbl": "TSUNAMI" if is_tsu else "USGS",
            "storm": False, "tsu": is_tsu, "mag": p["mag"]
        })
except Exception:
    pass

with open("seismo.json", "w") as out:
    json.dump(data, out, indent=2)

