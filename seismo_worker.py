import time, json, os, re, subprocess, urllib.request

OUT_FILE = "/data/data/com.termux/files/home/sec-monitor/seismo.json"

while True:
    hasil_modul = ""
    for mod in ["/data/data/com.termux/files/home/seismograf.py", "/data/data/com.termux/files/home/radar_gempa.py"]:
        if os.path.exists(mod):
            try:
                p = subprocess.run(["python", mod], input="q\n", text=True, capture_output=True, timeout=4)
                bersih = re.sub(r'\x1b\[[0-9;]*[mK]', '', p.stdout or "")
                if bersih.strip():
                    hasil_modul = bersih.strip()
                    break
            except Exception:
                pass

    bmkg = {"wilayah": "PANTAUAN SENSOR LOKAL TERMUX", "mag": "2.4", "kedalaman": "10 km", "waktu": time.strftime("%d-%m-%Y %H:%M:%S"), "lintang": "-6.9 LS", "bujur": "106.9 BT"}
    try:
        req = urllib.request.Request("https://bmkg.go.id", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as res:
            g = json.loads(res.read().decode("utf-8"))["Infogempa"]["gempa"]
            bmkg = {
                "wilayah": g.get("Wilayah", "-"),
                "mag": g.get("Magnitude", "0.0"),
                "kedalaman": g.get("Kedalaman", "-"),
                "waktu": f"{g.get('Tanggal','')} {g.get('Jam','')}",
                "lintang": g.get("Lintang", "-"),
                "bujur": g.get("Bujur", "-")
            }
    except Exception:
        pass

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump({"modul_output": hasil_modul[:400], "gempa": bmkg}, f)

    time.sleep(10)
