import json, math, os, ssl, urllib.request, urllib.parse
from datetime import datetime

# Koordinat Sukabumi
SLAT, SLON = -6.9277, 106.9300
CTX = ssl._create_unverified_context()

# Konfigurasi Telegram dari GitHub Secrets
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

def kirim_telegram(pesan):
    if not BOT_TOKEN or not CHAT_ID:
        print("Token/Chat ID Telegram belum diatur.")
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
        print("Notifikasi Telegram terkirim!")
    except Exception as e:
        print("Gagal kirim Telegram:", e)

def jarak(la1, lo1, la2, lo2):
    R = 6371.0
    dl, dn = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dl/2)**2 + math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(dn/2)**2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)

def get_gempa():
    res = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indonesia": [],
        "dunia": [],
        "sukabumi_alert": None
    }
    hdr = {"User-Agent": "Mozilla/5.0"}

    # 1. Ambil Data BMKG (URL Resmi)
    bmkg_u = "https://bmkg.go.id"
    for fn in ("gempaterkini.json", "gempadirasakan.json"):
        try:
            req = urllib.request.Request(bmkg_u + fn, headers=hdr)
            d = json.loads(urllib.request.urlopen(req, timeout=10, context=CTX).read().decode())
            for g in d.get("Infogempa", {}).get("gempa", []):
                la, lo = map(float, g.get("Coordinates", "0,0").split(","))
                j = jarak(SLAT, SLON, la, lo)
                it = {
                    "sumber": "BMKG",
                    "waktu": f"{g.get('Tanggal')} {g.get('Jam')}",
                    "mag": float(g.get("Magnitude", 0)),
                    "kedalaman": g.get("Kedalaman"),
                    "wilayah": g.get("Wilayah"),
                    "lat": la,
                    "lon": lo,
                    "jarak_sukabumi_km": j
                }
                res["indonesia"].append(it)
                if j <= 150 and not res["sukabumi_alert"]:
                    res["sukabumi_alert"] = it
        except Exception as e:
            print(f"Error BMKG ({fn}):", e)

    # 2. Ambil Data USGS (URL Resmi GeoJSON)
    usgs_u = "https://usgs.gov"
    try:
        req = urllib.request.Request(usgs_u, headers=hdr)
        d = json.loads(urllib.request.urlopen(req, timeout=10, context=CTX).read().decode())
        for f in d.get("features", []):
            if len(res["dunia"]) >= 25:
                break
            p = f.get("properties", {})
            lo, la, dp = f.get("geometry", {}).get("coordinates", (0, 0, 0))
            j = jarak(SLAT, SLON, float(la), float(lo))
            it = {
                "sumber": "USGS",
                "waktu": p.get("time"),
                "mag": round(float(p.get("mag") or 0), 1),
                "kedalaman": f"{round(float(dp), 1)} km",
                "wilayah": p.get("place", "Unknown"),
                "lat": float(la),
                "lon": float(lo),
                "jarak_sukabumi_km": j
            }
            res["dunia"].append(it)
            if j <= 150 and not res["sukabumi_alert"]:
                res["sukabumi_alert"] = it
    except Exception as e:
        print("Error USGS:", e)

    return res

if __name__ == "__main__":
    data_baru = get_gempa()
    
    # Cek apakah gempa bahaya ini sudah pernah dikirim sebelumnya agar tidak spam
    alert_terakhir = None
    if os.path.exists("seismo.json"):
        try:
            with open("seismo.json", "r") as f:
                data_lama = json.load(f)
                alert_terakhir = data_lama.get("sukabumi_alert")
        except Exception:
            pass

    # Simpan hasil terbaru ke seismo.json
    with open("seismo.json", "w") as f:
        json.dump(data_baru, f, indent=2)

    # Kirim Telegram HANYA jika ada gempa dekat Sukabumi DAN datanya baru
    alert_baru = data_baru.get("sukabumi_alert")
    if alert_baru and alert_baru != alert_terakhir:
        pesan = (
            f"🚨 <b>PERINGATAN GEMPA DEKAT SUKABUMI</b> 🚨\n\n"
            f"• <b>Sumber:</b> {alert_baru['sumber']}\n"
            f"• <b>Magnitudo:</b> M {alert_baru['mag']}\n"
            f"• <b>Jarak:</b> {alert_baru['jarak_sukabumi_km']} km dari Sukabumi\n"
            f"• <b>Kedalaman:</b> {alert_baru['kedalaman']}\n"
            f"• <b>Lokasi:</b> {alert_baru['wilayah']}\n"
            f"• <b>Waktu:</b> {alert_baru['waktu']}"
        )
        kirim_telegram(pesan)

