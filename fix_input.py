p_html = "/data/data/com.termux/files/home/sec-monitor/index.html"
h = open(p_html).read()
if "replyInput" not in h:
    box = '<div style="display:flex;gap:6px;margin-top:8px"><input type="text" id="replyInput" placeholder="Ketik jawaban/pilihan untuk modul aktif..." style="flex:1;background:#020408;border:1px solid #10b981;color:#10b981;padding:7px 10px;border-radius:6px;font-size:0.8rem;outline:none" onkeypress="if(event.key===\'Enter\')sendReply()"><button onclick="sendReply()" style="background:rgba(16,185,129,0.2);border:1px solid #10b981;color:#10b981;padding:0 12px;border-radius:6px;font-weight:bold;font-size:0.78rem">KIRIM</button></div>'
    h = h.replace('<div id="con-body">Menunggu perintah modul (0-30)... Semua sensor jaringan & keamanan siaga.</div>', '<div id="con-body">Menunggu perintah modul (0-30)... Semua sensor jaringan & keamanan siaga.</div>' + box)
    open(p_html, "w").write(h)

p_js = "/data/data/com.termux/files/home/sec-monitor/app.js"
j = open(p_js).read()
if "function sendReply" not in j:
    j += '\nfunction sendReply(){const el=document.getElementById("replyInput");const v=el.value.trim();if(tmr){fetch("/send?txt="+encodeURIComponent(v));el.value="";}}\n'
    open(p_js, "w").write(j)
print("KOLOM INTERAKTIF BERHASIL DITAMBAHKAN!")
