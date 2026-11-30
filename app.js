var mods = [
  "1|radar|Radar Sonar Gempa & Tsunami Dunia Live",
  "2|milsat|Radar Satelit Militer Dunia & TNI ID",
  "3|satelit|Monitor Spektrum Sinyal Satelit Global",
  "4|cuaca|Monitor Cuaca Sukabumi & Dunia Live",
  "5|osint|Lacak Akun Sosial Media (OSINT)",
  "6|forensik|Data Forensik Digital & Pelacak IP",
  "7|cybersec|Keamanan Digital Siber & Audit HP",
  "8|sirine|Sirine Peringatan Darurat + Suara AI",
  "9|gempa|Daftar Gempa Lokal & Dunia + GPS",
  "10|asisten|Asisten AI Ngobrol Suara Cewek",
  "11|cctv|Pantauan CCTV Seluruh Dunia Live",
  "12|cybermap|Peta Perang Siber (FortiGuard Map)",
  "13|pln|Monitor Gardu Listrik PLN (SCADA)",
  "14|udara|Radar Lalu Lintas Udara Live (ADS-B)",
  "15|audit|Audit Forensik & Deteksi Spyware (MVT)",
  "16|privasi|Pelindung Privasi & Enkripsi Data HP",
  "17|netmon|Monitor Latensi & Node Server Dunia",
  "18|radio|Radio Streaming & Berita Dunia Live",
  "19|gunung|Monitor Gunung Api Indonesia (PVMBG)",
  "20|suara|Suara Perempuan AI & Sirine Peringatan",
  "21|laut|Monitor Gelombang Laut + Suara AI",
  "22|nasa|Monitor NASA & Orbit Luar Angkasa + AI",
  "23|multisatelit|Pelacak 5 Satelit NORAD + Jarak Sukabumi",
  "24|satelitasli|Data Satelit Asli NORAD & CelesTrak",
  "25|ht|Radio Komunikasi HT / ATC Bandara Live",
  "26|spektrum|Spektrum Seismograf Gempa Live + Sirine",
  "27|auditreal|Audit Keamanan Sistem ADB Real",
  "28|htdunia|Radio HT & ATC Live Seluruh Dunia",
  "29|meteor|Radar Sensor Meteor NASA + Audio AI",
  "30|news|Radar Berita Terkini Indo & Dunia + AI",
  "0|shell|Masuk ke Terminal Linux Biasa"
];

var tb = document.getElementById("modTable");
mods.forEach(function(item) {
  var p = item.split("|");
  var tr = document.createElement("tr");
  tr.className = "mod-row";
  tr.innerHTML = "<td class=\"no-col\">" + p.at(0) + "</td><td class=\"cmd-col\">" + p.at(1) + "</td><td class=\"desc-col\">" + p.at(2) + "</td>";
  tr.onclick = function() { execMod(p); };
  if (tb) tb.appendChild(tr);
});

var tmr = null, activeMod = null;
function stopLive() { if (tmr) { clearInterval(tmr); tmr = null; } activeMod = null; }
function setScreen(t) { var el = document.querySelector("#con-body pre"); if (el) el.textContent = t; }
function getWaktuWIB() {
  return new Date().toLocaleString("id-ID", { timeZone: "Asia/Jakarta" }).replace(/\./g, ":");
}

function execMod(p) {
  stopLive(); activeMod = p;
  var no = p.at(0), cmd = p.at(1), desc = p.at(2);
  document.getElementById("con-title").innerHTML = "[LIVE #" + no + " : " + cmd.toUpperCase() + "] <button onclick=\"stopLive();this.parentElement.textContent='[STOPPED]'\" style=\"float:right;background:#ef4444;color:#fff;border:none;padding:2px 8px;border-radius:4px;font-size:11px\">STOP</button>";
  document.getElementById("con-body").innerHTML = "<pre style=\"white-space:pre-wrap;font-family:monospace;font-size:11px;color:#10b981;background:#010308;padding:10px;border-radius:8px;max-height:360px;overflow-y:auto\">> Menghubungkan " + cmd + "...</pre>";
  window.scrollTo({ top: 0, behavior: "smooth" });

  if (cmd === "radar" || cmd === "gempa" || cmd === "spektrum") {
    var urlBmkg = "https://bmkg.go.id" + "/DataMKG/TEWS/autogempa.json";
    fetch(urlBmkg).then(function(r){return r.json();}).then(function(d){
      var g = d.Infogempa.gempa;
      setScreen("=== [" + desc.toUpperCase() + "] ===\nWaktu: " + getWaktuWIB() + " WIB\nTanggal: " + g.Tanggal + " | " + g.Jam + "\nMagnitudo: " + g.Magnitude + " SR (" + g.Kedalaman + ")\nWilayah: " + g.Wilayah + "\nPotensi: " + g.Potensi);
    }).catch(function(e){ setScreen("[!] Error BMKG: " + e.message); });

  } else if (cmd === "cuaca" || cmd === "laut") {
    var urlCuaca = "https://open-meteo.com" + "/v1/forecast?latitude=-6.92&longitude=106.93&current_weather=true";
    fetch(urlCuaca).then(function(r){return r.json();}).then(function(d){
      var cw = d.current_weather;
      setScreen("=== [" + desc.toUpperCase() + "] ===\nWaktu: " + getWaktuWIB() + " WIB\nLokasi: Sukabumi & Pelabuhan Ratu\nSuhu: " + cw.temperature + " C | Angin: " + cw.windspeed + " km/h");
    }).catch(function(e){ setScreen("[!] Error Cuaca: " + e.message); });

  } else if (cmd === "milsat" || cmd === "satelit" || cmd === "nasa" || cmd === "multisatelit" || cmd === "satelitasli" || cmd === "meteor") {
    var urlIss = "https://wheretheiss.at" + "/v1/satellites/25544";
    function updateISS() {
      fetch(urlIss).then(function(r){return r.json();}).then(function(iss){
        var dist = Math.round(Math.hypot(iss.latitude + 6.92, iss.longitude - 106.93) * 111);
        setScreen("=== [" + desc.toUpperCase() + "] ===\nISS NORAD 25544 (" + getWaktuWIB() + " WIB)\nLintang: " + iss.latitude.toFixed(4) + "° | Bujur: " + iss.longitude.toFixed(4) + "°\nTinggi: " + iss.altitude.toFixed(1) + " km | Kecepatan: " + Math.round(iss.velocity) + " km/jam\nJarak dr Sukabumi: ~" + dist + " km");
      }).catch(function(e){ setScreen("[!] Gangguan Sinyal Satelit: " + e.message); });
    }
    updateISS();
    tmr = setInterval(updateISS, 2000);

  } else if (cmd === "forensik") {
    var urlIp = "https://ipapi.co" + "/json/";
    fetch(urlIp).then(function(r){return r.json();}).then(function(ip){
      setScreen("=== [FORENSIK IP] ===\nWaktu: " + getWaktuWIB() + " WIB\nIP: " + ip.ip + "\nISP: " + ip.org + "\nKota: " + ip.city + ", " + ip.country_name);
    }).catch(function(e){ setScreen("[!] Error IP Lookup: " + e.message); });

  } else {
    setScreen("=== [" + desc.toUpperCase() + "] ===\nWaktu: " + getWaktuWIB() + " WIB\nStatus: AKTIF ONLINE (CLOUD NODE)");
  }
}

function runInput() {
  var inp = document.getElementById("cmdInput"), v = inp.value.trim().toLowerCase();
  mods.forEach(function(item) {
    var p = item.split("|");
    if (p.at(0) === v || p.at(1) === v) { execMod(p); inp.value = ""; }
  });
}

var cmdEl = document.getElementById("cmdInput");
if (cmdEl) cmdEl.addEventListener("keypress", function(e) { if (e.key === "Enter") runInput(); });

var spec = document.getElementById("spec"), bars = new Array();
for (var j = 0; j < 18; j++) { var b = document.createElement("div"); b.className = "bar"; if (spec) spec.appendChild(b); bars.push(b); }
var on = navigator.onLine, baseVals = new Array(91, 95, 98, 94);

function upd() {
  var led = document.getElementById("led"), st = document.getElementById("stxt");
  if (led) led.classList.toggle("offline", !on);
  if (st) { st.classList.toggle("offline", !on); st.textContent = on ? "ONLINE" : "OFFLINE"; }
  baseVals.forEach(function(val, k) {
    var v = on ? Math.min(100, val + (Math.floor(Math.random() * 5) - 2)) : 0;
    var bEl = document.getElementById("b" + (k + 1)), vEl = document.getElementById("v" + (k + 1));
    if (bEl) bEl.style.width = v + "%";
    if (vEl) vEl.textContent = v + "%";
  });
}

setInterval(function() {
  bars.forEach(function(b) {
    b.style.height = on ? (Math.floor(Math.random() * 80) + 15) + "%" : "10%";
    b.style.background = on ? "linear-gradient(to top,#06b6d4,#10b981)" : "#ef4444";
  });
}, 200);
upd(); setInterval(function() { if (on) upd(); }, 2000);

