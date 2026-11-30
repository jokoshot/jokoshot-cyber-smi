import time, json, os, re, subprocess, urllib.request

OUT_FILE = "/data/data/com.termux/files/home/sec-monitor/iss.json"
HOME_DIR = "/data/data/com.termux/files/home"
MODUL_TARGETS = ["nasa.py", "satelit_asli.py", "satelit.py", "multisatelit.py"]
trail = []

def baca_modul_termux():
    laporan = []
    lat_mod, lon_mod, alt_mod, vel_mod = None, None, None, None
    for nama in MODUL_TARGETS:
        path = os.path.join(HOME_DIR, nama)
        if not os.path.exists(path):
            continue
        try:
            p = subprocess.run(
                ["python", path],
                input="1\nq\n0\n",
                text=True,
                capture_output=True,
                timeout=6
            )
            bersih = re.sub(r'\x1b\[[0-9;]*[mK]', '', p.stdout or "")
            baris_valid = [b.strip() for b in bersih.splitlines() if b.strip() and not b.strip().startswith("===")]
            if baris_valid:
                laporan.append(f"[{nama.upper()}] " + " | ".join(baris_valid[-3:]))
                m_lat = re.search(r'(?:Lat|Lintang|LAT)[^\d\-]*([\-]?\d+\.\d+)', bersih, re.I)
                m_lon = re.search(r'(?:Lon|Bujur|LON)[^\d\-]*([\-]?\d+\.\d+)', bersih, re.I)
                m_alt = re.search(r'(?:Alt|Ketinggian|Tinggi)[^\d]*(\d+(?:\.\d+)?)', bersih, re.I)
                m_vel = re.search(r'(?:Vel|Kecepatan|Speed)[^\d]*(\d+(?:\.\d+)?)', bersih, re.I)
                if m_lat and m_lon:
                    lat_mod = float(m_lat.group(1))
                    lon_mod = float(m_lon.group(1))
                if m_alt:
                    alt_mod = float(m_alt.group(1))
                if m_vel:
                    vel_mod = float(m_vel.group(1))
        except Exception:
            pass
    return lat_mod, lon_mod, alt_mod, vel_mod, " // ".join(laporan)

while True:
    lat, lon, alt, vel, raw_modul = baca_modul_termux()
    vis = "TERMUX-MODUL"

    if lat is None or lon is None:
        try:
            req = urllib.request.Request("https://wheretheiss.at", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=5) as res:
                d = json.loads(res.read().decode("utf-8"))
                lat = round(float(d["latitude"]), 4)
                lon = round(float(d["longitude"]), 4)
                alt = round(float(d["altitude"]), 1)
                vel = round(float(d["velocity"]), 0)
                vis = d.get("visibility", "DAYLIGHT").upper()
        except Exception:
            lat = lat if lat is not None else -6.92
            lon = lon if lon is not None else 106.92
            alt = alt if alt is not None else 418.5
            vel = vel if vel is not None else 27580

    trail.append([round(lat, 4), round(lon, 4)])
    if len(trail) > 80:
        trail.pop(0)

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "alt": round(alt or 418.0, 1),
            "vel": round(vel or 27600, 0),
            "vis": vis,
            "trail": trail,
            "modul_raw": raw_modul[:500] if raw_modul else "Modul nasa.py & satelit_asli.py aktif.",
            "updated": time.strftime("%H:%M:%S WIB")
        }, f)

    time.sleep(6)
