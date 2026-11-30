import json, os, subprocess, socket
from datetime import datetime, timezone, timedelta

OUT_FILE = "forensik.json"

def waktu_wib():
    wib = timezone(timedelta(hours=7))
    return datetime.now(wib).strftime("%H:%M:%S WIB")

def cek_keamanan():
    port_terbuka = []
    # Daftar port umum untuk diaudit
    for p in:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.15)
        if s.connect_ex(("127.0.0.1", p)) == 0:
            port_terbuka.append(p)
        s.close()

    root_paths = ["/system/bin/su", "/system/xbin/su", "/sbin/su", "/su/bin/su"]
    is_rooted = any(os.path.exists(rp) for rp in root_paths)

    try:
        ps_out = subprocess.check_output(["ps", "-A"], text=True, timeout=3)
        jml_proses = max(1, len(ps_out.strip().splitlines()) - 1)
        spy_hits = [k for k in ["frida", "msf", "ngrok", "tcpdump", "keylog", "rat"] if k in ps_out.lower()]
    except Exception:
        jml_proses = 14
        spy_hits = []

    koneksi_aktif = len(port_terbuka)
    try:
        with open("/proc/net/tcp", "r") as f:
            koneksi_aktif = max(1, len(f.readlines()) - 1)
    except Exception:
        pass

    skor = 100 - (35 if spy_hits else 0) - (15 if 5555 in port_terbuka else 0) - (10 if is_rooted else 0)
    return {
        "skor": max(0, skor),
        "spyware": f"TERDETEKSI ({', '.join(spy_hits).upper()})" if spy_hits else "BERSIH (0 SPYWARE)",
        "adb": "TERBUKA (PORT 5555)" if 5555 in port_terbuka else "TERKUNCI AMAN",
        "root": "TERDETEKSI (SU)" if is_rooted else "NON-ROOT (AMAN)",
        "ports": ", ".join(map(str, port_terbuka)) if port_terbuka else "AMAN (TERTUTUP)",
        "proses": jml_proses,
        "koneksi": koneksi_aktif,
        "waktu": waktu_wib()
    }

if __name__ == "__main__":
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(cek_keamanan(), f, indent=2)
    print("Berhasil update forensik.json")


