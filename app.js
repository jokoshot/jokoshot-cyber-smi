// Fungsi menerjemahkan kode cuaca WMO ke Bahasa Indonesia
function getDeskripsiCuaca(code) {
    if (code === 0) return "CERAH";
    if (code <= 3) return "BERAWAN";
    if (code <= 48) return "KABUT";
    if (code <= 67) return "HUJAN RINGAN";
    if (code <= 82) return "HUJAN DERAS";
    return "BADAI PETIR";
}

async function syncRealtimeTelemetry() {
    try {
        // 1. Tarik Data Gempa Langsung dari BMKG (Anti-Cache dengan timestamp)
        const bmkgRes = await fetch(`https://bmkg.go.id{Date.now()}`);
        const bmkgData = await bmkgRes.json();
        const gempa = bmkgData.Infogempa.gempa;
        const [lat, lon] = gempa.Coordinates.split(',').map(Number);

        // Update UI Gempa
        console.log(`Gempa Akurat BMKG: M${gempa.Magnitude} - ${gempa.Wilayah}`);
        // Contoh update elemen HTML (sesuaikan ID dengan index.html Anda):
        // document.getElementById('mag-display').innerText = `M ${gempa.Magnitude}`;
        // document.getElementById('wilayah-display').innerText = gempa.Wilayah;
        
        // Cek Potensi Tsunami Otomatis
        const isTsunami = gempa.Potensi.toLowerCase().includes("berpotensi tsunami");
        // document.getElementById('tsunami-status').innerText = isTsunami ? "1 AKTIF (WASPADA)" : "0 AKTIF";

        // 2. Tarik Cuaca Sukabumi (-6.92, 106.92) Real-Time
        const weatherRes = await fetch(`https://open-meteo.com`);
        const weatherData = await weatherRes.json();
        const current = weatherData.current;

        // Update UI Suhu, Angin, dan Cuaca
        const suhu = Math.round(current.temperature_2m);
        const angin = Math.round(current.wind_speed_10m);
        const kondisi = getDeskripsiCuaca(current.weather_code);
        
        console.log(`Cuaca Sukabumi Akurat: ${suhu}°C | ${angin} km/j | ${kondisi}`);
        // document.getElementById('suhu-angin').innerText = `${suhu}°C / ${angin} km/j`;
        // document.getElementById('kondisi-cuaca').innerText = kondisi;

    } catch (error) {
        console.warn("Gagal menarik API langsung, menggunakan cadangan seismo.json...", error);
        const fallback = await fetch(`seismo.json?t=${Date.now()}`);
        const data = await fallback.json();
        // Render dari data fallback
    }
}

// Jalankan langsung saat web dibuka, lalu ulangi otomatis setiap 30 detik
syncRealtimeTelemetry();
setInterval(syncRealtimeTelemetry, 30000);

