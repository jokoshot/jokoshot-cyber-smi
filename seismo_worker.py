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

if __name__ == "__main__":
    waktu_lama = ""
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                waktu_lama = json.load(f).get("gempa", {}).get("waktu", "")
        except Exception:
            pass

    try:
        req = urllib.request.Request("https://bmkg.go.id", headers={"User-Agent": "Mozilla/5.0"})
        g = json.loads(urllib.request.urlopen(req, timeout=10, context=CTX).read().decode("utf-8"))["Infogempa"]["gempa"]
        
        coords = g.get("Coordinates", "0,0").split(",")
        jarak_smi = hitung_jarak(SLAT, SLON, float(coords), float(coords))
        
        bmkg = {
            "wilayah": g.get("Wilayah", "-"),
            "mag": g.get("Magnitude", "0.0"),
            "kedalaman": g.get("Kedalaman", "-"),
            "waktu": f"{g.get('Tanggal', '')} {g.get('Jam', '')}",
            "lintang": g.get("Lintang", "-"),
            "bujur": g.get("Bujur", "-"),
            "potensi": g.get("Potensi", "-"),
            "jarak_sukabumi_km": jarak_smi
        }

        with open(OUT_FILE, "w", encoding="utf-8") as f:
            json.dump({"modul_output": f"BMKG LIVE | Jarak: {jarak_smi} km", "gempa": bmkg}, f, indent=2)
        print("Berhasil update seismo.json:", bmkg["wilayah"])

        # Kirim notifikasi HP jika ada gempa baru DAN (jarak <= 200 km dari Sukabumi ATAU Magnitudo >= 5.0)
        mag_float = float(bmkg["mag"])
        if bmkg["waktu"] != waktu_lama and (jarak_smi <= 200 or mag_float >= 5.0):
            judul = f"GEMPA M {bmkg['mag']} ({jarak_smi} km dr Sukabumi)"
            pesan = (
                f"Lokasi: {bmkg['wilayah']}\n"
                f"Kedalaman: {bmkg['kedalaman']}\n"
                f"Waktu: {bmkg['waktu']}\n"
                f"Potensi: {bmkg['potensi']}"
            )
            kirim_ntfy(judul, pesan, prioritas="urgent" if jarak_smi <= 100 else "high")

    except Exception as e:
        print("Gagal ambil data BMKG:", e)

