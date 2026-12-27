#!/usr/bin/env python3
"""Build the F1 Real Sound Archive & Engine Encyclopedia at docs/sounds/index.html.
100% REAL track-recorded Formula 1 audio clips (CC BY-SA Wikimedia Commons)
with native MP3 + OGG playback (Chrome/Firefox/Safari/iOS), era filters,
and real-time audio spectrum visualizer.
"""
import html as H
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, THEME_HEAD, CF_BEACON, nav_bar

OUT_HTML = "docs/sounds/index.html"
REAL_SOUNDS_JSON = "data/real_f1_sounds.json"

# Rich F1 metadata for each verified Wikimedia Commons real F1 audio recording
META = {
    "Ferrari F60 (2009).ogg": ("Ferrari F60", 2009, "V8", "2.4L Ferrari 056 V8 (18,000 RPM)", "Kimi Räikkönen · Felipe Massa", "ferrari", "Raw real-world recording of Ferrari's 2.4L naturally aspirated V8 screaming up the rev range."),
    "Brawn-Mercedes BGP 001 (2009).ogg": ("Brawn-Mercedes BGP 001", 2009, "V8", "2.4L Mercedes FO 108W V8", "Jenson Button (2009 WDC)", "brawn", "The fairytale 2009 World Champion car's razor-sharp Mercedes 2.4L V8 recorded live."),
    "Red Bull-Renault RB5 (2009).ogg": ("Red Bull-Renault RB5", 2009, "V8", "2.4L Renault RS27 V8", "Sebastian Vettel · Mark Webber", "red-bull", "Adrian Newey's first Red Bull race winner powered by the screaming Renault RS27 V8."),
    "McLaren-Mercedes MP4 23 (2008).ogg": ("McLaren-Mercedes MP4-23", 2008, "V8", "2.4L Mercedes FO 108V V8", "Lewis Hamilton (2008 WDC)", "mclaren", "Lewis Hamilton's 2008 World Championship-winning McLaren-Mercedes V8 recorded live."),
    "Williams-Cosworth FW32 (2010).ogg": ("Williams-Cosworth FW32", 2010, "V8", "2.4L Cosworth CA2010 V8", "Rubens Barrichello · Nico Hülkenberg", "williams", "High-revving Cosworth CA2010 2.4L V8 bark from the 2010 Formula 1 season."),
    "Williams-Renault FW18 (1996).ogg": ("Williams-Renault FW18", 1996, "V10", "3.0L Renault RS8 V10", "Damon Hill (1996 WDC) · Jacques Villeneuve", "williams", "Iconic 3.0L Renault V10 howl from the dominant 1996 World Championship Williams."),
    "Red Bull-Cosworth RB1 (2005).ogg": ("Red Bull-Cosworth RB1", 2005, "V10", "3.0L Cosworth TJ2005 V10", "David Coulthard · Christian Klien", "red-bull", "The final year of unrestricted 3.0L V10 screamers — Red Bull Racing's very first F1 car."),
    "Red-Bull-Cosworth-STR1-2006-David-Coulthard.ogg": ("Toro Rosso STR1 (V10)", 2006, "V10", "3.0L Cosworth TJ2005 V10", "David Coulthard (Demo)", "toro-rosso", "Authentic live V10 flyby and revving of the 2006 Cosworth-powered chassis."),
    "Alfa Romeo 182 (1982).ogg": ("Alfa Romeo 182", 1982, "V12", "3.0L Alfa Romeo 1260 V12", "Andrea de Cesaris · Bruno Giacomelli", "alfa-romeo", "Pure Italian 3.0L naturally aspirated V12 symphony from the 1982 Formula 1 season."),
    "Superleague Formula V12 Brands Hatch 2010.ogg": ("V12 Track Flyby — Brands Hatch", 2010, "V12", "4.2L Menard V12 (Trackside)", "Brands Hatch Circuit Flyby", "", "Real trackside recording of a screaming naturally aspirated V12 flying past at Brands Hatch."),
    "McLaren-Honda MP4 4 (1988) driven by Bruno Senna.ogg": ("McLaren-Honda MP4/4", 1988, "Turbo", "1.5L Honda RA168E V6 Turbo", "Ayrton Senna (1988 WDC) · Bruno Senna", "mclaren", "The most dominant F1 car of its era (15/16 wins) — real Honda 1.5L V6 Turbo sound driven by Bruno Senna."),
    "McLaren-Tag MP4 2C (1986).ogg": ("McLaren-TAG MP4/2C", 1986, "Turbo", "1.5L TAG-Porsche TTE PO1 V6 Turbo", "Alain Prost (1986 WDC)", "mclaren", "Alain Prost's 1986 championship-winning TAG-Porsche V6 Turbo recorded live."),
    "Beatrice Lola-Hart THL 1 (1985).ogg": ("Lola-Hart THL1", 1985, "Turbo", "1.5L Hart 415T Inline-4 Turbo", "Alan Jones", "lola", "Raw 1980s turbocharged Formula 1 boost & exhaust roar from the Hart 415T engine."),
    "Toleman-Hart TG183B (1983).ogg": ("Toleman-Hart TG183B", 1983, "Turbo", "1.5L Hart 415T Turbo", "Derek Warwick · Ayrton Senna (1984 debut)", "toleman", "Early-80s turbo whistle and visceral boost from the chassis Ayrton Senna debuted in."),
    "Benetton-Ford B192 (1992).ogg": ("Benetton-Ford B192", 1992, "V8-3.5", "3.5L Ford HB V8", "Michael Schumacher (1st GP Win)", "benetton", "The car in which Michael Schumacher won his very first Grand Prix (Spa 1992)."),
    "Benetton-Ford B188 (1988).ogg": ("Benetton-Ford B188", 1988, "V8-3.5", "3.5L Ford Cosworth DFR V8", "Alessandro Nannini · Thierry Boutsen", "benetton", "Crisp naturally aspirated 3.5L Ford V8 from the final year of the turbo era."),
    "Lotus-Cosworth 79 (1978).ogg": ("Lotus-Cosworth 79", 1978, "DFV", "3.0L Ford Cosworth DFV V8", "Mario Andretti (1978 WDC)", "lotus", "The legendary 'Black Beauty' ground-effect champion powered by the iconic Cosworth DFV."),
    "Tyrrell-Cosworth P34 (1976).ogg": ("Tyrrell-Cosworth P34 (6-Wheeler)", 1976, "DFV", "3.0L Ford Cosworth DFV V8", "Jody Scheckter · Patrick Depailler", "tyrrell", "Formula 1's famous six-wheeled GP winner with raw 1970s Cosworth DFV sound."),
    "Williams-Cosworth FW05 (1976).ogg": ("Williams-Cosworth FW05", 1976, "DFV", "3.0L Ford Cosworth DFV V8", "Jacky Ickx", "williams", "Unfiltered 1976 mechanical Cosworth DFV V8 snarl."),
    "Lotus-Cosworth 72E (1973).ogg": ("Lotus-Cosworth 72E", 1973, "DFV", "3.0L Ford Cosworth DFV V8", "Emerson Fittipaldi · Ronnie Peterson", "lotus", "One of the greatest F1 designs ever — roaring Cosworth DFV recorded live."),
    "McLaren-Cosworth M23 (1973).ogg": ("McLaren-Cosworth M23", 1973, "DFV", "3.0L Ford Cosworth DFV V8", "Emerson Fittipaldi · James Hunt", "mclaren", "The championship-winning McLaren M23 powered by the 3.0L Cosworth DFV."),
    "Tyrrell-Cosworth 002 (1971).ogg": ("Tyrrell-Cosworth 002", 1971, "DFV", "3.0L Ford Cosworth DFV V8", "François Cevert · Jackie Stewart", "tyrrell", "Classic early-1970s Cosworth DFV exhaust note from Tyrrell's title era."),
    "Matra-Cosworth MS80 (1969).ogg": ("Matra-Cosworth MS80", 1969, "DFV", "3.0L Ford Cosworth DFV V8", "Jackie Stewart (1969 WDC)", "matra", "Jackie Stewart's 1969 World Championship-winning Matra MS80 recorded live."),
    "BRM P578 (1962).ogg": ("BRM P578", 1962, "Classic", "1.5L BRM P56 V8", "Graham Hill (1962 WDC)", "brm", "Graham Hill's 1962 World Champion BRM — crisp high-revving 1.5L British V8."),
    "Lotus-BRM 24 (1962).ogg": ("Lotus-BRM 24", 1962, "Classic", "1.5L BRM V8", "Jim Clark · Trevor Taylor", "lotus", "Early-1960s 1.5-litre V8 Grand Prix sound from Team Lotus."),
    "Lotus-Climax 12 (1958).ogg": ("Lotus-Climax 12", 1958, "Classic", "2.0L Coventry Climax FPF Inline-4", "Cliff Allison · Graham Hill", "lotus", "Lotus's very first Formula 1 car — authentic 1958 Coventry Climax engine note."),
    "Vanwall (1957).ogg": ("Vanwall VW5", 1957, "Classic", "2.5L Vanwall Inline-4", "Stirling Moss · Tony Brooks", "vanwall", "The historic British Vanwall that won the first-ever Constructors' Championship."),
    "Mercedes-Benz W196 (1954).ogg": ("Mercedes-Benz W196", 1954, "Classic", "2.5L Mercedes M196 Straight-8", "Juan Manuel Fangio (1954–55 WDC)", "mercedes", "Juan Manuel Fangio's legendary Silver Arrow — real 2.5L desmodromic Straight-8 roar."),
    "F1-start-echoing-in-the-grounds-of-Goodwood-House.ogg": ("F1 Launch & Echo — Goodwood", 2009, "Track", "Trackside F1 Standing Start", "Live Trackside Recording", "", "Real trackside recording of an F1 car launching hard and echoing across Goodwood grounds."),
}


def to_mp3_url(ogg_url):
    base = ogg_url.split("?")[0]
    # https://upload.wikimedia.org/wikipedia/commons/a/aa/File.ogg
    # -> https://upload.wikimedia.org/wikipedia/commons/transcoded/a/aa/File.ogg/File.ogg.mp3
    marker = "/wikipedia/commons/"
    if marker not in base:
        return ""
    prefix, rest = base.split(marker, 1)
    fname = rest.rsplit("/", 1)[-1]
    return f"{prefix}{marker}transcoded/{rest}/{fname}.mp3"


def main():
    os.makedirs("docs/sounds", exist_ok=True)
    raw = json.load(open(REAL_SOUNDS_JSON, encoding="utf-8"))
    tracks = []
    for item in raw:
        t = item["title"]
        if t not in META:
            continue
        name, yr, era, engine, driver, team, desc = META[t]
        ogg_clean = item["url"].split("?")[0]
        tracks.append({
            "name": name,
            "year": yr,
            "era": era,
            "engine": engine,
            "driver": driver,
            "team": team,
            "desc": desc,
            "ogg": ogg_clean,
            "mp3": to_mp3_url(ogg_clean),
            "source": item["desc_url"],
            "license": item["license"],
            "kb": round(item["size"] / 1024),
        })

    # Sort newest iconic screamers first (V8/V10/V12/Turbo/DFV/Classic)
    era_order = {"V10": 0, "V12": 1, "V8": 2, "Turbo": 3, "V8-3.5": 4, "DFV": 5, "Classic": 6, "Track": 7}
    tracks.sort(key=lambda x: (era_order.get(x["era"], 9), -x["year"], x["name"]))

    title = "F1 Real Engine Sound Archive (1954–2010 · V12, V10, V8, Turbo & DFV) · F1 Battle Radar"
    desc = (
        f"Listen to {len(tracks)} 100% real, track-recorded Formula 1 engine & car audio clips "
        "(Ferrari F60 V8, Williams FW18 V10, McLaren MP4/4 Honda Turbo, Brawn BGP 001, Alfa Romeo V12, "
        "Lotus 79 DFV, Mercedes W196 Straight-8) with live spectrum visualizer."
    )
    canonical = f"{BASE_URL}/sounds/"
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": title,
        "url": canonical,
        "description": desc,
    })

    tracks_json = json.dumps(tracks, ensure_ascii=False)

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
    .player-deck{{background:linear-gradient(180deg,#131422,#0b0c14);border:1px solid #2d2f4a;border-radius:14px;padding:18px 20px;margin-bottom:20px;box-shadow:0 16px 38px rgba(0,0,0,.48)}}
    .deck-top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:12px}}
    .deck-title{{font-size:20px;font-weight:900;color:#fff}}
    .deck-meta{{font-size:13px;color:#9ea0bc;margin-top:3px}}
    .deck-badge{{background:rgba(0,210,190,.14);border:1px solid rgba(0,210,190,.45);color:#4de8d8;font-family:ui-monospace,monospace;font-size:11px;font-weight:800;padding:4px 10px;border-radius:99px}}
    .spec-canvas{{width:100%;height:110px;background:#090a11;border:1px solid #25273e;border-radius:10px;display:block;margin-bottom:12px}}
    .deck-controls{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .pbtn{{background:#181a2a;border:1px solid #323452;color:#e6e8f8;padding:9px 15px;border-radius:9px;font-weight:800;font-size:13.5px;cursor:pointer;transition:all .15s}}
    .pbtn:hover{{border-color:#00d2be;color:#fff}}
    .pbtn.pri{{background:linear-gradient(135deg,#e10600,#b30000);border-color:#ff3b30;color:#fff}}
    .deck-audio{{flex:1;min-width:240px;height:38px;filter:invert(.92) hue-rotate(180deg)}}
    .deck-links{{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;font-size:12px;color:#8e90ae}}
    .deck-links a{{color:#4de8d8;text-decoration:none;font-weight:700}}
    .deck-links a:hover{{text-decoration:underline}}
    .filter-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:16px}}
    .pills{{display:flex;flex-wrap:wrap;gap:6px}}
    .pill{{background:#121320;border:1px solid #2c2e48;color:#c8cae0;padding:6px 12px;border-radius:99px;font-size:12.5px;font-weight:800;cursor:pointer}}
    .pill:hover,.pill.on{{border-color:#e10600;background:rgba(225,6,0,.18);color:#fff}}
    .f-search{{background:#0d0e17;border:1px solid #2e304c;color:#fff;padding:8px 12px;border-radius:8px;font-size:13px;min-width:230px;outline:none}}
    .f-search:focus{{border-color:#00d2be}}
    .snd-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}}
    .scard{{background:#141522;border:1px solid #282a42;border-radius:12px;padding:15px;display:flex;flex-direction:column;gap:8px;transition:all .16s;cursor:pointer}}
    .scard:hover{{border-color:#00d2be;transform:translateY(-2px)}}
    .scard.playing{{border-color:#e10600;box-shadow:0 0 0 1px rgba(225,6,0,.45),0 10px 26px rgba(225,6,0,.16)}}
    .scard-top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}}
    .scard-name{{font-weight:900;font-size:15.5px;color:#fff}}
    .scard-yr{{font-family:ui-monospace,monospace;font-size:11px;font-weight:900;padding:3px 8px;border-radius:99px;background:#0e0f18;border:1px solid #323450;color:#ffd600;white-space:nowrap}}
    .scard-tags{{display:flex;flex-wrap:wrap;gap:5px;font-family:ui-monospace,monospace;font-size:11px;color:#a4a6c2}}
    .scard-tags span{{background:#0d0e17;padding:2px 7px;border-radius:5px;border:1px solid #23253a}}
    .scard-desc{{font-size:12.5px;color:#b2b4ce;line-height:1.45;margin:0}}
    .scard-foot{{margin-top:auto;display:flex;gap:7px;align-items:center;padding-top:6px}}
    .scard-foot button,.scard-foot a{{font-size:12px;font-weight:800;padding:6px 11px;border-radius:7px;border:1px solid #30324c;background:#0f101a;color:#e0e2f6;cursor:pointer;text-decoration:none}}
    .scard-foot button.play-btn{{background:rgba(225,6,0,.16);border-color:rgba(225,6,0,.5);color:#fff}}
    .scard-foot button:hover,.scard-foot a:hover{{border-color:#00d2be;color:#fff}}
  </style>
</head>
<body>
{nav_bar("sounds")}
<main class="wrap">
  <section class="snd-hero">
    <h1>🔊 F1 Real Engine Sound Archive ({len(tracks)} Authentic Recordings)</h1>
    <p>100% <strong>real, track-recorded Formula 1 audio</strong> — zero synthesized effects. Hear the authentic roar of V10 screamers, V12 symphonies, 18,000 RPM V8s, 1980s Honda &amp; TAG-Porsche Turbos, Cosworth DFVs, and 1950s Silver Arrows (CC BY-SA Wikimedia Commons Archive).</p>
  </section>

  <!-- Now-Playing Deck -->
  <section class="player-deck" id="deck">
    <div class="deck-top">
      <div>
        <div class="deck-title" id="d-title">Select any real F1 recording below to play</div>
        <div class="deck-meta" id="d-meta">Click a card to stream authentic recorded F1 engine audio</div>
      </div>
      <span class="deck-badge" id="d-badge">🎙️ REAL RECORDING</span>
    </div>

    <canvas id="spec-canvas" class="spec-canvas" width="900" height="110"></canvas>

    <div class="deck-controls">
      <button type="button" class="pbtn" id="btn-prev">⏮ Prev</button>
      <button type="button" class="pbtn pri" id="btn-play">▶ Play</button>
      <button type="button" class="pbtn" id="btn-next">Next ⏭</button>
      <audio id="f1-audio" class="deck-audio" controls preload="none" crossorigin="anonymous"></audio>
    </div>

    <div class="deck-links" id="d-links"></div>
  </section>

  <div class="filter-bar">
    <div class="pills" id="era-pills">
      <button type="button" class="pill on" data-era="all">All ({len(tracks)})</button>
      <button type="button" class="pill" data-era="V10">🔥 V10</button>
      <button type="button" class="pill" data-era="V12">🎶 V12</button>
      <button type="button" class="pill" data-era="V8">⚡ 2.4L V8</button>
      <button type="button" class="pill" data-era="Turbo">💨 1980s Turbo</button>
      <button type="button" class="pill" data-era="V8-3.5">🏁 3.5L V8</button>
      <button type="button" class="pill" data-era="DFV">🔧 Cosworth DFV</button>
      <button type="button" class="pill" data-era="Classic">🕰️ 1950s–60s</button>
      <button type="button" class="pill" data-era="Track">🏟️ Trackside</button>
    </div>
    <input type="search" id="f-search" class="f-search" placeholder="🔍 Search car, engine, driver, year...">
  </div>

  <div class="snd-grid" id="snd-grid"></div>
</main>

<footer style="margin:32px auto 0;max-width:1280px;padding:16px 20px 28px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px">
  <span>F1 Battle Radar · Real F1 Audio Archive (CC BY-SA via Wikimedia Commons) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me" style="color:#4de8d8">📸 @f1zerotoengineer</a></span>
  <span><a href="{BASE_URL}/" style="color:#4de8d8">Home</a> · <a href="{BASE_URL}/constructors/" style="color:#4de8d8">Constructors</a> · <a href="{BASE_URL}/circuits/" style="color:#4de8d8">3D Circuits</a> · <a href="{BASE_URL}/query/" style="color:#4de8d8">Ask SQL</a></span>
</footer>
{CF_BEACON}

<script>
(function(){{
  const TRACKS = {tracks_json};
  let curIdx = 0;
  let curEra = "all";

  const audio = document.getElementById("f1-audio");
  const grid = document.getElementById("snd-grid");
  const playBtn = document.getElementById("btn-play");
  const canvas = document.getElementById("spec-canvas");
  const ctx = canvas.getContext("2d");

  let ac = null, analyser = null, srcNode = null;
  function initVisualizer() {{
    if (ac) {{ if (ac.state === "suspended") ac.resume(); return; }}
    try {{
      const Ctx = window.AudioContext || window.webkitAudioContext;
      ac = new Ctx();
      analyser = ac.createAnalyser();
      analyser.fftSize = 256;
      srcNode = ac.createMediaElementSource(audio);
      srcNode.connect(analyser);
      analyser.connect(ac.destination);
    }} catch (e) {{
      // Fallback: audio still plays cleanly even if CORS blocks analyser
      analyser = null;
    }}
  }}

  function loadTrack(idx, autoplay) {{
    curIdx = (idx + TRACKS.length) % TRACKS.length;
    const t = TRACKS[curIdx];
    document.getElementById("d-title").textContent = `${{t.name}} (${{t.year}})`;
    document.getElementById("d-meta").textContent = `${{t.engine}} · ${{t.driver}}`;
    document.getElementById("d-badge").textContent = `🎙️ REAL ${{t.era.toUpperCase()}} · ${{t.kb}} KB`;

    const links = [];
    if (t.team) links.push(`<a href="/constructors/${{t.team}}/">🏭 Team Wiki</a>`);
    if (t.year >= 1950 && t.year <= 2026) links.push(`<a href="/races/season/${{t.year}}/">🏁 ${{t.year}} Season</a>`);
    links.push(`<a href="${{t.source}}" target="_blank" rel="noopener">📜 Source (${{t.license}}) ↗</a>`);
    document.getElementById("d-links").innerHTML = links.join(" · ");

    // Prefer MP3 (works on Safari + Chrome + Firefox), fallback to OGG
    audio.innerHTML = `<source src="${{t.mp3}}" type="audio/mpeg"><source src="${{t.ogg}}" type="audio/ogg">`;
    audio.load();

    document.querySelectorAll(".scard").forEach(c => c.classList.toggle("playing", Number(c.dataset.idx) === curIdx));
    if (autoplay) {{
      initVisualizer();
      audio.play().catch(() => {{}});
    }}
  }}

  audio.addEventListener("play", () => {{ initVisualizer(); playBtn.textContent = "⏸ Pause"; }});
  audio.addEventListener("pause", () => {{ playBtn.textContent = "▶ Play"; }});
  audio.addEventListener("ended", () => {{ playBtn.textContent = "▶ Play"; }});

  playBtn.onclick = () => {{
    if (!audio.currentSrc && !audio.querySelector("source")) {{ loadTrack(0, true); return; }}
    if (audio.paused) {{ initVisualizer(); audio.play().catch(() => {{}}); }}
    else audio.pause();
  }};
  document.getElementById("btn-prev").onclick = () => loadTrack(curIdx - 1, true);
  document.getElementById("btn-next").onclick = () => loadTrack(curIdx + 1, true);

  function renderGrid() {{
    const q = document.getElementById("f-search").value.trim().toLowerCase();
    grid.innerHTML = "";
    TRACKS.forEach((t, idx) => {{
      if (curEra !== "all" && t.era !== curEra) return;
      if (q && !`${{t.name}} ${{t.year}} ${{t.engine}} ${{t.driver}} ${{t.desc}}`.toLowerCase().includes(q)) return;
      const d = document.createElement("article");
      d.className = "scard" + (idx === curIdx ? " playing" : "");
      d.dataset.idx = idx;
      d.innerHTML = `
        <div class="scard-top">
          <div class="scard-name">${{t.name}}</div>
          <span class="scard-yr">${{t.year}}</span>
        </div>
        <div class="scard-tags">
          <span>⚙️ ${{t.engine}}</span>
          <span>👤 ${{t.driver}}</span>
        </div>
        <p class="scard-desc">${{t.desc}}</p>
        <div class="scard-foot">
          <button type="button" class="play-btn">▶ Play Real Audio</button>
          ${{t.team ? `<a href="/constructors/${{t.team}}/" onclick="event.stopPropagation()">Team →</a>` : ""}}
          <a href="${{t.source}}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${{t.license}} ↗</a>
        </div>`;
      d.onclick = () => {{
        loadTrack(idx, true);
        document.getElementById("deck").scrollIntoView({{ behavior: "smooth", block: "nearest" }});
      }};
      grid.appendChild(d);
    }});
  }}

  document.querySelectorAll("#era-pills .pill").forEach(p => {{
    p.onclick = () => {{
      document.querySelectorAll("#era-pills .pill").forEach(x => x.classList.remove("on"));
      p.classList.add("on");
      curEra = p.dataset.era;
      renderGrid();
    }};
  }});
  document.getElementById("f-search").addEventListener("input", renderGrid);

  // Live FFT Spectrum Visualizer for real audio
  function drawSpec() {{
    requestAnimationFrame(drawSpec);
    const W = canvas.width, H = canvas.height;
    ctx.fillStyle = "#090a11";
    ctx.fillRect(0, 0, W, H);
    if (analyser && !audio.paused) {{
      const bins = new Uint8Array(analyser.frequencyBinCount);
      analyser.getByteFrequencyData(bins);
      const n = 72, bw = W / n;
      for (let i = 0; i < n; i++) {{
        const v = bins[i] / 255;
        const bh = Math.max(2, v * (H - 12));
        ctx.fillStyle = `hsl(${{175 - v * 175}}, 90%, 54%)`;
        ctx.fillRect(i * bw + 1, H - bh, bw - 2, bh);
      }}
    }} else {{
      ctx.fillStyle = "#1b1d30";
      ctx.fillRect(0, H / 2 - 1, W, 2);
    }}
  }}

  renderGrid();
  loadTrack(0, false);
  drawSpec();
}})();
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Generated {OUT_HTML} with {len(tracks)} REAL F1 audio recordings!")


if __name__ == "__main__":
    main()
