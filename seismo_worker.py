import json, math, os, requests, urllib3
from datetime import datetime, timezone

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

OUT_FILE = "seismo.json"
SLAT, SLON = -6.9277, 106.9300
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
    "Accept": "application/json"
}

def kirim_ntfy(judul, pesan, prioritas="high"):
    if not NTFY_TOPIC:
        return
    try:
        requests.post(
            f"https://ntfy.sh{NTFY_TOPIC}",
            data=pesan.encode("utf-8"),
            headers={"Title": judul.encode("utf-8"), "Priority": prioritas, "Tags": "rotating_light,warning"},
            timeout=10
        )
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
            f"Segera jauhi pantai menuju tempat tinggi!"
        )
    elif m >= 5.0:
        return "WASPADA GEMPA KUAT", False, (
            f"Gempa signifikan magnitudo {m} terdeteksi di {wilayah}. Waspada gempa susulan."
        )
    elif m >= 3.5:
        return "GEMPA DIRASAKAN", False, (
            f"Terdeteksi gempa magnitudo {m} di {wilayah} kedalaman {kedalaman}. Tetap waspada."
        )
    else:
        return "INFO GEMPA DUNIA", False, f"Gempa magnitudo {m} tercatat di {wilayah}."

def main():
    daftar_gempa = []

    # 1. Sumber Global Utama: USGS Earthquake API (Seluruh Dunia M2.5+)
    try:
        r = requests.get(
            "https://usgs.gov",
            headers=HEADERS,
            timeout=20
        )
        r.raise_for_status()
        usgs = r.json()
        for feat in usgs.get("features", []):
            props = feat["properties"]
            coords = feat["geometry"]["coordinates"]
            lon, lat, depth = coords[0], coords[1], round(float(coords[2] or 0), 1)
            mag = round(float(props["mag"] or 0), 1)
            wilayah = props.get("place") or "Wilayah Global"
            waktu_ms = props["time"]
            dt_utc = datetime.fromtimestamp(waktu_ms / 1000, tz=timezone.utc)
            waktu_str = dt_utc.strftime("%d %b %Y %H:%M:%S UTC")
            jarak = hitung_jarak(SLAT, SLON, lat, lon)
            status, tsunami, msg = buat_himbauan_ai(mag, f"{depth} km", wilayah, jarak)

            daftar_gempa.append({
                "id": f"USGS-{feat['id']}",
                "timestamp": dt_utc.isoformat(),
                "mag": mag,
                "info": f"[GLOBAL] {wilayah}\n{waktu_str} • {depth} km • Jarak SMI: {jarak} km",
                "ai": {"status": status, "tsunami": tsunami, "msg": msg}
            })
        print(f"Berhasil ambil {len(daftar_gempa)} data dari USGS.")
    except Exception as e:
        print("Error USGS:", repr(e))

    # 2. Sumber Global Cadangan: EMSC SeismicPortal (jika USGS gangguan)
    if not daftar_gempa:
        try:
            r_emsc = requests.get(
                "https://seismicportal.eu",
                headers=HEADERS,
                timeout=20
            )
            r_emsc.raise_for_status()
            emsc = r_emsc.json()
            for feat in emsc.get("features", []):
                p = feat["properties"]
                lat, lon = float(p["lat"]), float(p["lon"])
                depth = round(float(p.get("depth", 0)), 1)
                mag = round(float(p.get("mag", 0)), 1)
                wilayah = p.get("flynn_region") or "Global Region"
                waktu_str = p.get("time", "")
                jarak = hitung_jarak(SLAT, SLON, lat, lon)
                status, tsunami, msg = buat_himbauan_ai(mag, f"{depth} km", wilayah, jarak)

                daftar_gempa.append({
                    "id": f"EMSC-{feat.get('id', waktu_str)}",
                    "timestamp": waktu_str,
                    "mag": mag,
                    "info": f"[EMSC GLOBAL] {wilayah}\n{waktu_str} • {depth} km • Jarak SMI: {jarak} km",
                    "ai": {"status": status, "tsunami": tsunami, "msg": msg}
                })
            print(f"Berhasil ambil {len(daftar_gempa)} data dari EMSC.")
        except Exception as e:
            print("Error EMSC:", repr(e))

    # 3. Sumber Lokal Indonesia: BMKG
    try:
        r_bmkg = requests.get(
            "https://bmkg.go.id",
            headers=HEADERS,
            timeout=15,
            verify=False
        )
        r_bmkg.raise_for_status()
        g = r_bmkg.json()["Infogempa"]["gempa"]
        lat, lon = map(float, g["Coordinates"].split(","))
        jarak = hitung_jarak(SLAT, SLON, lat, lon)
        status, tsunami, msg = buat_himbauan_ai(
            g["Magnitude"], g["Kedalaman"], g["Wilayah"], jarak, g.get("Potensi", "")
        )
        daftar_gempa.append({
            "id": f"BMKG-{g['DateTime']}",
            "timestamp": g["DateTime"],
            "mag": float(g["Magnitude"]),
            "info": f"[BMKG] {g['Wilayah']}\n{g['Tanggal']} {g['Jam']} • {g['Kedalaman']} • Jarak SMI: {jarak} km",
            "ai": {"status": status, "tsunami": tsunami, "msg": msg}
        })
        print("Berhasil ambil data BMKG.")
    except Exception as e:
        print("Error BMKG:", repr(e))

    daftar_gempa.sort(key=lambda x: str(x["timestamp"]), reverse=True)

    id_lama = ""
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                lama = json.load(f)
                if isinstance(lama, list) and lama:
                    id_lama = lama[0].get("id", "")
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

