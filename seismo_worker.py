import json, math, os, ssl, urllib.request

OUT_FILE = "seismo.json"
SLAT, SLON = -6.9277, 106.9300
CTX = ssl._create_unverified_context()
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "")

def kirim_ntfy(judul, pesan, prioritas="high"):
    if not NTFY_TOPIC:
        print("Info: NTFY_TOPIC belum diset di GitHub Secrets.")
        return
    url = f"https://ntfy.sh{NTFY_TOPIC}"
    headers = {
        "Title": judul.encode("utf-8"),
        "Priority": prioritas,
        "Tags": "rotating_light,warning"
    }
    try:
        req = urllib.request.Request(url, data=pesan.encode("utf-8"), headers=headers, method="POST")
        urllib.request.urlopen(req, timeout=10, context=CTX)
        print("Notifikasi ntfy berhasil dikirim!")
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
            f"PERINGATAN TSUNAMI! Gempa besar magnitudo {m} di {wilayah} ({jarak_km} km dari Sukabumi). "
            f"Segera jauhi pantai menuju tempat tinggi sekarang juga!"
        )
    elif m >= 5.0:
        return "WASPADA GEMPA KUAT", False, (
            f"Gempa signifikan magnitudo {m} kedalaman {kedalaman} di {wilayah} ({jarak_km} km dari Sukabumi). "
            f"Waspada gempa susulan dan jauhi bangunan retak."
        )
    elif m >= 3.5:
        return "GEMPA DIRASAKAN", False, (
            f"Gempa magnitudo {m} terdeteksi di {wilayah} ({jarak_km} km dari Sukabumi). "
            f"Guncangan dapat dirasakan, tetap tenang dan waspada."
        )
    return "GEMPA KECIL / MIKRO", False, (
        f"Aktivitas gempa kecil magnitudo {m} di {wilayah} kedalaman {ked}. Tidak berpotensi tsunami."
    )

def format_gempa(g):
    coords = g.get("Coordinates", "0,0").split(",")
    lat_val = float(coords.pop(0))
    lon_val = float(coords.pop(0))
    jarak_smi = hitung_jarak(SLAT, SLON, lat_val, lon_val)
    mag_val = g.get("Magnitude", "0.0")
    ked_val = g.get("Kedalaman", "-")
    wil_val = g.get("Wilayah", "-")
    pot_val = g.get("Potensi", "Tidak berpotensi tsunami")
    st_ai, is_tsu, msg_ai = buat_himbauan_ai(mag_val, ked_val, wil_val, jarak_smi, pot_val)
    return {
        "wilayah": wil_val,
        "mag": mag_val,
        "kedalaman": ked_val,
        "waktu": f"{g.get('Tanggal', '')} {g.get('Jam', '')}",
        "lintang": g.get("Lintang", "-"),
        "bujur": g.get("Bujur", "-"),
        "potensi": pot_val,
        "dirasakan": g.get("Dirasakan", "-"),
        "jarak_sukabumi_km": jarak_smi,
        "status_ai": st_ai,
        "himbauan_ai": msg_ai,
        "is_tsunami": is_tsu
    }

if __name__ == "__main__":
    waktu_lama = ""
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                waktu_lama = json.load(f).get("gempa", {}).get("waktu", "")
        except Exception:
            pass

    hdr = {"User-Agent": "Mozilla/5.0"}
    try:
        # 1. Gempa terbaru (autogempa)
        req1 = urllib.request.Request("https://bmkg.go.id", headers=hdr)
        g_auto = json.loads(urllib.request.urlopen(req1, timeout=10, context=CTX).read().decode("utf-8"))["Infogempa"]["gempa"]
        bmkg = format_gempa(g_auto)

        # 2. Daftar gempa kecil (dirasakan) & besar (M 5.0+)
        daftar_semua = [bmkg]
        for ep in ("gempadirasakan.json", "gempaterkini.json"):
            try:
                r_list = urllib.request.Request(f"https://bmkg.go.id{ep}", headers=hdr)
                d_list = json.loads(urllib.request.urlopen(r_list, timeout=10, context=CTX).read().decode("utf-8"))
                for item in d_list.get("Infogempa", {}).get("gempa", [])[:8]:
                    daftar_semua.append(format_gempa(item))
            except Exception:
                pass

        with open(OUT_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "judul_output": f"BMKG LIVE | Jarak: {bmkg['jarak_sukabumi_km']} km",
                "gempa": bmkg,
                "daftar_gempa": daftar_semua
            }, f, indent=2)
        print("Berhasil update seismo.json:", bmkg["wilayah"])

        mag_float = float(bmkg["mag"])
        if bmkg["waktu"] != waktu_lama and (bmkg["jarak_sukabumi_km"] <= 200 or mag_float >= 5.0):
            judul = f"{bmkg['status_ai']} M {bmkg['mag']} ({bmkg['jarak_sukabumi_km']} km dr Sukabumi)"
            pesan = (
                f"Lokasi: {bmkg['wilayah']}\n"
                f"Kedalaman: {bmkg['kedalaman']}\n"
                f"Waktu: {bmkg['waktu']}\n"
                f"Potensi: {bmkg['potensi']}\n\n"
                f"Himbauan AI: {bmkg['himbauan_ai']}"
            )
            kirim_ntfy(judul, pesan, prioritas="urgent" if bmkg["jarak_sukabumi_km"] <= 100 else "high")
    except Exception as e:
        print("Gagal ambil data BMKG:", e)

