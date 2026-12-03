<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>SATELIT INATEWS & CUACA 3D</title>
  <link href="https://googleapis.com" rel="stylesheet">
  <script src="https://unpkg.com"></script>
  <style>
    :root { --bg:#030812; --panel:rgba(8,19,36,.94); --cyan:#00f3ff; --dim:rgba(0,243,255,.25); --amber:#ffaa00; --red:#ff2a4b; --green:#00ff88; --bolt:#ffe600; }
    * { box-sizing:border-box; margin:0; padding:0; }
    body { background:var(--bg); color:#d8f3ff; font-family:'Share Tech Mono',monospace; min-height:100vh; overflow-x:hidden; }
    header { display:flex; justify-content:space-between; align-items:center; padding:10px 12px; border-bottom:1px solid var(--cyan); background:#040c18; gap:6px; }
    .brand { display:flex; align-items:center; gap:8px; min-width:0; }
    .dot { width:9px; height:9px; background:var(--green); border-radius:50%; box-shadow:0 0 10px var(--green); flex-shrink:0; }
    h1 { font-family:'Orbitron',sans-serif; font-size:0.8rem; color:var(--cyan); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
    .badge { padding:3px 7px; border:1px solid var(--green); color:var(--green); font-size:0.64rem; white-space:nowrap; }
    .badge.danger { border-color:var(--red); background:var(--red); color:#fff; }
    .dashboard { display:flex; flex-direction:column; gap:10px; padding:10px; }
    .panel { background:var(--panel); border:1px solid var(--dim); border-radius:4px; overflow:hidden; position:relative; }
    .p-head { padding:7px 10px; background:rgba(0,243,255,.08); border-bottom:1px solid var(--dim); font-family:'Orbitron',sans-serif; font-size:0.65rem; color:var(--cyan); display:flex; justify-content:space-between; }
    .radar { height:56vh; min-height:350px; background:#01040a; }
    #globeViz { width:100%; height:100%; }
    .hud { position:absolute; top:34px; left:10px; right:10px; pointer-events:none; z-index:5; }
    .hud-box { display:inline-block; background:rgba(3,8,20,.82); border-left:2px solid var(--cyan); padding:5px 8px; font-size:0.65rem; line-height:1.45; }
    .ctrls { position:absolute; bottom:10px; left:10px; right:10px; display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px; z-index:6; }
    button { background:rgba(4,16,32,.92); border:1px solid var(--cyan); color:var(--cyan); padding:8px 2px; font-family:'Share Tech Mono',monospace; font-size:0.66rem; border-radius:3px; cursor:pointer; white-space:nowrap; }
    button:active { background:var(--cyan); color:#000; }
    .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:6px; padding:10px; }
    .box { background:rgba(0,0,0,.45); border:1px solid rgba(0,243,255,.15); padding:7px; }
    .box span { display:block; font-size:0.6rem; color:#7ca5b8; }
    .box strong { font-family:'Orbitron',sans-serif; font-size:0.78rem; color:var(--cyan); }
    .alert { margin:0 10px 10px; padding:8px; border:1px solid var(--green); background:rgba(0,255,136,.08); text-align:center; font-size:0.72rem; }
    #waveCanvas { width:100%; height:85px; display:block; }
    .feed { max-height:350px; overflow-y:auto; }
    .item { padding:9px 10px; border-bottom:1px solid rgba(0,243,255,.1); display:flex; gap:9px; align-items:center; cursor:pointer; }
    .item.active { background:rgba(0,243,255,.15); border-left:3px solid var(--cyan); }
    .mag { width:46px; height:42px; border:1px solid var(--cyan); display:flex; flex-direction:column; align-items:center; justify-content:center; font-family:'Orbitron',sans-serif; flex-shrink:0; font-size:0.82rem; font-weight:700; }
    .mag.warn { border-color:var(--amber); color:var(--amber); }
    .mag.danger { border-color:var(--red); color:var(--red); }
    .mag.weather { border-color:var(--bolt); color:var(--bolt); }
    .mag small { font-size:0.5rem; font-weight:400; }
    .info { min-width:0; flex:1; }
    .info h4 { font-size:0.76rem; color:#fff; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
    .info p { font-size:0.65rem; color:#8ab4c9; margin-top:2px; }
  </style>
</head>
<body>
  <header>
    <div class="brand"><div class="dot"></div><h1>INATEWS & CUACA 3D</h1></div>
    <div id="syncBadge" class="badge">LIVE 24J</div>
  </header>
  <div class="dashboard">
    <div class="panel radar" id="globeBox">
      <div class="p-head"><span>GLOBE 3D GEMPA, TSUNAMI & AWAN PETIR</span><span>LIVE</span></div>
      <div class="hud"><div class="hud-box">
        <div>GPS: <strong id="hudCoords">-6.92°, 106.92°</strong></div>
        <div>INFO: <strong id="hudTitle">Menarik data satelit...</strong></div>
        <div><span style="color:#ffaa00">━ LEMPENG AKTIF</span> | <span style="color:#00ff88">☁ AWAN 3D</span></div>
      </div></div>
      <div id="globeViz"></div>
      <div class="ctrls">
        <button onclick="focusSk()">📍 SUKABUMI</button>
        <button onclick="focusId()">🇮🇩 INDONESIA</button>
        <button onclick="loadData()">🔄 SYNC</button>
      </div>
    </div>
    <div class="panel">
      <div class="p-head"><span>TELEMETRI SUKABUMI & GEMPA</span></div>
      <div class="grid2">
        <div class="box"><span>SUHU / ANGIN SUKABUMI</span><strong id="skTemp">MEMUAT...</strong></div>
        <div class="box"><span>CUACA / PETIR SUKABUMI</span><strong id="skWeather">MEMUAT...</strong></div>
        <div class="box"><span>GEMPA TERBARU</span><strong id="latestMag">MEMUAT...</strong></div>
        <div class="box"><span>TSUNAMI DUNIA</span><strong id="tsuCount">0 AKTIF</strong></div>
      </div>
      <div id="alertBox" class="alert">Pemantauan otomatis BMKG, USGS Dunia & Cuaca Sukabumi aktif 24 jam.</div>
    </div>
    <div class="panel">
      <div class="p-head"><span>GRAFIK SEISMIK & DETEKTOR PETIR</span><span>LIVE</span></div>
      <canvas id="waveCanvas"></canvas>
    </div>
    <div class="panel">
      <div class="p-head"><span>FEED LIVE BMKG, USGS & CUACA</span><span id="fCount">0</span></div>
      <div id="feedList" class="feed"></div>
    </div>
  </div>
  <script>
    const plates = [
      { coords: [[5.5,94],[2,96.5],[-2.5,99.5],[-6.5,103.5],[-8.8,107.5],[-9.5,113],[-10.2,118.5],[-9.2,124]] },
      { coords: [[-9.2,124],[-7.2,129.5],[-4.5,131],[-1.5,128],[1.5,126.5],[4.5,126.8]] },
      { coords: [[1.5,126.5],[-0.5,132],[-2.2,138],[-4,144],[-6,150]] },
      { coords: [[4.5,126.8],[10,126.5],[18,122.5],[25,123],[34,138],[42,145]] }
    ];
    let points = [], active = null, amp = 10;
    const box = document.getElementById('globeBox');
    const world = Globe()(document.getElementById('globeViz'))
      .width(box.clientWidth).height(box.clientHeight - 28)
      .globeImageUrl('https://unpkg.com')
      .backgroundColor('rgba(0,0,0,0)')
      .atmosphereColor('#00f3ff').atmosphereAltitude(0.15)
      .pathsData(plates).pathPoints('coords')
      .pathPointLat(p => p[0]).pathPointLng(p => p[1])
      .pathColor(() => 'rgba(255,170,0,0.85)').pathStroke(2)
      .pathDashLength(0.05).pathDashGap(0.02).pathDashAnimateTime(7000);
    world.controls().autoRotate = true;
    world.controls().autoRotateSpeed = 0.45;

    function wDesc(c, cl) {
      if (c >= 95) return { t: "⚡ BADAI PETIR", s: true };
      if (c >= 80) return { t: "🌧️ HUJAN LEBAT", s: true };
      if (c >= 61) return { t: "🌦️ HUJAN", s: false };
      return { t: "☁️ AWAN " + cl + "%", s: false };
    }

    async function loadData() {
      document.getElementById('syncBadge').innerText = 'SYNC...';
      let list = [], tsu = 0;
      const locs = [
        { n: "Sukabumi, Jabar (GPS)", lat: -6.9237, lng: 106.9287, p: true },
        { n: "Palabuhanratu, Sukabumi", lat: -7.0222, lng: 106.5489 },
        { n: "Jakarta & Laut Jawa", lat: -6.1751, lng: 106.8650 }
      ];
      for (const l of locs) {
        try {
          const r = await fetch("https://open-meteo.com" + l.lat + "&longitude=" + l.lng + "&current=temperature_2m,weather_code,cloud_cover,wind_speed_10m");
          const d = (await r.json()).current;
          const w = wDesc(d.weather_code, d.cloud_cover);
          if (l.p) {
            document.getElementById('skTemp').innerText = d.temperature_2m + "°C / " + d.wind_speed_10m + " km/j";
            document.getElementById('skWeather').innerText = w.t;
          }
          list.push({ id: l.n, type: 'W', title: l.n, sub: w.t + " • " + d.temperature_2m + "°C", lat: l.lat, lng: l.lng, val: Math.round(d.temperature_2m) + '°', lbl: w.s ? '⚡PETIR' : 'CUACA', storm: w.s, tsu: false, mag: 0 });
        } catch(e) {}
      }
      try {
        const r = await fetch('https://allorigins.win' + encodeURIComponent('https://bmkg.go.id'));
        const g = JSON.parse((await r.json()).contents).Infogempa.gempa;
        const [lat, lng] = g.Coordinates.split(',').map(Number);
        const mag = parseFloat(g.Magnitude);
        const isT = g.Potensi.toLowerCase().includes('berpotensi tsunami');
        if (isT) tsu++;
        document.getElementById('latestMag').innerText = mag + " SR (BMKG)";
        list.unshift({ id: 'bmkg', type: 'Q', title: "[BMKG] " + g.Wilayah, sub: g.Jam + " • " + g.Kedalaman, lat, lng, val: mag.toFixed(1), lbl: 'BMKG', storm: false, tsu: isT, mag });
      } catch(e) {}
      try {
        const r = await fetch('https://usgs.gov');
        const fs = (await r.json()).features.slice(0, 12);
        if (document.getElementById('latestMag').innerText === 'MEMUAT...' && fs[0]) {
          document.getElementById('latestMag').innerText = fs[0].properties.mag.toFixed(1) + " SR";
        }
        fs.forEach(f => {
          const p = f.properties, c = f.geometry.coordinates, isT = p.tsunami === 1;
          if (isT) tsu++;
          list.push({ id: f.id, type: 'Q', title: "[DUNIA] " + p.place, sub: "Kedalaman " + Math.round(c[2]) + " km", lat: c[1], lng: c[0], val: p.mag.toFixed(1), lbl: isT ? 'TSUNAMI' : 'USGS', storm: false, tsu: isT, mag: p.mag });
        });
      } catch(e) {}

      points = list;
      document.getElementById('tsuCount').innerText = tsu + " AKTIF";
      document.getElementById('fCount').innerText = points.length + " LIVE";
      document.getElementById('syncBadge').innerText = tsu > 0 ? '⚠️ TSUNAMI' : 'API 24J: LIVE';
      document.getElementById('syncBadge').className = tsu > 0 ? 'badge danger' : 'badge';

      world.pointsData(points).pointLat('lat').pointLng('lng')
        .pointColor(d => d.tsu ? '#ff2a4b' : (d.type === 'W' ? (d.storm ? '#ffe600' : '#00ff88') : '#00f3ff'))
        .pointAltitude(d => d.type === 'W' ? 0.08 : (d.tsu ? 0.16 : d.mag * 0.015))
        .pointRadius(d => d.type === 'W' ? 0.45 : d.mag * 0.14)
        .ringsData(points).ringLat('lat').ringLng('lng')
        .ringColor(d => d.tsu ? ['#ff2a4b','rgba(255,42,75,0)'] : ['#00f3ff','rgba(0,243,255,0)'])
        .ringMaxRadius(d => d.tsu ? 14 : 6).ringPropagationSpeed(2.5).ringRepeatPeriod(900);

      document.getElementById('feedList').innerHTML = points.map((it, i) =>
        '<div class="item ' + (active && it.id === active.id ? 'active' : '') + '" onclick="pick(' + i + ')">' +
        '<div class="mag ' + (it.tsu ? 'danger' : (it.type === 'W' ? 'weather' : (it.mag >= 5.5 ? 'warn' : ''))) + '">' +
        it.val + '<small>' + it.lbl + '</small></div>' +
        '<div class="info"><h4>' + it.title + '</h4><p>' + it.sub + '</p></div></div>'
      ).join('');
      if (!active && points[0]) pick(0, false);
    }

    function pick(i, cam = true) {
      active = points[i];
      if (!active) return;
      amp = active.tsu ? 36 : (active.storm ? 26 : 12);
      document.getElementById('hudCoords').innerText = active.lat.toFixed(2) + "°, " + active.lng.toFixed(2) + "°";
      document.getElementById('hudTitle').innerText = active.title;
      if (cam) world.pointOfView({ lat: active.lat, lng: active.lng, altitude: 1.1 }, 900);
    }

    function focusSk() { world.pointOfView({ lat: -6.9237, lng: 106.9287, altitude: 0.85 }, 1000); }
    function focusId() { world.pointOfView({ lat: -2.5, lng: 118.0, altitude: 1.6 }, 1000); }

    const cv = document.getElementById('waveCanvas'), ctx = cv.getContext('2d');
    let wd = new Array(90).fill(0);
    function draw() {
      cv.width = cv.parentElement.clientWidth; cv.height = 85;
      ctx.clearRect(0, 0, cv.width, 85);
      wd.shift(); wd.push((Math.random() - 0.5) * amp);
      ctx.strokeStyle = (active && active.tsu) ? '#ff2a4b' : '#00f3ff';
      ctx.beginPath();
      wd.forEach((v, i) => { const x = (i / 89) * cv.width, y = 42.5 + v; i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); });
      ctx.stroke();
      requestAnimationFrame(draw);
    }

    loadData();
    setInterval(loadData, 60000);
    draw();
  </script>
</body>
</html>

