#!/usr/bin/env python3
"""Generate the F1 Engineering, Aerodynamics & Strategy Knowledge Hub under docs/glossary/index.html.
Designed for @f1zerotoengineer fans & learners: searchable, filterable engineering concepts.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

TERMS = [
    ("Undercut", "strategy", "Pit Strategy",
     "Pitting 1–2 laps BEFORE the car ahead to exploit fresh-tyre grip on an out-lap and jump them when they pit later. Most effective on high-degradation tracks like Bahrain, Barcelona, and Hungaroring.",
     "Typical gain: 1.5–2.5s on a single out-lap.", "/telemetry/?session=202501"),
    ("Overcut", "strategy", "Pit Strategy",
     "Staying out in clean air AFTER a rival pits, pushing on warmed-up tyres while the rival struggles with tyre warm-up or traffic. Classic weapon at Monaco, Imola, and street circuits.",
     "Works best when tyre warm-up is slow and track position is king.", "/telemetry/?session=202508"),
    ("Tyre Cliff", "strategy", "Tyre Physics",
     "The sudden, non-linear drop in lap time (often +1.0 to +2.5s/lap within 2 laps) once tread rubber wears down to the carcass or thermal degradation spikes.",
     "Detected live in F1 Battle Radar's Tyre Deg & Cliff widget.", "/telemetry/"),
    ("Safety Car Free-Stop Delta", "strategy", "Race Strategy",
     "Under a Safety Car or VSC, cars on track drive ~40% slower while pit-lane speed stays fixed (80 km/h), cutting effective pit loss by ~40–50% (e.g. from 22s down to ~12s).",
     "Pitting under SC/VSC is often worth 8–11 seconds of free race time.", "/telemetry/?session=202122&lap=53"),
    ("Double Stack Pit Stop", "strategy", "Pit Strategy",
     "Bringing both teammates into the pit box on the exact same lap (usually under SC). Requires a 3–5s gap between teammates so the second car doesn't queue.",
     "Mercedes & Red Bull execute double stacks in under 5.5s combined.", "/games/?game=pitstop"),
    ("Graining vs Blistering", "strategy", "Tyre Physics",
     "Graining occurs when a cold tyre slides across the track, tearing surface rubber into little balls. Blistering occurs when the internal carcass overheats, causing pockets of rubber to burst outward.",
     "Graining can clear up; blistering permanently damages the tyre.", "/circuits/silverstone/"),
    ("MGU-K Superclipping", "power", "Power Unit",
     "Happens at the end of long straights when the MGU-K hits its per-lap electrical deployment limit (or switches to harvesting while the driver is still at 100% throttle), causing a sudden speed plateau or drop.",
     "Major performance factor under 2026/27 50% electric power unit rules.", "/telemetry/"),
    ("2026/27 Active Aerodynamics (X-Mode & Z-Mode)", "aero", "2026/27 Regs",
     "Moveable front and rear wings that switch between high-downforce Z-Mode (corners) and low-drag X-Mode (straights) to reduce drag and save electrical energy on long straights.",
     "Replaces traditional DRS as the standard straight-line efficiency tool.", "/calendar/"),
    ("Manual Override Mode (MOM)", "power", "2026/27 Regs",
     "The overtaking boost replacing DRS from 2026: when within 1 second of the car ahead, the trailing driver gets extra MGU-K electrical deployment up to 337 km/h while the leading car's electrical power tapers off after 290 km/h.",
     "Delivers up to +350 kW extra electrical push for overtaking.", "/telemetry/"),
    ("Dirty Air & Aero Wake", "aero", "Aerodynamics",
     "Turbulent, lower-energy airflow trailing behind a Formula 1 car that reduces front downforce on the chasing car by 15–35%, causing understeer and accelerated front-tyre overheating.",
     "Why closing from 1.0s to 0.4s is the hardest part of an overtake.", "/circuits/hungaroring/"),
    ("Ground Effect & Venturi Tunnels", "aero", "Aerodynamics",
     "Underfloor sculpted tunnels accelerate air beneath the car, creating a low-pressure zone (Bernoulli principle) that sucks the car to the asphalt with far less drag than top-surface wings.",
     "Generates over 60% of a modern F1 car's total downforce.", "/constructors/red-bull/"),
    ("Porpoising & Bouncing", "aero", "Aerodynamics",
     "Violent vertical oscillation at high speed when ground-effect downforce pulls the floor too close to the asphalt, stalling the airflow, popping the car back up, and repeating at 4–6 Hz.",
     "Solved via floor-edge stiffening, ride-height tuning, and FIA TD039.", "/constructors/mercedes/"),
    ("Slipstream (Tow)", "aero", "Aerodynamics",
     "Tucking directly behind a car on a long straight to ride its low-pressure wake, reducing aerodynamic drag and gaining +10 to +18 km/h of closing speed before the braking zone.",
     "Crucial at Monza, Baku, Spa (Kemmel Straight), and Mexico City.", "/circuits/monza/"),
    ("DRS Train", "aero", "Race Dynamics",
     "A chain of 3+ cars each within 1.0s of the car ahead — because every driver gets DRS/boost simultaneously, the speed advantage cancels out and overtakes stall.",
     "Often broken only by an aggressive undercut or tyre offset.", "/circuits/imola/"),
    ("Outwash vs Inwash", "aero", "Aerodynamics",
     "Outwash pushes turbulent front-tyre wake outward away from the floor and sidepods; inwash directs airflow inward toward the coke-bottle region and beam wing.",
     "Front wing endplates and floor fences are tuned to manage tyre wake.", "/constructors/ferrari/"),
    ("Brake Migration (BMIG) & Brake Balance (BBAL)", "telemetry", "Car Setup",
     "BBAL sets the static front/rear hydraulic brake split (e.g. 56% front); Brake Migration dynamically shifts balance forward under peak braking and rearward as pedal pressure releases into the apex.",
     "Drivers adjust BBAL corner-by-corner on the steering wheel.", "/circuits/baku/"),
    ("Lift and Coast (LiCo)", "telemetry", "Race Management",
     "Lifting off the throttle 50–150m before the normal braking point and coasting into the corner to save fuel, harvest battery energy, or cool brakes/PU temperatures.",
     "Saves up to 0.15 kg of fuel per lap with minimal lap-time loss.", "/circuits/spielberg/"),
    ("Fuel Load Effect", "telemetry", "Physics",
     "Every 10 kg of fuel costs roughly 0.30–0.35 seconds per lap. Starting a race with ~105 kg of fuel makes Lap 1 cars ~3.2 seconds slower than on low fuel at the finish.",
     "Explains why fastest laps almost always happen in the final 5 laps.", "/records/"),
    ("Parc Fermé", "rules", "FIA Regulations",
     "Strict lock-down period starting from Qualifying where teams cannot change major mechanical/aero setup parameters (suspension, gear ratios, wing specs) without starting from the pit lane.",
     "Sprint weekends open a brief Parc Fermé window between Sprint & GP Quali.", "/races/"),
    ("Track Limits & 5-Second Penalty", "rules", "FIA Regulations",
     "All four tyres crossing the white track-edge line counts as a strike. 3 strikes = Black & White warning flag; 4th strike = 5-second time penalty (plus lap deletion in Qualifying).",
     "Strictly policed at Austria (Red Bull Ring), Lusail, and Austin.", "/circuits/red-bull-ring/"),
    ("107% Qualifying Rule", "rules", "FIA Regulations",
     "Any driver whose Q1 lap time exceeds 107% of the fastest Q1 time fails to qualify unless FIA stewards grant permission based on free-practice pace.",
     "Protects safety by keeping dangerously slow cars off the race grid.", "/races/"),
    ("Speed Trap & Mini-Sectors", "telemetry", "Timing",
     "Tracks are split into 3 FIA Sectors and ~20–25 Mini-Sectors (purple = overall fastest, green = personal best, yellow = slower). The Speed Trap measures peak km/h before the heaviest braking zone.",
     "Explore exact FIA sectors & speed traps on all 78 3D Circuit pages.", "/circuits/"),
]


def main():
    os.makedirs("docs/glossary", exist_ok=True)
    title = "F1 Engineering, Aero & Strategy Knowledge Hub · Zero to Engineer · F1 Battle Radar"
    desc = (
        "Master Formula 1 engineering, aerodynamics, power units, pit strategy, telemetry, and FIA rules: "
        "Undercut, Overcut, MGU-K Superclipping, Active Aero, Tyre Cliff, Ground Effect, and more."
    )

    cards = []
    for name, cat, tag, body, note, link in TERMS:
        cards.append(
            f'<article class="gl-card" data-cat="{cat}">'
            f'<div class="gl-top"><h3>{html.escape(name)}</h3><span class="gl-tag {cat}">{html.escape(tag)}</span></div>'
            f'<p class="gl-body">{html.escape(body)}</p>'
            f'<div class="gl-foot"><span>💡 {html.escape(note)}</span><a href="{link}">Explore →</a></div>'
            f"</article>"
        )

    ld_gl = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f"What is {name} in Formula 1?", "acceptedAnswer": {"@type": "Answer", "text": f"{body} {note}"}}
            for name, _, _, body, note, _ in TERMS
        ],
    }

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/glossary/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/glossary/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_gl, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:#9a9ab4;margin:0 0 16px;font-size:14px}}
    .gl-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#181824;border:1px solid #2b2b40;border-radius:10px;padding:12px 14px;margin-bottom:18px}}
    .gl-bar input{{flex:1 1 220px;background:#0e0e16;color:#fff;border:1px solid #32324c;border-radius:6px;padding:8px 11px;font-size:13px;outline:none}}
    .gl-bar input:focus{{border-color:#00d2be}}
    .gl-pill{{background:#11111a;color:#c8c8de;border:1px solid #2e2e46;border-radius:99px;padding:6px 12px;font-size:12px;font-weight:700;cursor:pointer}}
    .gl-pill.on,.gl-pill:hover{{background:#e10600;border-color:#e10600;color:#fff}}
    .gl-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:14px}}
    @media(max-width:520px){{.gl-grid{{grid-template-columns:1fr}}}}
    .gl-card{{background:#181824;border:1px solid #2b2b40;border-radius:10px;padding:16px 18px;display:flex;flex-direction:column;gap:8px}}
    .gl-card.hide{{display:none}}
    .gl-top{{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}}
    .gl-card h3{{margin:0;font-size:16.5px;color:#fff}}
    .gl-tag{{font-family:ui-monospace,monospace;font-size:10px;font-weight:800;text-transform:uppercase;padding:3px 7px;border-radius:4px;white-space:nowrap}}
    .gl-tag.strategy{{background:rgba(225,6,0,.18);color:#ff7874}}
    .gl-tag.aero{{background:rgba(0,210,190,.16);color:#00d2be}}
    .gl-tag.power{{background:rgba(255,214,0,.18);color:#ffd600}}
    .gl-tag.telemetry{{background:rgba(165,110,255,.2);color:#d2a8ff}}
    .gl-tag.rules{{background:rgba(255,135,0,.18);color:#ffaa44}}
    .gl-body{{margin:0;font-size:13.5px;color:#d2d2e4;flex:1}}
    .gl-foot{{display:flex;justify-content:space-between;align-items:center;gap:10px;padding-top:8px;border-top:1px solid #242438;font-size:11.5px;color:#9898b2}}
    .gl-foot a{{font-weight:800;white-space:nowrap}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("glossary")}

  <h1>🧠 F1 Engineering &amp; Strategy Knowledge Hub</h1>
  <p class="lead">Zero-to-Engineer encyclopedia of Formula 1 aerodynamics, power units, pit strategy, telemetry &amp; FIA regulations — curated for <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me"><b>@f1zerotoengineer</b></a>.</p>

  <section class="gl-bar">
    <input type="search" id="gl-q" placeholder="🔍 Search concepts (e.g. Undercut, Clipping, Active Aero, Porpoising, Tyre Cliff)..." autocomplete="off">
    <button class="gl-pill on" data-c="all">All ({len(TERMS)})</button>
    <button class="gl-pill" data-c="strategy">🛞 Strategy &amp; Tyres</button>
    <button class="gl-pill" data-c="aero">🌀 Aerodynamics</button>
    <button class="gl-pill" data-c="power">⚡ Power Unit &amp; 2026/27</button>
    <button class="gl-pill" data-c="telemetry">📊 Telemetry</button>
    <button class="gl-pill" data-c="rules">🚦 FIA Rules</button>
  </section>

  <section class="gl-grid" id="gl-grid">{"".join(cards)}</section>

  <footer>
    <span>F1 Battle Radar · F1 Zero-to-Engineer Knowledge Hub · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/telemetry/">Live Telemetry</a> · <a href="{BASE_URL}/games/?game=strategy">Pit Strategy Game</a> · <a href="{BASE_URL}/circuits/">3D Circuits</a></span>
  </footer>
</div>
<script>
(function(){{
  let cat = 'all';
  const qEl = document.getElementById('gl-q');
  const cards = Array.from(document.querySelectorAll('.gl-card'));
  function apply() {{
    const q = qEl.value.trim().toLowerCase();
    cards.forEach(c => {{
      const ok = (cat === 'all' || c.dataset.cat === cat) && (!q || (c.textContent || '').toLowerCase().includes(q));
      c.classList.toggle('hide', !ok);
    }});
  }}
  qEl.addEventListener('input', apply);
  document.querySelectorAll('.gl-pill').forEach(b => b.onclick = () => {{
    document.querySelectorAll('.gl-pill').forEach(x => x.classList.remove('on'));
    b.classList.add('on'); cat = b.dataset.c; apply();
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/glossary/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/glossary/index.html ({len(TERMS)} F1 engineering & strategy concepts).")


if __name__ == "__main__":
    main()
