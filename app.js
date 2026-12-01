GKwindow.AudioContext=function(){};window.webkitAudioContext=function(){};if(window.speechSynthesis)window.speechSynthesis.speak=function(){};HTMLMediaElement.prototype.play=function(){return Promise.resolve();};
const mods = [
  ["1","radar","Radar Sonar Gempa & Tsunami Dunia Live"],
  ["2","milsat","Radar Satelit Militer Dunia & TNI ID"],
  ["3","satelit","Monitor Spektrum Sinyal Satelit Global"],
  ["4","cuaca","Monitor Cuaca Sukabumi & Dunia Live"],
  ["5","osint","Lacak Akun Sosial Media (OSINT)"],
  ["6","forensik","Data Forensik Digital & Pelacak IP"],
  ["7","cybersec","Keamanan Digital Siber & Audit HP"],
  ["8","sirine","Sirine Peringatan Darurat + Suara AI"],
  ["9","gempa","Daftar Gempa Lokal & Dunia + GPS"],
  ["10","asisten","Asisten AI Ngobrol Suara Cewek"],
  ["11","cctv","Pantauan CCTV Seluruh Dunia Live"],
  ["12","cybermap","Peta Perang Siber (FortiGuard Map)"],
  ["13","pln","Monitor Gardu Listrik PLN (SCADA)"],
  ["14","udara","Radar Lalu Lintas Udara Live (ADS-B)"],
  ["15","audit","Audit Forensik & Deteksi Spyware (MVT)"],
  ["16","privasi","Pelindung Privasi & Enkripsi Data HP"],
  ["17","netmon","Monitor Latensi & Node Server Dunia"],
  ["18","radio","Radio Streaming & Berita Dunia Live"],
  ["19","gunung","Monitor Gunung Api Indonesia (PVMBG)"],
  ["20","suara","Suara Perempuan AI & Sirine Peringatan"],
  ["21","laut","Monitor Gelombang Laut + Suara AI"],
  ["22","nasa","Monitor NASA & Orbit Luar Angkasa + AI"],
  ["23","multisatelit","Pelacak 5 Satelit NORAD + Jarak Sukabumi"],
  ["24","satelitasli","Data Satelit Asli NORAD & CelesTrak"],
  ["25","ht","Radio Komunikasi HT / ATC Bandara Live"],
  ["26","spektrum","Spektrum Seismograf Gempa Live + Sirine"],
  ["27","auditreal","Audit Keamanan Sistem ADB Real"],
  ["28","htdunia","Radio HT & ATC Live Seluruh Dunia"],
  ["29","meteor","Radar Sensor Meteor NASA + Audio AI"],
  ["30","news","Radar Berita Terkini Indo & Dunia + AI"],
  ["0","shell","Masuk ke Terminal Linux Biasa"]
];
const tb = document.getElementById("modTable");
mods.forEach(m => {
  const tr = document.createElement("tr");
  tr.className = "mod-row";
  tr.innerHTML = `<td class="no-col">${m[0]}</td><td class="cmd-col">${m[1]}</td><td class="desc-col">${m[2]}</td>`;
  tr.onclick = () => execMod(m);
  tb.appendChild(tr);
});
let tmr = null;
function stopLive() { if (tmr) { clearInterval(tmr); tmr = null; } fetch("/stop").catch(()=>{}); }
function execMod(m) {
  stopLive();
  document.getElementById("con-title").innerHTML = `[LIVE #${m[0]} : ${m[1].toUpperCase()}] <button onclick="stopLive();this.parentElement.textContent='[STOPPED]'" style="float:right;background:#ef4444;color:#fff;border:none;padding:2px 8px;border-radius:4px;font-size:11px">STOP</button>`;
  document.getElementById("con-body").innerHTML = `<pre style="white-space:pre;overflow-x:auto;font-family:monospace;font-size:clamp(8px,2.2vw,12px);line-height:1.25;color:#10b981;background:#010308;padding:10px;border-radius:8px;max-height:360px;overflow-y:auto;border:1px solid rgba(16,185,129,0.25)">> Menghubungkan ${m[1]}...</pre>`;
  window.scrollTo({ top: 0, behavior: "smooth" });
  fetch("/start?cmd=" + encodeURIComponent(m[1])).then(r => r.json()).then(d => {
    const pre = document.querySelector("#con-body pre");
    if (pre) pre.textContent = d.output;
    tmr = setInterval(() => {
      fetch("/poll").then(r => r.json()).then(p => { if (pre && p.output) pre.textContent = p.output; }).catch(()=>{});
    }, 650);
  });
}
function runInput() {
  const v = document.getElementById("cmdInput").value.trim().toLowerCase();
  const f = mods.find(m => m[0] === v || m[1] === v);
  if (f) { execMod(f); document.getElementById("cmdInput").value = ""; }
}
document.getElementById("cmdInput").addEventListener("keypress", e => { if (e.key === "Enter") runInput(); });
const spec = document.getElementById("spec"), bars = [];
for (let i = 0; i < 19; i++) { const b = document.createElement("div"); b.className = "bar"; spec.appendChild(b); bars.push(b); }
let on = navigator."online";
function upd() {
  document.getElementById("led").classList.toggle("offline", !on);
  const st = document.getElementById("stxt");
  st.classList.toggle("online", !on);
  st.textContent = on ? "ONLINE" : "OFFLINE";
  [91,95,98,94].forEach((t, i) => {
    const v = on ? Math.min(100, t + (Math.floor(Math.random()*5)-2)) : 0;
    document.getElementById("b"+(i+1)).style.width = v + "%";
    document.getElementById("v"+(i+1)).textContent = v + "%";
  });
}
setInterval(() => bars.forEach(b => { b.style.height = on ? (Math.floor(Math.random()*80)+15)+"%" : "10%"; b.style.background = on ? "linear-gradient(to top,#06b6d4,#10b981)" : "#ef4444"; }), 200);
window.addEventListener("online", () => { on = true; upd(); });
window.addEventListener("online", () => { on = false; upd(); });
setTimeout(upd, 200); setInterval(() => { if (on) upd(); }, 2000);

function sendReply(){const el=document.getElementById("replyInput");const v=el.value.trim();if(tmr){fetch("/send?txt="+encodeURIComponent(v));el.value="";}}
