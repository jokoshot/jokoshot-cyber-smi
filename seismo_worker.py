import json
from datetime import datetime

data = {
    "updated": datetime.utcnow().strftime("%H:%M UTC"),
    "sukabumi": {"temp": "26°C", "wind": "15 km/j", "weather": "☁️ BERAWAN", "storm": False},
    "tsunami_count": 0,
    "points": []
}

try:
    with open("sk.json", "r", encoding="utf-8") as f:
        cur = json.load(f)["current"]
    code = cur["weather_code"]
    cloud = cur["cloud_cover"]
    storm = code >= 80
    w_txt = "⚡ BADAI PETIR" if code >= 95 else ("🌧️ HUJAN LEBAT" if code >= 80 else f"☁️ AWAN {cloud}%")
    temp_val = cur["temperature_2m"]
    wind_val = cur["wind_speed_10m"]
    data["sukabumi"] = {
        "temp": f"{temp_val}°C",
        "wind": f"{wind_val} km/j",
        "weather": w_txt,
        "storm": storm
    }
    data["points"].append({
        "id": "sk-gps", "type": "W", "title": "Sukabumi, Jabar (GPS)",
        "sub": f"{w_txt} • Suhu {temp_val}°C",
        "lat": -6.9237, "lng": 106.9287,
        "val": f"{round(temp_val)}°", "lbl": "⚡PETIR" if storm else "CUACA",
        "storm": storm, "tsu": False, "mag": 0
    })
except Exception as e:
    print("SK err:", e)

try:
    with open("bmkg.json", "r", encoding="utf-8") as f:
        g = json.load(f)["Infogempa"]["gempa"]
    lat, lng = map(float, g["Coordinates"].split(","))
    mag = float(g["Magnitude"])
    tsu = "berpotensi tsunami" in g["Potensi"].lower()
    if tsu:
        data["tsunami_count"] += 1
    data["points"].insert(0, {
        "id": f"bmkg-{g['DateTime']}", "type": "Q", "title": f"[BMKG] {g['Wilayah']}",
        "sub": f"{g['Jam']} • {g['Kedalaman']}",
        "lat": lat, "lng": lng, "val": f"{mag:.1f}", "lbl": "BMKG",
        "storm": False, "tsu": tsu, "mag": mag
    })
except Exception as e:
    print("BMKG err:", e)

try:
    with open("usgs.json", "r", encoding="utf-8") as f:
        feats = json.load(f)["features"][:20]
    for item in feats:
        p = item["properties"]
        c = item["geometry"]["coordinates"]
        tsu = p.get("tsunami", 0) == 1
        if tsu:
            data["tsunami_count"] += 1
        data["points"].append({
            "id": item["id"], "type": "Q", "title": f"[DUNIA] {p['place']}",
            "sub": f"Kedalaman {round(c[2])} km",
            "lat": c[1], "lng": c[0], "val": f"{p['mag']:.1f}",
            "lbl": "TSUNAMI" if tsu else "USGS",
            "storm": False, "tsu": tsu, "mag": p["mag"]
        })
except Exception as e:
    print("USGS err:", e)

with open("seismo.json", "w", encoding="utf-8") as out:
    json.dump(data, out, indent=2, ensure_ascii=False)

