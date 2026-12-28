#!/usr/bin/env python3
"""Generate the Interactive F1 Pit Wall Strategy Calculator under docs/strategy/index.html.
Lets fans pick any F1 circuit (real laps, base lap time, pit-lane loss, tyre deg) and compare
1-Stop vs 2-Stop tyre compound strategies with a live cumulative race-time SVG chart.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

TRACKS = [
    {"id": "bahrain", "name": "🇧🇭 Bahrain (Sakhir)", "laps": 57, "base": 94.0, "pit": 22.8, "deg": 1.35},
    {"id": "jeddah", "name": "🇸🇦 Saudi Arabia (Jeddah)", "laps": 50, "base": 91.5, "pit": 20.5, "deg": 0.75},
    {"id": "melbourne", "name": "🇦🇺 Australia (Albert Park)", "laps": 58, "base": 80.5, "pit": 19.2, "deg": 0.95},
    {"id": "suzuka", "name": "🇯🇵 Japan (Suzuka)", "laps": 53, "base": 93.8, "pit": 22.5, "deg": 1.30},
    {"id": "barcelona", "name": "🇪🇸 Spain (Catalunya)", "laps": 66, "base": 77.5, "pit": 21.6, "deg": 1.40},
    {"id": "monaco", "name": "🇲🇨 Monaco (Monte Carlo)", "laps": 78, "base": 74.5, "pit": 19.5, "deg": 0.55},
    {"id": "silverstone", "name": "🇬🇧 Great Britain (Silverstone)", "laps": 52, "base": 89.2, "pit": 20.4, "deg": 1.25},
    {"id": "spa", "name": "🇧🇪 Belgium (Spa-Francorchamps)", "laps": 44, "base": 107.0, "pit": 22.0, "deg": 1.15},
    {"id": "monza", "name": "🇮🇹 Italy (Monza)", "laps": 53, "base": 83.0, "pit": 24.2, "deg": 0.85},
    {"id": "singapore", "name": "🇸🇬 Singapore (Marina Bay)", "laps": 62, "base": 96.5, "pit": 28.5, "deg": 1.05},
    {"id": "austin", "name": "🇺🇸 USA (COTA Austin)", "laps": 56, "base": 97.5, "pit": 20.2, "deg": 1.30},
    {"id": "interlagos", "name": "🇧🇷 Brazil (Interlagos)", "laps": 71, "base": 73.2, "pit": 21.0, "deg": 1.20},
    {"id": "abudhabi", "name": "🇦🇪 Abu Dhabi (Yas Marina)", "laps": 58, "base": 87.5, "pit": 21.5, "deg": 1.05},
]


def main():
    os.makedirs("docs/strategy", exist_ok=True)
    title = "F1 Pit Wall Strategy Calculator · 1-Stop vs 2-Stop Tyre Simulator · F1 Battle Radar"
    desc = "Simulate Formula 1 1-Stop vs 2-Stop pit strategies across real F1 circuits with Soft, Medium, and Hard tyre degradation, fuel burn, and Safety Car pit deltas."

    tr_opts = "".join(f'<option value="{i}">{html.escape(t["name"])} ({t["laps"]}L · Pit {t["pit"]}s)</option>' for i, t in enumerate(TRACKS))
    comp_opts = '<option value="S">🔴 Soft (Fastest · High Deg)</option><option value="M" selected>🟡 Medium (Balanced)</option><option value="H">⚪ Hard (Durable · Slower)</option>'

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/strategy/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/strategy/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/strategy/","applicationCategory":"SportsApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 18px;font-size:14px}}
    .st-grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}}
    @media(max-width:780px){{.st-grid{{grid-template-columns:1fr}}}}
    .panel{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:16px}}
    .panel.a{{border-top:3px solid var(--f1-red)}} .panel.b{{border-top:3px solid var(--cyan)}}
    .panel h2{{margin:0 0 12px;font-size:16px}}
    .fld{{display:grid;grid-template-columns:130px 1fr;gap:8px;align-items:center;margin-bottom:9px;font-size:12.5px}}
    .fld select,.fld input{{background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:7px 9px;font-size:13px}}
    .verdict{{background:var(--surface);border:2px solid var(--cyan);border-radius:10px;padding:16px 18px;margin-bottom:16px;font-size:16px;font-weight:800}}
    .chart-wrap svg{{width:100%;height:260px;display:block;background:var(--input-bg);border:1px solid var(--border);border-radius:8px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("strategy")}

  <h1>🛞 F1 Pit Wall Strategy Calculator (1-Stop vs 2-Stop)</h1>
  <p class="lead">Model tyre compound pace, thermal degradation, fuel burn, and pit-lane time loss to find the fastest race strategy on any circuit.</p>

  <section class="panel" style="margin-bottom:16px">
    <div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center">
      <label style="font-weight:800;font-size:13px">Circuit: <select id="sc-tr" style="background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:7px 10px;margin-left:6px">{tr_opts}</select></label>
      <label style="font-weight:700;font-size:13px;cursor:pointer"><input type="checkbox" id="sc-flag"> 🟡 Safety Car during 1st Pit Window (-45% pit loss)</label>
    </div>
  </section>

  <div class="st-grid">
    <section class="panel a">
      <h2>🔴 Strategy A (1-Stop)</h2>
      <div class="fld"><label>Stint 1 Tyre</label><select id="a-c1">{comp_opts}</select></div>
      <div class="fld"><label>Pit Lap</label><input type="number" id="a-p1" value="24" min="5" max="65"></div>
      <div class="fld"><label>Stint 2 Tyre</label><select id="a-c2"><option value="S">🔴 Soft</option><option value="M">🟡 Medium</option><option value="H" selected>⚪ Hard</option></select></div>
    </section>

    <section class="panel b">
      <h2>🔵 Strategy B (2-Stop)</h2>
      <div class="fld"><label>Stint 1 Tyre</label><select id="b-c1"><option value="S" selected>🔴 Soft</option><option value="M">🟡 Medium</option><option value="H">⚪ Hard</option></select></div>
      <div class="fld"><label>Pit Lap 1</label><input type="number" id="b-p1" value="16" min="5" max="55"></div>
      <div class="fld"><label>Stint 2 Tyre</label><select id="b-c2">{comp_opts}</select></div>
      <div class="fld"><label>Pit Lap 2</label><input type="number" id="b-p2" value="38" min="12" max="70"></div>
      <div class="fld"><label>Stint 3 Tyre</label><select id="b-c3"><option value="S">🔴 Soft</option><option value="M">🟡 Medium</option><option value="H" selected>⚪ Hard</option></select></div>
    </section>
  </div>

  <div class="verdict" id="st-out">Calculating optimal strategy...</div>
  <section class="panel chart-wrap">
    <h2>📈 Lap-by-Lap Pace Comparison (Strategy A vs Strategy B)</h2>
    <div id="st-svg"></div>
  </section>

  <footer>
    <span>F1 Battle Radar · Pit Wall Strategy Calculator · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/glossary/">🧠 Strategy Knowledge Hub</a> · <a href="{BASE_URL}/games/?game=strategy">🎮 Pit Strategy Game</a> · <a href="{BASE_URL}/telemetry/">⚡ Live Telemetry</a></span>
  </footer>
</div>
<script>
(function(){{
  const TRACKS = {json.dumps(TRACKS)};
  const COMP = {{
    S: {{ pace: -0.75, deg: 0.115, cliff: 17 }},
    M: {{ pace:  0.00, deg: 0.068, cliff: 28 }},
    H: {{ pace:  0.55, deg: 0.038, cliff: 44 }},
  }};

  function simRace(tr, stints, pitLaps, scFirst) {{
    let total = 0, sIdx = 0, age = 0;
    const lapTimes = [];
    for (let lap = 1; lap <= tr.laps; lap++) {{
      if (sIdx < pitLaps.length && lap === pitLaps[sIdx] + 1) {{
        const loss = (sIdx === 0 && scFirst) ? tr.pit * 0.55 : tr.pit;
        total += loss;
        sIdx++;
        age = 0;
      }}
      age++;
      const c = COMP[stints[sIdx]];
      const fuelBonus = ((lap - 1) / tr.laps) * 3.0;
      const cliffPen = age > c.cliff ? Math.pow(age - c.cliff, 1.55) * 0.12 * tr.deg : 0;
      const lt = tr.base + c.pace - fuelBonus + age * c.deg * tr.deg + cliffPen;
      total += lt;
      lapTimes.push(lt);
    }}
    return {{ total, lapTimes }};
  }}

  function fmtTime(sec) {{
    const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = (sec % 60).toFixed(1).padStart(4, '0');
    return `${{h}}h ${{String(m).padStart(2,'0')}}m ${{s}}s`;
  }}

  function calc() {{
    const tr = TRACKS[Number(document.getElementById('sc-tr').value)] || TRACKS[0];
    const sc = document.getElementById('sc-flag').checked;
    const ap1 = Math.max(4, Math.min(tr.laps - 4, Number(document.getElementById('a-p1').value) || 24));
    const bp1 = Math.max(4, Math.min(tr.laps - 10, Number(document.getElementById('b-p1').value) || 16));
    const bp2 = Math.max(bp1 + 5, Math.min(tr.laps - 4, Number(document.getElementById('b-p2').value) || 38));

    const resA = simRace(tr, [document.getElementById('a-c1').value, document.getElementById('a-c2').value], [ap1], sc);
    const resB = simRace(tr, [document.getElementById('b-c1').value, document.getElementById('b-c2').value, document.getElementById('b-c3').value], [bp1, bp2], sc);
    const diff = Math.abs(resA.total - resB.total).toFixed(2);
    const aWins = resA.total <= resB.total;
    document.getElementById('st-out').innerHTML = aWins
      ? `🏆 <span style="color:var(--red-soft)">Strategy A (1-Stop)</span> is faster by <span style="color:var(--yellow)">${{diff}}s</span>! (1-Stop: ${{fmtTime(resA.total)}} vs 2-Stop: ${{fmtTime(resB.total)}})`
      : `🏆 <span style="color:var(--cyan)">Strategy B (2-Stop)</span> is faster by <span style="color:var(--yellow)">${{diff}}s</span>! (2-Stop: ${{fmtTime(resB.total)}} vs 1-Stop: ${{fmtTime(resA.total)}})`;

    // Render SVG pace chart
    const allV = [...resA.lapTimes, ...resB.lapTimes];
    const minV = Math.min(...allV) - 0.5, maxV = Math.max(...allV) + 0.5;
    const W = 800, H = 240, pL = 46, pR = 16, pT = 18, pB = 26;
    const xOf = i => pL + (i / (tr.laps - 1)) * (W - pL - pR);
    const yOf = v => pT + ((v - minV) / Math.max(maxV - minV, 1)) * (H - pT - pB);
    const poly = arr => arr.map((v, i) => `${{xOf(i).toFixed(1)}},${{yOf(v).toFixed(1)}}`).join(' ');
    document.getElementById('st-svg').innerHTML = `<svg viewBox="0 0 ${{W}} ${{H}}">
      <polyline fill="none" stroke="var(--f1-red)" stroke-width="2.5" points="${{poly(resA.lapTimes)}}"/>
      <polyline fill="none" stroke="var(--cyan)" stroke-width="2.5" points="${{poly(resB.lapTimes)}}"/>
      <text x="${{pL}}" y="${{H - 6}}" fill="var(--muted)" font-size="11" font-family="ui-monospace,monospace">Lap 1 → Lap ${{tr.laps}} (Lower = Faster Lap Time)</text>
      <text x="${{W - pR}}" y="15" text-anchor="end" fill="var(--red-soft)" font-size="11" font-weight="800">● 1-Stop</text>
      <text x="${{W - pR - 75}}" y="15" text-anchor="end" fill="var(--cyan)" font-size="11" font-weight="800">● 2-Stop</text>
    </svg>`;
  }}

  document.querySelectorAll('select,input').forEach(el => el.addEventListener('change', calc));
  calc();
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/strategy/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/strategy/index.html ({len(TRACKS)} circuits).")


if __name__ == "__main__":
    main()
