import json, math, socket, ssl, struct, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
SLAT, SLON = -6.9277, 106.9300
CTX = ssl._create_unverified_context()

def resolve_dns(host):
    q = b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" + b"".join(bytes([len(p)]) + p.encode() for p in host.split(".")) + b"\x00\x00\x01\x00\x01"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(4)
    s.sendto(q, ("8.8.8.8", 53))
    r, _ = s.recvfrom(512)
    return socket.inet_ntoa(r[-4:])

_orig_getaddrinfo = socket.getaddrinfo
def _custom_getaddrinfo(host, port, *args, **kwargs):
    if host in ("data.bmkg.go.id", "earthquake.usgs.gov"):
        try: host = resolve_dns(host)
        except Exception: pass
    return _orig_getaddrinfo(host, port, *args, **kwargs)
socket.getaddrinfo = _custom_getaddrinfo

def jarak(la1, lo1, la2, lo2):
    R = 6371.0
    dl, dn = math.radians(la2-la1), math.radians(lo2-lo1)
    a = math.sin(dl/2)**2 + math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(dn/2)**2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)), 1)

def get_gempa():
    res = {"indonesia": list(), "dunia": list(), "sukabumi_alert": None}
    hdr = {"User-Agent": "Mozilla/5.0"}
    bmkg_u = "https://bmkg.go.id"
    for fn in ("gempaterkini.json", "gempadirasakan.json"):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(bmkg_u + fn, headers=hdr), timeout=8, context=CTX).read().decode())
            for g in d.get("Infogempa", {}).get("gempa", list()):
                la, lo = map(float, g.get("Coordinates", "0,0").split(","))
                j = jarak(SLAT, SLON, la, lo)
                it = {"sumber":"BMKG","waktu":f"{g.get('Tanggal')} {g.get('Jam')}","mag":float(g.get("Magnitude",0)),"kedalaman":g.get("Kedalaman"),"wilayah":g.get("Wilayah"),"lat":la,"lon":lo,"jarak_sukabumi_km":j}
                res["indonesia"].append(it)
                if j <= 150 and not res["sukabumi_alert"]: res["sukabumi_alert"] = it
        except Exception: pass
    usgs_u = "https://usgs.gov"
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(usgs_u, headers=hdr), timeout=8, context=CTX).read().decode())
        for f in d.get("features", list()):
            if len(res["dunia"]) >= 25: break
            p = f.get("properties", {})
            lo, la, dp = f.get("geometry", {}).get("coordinates", (0,0,0))
            j = jarak(SLAT, SLON, float(la), float(lo))
            it = {"sumber":"USGS","waktu":p.get("time"),"mag":round(float(p.get("mag") or 0),1),"kedalaman":f"{round(float(dp),1)} km","wilayah":p.get("place","Unknown"),"lat":float(la),"lon":float(lo),"jarak_sukabumi_km":j}
            res["dunia"].append(it)
            if j <= 150 and not res["sukabumi_alert"]: res["sukabumi_alert"] = it
    except Exception: pass
    return res

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/api/gempa"):
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
            self.wfile.write(json.dumps(get_gempa()).encode())
        else:
            self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers()
            self.wfile.write(open("/data/data/com.termux/files/home/sec-monitor/seismograf.html","rb").read())
HTTPServer(("0.0.0.0", 8090), H).serve_forever()
