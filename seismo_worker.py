import requests
import json
from datetime import datetime

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) INATEWS-Monitor/1.0'}

def fetch_bmkg_data():
    data_output = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S WIB"),
        "gempa_terbaru": {},
        "gempa_dirasakan": [],
        "cuaca_sukabumi": {}
    }

    # 1. Ambil Data Gempa Terbaru (Autogempa BMKG)
    try:
        res_gempa = requests.get("https://bmkg.go.id", headers=HEADERS, timeout=10)
        if res_gempa.status_code == 200:
            gempa = res_gempa.json()['Infogempa']['gempa']
            coords = gempa['Coordinates'].split(',')
            data_output["gempa_terbaru"] = {
                "tanggal": gempa['Tanggal'],
                "jam": gempa['Jam'],
                "magnitudo": float(gempa['Magnitude']),
                "kedalaman": gempa['Kedalaman'],
                "wilayah": gempa['Wilayah'],
                "potensi": gempa['Potensi'],
                "lat": float(coords[0]),
                "lon": float(coords[1]),
                "shakemap": f"https://bmkg.go.id{gempa['Shakemap']}"
            }
    except Exception as e:
        print(f"Error Gempa: {e}")

    # 2. Ambil Data Cuaca Sukabumi Real-time (Open-Meteo Akurat & Gratis tanpa API Key)
    try:
        url_cuaca = "https://open-meteo.com"
        res_cuaca = requests.get(url_cuaca, timeout=10)
        if res_cuaca.status_code == 200:
            curr = res_cuaca.json()['current']
            data_output["cuaca_sukabumi"] = {
                "suhu": round(curr['temperature_2m']),
                "angin": round(curr['wind_speed_10m']),
                "kode_cuaca": curr['weather_code']
            }
    except Exception as e:
        print(f"Error Cuaca: {e}")

    with open("seismo.json", "w", encoding="utf-8") as f:
        json.dump(data_output, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    fetch_bmkg_data()

