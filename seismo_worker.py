import requests
import json

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) INATEWS-Radar/1.0'}

def get_weather_ui(code):
    if code == 0: return "☀️ CERAH"
    if code <= 3: return "☁️ BERAWAN"
    if code <= 48: return "🌫️ KABUT"
    if code <= 67: return "🌧️ HUJAN RINGAN"
    if code <= 82: return "⛈️ HUJAN DERAS"
    return "⚡ BADAI PETIR"

def run():
    output = {
        "sukabumi": {"temp": "24°C", "wind": "5 km/j", "weather": "☁️ BERAWAN"},
        "tsunami_count": 0,
        "points": []
    }

    # 1. Cuaca Sukabumi
    try:
        r = requests.get("https://open-meteo.com", timeout=10)
        if r.status_code == 200:
            cur = r.json()["current"]
            temp = round(cur["temperature_2m"])
            wind = round(cur["wind_speed_10m"])
            w_text = get_weather_ui(cur["weather_code"])
            output["sukabumi"] = {"temp": f"{temp}°C", "wind": f"{wind} km/j", "weather": w_text}
            output["points"].append({
                "id": "weather-smi",
                "type": "W",
                "val": f"{temp}°",
                "lbl": "CUACA",
                "title": "[CUACA] KOTA SUKABUMI",
                "sub": f"{w_text} • Angin {wind} km/j",
                "lat": -6.92,
                "lng": 106.92,
                "tsu": False
            })
    except Exception as e:
        print("Weather error:", e)

    # 2. Gempa BMKG (Autogempa + Gempaterkini)
    try:
        raw = []
        r1 = requests.get("https://bmkg.go.id", headers=HEADERS, timeout=10)
        if r1.status_code == 200:
            raw.append(r1.json()["Infogempa"]["gempa"])

        r2 = requests.get("https://bmkg.go.id", headers=HEADERS, timeout=10)
        if r2.status_code == 200:
            for g in r2.json()["Infogempa"]["gempa"]:
                if not any(x.get("DateTime") == g.get("DateTime") for x in raw):
                    raw.append(g)

        tsu = 0
        for g in reversed(raw):
            lat, lng = map(float, g["Coordinates"].split(","))
            is_tsu = "berpotensi tsunami" in g.get("Potensi", "").lower()
            if is_tsu:
                tsu += 1
            output["points"].insert(0, {
                "id": g.get("DateTime", f"{g['Tanggal']}-{g['Jam']}"),
                "type": "Q",
                "val": f"{float(g['Magnitude']):.1f}",
                "lbl": "SR",
                "title": f"[BMKG] {g['Wilayah']}",
                "sub": f"{g['Tanggal']} {g['Jam']} • Kedalaman {g['Kedalaman']} • {g['Potensi']}",
                "lat": lat,
                "lng": lng,
                "tsu": is_tsu
            })
        output["tsunami_count"] = tsu
    except Exception as e:
        print("BMKG error:", e)

    with open("seismo.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    run()

