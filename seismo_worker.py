import json, math, os, ssl, time, urllib.request, urllib.parse

OUT_FILE = "seismo.json"
SLAT, SLON = -6.9277, 106.9300  # Koordinat Sukabumi
CTX = ssl._create_unverified_context()

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

def kirim_telegram(pesan):
    if not BOT_TOKEN or not CHAT_ID:
        print("Info: TELEGRAM_BOT_TOKEN atau TELEGRAM_CHAT_ID belum diset.")
        return
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": pesan,
        "parse_mode": "HTML"
    }).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=data)
        urllib.request.urlopen(req, timeout=10, context=CTX)
        print("Notifikasi Telegram berhasil dikirim!")
    except Exception as e:
        print("Gagal kirim Telegram:", e)

def hitung_jarak(la1, lo1, la2, lo2):
    R = 6371.0
    dl, dn = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dl/2)**2 + math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(dn/2)**2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)

def ambil_data_bmkg():
    hdr = {"User-Agent": "Mozilla/5.0"}
    url = "https://bmkg.go.id"
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=10, context=CTX) as res:
        g = json.loads(res.read().decode("utf-8"))["Infogempa"]["gempa"]
        
        coords = g.get("Coordinates", "0,0").split(",")
        la, lo = float(coords[0]), float(coords[1])
        jarak_smi = hitung_jarak(SLAT, SLON, la, lo)
        
        return {
            "wilayah": g.get("Wilayah", "-"),
            "mag": g.get("Magnitude", "0.0"),
            "kedalaman": g.get("Kedalaman", "-"),
            "waktu": f"{g.get('Tanggal', '')} {g.get('Jam', '')}",
            "lintang": g.get("Lintang", "-"),
            "bujur": g.get("Bujur", "-"),
            "potensi": g.get("Potensi", "-"),
            "dirasakan": g.get("Dirasakan", "-"),
            "jarak_sukabumi_km": jarak_smi
        }

if __name__ == "__main__":
    # Baca data lama untuk perbandingan notifikasi
    waktu_lama = ""
    if os.path.exists(OUT_FILE):
        try:
            with open(OUT_FILE, "r", encoding="utf-8") as f:
                data_lama = json.load(f)
                waktu_lama = data_lama.get("gempa", {}).get("waktu", "")
        except Exception:
            pass

    try:
        bmkg = ambil_data_bmkg()
        status_teks = f"BMKG LIVE | Jarak ke Sukabumi: {bmkg['jarak_sukabumi_km']} km | {bmkg['potensi']}"
        
        # Simpan ke seismo.json
        with open(OUT_FILE, "w", encoding="utf-8") as f:
            json.dump({"modul_output": status_teks, "gempa": bmkg}, f, indent=2)
        print("Berhasil update seismo.json:", bmkg["wilayah"])

        # Kirim notifikasi Telegram jika ada gempa baru DAN (jarak <= 200 km dari Sukabumi ATAU Magnitudo >= 5.0)
        mag_float = float(bmkg["mag"])
        if bmkg["waktu"] != waktu_lama and (bmkg["jarak_sukabumi_km"] <= 200 or mag_float >= 5.0):
            pesan = (
                f"⚠️ <b>INFO GEMPA TERKINI (BMKG)</b> ⚠️\n\n"
                f"• <b>Magnitudo:</b> M {bmkg['mag']}\n"
                f"• <b>Lokasi:</b> {bmkg['wilayah']}\n"
                f"• <b>Jarak ke Sukabumi:</b> {bmkg['jarak_sukabumi_km']} km\n"
                f"• <b>Kedalaman:</b> {bmkg['kedalaman']}\n"
                f"• <b>Waktu:</b> {bmkg['waktu']}\n"
                f"• <b>Potensi:</b> {bmkg['potensi']}"
            )
            kirim_telegram(pesan)

    except Exception as e:
        print("Gagal mengambil data BMKG:", e)

