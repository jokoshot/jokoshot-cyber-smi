import json, math, os, ssl, urllib.request, urllib.parse

OUT_FILE = "seismo.json"
SLAT, SLON = -6.9277, 106.9300
CTX = ssl._create_unverified_context()

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

def kirim_telegram(pesan):
    if not BOT_TOKEN or not CHAT_ID:
        print("Token/Chat ID belum diset.")
        return
    url = f"https://telegram.org{BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": pesan, "parse_mode": "HTML"}).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    urllib.request.urlopen(req, timeout=10, context=CTX)
    print("Notifikasi Telegram terkirim!")

def hitung_jarak(la1, lo1, la2, lo2):
    R = 6371.0
    dl, dn = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dl/2)**2 + math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(dn/2)**2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)

if __name__ == "__main__":
    req = urllib.request.Request("https://bmkg.go.id", headers={"User-Agent": "Mozilla/5.0"})
    g = json.loads(urllib.request.urlopen(req, timeout=10, context=CTX).read().decode("utf-8"))["Infogempa"]["gempa"]
    
    coords = g.get("Coordinates", "0,0").split(",")
    jarak_smi = hitung_jarak(SLAT, SLON, float(coords[0]), float(coords[1]))
    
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

    pesan = (
        f"🚨 <b>TES NOTIFIKASI GEMPA (BMKG)</b>\n\n"
        f"• <b>Magnitudo:</b> M {bmkg['mag']}\n"
        f"• <b>Lokasi:</b> {bmkg['wilayah']}\n"
        f"• <b>Jarak ke Sukabumi:</b> {jarak_smi} km\n"
        f"• <b>Waktu:</b> {bmkg['waktu']}"
    )
    kirim_telegram(pesan)

