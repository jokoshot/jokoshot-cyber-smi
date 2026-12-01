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

def buat_himbauan_ai(mag, kedalaman_str, wilayah, jarak_km, potensi=""):
    try:
        depth = int(''.join(filter(str.isdigit, str(kedalaman_str))))
    except:
        depth = 10

    is_tsunami = "berpotensi tsunami" in potensi.lower() and "tidak" not in potensi.lower()
    if not potensi and mag >= 6.8 and depth <= 40:
        is_tsunami = True

    if is_tsunami:
        status = "BAHAYA TSUNAMI"
        pesan = (
            f"PERINGATAN TSUNAMI! Gempa besar magnitudo {mag} terdeteksi di {wilayah}. "
            f"Berpotensi memicu gelombang tsunami. Masyarakat pesisir segera menjauh dari pantai menuju tempat tinggi!"
        )
    elif mag >= 5.0:
        status = "WASPADA GEMPA KUAT"
        pesan = (
            f"Gempa signifikan magnitudo {mag} kedalaman {depth} km di {wilayah}, "
            f"berjarak {jarak_km} km dari Sukabumi. Waspada gempa susulan dan jauhi bangunan retak."
        )
    elif mag >= 3.5:
        status = "GEMPA DIRASAKAN"
        pesan = (
            f"Gempa magnitudo {mag} terdeteksi di {wilayah} ({jarak_km} km dari Sukabumi). "
            f"Guncangan ringan hingga sedang dapat dirasakan. Tetap tenang dan pantau informasi resmi."
        )
    else:
        status = "GEMPA MIKRO / KECIL"
        pesan = (
            f"Aktivitas gempa kecil magnitudo {mag} tercatat di {wilayah} pada kedalaman {depth} km. "
            f"Tidak berpotensi tsunami."
        )

    return status, pesan, is_tsunami

def get_gempa():
    res = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indonesia": [],
        "dunia": [],
        "sukabumi_alert": None
    }
    hdr = {"User-Agent": "Mozilla/5.0"}

    # 1. Ambil Data BMKG
    bmkg_u = "https://bmkg.go.id"
    for fn in ("gempaterkini.json", "gempadirasakan.json"):
        try:
            req = urllib.request.Request(bmkg_u + fn, headers=hdr)
            d = json.loads(urllib.request.urlopen(req, timeout=10, context=CTX).read().decode())
            for g in d.get("Infogempa", {}).get("gempa", []):
                la, lo = map(float, g.get("Coordinates", "0,0").split(","))
                j = jarak(SLAT, SLON, la, lo)
                mag_val = float(g.get("Magnitude", 0))
                ked_val = g.get("Kedalaman", "")
                wil_val = g.get("Wilayah", "")
                pot_val = g.get("Potensi", "")
                status_ai, pesan_ai, is_tsunami = buat_himbauan_ai(mag_val, ked_val, wil_val, j, pot_val)
                it = {
                    "sumber": "BMKG",
                    "waktu": f"{g.get('Tanggal')} {g.get('Jam')}",
                    "mag": mag_val,
                    "kedalaman": ked_val,
                    "wilayah": wil_val,
                    "lat": la,
                    "lon": lo,
                    "jarak_sukabumi_km": j,
                    "status_ai": status_ai,
                    "himbauan_ai": pesan_ai,
                    "is_tsunami": is_tsunami
                }
                res["indonesia"].append(it)
                if j <= 150 and not res["sukabumi_alert"]:
                    res["sukabumi_alert"] = it
        except Exception as e:
            print(f"Error BMKG ({fn}):", e)

    # 2. Ambil Data USGS
    usgs_u = "https://usgs.gov"
    try:
        req = urllib.request.Request(usgs_u, headers=hdr)
        d = json.loads(urllib.request.urlopen(req, timeout=10, context=CTX).read().decode())
        for f in d.get("features", []):
            if len(res["dunia"]) >= 25:
                break
            p = f.get("properties", {})
            lo, la, dp = f.get("geometry", {}).get("coordinates", [0, 0, 0])
            j = jarak(SLAT, SLON, float(la), float(lo))
            mag_val = round(float(p.get("mag") or 0), 1)
            ked_val = f"{round(float(dp), 1)} km"
            wil_val = p.get("place", "Unknown")
            status_ai, pesan_ai, is_tsunami = buat_himbauan_ai(mag_val, ked_val, wil_val, j, "")
            it = {
                "sumber": "USGS",
                "waktu": p.get("time"),
                "mag": mag_val,
                "kedalaman": ked_val,
                "wilayah": wil_val,
                "lat": float(la),
                "lon": float(lo),
                "jarak_sukabumi_km": j,
                "status_ai": status_ai,
                "himbauan_ai": pesan_ai,
                "is_tsunami": is_tsunami
            }
            res["dunia"].append(it)
            if j <= 150 and not res["sukabumi_alert"]:
                res["sukabumi_alert"] = it
    except Exception as e:
        print("Error USGS:", e)

    return res

if __name__ == "__main__":
    data_baru = get_gempa()

    alert_terakhir = None
    if os.path.exists("seismo.json"):
        try:
            with open("seismo.json", "r") as f:
                data_lama = json.load(f)
                alert_terakhir = data_lama.get("sukabumi_alert")
        except Exception:
            pass

    with open("seismo.json", "w") as f:
        json.dump(data_baru, f, indent=2)

    alert_baru = data_baru.get("sukabumi_alert")
    if alert_baru and alert_baru != alert_terakhir:
        pesan = (
            f"🚨 <b>{alert_baru['status_ai']} - DEKAT SUKABUMI</b> 🚨\n\n"
            f"• <b>Sumber:</b> {alert_baru['sumber']}\n"
            f"• <b>Magnitudo:</b> M {alert_baru['mag']}\n"
            f"• <b>Jarak:</b> {alert_baru['jarak_sukabumi_km']} km dari Sukabumi\n"
            f"• <b>Kedalaman:</b> {alert_baru['kedalaman']}\n"
            f"• <b>Lokasi:</b> {alert_baru['wilayah']}\n"
            f"• <b>Waktu:</b> {alert_baru['waktu']}\n\n"
            f"🤖 <b>Himbauan AI:</b>\n{alert_baru['himbauan_ai']}"
        )
        kirim_telegram(pesan)

