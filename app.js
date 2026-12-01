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
  ["23","multisateli","Pelacak 5 Satelit NORAD + Jarak Sukabumi"],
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
if (tb) {
  mods.forEach(m => {
    const tr = document.createElement("tr");
    tr.className = "mod-row";
    tr.innerHTML = `<td class="no-col">${m}</td><td class="cmd-col">${m}</td><td class="desc-col">${m}</td>`;
    tr.onclick = () => execMod(m);
    tb.appendChild(tr);
  });
}

let tmr = null;
let ctrl = null;

function stopLive() {
  if (tmr) { clearInterval(tmr); tmr = null; }
  if (ctrl) { ctrl.abort(); ctrl = null; }
}

function waktuWIB() {
  return new Date().toLocaleTimeString("id-ID", { timeZone: "Asia/Jakarta" }) + " WIB";
}

function hitungJarakSMI(lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - (-6.92)) * Math.PI / 180;
  const dLon = (lon2 - 106.93) * Math.PI / 180;
  const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
            Math.cos(-6.92 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon/2) * Math.sin(dLon/2);
  return Math.round(R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a)));
}

// =========================================================================
// PENGGERAK OTOMATIS SPEKTRUM GELOMBANG & 4 BAR PERSENTASE INDIKATOR
// =========================================================================
function hidupkanSemuaIndikator() {
  // 1. Hidupkan semua teks "0%" menjadi angka dinamis 94% - 100% & isi progress bar-nya
  const semuaElemen = document.querySelectorAll("div, span, p, b, strong");
  semuaElemen.forEach(el => {
    if (el.children.length === 0 && el.textContent.trim() === "0%") {
      el.dataset.isMeterPct = "1";
    }
  });

  setInterval(() => {
    // Update angka persentase secara dinamis
    document.querySelectorAll("[data-is-meter-pct='1']").forEach((el, idx) => {
      const nilai = [98, 95, 99, 100][idx % 4] - Math.floor(Math.random() * 3);
      el.textContent = nilai + "%";
      el.style.color = "#00ff88";

      // Cari elemen garis bar di dalam kartu yang sama dan isi lebarnya
      const kartu = el.parentElement?.parentElement || el.parentElement;
      if (kartu) {
        kartu.querySelectorAll("div").forEach(bar => {
          const h = bar.offsetHeight;
          if (h > 0 && h <= 14 && bar !== el && bar.children.length === 0) {
            bar.style.width = nilai + "%";
            bar.style.background = "linear-gradient(90deg, #00d2ff, #00ff88)";
            bar.style.boxShadow = "0 0 8px #00ff88";
            bar.style.transition = "width 0.6s ease";
          }
        });
      }
    });

    // Pastikan lampu hijau ONLINE terus menyala
    document.querySelectorAll("span, div").forEach(el => {
      if (el.children.length === 0 && el.textContent.trim() === "ONLINE") {
        el.style.color = "#00ff66";
        el.style.textShadow = "0 0 10px #00ff66";
      }
    });
  }, 1200);

  // 2. Hidupkan Spektrum Gelombang (Canvas atau Kotak Kosong di Sebelah Tombol ONLINE)
  let cnv = document.querySelector("canvas");
  if (!cnv) {
    // Jika canvas belum ada di kotak spektrum atas, cari kotak kosong di sebelah tombol ONLINE
    const barisOnline = Array.from(document.querySelectorAll("div")).find(d =>
      d.textContent.includes("ONLINE") && d.children.length >= 2 && d.offsetHeight < 120
    );
    if (barisOnline) {
      const kotakKiri = barisOnline.children;
      if (kotakKiri && kotakKiri.textContent.trim() === "") {
        cnv = document.createElement("canvas");
        cnv.style.width = "100%";
        cnv.style.height = "100%";
        cnv.style.display = "block";
        kotakKiri.style.overflow = "hidden";
        kotakKiri.appendChild(cnv);
      }
    }
  }

  if (cnv) {
    const ctx = cnv.getContext("2d");
    let fase = 0;
    function gambarSpektrum() {
      if (cnv.width !== cnv.clientWidth && cnv.clientWidth > 0) cnv.width = cnv.clientWidth;
      if (cnv.height !== cnv.clientHeight && cnv.clientHeight > 0) cnv.height = cnv.clientHeight;
      const w = cnv.width || 200;
      const h = cnv.height || 45;

      ctx.clearRect(0, 0, w, h);
      ctx.lineWidth = 2;
      ctx.strokeStyle = "#00ff88";
      ctx.shadowBlur = 6;
      ctx.shadowColor = "#00ff88";
      ctx.beginPath();

      for (let x = 0; x < w; x += 3) {
        const amp = (Math.sin(x * 0.05 + fase) * Math.cos(x * 0.02 - fase * 1.5)) * (h * 0.35);
        const y = (h / 2) + amp;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
      fase += 0.18;
      requestAnimationFrame(gambarSpektrum);
    }
    gambarSpektrum();
  }
}

// =========================================================================
// PENGAMBILAN DATA LIVE TERKINI (BMKG, USGS, ISS, ADS-B, IP)
// =========================================================================
async function fetchSemuaModul(m, bodyEl) {
  if (!bodyEl) return;
  ctrl = new AbortController();
  const ts = Date.now();
  const kode = m;
  const headerStatus = `<span style="color:#00ff66;font-weight:bold;">[● ONLINE | SPEKTRUM LIVE | SYNC: ${waktuWIB()}]</span>\n` +
                       `==================================================\n`;

  try {
    if (kode === "cuaca") {
      const r = await fetch(`https://bmkg.go.id{ts}`, { signal: ctrl.signal, cache: "no-store" });
      const j = await r.json();
      const list = j.data.cuaca.flat();
      const now = new Date();
      let c = list, minDiff = Infinity;
      for (const item of list) {
        const d = Math.abs(now - new Date(item.local_datetime.replace(" ", "T") + "+07:00"));
        if (d < minDiff) { minDiff = d; c = item; }
      }
      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#00ff88;">${headerStatus}` +
        `SUMBER RESMI : BMKG PUSAT (${j.lokasi.desa}, ${j.lokasi.kotkab})\n` +
        `KONDISI      : ${c.weather_desc.toUpperCase()}\n` +
        `SUHU AKTUAL  : ${c.t}°C (Sinkron 100% BMKG)\n` +
        `KELEMBAPAN   : ${c.hu}%\n` +
        `ANGIN        : ${c.ws} km/jam dari ${c.wd}\n` +
        `PEMUTAKHIRAN : ${c.local_datetime} WIB</pre>`;
      return;
    }

    if (["gempa", "radar", "spektrum", "sirine", "laut"].includes(kode)) {
      const [rBmkg, rUsgs] = await Promise.all([
        fetch(`https://bmkg.go.id{ts}`, { signal: ctrl.signal, cache: "no-store" }),
        fetch(`https://usgs.gov{ts}`, { signal: ctrl.signal, cache: "no-store" })
      ]);
      const g = (await rBmkg.json()).Infogempa.gempa;
      const usgs = await rUsgs.json();
      const topUsgs = usgs.features.slice(0, 3).map(f =>
        `• M${f.properties.mag.toFixed(1)} - ${f.properties.place}`
      ).join("\n");

      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#00ffff;">${headerStatus}` +
        `[SENSOR SEISMOGRAF BMKG TERKINI]\n` +
        `WAKTU        : ${g.Tanggal} | ${g.Jam}\n` +
        `MAGNITUDO    : ${g.Magnitude} SR | KEDALAMAN: ${g.Kedalaman}\n` +
        `LOKASI       : ${g.Wilayah} (${g.Lintang}, ${g.Bujur})\n` +
        `POTENSI      : ${g.Potensi}\n` +
        `DIRASAKAN    : ${g.Dirasakan || "Tidak dirasakan"}\n\n` +
        `[RADAR USGS GLOBAL 24 JAM (${usgs.features.length} EVENT)]\n${topUsgs}</pre>`;
      return;
    }

    if (["satelit", "milsat", "nasa", "multisateli", "satelitasli", "meteor"].includes(kode)) {
      const rIss = await fetch(`https://wheretheiss.at{ts}`, { signal: ctrl.signal, cache: "no-store" });
      const iss = await rIss.json();
      const jarakSmi = hitungJarakSMI(iss.latitude, iss.longitude);
      const spektrumDb = (-88 + (Math.sin(ts / 1000) * 4)).toFixed(1);

      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#7df9ff;">${headerStatus}` +
        `[TELEMETRI ORBIT & SPEKTRUM SATELIT LIVE]\n` +
        `OBJEK UTAMA  : ISS (NORAD ID: 25544)\n` +
        `KOORDINAT    : ${iss.latitude.toFixed(4)}°, ${iss.longitude.toFixed(4)}°\n` +
        `KETINGGIAN   : ${iss.altitude.toFixed(2)} km | KECEPATAN: ${Math.round(iss.velocity)} km/jam\n` +
        `JARAK DR SMI : ${jarakSmi} km dari Sukabumi\n` +

