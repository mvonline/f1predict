#!/usr/bin/env python3
"""Build the F1 Sound & Engine Voice Encyclopedia at docs/sounds/index.html.
100% client-side Web Audio API physically-modeled engine synthesizer (V12, V10, V8,
V6 Hybrid, 2026 Active-Aero V6, 1980s Turbo, Cosworth DFV, 1950s Straight-8),
legendary F1 cars showcase, and stereo Doppler + reverb circuit flyby simulator.
"""
import html as H
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, THEME_HEAD, CF_BEACON, nav_bar

OUT_HTML = "docs/sounds/index.html"


def main():
    os.makedirs("docs/sounds", exist_ok=True)
    title = "F1 Sound & Engine Encyclopedia (V12, V10, V8, V6 & Circuits) · F1 Battle Radar"
    desc = (
        "Interactive Formula 1 Sound & Engine Encyclopedia: hear and rev V12, 19,000 RPM V10, "
        "blown-diffuser V8, V6 Turbo-Hybrid & 2026 Power Units, legendary F1 cars (Ferrari F2004, "
        "McLaren MP4/4, Red Bull RB9, Mercedes W11/W17), and iconic circuit flybys (Monaco Tunnel, Monza, Spa)."
    )
    canonical = f"{BASE_URL}/sounds/"
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "F1 Sound & Engine Voice Encyclopedia",
        "url": canonical,
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "Any (Web Audio API)",
        "description": desc,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    })

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{H.escape(title)}</title>
  <meta name="description" content="{H.escape(desc)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{H.escape(title)}">
  <meta property="og:description" content="{H.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <script type="application/ld+json">{jsonld}</script>
  {THEME_HEAD}
  <style>
    .snd-hero{{background:radial-gradient(circle at 85% 15%,rgba(225,6,0,.22),transparent 46%),radial-gradient(circle at 12% 85%,rgba(0,210,190,.16),transparent 46%),#141522;border:1px solid #2b2d44;border-radius:14px;padding:24px;margin-bottom:20px}}
    .snd-hero h1{{margin:0 0 8px;font-size:30px;letter-spacing:-.4px}}
    .snd-hero p{{margin:0;color:#b4b6d0;font-size:14.5px;max-width:860px}}
    .dyno-box{{background:linear-gradient(180deg,#121320,#0b0c14);border:1px solid #2c2e48;border-radius:14px;padding:18px;margin-bottom:22px;box-shadow:0 14px 36px rgba(0,0,0,.45)}}
    .dyno-top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px}}
    .dyno-title{{font-size:19px;font-weight:900;color:#fff}}
    .dyno-sub{{font-size:12.5px;color:#989ab6}}
    .shift-leds{{display:flex;gap:5px;align-items:center}}
    .led{{width:13px;height:13px;border-radius:50%;background:#1e2030;border:1px solid #30324a;transition:all .06s}}
    .led.g{{background:#00e676;box-shadow:0 0 10px #00e676}}
    .led.r{{background:#ff1744;box-shadow:0 0 10px #ff1744}}
    .led.b{{background:#2979ff;box-shadow:0 0 12px #2979ff}}
    .dyno-vis{{display:grid;grid-template-columns:220px 1fr;gap:14px;align-items:center;margin-bottom:14px}}
    @media(max-width:740px){{.dyno-vis{{grid-template-columns:1fr}}}}
    .tach-card{{background:#0e0f18;border:1px solid #272940;border-radius:10px;padding:14px;text-align:center}}
    .rpm-num{{font-family:ui-monospace,monospace;font-size:34px;font-weight:900;color:#fff;letter-spacing:-1px}}
    .rpm-lbl{{font-size:11px;color:#8e90ae;text-transform:uppercase;letter-spacing:1px}}
    .gear-badge{{display:inline-block;margin-top:8px;background:rgba(225,6,0,.2);border:1px solid rgba(225,6,0,.55);color:#ff7e79;font-family:ui-monospace,monospace;font-size:15px;font-weight:900;padding:4px 14px;border-radius:7px}}
    .spec-canvas{{width:100%;height:132px;background:#0a0b12;border:1px solid #26283e;border-radius:10px;display:block}}
    .dyno-ctrl{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .sbtn{{background:#181a2a;border:1px solid #323452;color:#e0e2f6;padding:10px 16px;border-radius:9px;font-weight:800;font-size:13.5px;cursor:pointer;user-select:none;transition:all .15s}}
    .sbtn:hover{{border-color:#00d2be;color:#fff}}
    .sbtn.pri{{background:linear-gradient(135deg,#e10600,#b30000);border-color:#ff3b30;color:#fff}}
    .sbtn.pri:active,.sbtn.pri.on{{transform:scale(.97);box-shadow:0 0 18px rgba(225,6,0,.55)}}
    .sbtn.cyan{{background:rgba(0,210,190,.16);border-color:rgba(0,210,190,.55);color:#00f0d8}}
    .sbtn.cyan.on{{background:rgba(0,210,190,.3);color:#fff}}
    .rpm-slider-wrap{{flex:1;min-width:200px;display:flex;align-items:center;gap:10px;background:#0e0f18;border:1px solid #272940;border-radius:9px;padding:8px 12px}}
    .rpm-slider-wrap input{{flex:1;accent-color:#e10600}}
    .sec-h{{margin:26px 0 12px;font-size:20px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}}
    .sec-h small{{font-size:12.5px;color:#8e90ae;font-weight:500}}
    .snd-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}}
    .ecard{{background:#141522;border:1px solid #282a42;border-radius:12px;padding:15px;display:flex;flex-direction:column;gap:8px;transition:border-color .18s,transform .18s;cursor:pointer}}
    .ecard:hover{{border-color:#00d2be;transform:translateY(-2px)}}
    .ecard.active{{border-color:#e10600;box-shadow:0 0 0 1px rgba(225,6,0,.4),0 10px 26px rgba(225,6,0,.15)}}
    .ecard-top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}}
    .ecard-name{{font-weight:900;font-size:15.5px;color:#fff}}
    .ecard-era{{font-family:ui-monospace,monospace;font-size:11px;font-weight:800;padding:3px 8px;border-radius:99px;background:#0e0f18;border:1px solid #30324c;color:#4de8d8;white-space:nowrap}}
    .ecard-specs{{display:flex;flex-wrap:wrap;gap:6px;font-family:ui-monospace,monospace;font-size:11px;color:#a0a2be}}
    .ecard-specs span{{background:#0d0e17;padding:2px 7px;border-radius:5px;border:1px solid #23253a}}
    .ecard-desc{{font-size:12.5px;color:#b2b4ce;line-height:1.45;margin:0}}
    .ecard-foot{{margin-top:auto;display:flex;gap:7px;padding-top:6px}}
    .ecard-foot button,.ecard-foot a{{font-size:12px;font-weight:800;padding:6px 10px;border-radius:7px;border:1px solid #30324c;background:#0f101a;color:#e0e2f6;cursor:pointer;text-decoration:none}}
    .ecard-foot button:hover,.ecard-foot a:hover{{border-color:#e10600;color:#fff}}
    .flyby-bar{{margin-top:8px;height:6px;background:#0d0e17;border-radius:99px;overflow:hidden}}
    .flyby-dot{{height:100%;width:0%;background:linear-gradient(90deg,#00d2be,#e10600);transition:width .05s linear}}
  </style>
</head>
<body>
{nav_bar("sounds")}
<main class="wrap">
  <section class="snd-hero">
    <h1>🔊 F1 Sound &amp; Engine Voice Encyclopedia</h1>
    <p>Experience the authentic acoustic evolution of Formula 1 — from 1950s front-engine Straight-8s and 19,000 RPM screaming V10s to blown-diffuser V8s, 2026 Active-Aero Hybrids, legendary championship cars, and stereo Doppler circuit flybys (Monaco Tunnel, Monza, Eau Rouge). Powered 100% by real-time Web Audio synthesis.</p>
  </section>

  <!-- Interactive Engine Dyno & FFT Visualizer -->
  <section class="dyno-box" id="dyno">
    <div class="dyno-top">
      <div>
        <div class="dyno-title" id="dyno-name">V10 Naturally Aspirated · Ferrari F2004 (2004)</div>
        <div class="dyno-sub" id="dyno-sub">3.0L V10 · 19,000 RPM Redline · 5 Firing Pulses/Rev · Iconic High-Pitch Wail</div>
      </div>
      <div class="shift-leds" id="shift-leds" aria-label="RPM Shift Lights">
        <span class="led"></span><span class="led"></span><span class="led"></span><span class="led"></span>
        <span class="led"></span><span class="led"></span><span class="led"></span><span class="led"></span>
        <span class="led"></span><span class="led"></span><span class="led"></span><span class="led"></span>
      </div>
    </div>

    <div class="dyno-vis">
      <div class="tach-card">
        <div class="rpm-num" id="rpm-val">4,200</div>
        <div class="rpm-lbl">Engine RPM</div>
        <div class="gear-badge" id="gear-val">GEAR N</div>
      </div>
      <canvas id="spec-canvas" class="spec-canvas" width="760" height="132"></canvas>
    </div>

    <div class="dyno-ctrl">
      <button type="button" class="sbtn pri" id="btn-power">🔊 Start Engine</button>
      <button type="button" class="sbtn pri" id="btn-rev">🔥 Hold to Rev (Space)</button>
      <button type="button" class="sbtn cyan" id="btn-lap">🏁 Full Gearshift Run (1→8→2)</button>
      <div class="rpm-slider-wrap">
        <span style="font-size:11.5px;color:#9a9cb8;font-weight:800">RPM</span>
        <input type="range" id="rpm-slider" min="3000" max="19000" step="100" value="4200">
      </div>
      <div class="rpm-slider-wrap" style="max-width:160px">
        <span style="font-size:11.5px;color:#9a9cb8;font-weight:800">VOL</span>
        <input type="range" id="vol-slider" min="0" max="100" value="45">
      </div>
    </div>
  </section>

  <!-- 1. Engine Eras -->
  <h2 class="sec-h" id="engines">⚙️ Formula 1 Engine Eras (1950–2026) <small>Click any engine to load on the live Dyno</small></h2>
  <div class="snd-grid" id="engine-grid"></div>

  <!-- 2. Legendary Cars -->
  <h2 class="sec-h" id="cars">🏎️ Legendary Championship Cars Sound Vault <small>Authentic engine &amp; redline profiles</small></h2>
  <div class="snd-grid" id="car-grid"></div>

  <!-- 3. Iconic Circuits Flyby Acoustics -->
  <h2 class="sec-h" id="circuits">🏟️ Iconic Circuits Acoustic Flyby Simulator <small>Stereo Left→Right Doppler Shift + Track Reverb (Use headphones!)</small></h2>
  <div class="snd-grid" id="circuit-grid"></div>
</main>

<footer style="margin:32px auto 0;max-width:1280px;padding:16px 20px 28px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px">
  <span>F1 Battle Radar · Web Audio Engine &amp; Acoustic Lab · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me" style="color:#4de8d8">📸 @f1zerotoengineer</a></span>
  <span><a href="{BASE_URL}/" style="color:#4de8d8">Home</a> · <a href="{BASE_URL}/circuits/" style="color:#4de8d8">3D Circuits</a> · <a href="{BASE_URL}/constructors/" style="color:#4de8d8">Constructors</a> · <a href="{BASE_URL}/query/" style="color:#4de8d8">Ask SQL</a></span>
</footer>
{CF_BEACON}

<script>
(function(){{
  const ENGINES = [
    {{
      id: "v10", name: "3.0L V10 Naturally Aspirated", era: "1996–2005",
      cyl: 10, idle: 4200, redline: 19000, hp: "920 HP", weight: "92 kg",
      turbo: 0.0, electric: 0.0, crackle: 0.25, resonance: 1650, q: 3.4, drive: 22,
      desc: "The most iconic sound in motorsport history: 19,000 RPM piercing soprano scream with razor-sharp harmonic overtones."
    }},
    {{
      id: "v12", name: "3.5L / 3.0L V12 Naturally Aspirated", era: "1989–1995",
      cyl: 12, idle: 3800, redline: 16200, hp: "760 HP", weight: "132 kg",
      turbo: 0.0, electric: 0.0, crackle: 0.18, resonance: 2100, q: 4.2, drive: 18,
      desc: "Ferrari 412 T2 & McLaren-Honda MP4/6: silky, operatic 6-pulse-per-rev shriek that echoes across valleys."
    }},
    {{
      id: "v8", name: "2.4L V8 (Blown Diffuser Era)", era: "2006–2013",
      cyl: 8, idle: 4000, redline: 18000, hp: "780 HP", weight: "95 kg",
      turbo: 0.0, electric: 0.0, crackle: 0.72, resonance: 1350, q: 2.8, drive: 28,
      desc: "Aggressive 18,000 RPM metallic bark paired with violent off-throttle exhaust-blown diffuser crackle in corners."
    }},
    {{
      id: "v6h", name: "1.6L V6 Turbo-Hybrid (MGU-H)", era: "2014–2025",
      cyl: 6, idle: 3600, redline: 12600, hp: "1,020 HP", weight: "150 kg",
      turbo: 0.65, electric: 0.35, crackle: 0.22, resonance: 780, q: 2.2, drive: 16,
      desc: "Deep, muscular turbo-muffled V6 growl layered with high-pitched MGU-H turbine spool & wastegate whistle."
    }},
    {{
      id: "v6_2026", name: "2026 Active-Aero V6 Hybrid (No MGU-H)", era: "2026–Present",
      cyl: 6, idle: 3800, redline: 13200, hp: "1,000+ HP", weight: "150 kg",
      turbo: 0.45, electric: 0.75, crackle: 0.40, resonance: 1050, q: 2.9, drive: 24,
      desc: "With MGU-H removed, exhaust note is louder and rawer — paired with an unmistakable 350kW MGU-K electric whine."
    }},
    {{
      id: "turbo80", name: "1.5L V6 Twin-Turbo (1,300 HP Quali)", era: "1983–1988",
      cyl: 6, idle: 3400, redline: 12200, hp: "1,250 HP", weight: "145 kg",
      turbo: 0.92, electric: 0.0, crackle: 0.65, resonance: 860, q: 2.5, drive: 34,
      desc: "Brutal turbo lag followed by explosive boost surge and dramatic blow-off valve flutter on every lift."
    }},
    {{
      id: "dfv", name: "3.0L Ford Cosworth DFV V8", era: "1967–1983",
      cyl: 8, idle: 2900, redline: 10800, hp: "510 HP", weight: "162 kg",
      turbo: 0.0, electric: 0.0, crackle: 0.55, resonance: 920, q: 2.0, drive: 30,
      desc: "155 Grand Prix wins: raw, gritty, unfiltered mechanical V8 snarl that defined the golden ground-effect era."
    }},
    {{
      id: "str8", name: "2.5L Front-Engine Straight-8", era: "1950–1960",
      cyl: 8, idle: 2200, redline: 8500, hp: "290 HP", weight: "195 kg",
      turbo: 0.0, electric: 0.0, crackle: 0.42, resonance: 640, q: 1.7, drive: 20,
      desc: "Mercedes W196 & Maserati 250F: warm, throaty vintage burble with long mechanical gear shifts."
    }},
  ];

  const CARS = [
    {{ name: "Ferrari F2004", yr: 2004, eng: "v10", team: "ferrari", driver: "Michael Schumacher", note: "19,000 RPM Tipo 053 V10 — 15 wins in 18 races, still holds lap records." }},
    {{ name: "Ferrari 412 T2", yr: 1995, eng: "v12", team: "ferrari", driver: "Jean Alesi / Gerhard Berger", note: "The last V12 to win a Formula 1 Grand Prix — pure Italian symphony." }},
    {{ name: "Red Bull RB9", yr: 2013, eng: "v8", team: "red-bull", driver: "Sebastian Vettel", note: "Renault RS27-2013 V8 with Coanda blown-diffuser corner crackle." }},
    {{ name: "Mercedes-AMG W11", yr: 2020, eng: "v6h", team: "mercedes", driver: "Lewis Hamilton", note: "Fastest Formula 1 car ever built — 1,020 HP turbo-hybrid + DAS." }},
    {{ name: "Mercedes-AMG W17", yr: 2026, eng: "v6_2026", team: "mercedes", driver: "Kimi Antonelli (2026 WDC)", note: "2026 Active-Aero champion: louder MGU-H-free exhaust + 350kW MGU-K." }},
    {{ name: "McLaren MP4/4", yr: 1988, eng: "turbo80", team: "mclaren", driver: "Ayrton Senna & Alain Prost", note: "Honda RA168E 1.5L V6 Turbo — won 15 of 16 races in 1988." }},
    {{ name: "Brawn BGP 001", yr: 2009, eng: "v8", team: "brawn", driver: "Jenson Button", note: "Mercedes FO 108W 2.4L V8 + double-diffuser fairytale championship." }},
    {{ name: "Lotus 79", yr: 1978, eng: "dfv", team: "lotus", driver: "Mario Andretti", note: "The 'Black Beauty' ground-effect pioneer powered by the Cosworth DFV." }},
  ];

  const CIRCUITS = [
    {{ id: "monaco", name: "🇲🇨 Monaco — Fairmont Tunnel", eng: "v10", speed: "295 km/h", reverb: 0.72, dur: 4.8, doppler: 1.24, desc: "Massive acoustic tunnel echo as a V10 screams from 3rd to 7th gear before hard braking for Nouvelle Chicane." }},
    {{ id: "monza", name: "🇮🇹 Monza — Main Straight (360 km/h)", eng: "v10", speed: "362 km/h", reverb: 0.25, dur: 4.4, doppler: 1.34, desc: "Temple of Speed: extreme high-velocity Doppler flyby followed by rapid 8th→1st braking downshifts." }},
    {{ id: "spa", name: "🇧🇪 Spa — Eau Rouge & Raidillon", eng: "v12", speed: "318 km/h", reverb: 0.58, dur: 5.2, doppler: 1.22, desc: "Ardennes forest valley reverberation as a V12 climbs flat-out through the compression." }},
    {{ id: "suzuka", name: "🇯🇵 Suzuka — 130R & S-Curves", eng: "v8", speed: "312 km/h", reverb: 0.22, dur: 4.6, doppler: 1.25, desc: "Razor-sharp V8 throttle modulation with off-throttle blown-diffuser crackle through the Esses." }},
    {{ id: "silverstone", name: "🇬🇧 Silverstone — Maggotts & Becketts", eng: "v6h", speed: "305 km/h", reverb: 0.18, dur: 4.5, doppler: 1.24, desc: "Open airfield acoustics: high-G rapid downshift/upshift flow with turbo whine cutting across the wind." }},
    {{ id: "baku", name: "🇦🇿 Baku — Castle Section Walls", eng: "v6_2026", speed: "345 km/h", reverb: 0.62, dur: 4.8, doppler: 1.28, desc: "Tight medieval stone walls bounce the raw 2026 V6 + MGU-K whine right back at the grandstands." }},
    {{ id: "yas-marina", name: "🇦🇪 Yas Marina — Pit-Exit Tunnel & Straight", eng: "v6_2026", speed: "338 km/h", reverb: 0.48, dur: 4.7, doppler: 1.27, desc: "Under-track tunnel exit resonance opening into a full-throttle night-race straight." }},
    {{ id: "interlagos", name: "🇧🇷 Interlagos — Pit Straight Bowl", eng: "v8", speed: "330 km/h", reverb: 0.42, dur: 4.5, doppler: 1.26, desc: "Natural amphitheatre bowl amplifies the V8 roar climbing uphill past the main grandstand." }},
  ];

  let curEng = ENGINES[0];
  let ac = null, masterGain = null, analyser = null;
  let running = false, revving = false, autoRun = false;
  let rpm = curEng.idle, targetRpm = curEng.idle, gear = 0;
  let nodes = null;

  function makeDistortionCurve(amount) {{
    const n = 256, curve = new Float32Array(n);
    for (let i = 0; i < n; i++) {{
      const x = (i * 2) / n - 1;
      curve[i] = ((3 + amount) * x * 20 * (Math.PI / 180)) / (Math.PI + amount * Math.abs(x));
    }}
    return curve;
  }}

  function createImpulse(ctx, seconds, decay) {{
    const len = Math.floor(ctx.sampleRate * seconds);
    const buf = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) {{
      const d = buf.getChannelData(ch);
      for (let i = 0; i < len; i++) {{
        d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay);
      }}
    }}
    return buf;
  }}

  function ensureAudio() {{
    if (!ac) {{
      const Ctx = window.AudioContext || window.webkitAudioContext;
      ac = new Ctx();
      masterGain = ac.createGain();
      masterGain.gain.value = (Number(document.getElementById("vol-slider").value) / 100) * 0.45;
      analyser = ac.createAnalyser();
      analyser.fftSize = 256;
      masterGain.connect(analyser);
      analyser.connect(ac.destination);
    }}
    if (ac.state === "suspended") ac.resume();
  }}

  function startEngine() {{
    ensureAudio();
    if (running) return;
    running = true;

    const osc1 = ac.createOscillator(); osc1.type = "sawtooth";
    const osc2 = ac.createOscillator(); osc2.type = "sawtooth";
    const oscSub = ac.createOscillator(); oscSub.type = "triangle";
    const oscTurbo = ac.createOscillator(); oscTurbo.type = "sine";
    const oscElec = ac.createOscillator(); oscElec.type = "triangle";

    // Noise source for exhaust roar & blown-diffuser crackle
    const nBuf = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate);
    const nd = nBuf.getChannelData(0);
    for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
    const noise = ac.createBufferSource(); noise.buffer = nBuf; noise.loop = true;
    const noiseFlt = ac.createBiquadFilter(); noiseFlt.type = "bandpass"; noiseFlt.frequency.value = 600; noiseFlt.Q.value = 1.4;
    const noiseGain = ac.createGain(); noiseGain.gain.value = 0.08;

    const g1 = ac.createGain(); g1.gain.value = 0.42;
    const g2 = ac.createGain(); g2.gain.value = 0.28;
    const gSub = ac.createGain(); gSub.gain.value = 0.35;
    const gTurbo = ac.createGain(); gTurbo.gain.value = 0.0;
    const gElec = ac.createGain(); gElec.gain.value = 0.0;

    const shaper = ac.createWaveShaper();
    shaper.curve = makeDistortionCurve(curEng.drive);
    shaper.oversample = "2x";

    const exhaustFlt = ac.createBiquadFilter();
    exhaustFlt.type = "bandpass";
    exhaustFlt.frequency.value = curEng.resonance;
    exhaustFlt.Q.value = curEng.q;

    const bodyFlt = ac.createBiquadFilter();
    bodyFlt.type = "lowpass";
    bodyFlt.frequency.value = 4800;

    const engineOut = ac.createGain();
    engineOut.gain.value = 0.72;

    osc1.connect(g1); osc2.connect(g2); oscSub.connect(gSub);
    g1.connect(shaper); g2.connect(shaper); gSub.connect(shaper);
    shaper.connect(exhaustFlt); exhaustFlt.connect(bodyFlt); bodyFlt.connect(engineOut);
    shaper.connect(bodyFlt);

    oscTurbo.connect(gTurbo); gTurbo.connect(engineOut);
    oscElec.connect(gElec); gElec.connect(engineOut);
    noise.connect(noiseFlt); noiseFlt.connect(noiseGain); noiseGain.connect(engineOut);

    engineOut.connect(masterGain);
    osc1.start(); osc2.start(); oscSub.start(); oscTurbo.start(); oscElec.start(); noise.start();

    nodes = {{ osc1, osc2, oscSub, oscTurbo, oscElec, noise, noiseGain, gTurbo, gElec, shaper, exhaustFlt, bodyFlt, engineOut }};
    document.getElementById("btn-power").textContent = "⏹ Stop Engine";
    document.getElementById("btn-power").classList.add("on");
  }}

  function stopEngine() {{
    if (!running || !nodes) return;
    running = false; autoRun = false; revving = false;
    try {{
      nodes.osc1.stop(); nodes.osc2.stop(); nodes.oscSub.stop();
      nodes.oscTurbo.stop(); nodes.oscElec.stop(); nodes.noise.stop();
      nodes.engineOut.disconnect();
    }} catch (e) {{}}
    nodes = null;
    document.getElementById("btn-power").textContent = "🔊 Start Engine";
    document.getElementById("btn-power").classList.remove("on");
    document.getElementById("btn-lap").classList.remove("on");
  }}

  function updateAudioParams(curRpm, liftOff) {{
    if (!running || !nodes || !ac) return;
    const now = ac.currentTime;
    const norm = Math.max(0, Math.min(1, (curRpm - curEng.idle) / (curEng.redline - curEng.idle)));
    const fireHz = (curRpm / 60) * (curEng.cyl / 2);

    nodes.osc1.frequency.setTargetAtTime(Math.max(40, fireHz * 0.5), now, 0.02);
    nodes.osc2.frequency.setTargetAtTime(Math.max(60, fireHz * 1.004), now, 0.02);
    nodes.oscSub.frequency.setTargetAtTime(Math.max(30, fireHz * 0.25), now, 0.02);

    // Turbo & MGU-K whine
    nodes.oscTurbo.frequency.setTargetAtTime(1400 + norm * 4800, now, 0.05);
    nodes.gTurbo.gain.setTargetAtTime(curEng.turbo * (0.02 + norm * 0.14), now, 0.05);

    nodes.oscElec.frequency.setTargetAtTime(520 + norm * 2400, now, 0.03);
    nodes.gElec.gain.setTargetAtTime(curEng.electric * (0.03 + norm * 0.13), now, 0.04);

    // Exhaust formant tracks RPM
    nodes.exhaustFlt.frequency.setTargetAtTime(curEng.resonance * (0.55 + norm * 0.95), now, 0.03);
    nodes.bodyFlt.frequency.setTargetAtTime(1800 + norm * 5200, now, 0.03);

    // Overrun / blown-diffuser crackle when lifting off throttle
    const crack = liftOff ? curEng.crackle * (0.14 + Math.random() * 0.28) : (0.04 + norm * 0.12);
    nodes.noiseGain.gain.setTargetAtTime(crack, now, 0.02);
  }}

  function selectEngine(eng, customTitle, customSub) {{
    curEng = eng;
    rpm = eng.idle; targetRpm = eng.idle; gear = 0;
    const sl = document.getElementById("rpm-slider");
    sl.min = eng.idle; sl.max = eng.redline; sl.value = eng.idle;
    document.getElementById("dyno-name").textContent = customTitle || `${{eng.name}} (${{eng.era}})`;
    document.getElementById("dyno-sub").textContent = customSub || `${{eng.cyl}} Cylinders · ${{eng.redline.toLocaleString()}} RPM Redline · ${{eng.hp}} · ${{eng.weight}}`;
    if (nodes) {{
      nodes.shaper.curve = makeDistortionCurve(eng.drive);
      nodes.exhaustFlt.Q.value = eng.q;
    }}
    document.querySelectorAll("#engine-grid .ecard").forEach(c => c.classList.toggle("active", c.dataset.eid === eng.id));
  }}

  // Play stereo Doppler + Reverb circuit flyby!
  function playCircuitFlyby(cir, barEl) {{
    ensureAudio();
    const eng = ENGINES.find(e => e.id === cir.eng) || ENGINES[0];
    const dur = cir.dur;
    const now = ac.currentTime;

    const osc1 = ac.createOscillator(); osc1.type = "sawtooth";
    const osc2 = ac.createOscillator(); osc2.type = "sawtooth";
    const oscT = ac.createOscillator(); oscT.type = "sine";
    const shaper = ac.createWaveShaper(); shaper.curve = makeDistortionCurve(eng.drive);
    const flt = ac.createBiquadFilter(); flt.type = "bandpass"; flt.frequency.value = eng.resonance; flt.Q.value = eng.q;

    const panner = ac.createStereoPanner ? ac.createStereoPanner() : null;
    const dry = ac.createGain(); dry.gain.value = 1 - cir.reverb * 0.45;
    const wet = ac.createGain(); wet.gain.value = cir.reverb * 0.85;
    const conv = ac.createConvolver(); conv.buffer = createImpulse(ac, 1.2 + cir.reverb * 1.4, 2.2);
    const env = ac.createGain();

    const baseFire = (eng.redline * 0.88 / 60) * (eng.cyl / 2);
    // Approach (higher Doppler pitch) -> Pass Apex -> Recede (lower Doppler pitch) + 2 downshift blips!
    const hi = baseFire * cir.doppler;
    const lo = baseFire / cir.doppler;
    const apex = now + dur * 0.46;

    osc1.frequency.setValueAtTime(hi * 0.46, now);
    osc1.frequency.linearRampToValueAtTime(hi * 0.52, apex - 0.25);
    osc1.frequency.exponentialRampToValueAtTime(lo * 0.48, apex + 0.35);
    osc1.frequency.linearRampToValueAtTime(lo * 0.36, now + dur * 0.78);
    // Downshift blip 1 & 2
    osc1.frequency.setValueAtTime(lo * 0.44, now + dur * 0.80);
    osc1.frequency.linearRampToValueAtTime(lo * 0.31, now + dur * 0.90);
    osc1.frequency.setValueAtTime(lo * 0.38, now + dur * 0.92);
    osc1.frequency.linearRampToValueAtTime(lo * 0.26, now + dur);

    osc2.frequency.setValueAtTime(hi * 0.92, now);
    osc2.frequency.linearRampToValueAtTime(hi * 1.04, apex - 0.25);
    osc2.frequency.exponentialRampToValueAtTime(lo * 0.96, apex + 0.35);
    osc2.frequency.linearRampToValueAtTime(lo * 0.55, now + dur);

    oscT.frequency.setValueAtTime(3200, now);
    oscT.frequency.exponentialRampToValueAtTime(1600, now + dur);
    const gT = ac.createGain(); gT.gain.value = (eng.turbo + eng.electric) * 0.08;

    env.gain.setValueAtTime(0.001, now);
    env.gain.exponentialRampToValueAtTime(0.75, apex);
    env.gain.exponentialRampToValueAtTime(0.18, now + dur * 0.82);
    env.gain.exponentialRampToValueAtTime(0.001, now + dur);

    osc1.connect(shaper); osc2.connect(shaper); shaper.connect(flt); flt.connect(env);
    oscT.connect(gT); gT.connect(env);

    if (panner) {{
      panner.pan.setValueAtTime(-0.92, now);
      panner.pan.linearRampToValueAtTime(0.0, apex);
      panner.pan.linearRampToValueAtTime(0.92, now + dur);
      env.connect(panner);
      panner.connect(dry); panner.connect(conv); conv.connect(wet);
    }} else {{
      env.connect(dry); env.connect(conv); conv.connect(wet);
    }}
    dry.connect(masterGain); wet.connect(masterGain);

    osc1.start(now); osc2.start(now); oscT.start(now);
    osc1.stop(now + dur + 0.05); osc2.stop(now + dur + 0.05); oscT.stop(now + dur + 0.05);

    // Animate progress bar
    const t0 = performance.now();
    function animBar() {{
      const pct = Math.min(100, ((performance.now() - t0) / (dur * 1000)) * 100);
      barEl.style.width = pct + "%";
      if (pct < 100) requestAnimationFrame(animBar);
      else setTimeout(() => barEl.style.width = "0%", 350);
    }}
    animBar();
  }}

  // Render cards
  const engGrid = document.getElementById("engine-grid");
  ENGINES.forEach((e, i) => {{
    const d = document.createElement("article");
    d.className = "ecard" + (i === 0 ? " active" : "");
    d.dataset.eid = e.id;
    d.innerHTML = `
      <div class="ecard-top"><div class="ecard-name">${{e.name}}</div><span class="ecard-era">${{e.era}}</span></div>
      <div class="ecard-specs"><span>🔴 ${{e.redline.toLocaleString()}} RPM</span><span>⚡ ${{e.hp}}</span><span>⚙️ ${{e.cyl}} Cyl</span></div>
      <p class="ecard-desc">${{e.desc}}</p>
      <div class="ecard-foot"><button type="button" class="play-eng">🔊 Load &amp; Rev</button></div>`;
    d.onclick = () => {{
      selectEngine(e);
      startEngine();
      revving = true;
      setTimeout(() => {{ revving = false; }}, 1100);
    }};
    engGrid.appendChild(d);
  }});

  const carGrid = document.getElementById("car-grid");
  CARS.forEach((c) => {{
    const eng = ENGINES.find(e => e.id === c.eng) || ENGINES[0];
    const d = document.createElement("article");
    d.className = "ecard";
    d.innerHTML = `
      <div class="ecard-top"><div class="ecard-name">${{c.name}}</div><span class="ecard-era">${{c.yr}}</span></div>
      <div class="ecard-specs"><span>👤 ${{c.driver}}</span><span>🔊 ${{eng.name.split(" ")[1]}} · ${{eng.redline.toLocaleString()}} RPM</span></div>
      <p class="ecard-desc">${{c.note}}</p>
      <div class="ecard-foot">
        <button type="button" class="hear-car">▶ Hear &amp; Shift</button>
        <a href="/constructors/${{c.team}}/" onclick="event.stopPropagation()">Team Wiki →</a>
      </div>`;
    d.querySelector(".hear-car").onclick = () => {{
      selectEngine(eng, `${{c.name}} (${{c.yr}})`, `${{c.driver}} · ${{eng.name}} · ${{eng.redline.toLocaleString()}} RPM`);
      startEngine();
      triggerFullRun();
      document.getElementById("dyno").scrollIntoView({{ behavior: "smooth", block: "center" }});
    }};
    carGrid.appendChild(d);
  }});

  const cirGrid = document.getElementById("circuit-grid");
  CIRCUITS.forEach((c) => {{
    const d = document.createElement("article");
    d.className = "ecard";
    d.innerHTML = `
      <div class="ecard-top"><div class="ecard-name">${{c.name}}</div><span class="ecard-era">${{c.speed}}</span></div>
      <p class="ecard-desc">${{c.desc}}</p>
      <div class="flyby-bar"><div class="flyby-dot"></div></div>
      <div class="ecard-foot">
        <button type="button" class="play-cir">🎧 Play Stereo Flyby</button>
        <a href="/circuits/${{c.id}}/" onclick="event.stopPropagation()">3D Circuit →</a>
      </div>`;
    const dot = d.querySelector(".flyby-dot");
    d.querySelector(".play-cir").onclick = () => playCircuitFlyby(c, dot);
    cirGrid.appendChild(d);
  }});

  // Full 1->8->2 Gearshift Run
  let runTimer = 0;
  function triggerFullRun() {{
    startEngine();
    autoRun = true;
    runTimer = 0;
    gear = 1;
    rpm = curEng.idle + 1800;
    document.getElementById("btn-lap").classList.add("on");
  }}

  // Wire Dyno controls
  document.getElementById("btn-power").onclick = () => {{ if (running) stopEngine(); else startEngine(); }};
  const revBtn = document.getElementById("btn-rev");
  const startRev = () => {{ startEngine(); autoRun = false; revving = true; revBtn.classList.add("on"); }};
  const stopRev = () => {{ revving = false; revBtn.classList.remove("on"); }};
  revBtn.addEventListener("pointerdown", startRev);
  window.addEventListener("pointerup", stopRev);
  window.addEventListener("keydown", e => {{ if (e.code === "Space" && e.target.tagName !== "INPUT") {{ e.preventDefault(); startRev(); }} }});
  window.addEventListener("keyup", e => {{ if (e.code === "Space") stopRev(); }});

  document.getElementById("btn-lap").onclick = () => {{
    if (autoRun) {{ autoRun = false; document.getElementById("btn-lap").classList.remove("on"); }}
    else triggerFullRun();
  }};

  document.getElementById("rpm-slider").addEventListener("input", e => {{
    startEngine();
    autoRun = false;
    targetRpm = Number(e.target.value);
    rpm = targetRpm;
  }});

  document.getElementById("vol-slider").addEventListener("input", e => {{
    if (masterGain && ac) masterGain.gain.setTargetAtTime((Number(e.target.value) / 100) * 0.45, ac.currentTime, 0.03);
  }});

  // Main 60fps Dyno physics + Spectrum Visualizer loop
  const canvas = document.getElementById("spec-canvas");
  const ctx = canvas.getContext("2d");
  const leds = Array.from(document.querySelectorAll("#shift-leds .led"));
  const rpmEl = document.getElementById("rpm-val");
  const gearEl = document.getElementById("gear-val");
  const sliderEl = document.getElementById("rpm-slider");
  let lastT = performance.now();

  function frame(now) {{
    requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - lastT) / 1000);
    lastT = now;

    let liftOff = false;
    if (autoRun && running) {{
      runTimer += dt;
      if (runTimer < 5.6) {{
        // Accelerating 1 -> 8
        const accel = (curEng.redline - curEng.idle) * (0.95 / (0.65 + gear * 0.22));
        rpm += accel * dt;
        if (rpm >= curEng.redline * 0.97 && gear < 8) {{
          gear++;
          rpm = curEng.redline * 0.72;
        }} else if (rpm > curEng.redline) {{
          rpm = curEng.redline - Math.random() * 220;
        }}
      }} else if (runTimer < 8.4) {{
        // Hard braking downshifts 8 -> 2 with throttle blips
        liftOff = true;
        rpm -= (curEng.redline - curEng.idle) * 0.95 * dt;
        if (rpm < curEng.redline * 0.54 && gear > 2) {{
          gear--;
          rpm = curEng.redline * 0.78; // blip!
        }}
      }} else {{
        autoRun = false;
        gear = 0;
        document.getElementById("btn-lap").classList.remove("on");
      }}
    }} else if (revving && running) {{
      gear = 0;
      rpm += (curEng.redline - curEng.idle) * 1.45 * dt;
      if (rpm > curEng.redline) rpm = curEng.redline - Math.random() * 280;
    }} else if (running) {{
      if (rpm > curEng.idle + 350) {{
        liftOff = true;
        rpm -= (curEng.redline - curEng.idle) * 0.72 * dt;
      }} else {{
        rpm = curEng.idle + Math.sin(now * 0.025) * 90;
      }}
    }}

    rpm = Math.max(curEng.idle, Math.min(curEng.redline, rpm));
    updateAudioParams(rpm, liftOff);

    rpmEl.textContent = Math.round(rpm).toLocaleString();
    gearEl.textContent = gear === 0 ? "GEAR N" : `GEAR ${{gear}}`;
    if (revving || autoRun) sliderEl.value = Math.round(rpm);

    // Shift LEDs
    const pct = (rpm - curEng.idle) / (curEng.redline - curEng.idle);
    leds.forEach((el, i) => {{
      const thr = 0.45 + (i / leds.length) * 0.52;
      el.className = "led";
      if (running && pct >= thr) {{
        el.classList.add(i < 4 ? "g" : (i < 8 ? "r" : "b"));
      }}
    }});

    // Draw live FFT Spectrum
    const W = canvas.width, H = canvas.height;
    ctx.fillStyle = "#0a0b12";
    ctx.fillRect(0, 0, W, H);
    if (analyser) {{
      const bins = new Uint8Array(analyser.frequencyBinCount);
      analyser.getByteFrequencyData(bins);
      const count = 64;
      const bw = W / count;
      for (let i = 0; i < count; i++) {{
        const v = bins[i] / 255;
        const bh = Math.max(2, v * (H - 12));
        const hue = 175 - v * 175;
        ctx.fillStyle = `hsl(${{hue}}, 90%, 54%)`;
        ctx.fillRect(i * bw + 1, H - bh, bw - 2, bh);
      }}
    }}
  }}
  requestAnimationFrame(frame);
}})();
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Generated {OUT_HTML}!")


if __name__ == "__main__":
    main()
