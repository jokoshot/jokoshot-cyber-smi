var mods = [
  "1|radar|Radar Gempa Terkini BMKG Indonesia (Real-Time)",
  "2|milsat|Pelacak Stasiun Luar Angkasa ISS (NORAD 25544)",
  "3|satelit|Telemetri Orbit Satelit Aktif (WhereTheISS API)",
  "4|cuaca|Monitor Cuaca & Tekanan Udara Sukabumi/Palabuhanratu",
  "5|osint|Pencarian Profil & Repositori Publik GitHub (OSINT)",
  "6|forensik|Analisis Forensik IP Publik, ISP & ASN (ipapi.co)",
  "7|cybersec|Audit Keamanan Browser, WebRTC & Enkripsi TLS",
  "8|sirine|Generator Nada Peringatan Darurat & Sirine (Web Audio)",
  "9|gempa|Daftar Gempa Global M4.5+ Terkini (USGS Live)",
  "10|asisten|Asisten Suara AI Pembaca Status Sistem (SpeechSynthesis)",
  "11|cctv|Pantauan Lalu Lintas & Peta Cuaca Interaktif (Windy)",
  "12|cybermap|Monitor Ancaman & Status Keamanan Internet (Cloudflare)",
  "13|pln|Status Daya Baterai & Sistem Kelistrikan Perangkat",
  "14|udara|Radar Penerbangan Sipil Live Area Jawa Barat (OpenSky)",
  "15|audit|Audit Perangkat Keras, CPU, RAM & Jaringan Lokal",
  "16|privasi|Pemeriksaan Izin Sensor, Lokasi & Pelacakan Browser",
  "17|netmon|Uji Latensi (Ping) Server DNS & API Global Real-Time",
  "18|radio|Monitor Frekuensi & Streaming Berita Publik (RRI/BMKG)",
  "19|gunung|Status Aktivitas Gunung Api Indonesia (MAGMA ESDM)",
  "20|suara|Sintesis Suara Peringatan Dini Otomatis (TTS Engine)",
  "21|laut|Monitor Gelombang Laut & Angin Palabuhanratu (Open-Meteo)",
  "22|nasa|Monitor Asteroid Dekat Bumi Hari Ini (NASA NeoWs)",
  "23|multisatelit|Kalkulasi Jarak Orbit ISS ke Koordinat Sukabumi",
  "24|satelitasli|Katalog Elemen Orbital TLE Satelit (CelesTrak)",
  "25|ht|Monitor Spektrum Audio Mikrofon Posko Live (dB Meter)",
  "26|spektrum|Sensor Akselerometer & Getaran Seismik Perangkat",
  "27|auditreal|Verifikasi Koneksi HTTPS & Sertifikat Keamanan",
  "28|htdunia|Direktori Frekuensi Radio Penerbangan & Maritim",
  "29|meteor|Data Radiasi Surya & Indeks UV Atmosfer (Open-Meteo)",
  "30|news|Berita Terkini Nasional & Kebencanaan (BMKG/RSS)",
  "0|shell|Informasi Terminal & Spesifikasi Sistem Operasi"
];

var tb = document.getElementById("modTable");
if (tb) {
  mods.forEach(function (item) {
    var p = item.split("|");
    var tr = document.createElement("tr");
    tr.className = "mod-row";
    tr.innerHTML =
      '<td class="no-col">' + p + '</td>' +
      '<td class="cmd-col">' + p + '</td>' +
      '<td class="desc-col">' + p + '</td>';
    tr.onclick = function () { execMod(p); };
    tb.appendChild(tr);
  });
}

var tmr = null, activeMod = null, audioCtx = null, micStream = null;

function stopLive() {
  if (tmr) { clearInterval(tmr); tmr = null; }
  if (micStream) {
    micStream.getTracks().forEach(function(t) { t.stop(); });
    micStream = null;
  }
  if (audioCtx) {
    audioCtx.close().catch(function(){});
    audioCtx = null;
  }
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  window.ondevicemotion = null;
  activeMod = null;
}

function setScreen(t) {
  var el = document.querySelector("#con-body pre");
  if (el) el.textContent = t;
}

function getWaktuWIB() {
  return new Date().toLocaleString("id-ID", { timeZone: "Asia/Jakarta" }).replace(/\./g, ":");
}

function bicara(teks) {
  if ('speechSynthesis' in window) {
    var u = new SpeechSynthesisUtterance(teks);
    u.lang = "id-ID";
    u.rate = 1.05;
    window.speechSynthesis.speak(u);
  }
}

function hitungJarakKm(lat1, lon1, lat2, lon2) {
  var R = 6371;
  var dLat = (lat2 - lat1) * Math.PI / 180;
  var dLon = (lon2 - lon1) * Math.PI / 180;
  var a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
          Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
          Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return Math.round(R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a)));
}

function execMod(p) {
  stopLive();
  activeMod = p;
  var no = p, cmd = p, desc = p;

  var titleEl = document.getElementById("con-title");
  var bodyEl = document.getElementById("con-body");
  if (titleEl) {
    titleEl.innerHTML = 'LIVE #' + no + ' - ' + cmd.toUpperCase() +
      ' <button onclick="stopLive()" style="float:right;cursor:pointer;">STOP</button>';
  }
  if (bodyEl) {
    bodyEl.innerHTML = '<pre style="white-space:pre-wrap;font-family:monospace;font-size:12px;">Memuat telemetri real-time...</pre>';
  }
  window.scrollTo({ top: 0, behavior: "smooth" });

  var LAT_PLR = -6.9875, LON_PLR = 106.5441;

  if (cmd === "radar") {
    fetch("https://bmkg.go.id")
      .then(function(r) { return r.json(); })
      .then(function(d) {
        var g = d.Infogempa.gempa;
        var out = "=== BMKG INATEWS LIVE ===\n" +
                  "Waktu Cek : " + getWaktuWIB() + " WIB\n" +
                  "Tanggal   : " + g.Tanggal + " | " + g.Jam + "\n" +
                  "Magnitudo : " + g.Magnitude + " SR (Kedalaman: " + g.Kedalaman + ")\n" +
                  "Koordinat : " + g.Lintang + ", " + g.Bujur + "\n" +
                  "Wilayah   : " + g.Wilayah + "\n" +
                  "Potensi   : " + g.Potensi + "\n" +
                  "Dirasakan : " + (g.Dirasakan || "-");
        setScreen(out);
      })
      .catch(function(e) { setScreen("[!] Gagal terhubung ke server BMKG: " + e.message); });
  }
  else if (cmd === "milsat" || cmd === "satelit" || cmd === "multisatelit") {
    function updateISS() {
      fetch("https://wheretheiss.at")
        .then(function(r) { return r.json(); })
        .then(function(iss) {
          var jarak = hitungJarakKm(LAT_PLR, LON_PLR, iss.latitude, iss.longitude);
          var out = "=== TELEMETRI ORBIT ISS (NORAD 25544) ===\n" +
                    "Waktu WIB   : " + getWaktuWIB() + "\n" +
                    "Lintang     : " + iss.latitude.toFixed(4) + "°\n" +
                    "Bujur       : " + iss.longitude.toFixed(4) + "°\n" +
                    "Ketinggian  : " + iss.altitude.toFixed(2) + " km\n" +
                    "Kecepatan   : " + Math.round(iss.velocity) + " km/jam\n" +
                    "Visibilitas : " + iss.visibility.toUpperCase() + "\n" +
                    "Jarak ke Palabuhanratu: " + jarak.toLocaleString("id-ID") + " km";
          setScreen(out);
        })
        .catch(function(e) { setScreen("[!] Gangguan sinyal satelit: " + e.message); });
    }
    updateISS();
    tmr = setInterval(updateISS, 3000);
  }
  else if (cmd === "cuaca" || cmd === "laut" || cmd === "meteor") {
    Promise.all([
      fetch("https://open-meteo.com" + LAT_PLR + "&longitude=" + LON_PLR + "&current=temperature_2m,relative_humidity_2m,surface_pressure,wind_speed_10m,shortwave_radiation,uv_index").then(function(r){ return r.json(); }),
      fetch("https://open-meteo.com" + LAT_PLR + "&longitude=" + LON_PLR + "&current=wave_height,wave_period,wave_direction").then(function(r){ return r.json(); })
    ]).then(function(res) {
      var w = res.current;
      var m = res.current;
      var out = "=== METEOROLOGI & MARITIM PALABUHANRATU ===\n" +
                "Waktu WIB       : " + getWaktuWIB() + "\n" +
                "Koordinat       : " + LAT_PLR + ", " + LON_PLR + "\n" +
                "Suhu Udara      : " + w.temperature_2m + " °C (Kelembaban: " + w.relative_humidity_2m + "%)\n" +
                "Tekanan Udara   : " + Math.round(w.surface_pressure) + " hPa (Normal Pesisir)\n" +
                "Kecepatan Angin : " + w.wind_speed_10m + " km/jam\n" +
                "Tinggi Gelombang: " + m.wave_height + " meter (Periode: " + m.wave_period + " detik)\n" +
                "Radiasi Surya   : " + w.shortwave_radiation + " W/m² | Indeks UV: " + w.uv_index;
      setScreen(out);
      if (cmd === "laut") bicara("Tinggi gelombang laut Palabuhanratu saat ini " + m.wave_height + " meter.");
    }).catch(function(e) { setScreen("[!] Gagal memuat data cuaca/maritim: " + e.message); });
  }
  else if (cmd === "osint") {
    var user = prompt("Masukkan username GitHub yang ingin dicek (contoh: jokoshot):", "jokoshot");
    if (!user) return setScreen("[!] Pencarian OSINT dibatalkan.");
    fetch("https://github.com" + encodeURIComponent(user))
      .then(function(r) { return r.json(); })
      .then(function(u) {
        if (u.message) return setScreen("[!] Akun tidak ditemukan: " + u.message);
        var out = "=== OSINT PROFIL PUBLIK GITHUB ===\n" +
                  "Username   : " + u.login + "\n" +
                  "Nama       : " + (u.name || "-") + "\n" +
                  "Bio        : " + (u.bio || "-") + "\n" +
                  "Lokasi     : " + (u.location || "-") + "\n" +
                  "Repo Publik: " + u.public_repos + " | Followers: " + u.followers + "\n" +
                  "Dibuat     : " + u.created_at;
        setScreen(out);
      })
      .catch(function(e) { setScreen("[!] Error OSINT: " + e.message); });
  }
  else if (cmd === "forensik") {
    fetch("https://ipapi.co")
      .then(function(r) { return r.json(); })
      .then(function(ip) {
        var out = "=== FORENSIK JARINGAN & IP PUBLIK ===\n" +
                  "Waktu WIB : " + getWaktuWIB() + "\n" +
                  "IP Publik : " + ip.ip + " (" + ip.version + ")\n" +
                  "ISP / Org : " + ip.org + " (" + ip.asn + ")\n" +
                  "Kota/Wil  : " + ip.city + ", " + ip.region + ", " + ip.country_name + "\n" +
                  "Koordinat : " + ip.latitude + ", " + ip.longitude;
        setScreen(out);
      })
      .catch(function(e) { setScreen("[!] Error IP Lookup: " + e.message); });
  }
  else if (cmd === "cybersec" || cmd === "audit" || cmd === "privasi" || cmd === "auditreal" || cmd === "shell") {
    var out = "=== DIAGNOSTIK & AUDIT SISTEM LOKAL ===\n" +
              "Waktu WIB      : " + getWaktuWIB() + "\n" +
              "Protokol Aman  : " + (location.protocol === "https:" ? "HTTPS TERENKRIPSI (AMAN)" : "HTTP TIDAK TERENKRIPSI") + "\n" +
              "Platform OS    : " + navigator.platform + "\n" +

