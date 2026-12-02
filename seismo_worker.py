import json, math, os, ssl, urllib.request
from datetime import datetime, timezone

OUT_FILE = "seismo.json"
SLAT, SLON = -6.9277, 106.9300
CTX = ssl._create_unverified_context()
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "")

def kirim_ntfy(judul, pesan, prioritas="high"):
    if not NTFY_TOPIC:
        return
    url = f"https://ntfy.sh{NTFY_TOPIC}"
    headers = {
        "Title": judul.encode("utf-8"),
        "Priority": prioritas,
        "Tags": "rotating_light,warning"
    }
    try:
        req = urllib.request.Request(url, data=pesan.encode("utf-8"), headers=headers)
        urllib.request.urlopen(req, timeout=10, context=CTX)
    except Exception as e:
        print("Gagal kirim ntfy:", e)

def hitung_jarak(la1, lo1, la2, lo2):
    R = 6371.0
    dl, dn = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dl/2)**2 + math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(dn/2)**2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)

def buat_himbauan_ai(mag, kedalaman, wilayah, jarak_km, potensi=""):
    m = float(mag or 0)
    is_tsunami = "berpotensi tsunami" in potensi.lower() and "tidak" not in potensi.lower()
    if is_tsunami:
        return "BAHAYA TSUNAMI", True, (
            f"PERINGATAN TSUNAMI! Gempa besar magnitudo {m} di {wilayah} ({jarak_km} km). "
            f"Segera jauhi pantai menuju tempat tinggi sekarang juga!"
        )
    elif m >= 5.0:
        return "WASPADA GEMPA KUAT", False, (
            f"Gempa signifikan magnitudo {m} terdeteksi di {wilayah}. "
            f"Waspada gempa susulan dan jauhi bangunan retak."
        )
    elif m >= 3.5:
        return "GEMPA DIRASAKAN", False, (
            f"Terdeteksi gempa magnitudo {m} di {wilayah} kedalaman {kedalaman}. Tetap tenang dan waspada."
        )
    else:
        return "INFO GEMPA", False, f"Gempa ringan magnitudo {m} tercatat di {wilayah}."

def ambil_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15, context=CTX) as res:
        return json.loads(res.read().decode("utf-8"))

def main():
    daftar_gempa = []

    # 1. Data BMKG (Indonesia)
    try:
        bmkg = ambil_json("https://bmkg.go.id")
        g = bmkg["Infogempa"]["gempa"]
        lat, lon = map(float, g["Coordinates"].split(","))
        jarak = hitung_jarak(SLAT, SLON, lat, lon)
        status, tsunami, msg = buat_himbauan_ai(
            g["Magnitude"], g["Kedalaman"], g["Wilayah"], jarak, g.get("Potensi", "")
        )
        info_teks = (
            f"{g['Wilayah']}\n"
            f"{g['Tanggal']} {g['Jam']} • {g['Kedalaman']} • Jarak SMI: {jarak} km\n"
            f"Dirasakan: {g.get('Dirasakan', '-')}"
        )
        daftar_gempa.append({
            "id": f"BMKG-{g['DateTime']}",
            "timestamp": g["DateTime"],
            "mag": float(g["Magnitude"]),
            "info": info_teks,
            "ai": {"status": status, "tsunami": tsunami, "msg": msg}
        })
    except Exception as e:
        print("Error BMKG:", e)

    # 2. Data USGS (Seluruh Dunia M2.5+ 24 Jam Terakhir)
    try:
        usgs = ambil_json("https://usgs.gov")
        for feat in usgs.get("features", [])[:20]:
            props = feat["properties"]
            coords = feat["geometry"]["coordinates"]
            lon, lat, depth = coords[0], coords[1], round(coords[2], 1)
            mag = round(float(props["mag"]), 1)
            wilayah = props["place"] or "Wilayah Global"
            waktu_ms = props["time"]
            dt_utc = datetime.fromtimestamp(waktu_ms / 1000, tz=timezone.utc)
            waktu_str = dt_utc.strftime("%d %b %Y %H:%M:%S UTC")
            jarak = hitung_jarak(SLAT, SLON, lat, lon)
            status, tsunami, msg = buat_himbauan_ai(mag, f"{depth} km", wilayah, jarak)

            info_teks = (
                f"[GLOBAL] {wilayah}\n"
                f"{waktu_str} • {depth} km • Jarak SMI: {jarak} km"
            )
            daftar_gempa.append({
                "id": f"USGS-{feat['id']}",
                "timestamp": dt_utc.isoformat(),
                "mag": mag,
                "info": info_teks,
                "ai": {"status": status, "tsunami": tsunami, "msg": msg}
            })
    except Exception as e:
        print("Error USGS:", e)

    daftar_gempa.sort(key=lambda x: x["timestamp"], reverse=True)

    id_lama = ""
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                lama = json.load(f)
                if isinstance(lama, list) and lama:
                    id_lama = lama[0].get("id", "")
                elif isinstance(lama, dict) and lama.get("gempa"):
                    id_lama = lama["gempa"][0].get("id", "")
        except Exception:
            pass

    if daftar_gempa and daftar_gempa[0]["id"] != id_lama:
        top = daftar_gempa[0]
        kirim_ntfy(
            f"[{top['ai']['status']}] M {top['mag']}",
            f"{top['info']}\n{top['ai']['msg']}",
            "urgent" if top["mag"] >= 5.0 else "high"
        )

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(daftar_gempa, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()

