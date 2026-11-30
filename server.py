import http.server, socketserver, subprocess, json, urllib.parse, os, re, threading, time

HOME = os.path.expanduser("~")
NAME_TO_NO = {
    "radar":"1","milsat":"2","satelit":"3","cuaca":"4","osint":"5","forensik":"6",
    "cybersec":"7","sirine":"8","gempa":"9","asisten":"10","cctv":"11",
    "pln":"13","udara":"14","audit":"15","privasi":"16","netmon":"17","radio":"18",
    "gunung":"19","suara":"20","laut":"21","nasa":"22","multisatelit":"23","satelitasli":"24",
    "ht":"25","spektrum":"26","auditreal":"27","htdunia":"28","meteor":"29","news":"30","shell":"0"
}

active_proc = None
latest_screen = "Siap menjalankan modul..."

def reader_thread(proc):
    global latest_screen
    buf = ""
    last_push = time.time()
    while proc.poll() is None:
        ch = proc.stdout.read(1)
        if not ch: break
        buf += ch
        now = time.time()
        if "\x1b[H" in buf or "\x1b[2J" in buf or (now - last_push > 0.25 and buf.strip()):
            frames = re.split(r'\x1b\[2J|\x1b\[H|\x1b\[3J', buf)
            clean_frames = [re.sub(r'\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', f).strip() for f in frames if f.strip()]
            if clean_frames:
                cand = clean_frames.pop()
                if "JOKOSHOT" not in cand or "Pilih" not in cand:
                    latest_screen = cand
            if len(frames) > 1: buf = frames.pop()
            last_push = now
    if buf.strip():
        latest_screen = re.sub(r'\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', buf).strip()

def stop_active():
    global active_proc
    if active_proc and active_proc.poll() is None:
        active_proc.terminate()
        try: active_proc.wait(timeout=1)
        except: active_proc.kill()
    active_proc = None

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.join(HOME, "sec-monitor"), **kwargs)
    def log_message(self, format, *args): pass
    def do_GET(self):
        global active_proc, latest_screen
        qs = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        if self.path.startswith("/start"):
            cmd = qs.get("cmd", "").strip().lower()
            no = NAME_TO_NO.get(cmd, cmd)
            stop_active()
            latest_screen = f"Membuka Modul #{no} ({cmd})..."
            env = os.environ.copy(); env["PYTHONUNBUFFERED"] = "1"
            active_proc = subprocess.Popen(
                ["python3", "-u", os.path.join(HOME, "command_center.py")],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, cwd=HOME, env=env
            )
            threading.Thread(target=reader_thread, args=(active_proc,), daemon=True).start()
            time.sleep(0.35)
            try:
                active_proc.stdin.write(no + "\n")
                active_proc.stdin.flush()
            except: pass
            time.sleep(0.5)
            self.send_json({"output": latest_screen})
        elif self.path.startswith("/send"):
            txt = qs.get("txt", "")
            if active_proc and active_proc.poll() is None:
                try: active_proc.stdin.write(txt + "\n"); active_proc.stdin.flush()
                except: pass
            time.sleep(0.4)
            self.send_json({"output": latest_screen})
        elif self.path.startswith("/poll"): self.send_json({"output": latest_screen})
        elif self.path.startswith("/stop"): stop_active(); self.send_json({"output": "[STREAM DIHENTIKAN]"})
        else: super().do_GET()
    def send_json(self, data):
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(data).encode())

socketserver.ThreadingTCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("", 8080), Handler) as httpd:
    print("JOKOSHOT SYNC 100% AKTIF!")
    httpd.serve_forever()
