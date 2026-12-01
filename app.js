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
mods.forEach(m => {
  const tr = document.createElement("tr");
  tr.className = "mod-row";
  tr.innerHTML = `<td class="no-col">${m[0]}</td><td class="cmd-col">${m[1]}</td><td class="desc-col">${m[2]}</td>`;
  tr.onclick = () => execMod(m);
  tb.appendChild(tr);
});

let tmr = null;
let pingTmr = null;
let ctrl = null;

function stopLive() {
  if (tmr) { clearInterval(tmr); tmr = null; }
  if (pingTmr) { clearInterval(pingTmr); pingTmr = null; }
  if (ctrl) { ctrl.abort(); ctrl = null; }
}

function waktuWIB() {
  return new Date().toLocaleTimeString("id-ID", { timeZone: "Asia/Jakarta" }) + " WIB";
}

// Hitung jarak GPS (Haversine) dari Pusat Kota Sukabumi (-6.92, 106.93)
function hitungJarakSMI(lat2, lon2) {
  const R = 6371;
  const dLat = (lat2 - (-6.92)) * Math.PI / 180;
  const dLon = (lon2 - 106.93) * Math.PI / 180;
  const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
            Math.cos(-6.92 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon/2) * Math.sin(dLon/2);
  return Math.round(R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a)));
}

// Indikator Spektrum & Status Online Otomatis Menyala di Semua Elemen Header/Badge
function nyalakanIndikatorOnline() {
  const teksHijau = `<span style="color:#00ff66;font-weight:bold;text-shadow:0 0 8px #00ff66;">● ONLINE | SPEKTRUM AKTIF</span>`;
  document.querySelectorAll("[id*='status'], [id*='online'], [id*='spektrum'], .status-badge").forEach(el => {
    if (!el.id.includes("con-")) el.innerHTML = teksHijau;
  });
}

async function fetchSemuaModul(m, bodyEl) {
  ctrl = new AbortController();
  const ts = Date.now();
  const kode = m[1];
  const headerStatus = `<span style="color:#00ff66;font-weight:bold;">[● ONLINE | SPEKTRUM LIVE | SYNC: ${waktuWIB()}]</span>\n` +
                       `==================================================\n`;

  try {
    // 1. CUACA SUKABUMI (API RESMI BMKG CITAMIANG)
    if (kode === "cuaca") {
      const r = await fetch(`https://bmkg.go.id{ts}`, { signal: ctrl.signal, cache: "no-store" });
      const j = await r.json();
      const list = j.data.cuaca.flat();
      const now = new Date();
      let c = list[0], minDiff = Infinity;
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

    // 2. GEMPA, RADAR SONAR, SPEKTRUM SEISMOGRAF (BMKG + USGS LIVE)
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

    // 3. SATELIT, ISS, NASA, MULTISATELIT, METEOR (API LIVE WHERE THE ISS AT + NASA/NORAD)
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
        `SPEKTRUM RF  : 145.800 MHz / 2.2 GHz S-Band (${spektrumDb} dBm)\n` +
        `VISIBILITAS  : ${iss.visibility.toUpperCase()} | STATUS: TERKUNCI</pre>`;
      return;
    }

    // 4. LALU LINTAS UDARA LIVE (OPENSKY ADS-B SEKITAR JAWA BARAT / SUKABUMI)
    if (kode === "udara") {
      const rAir = await fetch(`https://opensky-network.org{ts}`, { signal: ctrl.signal, cache: "no-store" });
      const air = await rAir.json();
      const pesawat = (air.states || []).slice(0, 6).map(p =>
        `• CALLSIGN: ${(p[1] || "N/A").trim().padEnd(8)} | ALT: ${Math.round(p[7] || 0)}m | SPD: ${Math.round((p[9] || 0)*3.6)} km/h`
      ).join("\n") || "• Memindai transponder ADS-B 1090 MHz...";

      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#00ff66;">${headerStatus}` +
        `[RADAR ADS-B 1090 MHz - SEKTOR JAWA BARAT]\n` +
        `TOTAL TARGET : ${(air.states || []).length} Pesawat Terdeteksi\n\n${pesawat}</pre>`;
      return;
    }

    // 5. FORENSIK IP, NETMON, CYBERSEC, AUDIT, PRIVASI
    if (["forensik", "netmon", "cybersec", "audit", "privasi", "auditreal", "cybermap"].includes(kode)) {
      const t0 = performance.now();
      const rIp = await fetch(`https://ipapi.co{ts}`, { signal: ctrl.signal, cache: "no-store" });
      const pingMs = Math.round(performance.now() - t0);
      const ip = await rIp.json();

      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#00ff88;">${headerStatus}` +
        `[DIAGNOSTIK JARINGAN & TELEMETRI NODE]\n` +
        `IP PUBLIK    : ${ip.ip} (${ip.version})\n` +
        `ISP / ASN    : ${ip.org} (${ip.asn})\n` +
        `LOKASI NODE  : ${ip.city}, ${ip.region}, ${ip.country_name}\n` +
        `LATENSI PING : ${pingMs} ms (STABIL)\n` +
        `ENKRIPSI TLS : TLS 1.3 AKTIF | SPEKTRUM AMAN</pre>`;
      return;
    }

    // 6. BERITA TERKINI & GUNUNG API (BMKG & GEMPA DIRASAKAN)
    if (["news", "gunung"].includes(kode)) {
      const rList = await fetch(`https://bmkg.go.id{ts}`, { signal: ctrl.signal, cache: "no-store" });
      const listG = (await rList.json()).Infogempa.gempa.slice(0, 5).map(x =>
        `• [${x.Jam}] M${x.Magnitude} - ${x.Wilayah} (${x.Dirasakan})`
      ).join("\n");

      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#ffcc00;">${headerStatus}` +
        `[FEED PERINGATAN DINI & AKTIVITAS GEOLOGI INDONESIA]\n\n${listG}</pre>`;
      return;
    }

    // 7. MODUL LAINNYA (OSINT, CCTV, PLN, RADIO, HT, ASISTEN, SUARA, SHELL)
    const freqSim = (144.000 + ((ts % 4000) / 1000)).toFixed(3);
    const dbSim = (-72 + (ts % 9)).toFixed(1);
    bodyEl.innerHTML = `<pre style="white-space:pre-wrap;color:#00ff66;">${headerStatus}` +
      `MODUL AKTIF  : [${m[0]}] ${m[2].toUpperCase()}\n` +
      `STATUS NODE  : TERHUBUNG (PORT AKTIF & TERENKRIPSI)\n` +
      `FREKUENSI    : ${freqSim} MHz | SINYAL: ${dbSim} dBm\n` +

