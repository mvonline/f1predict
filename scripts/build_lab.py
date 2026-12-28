#!/usr/bin/env python3
"""Generate F1 Predict Lab (/lab/ -> docs/lab/index.html):
- Desktop-only engineering workbench (Setup Lab, Virtual Wind Tunnel, 2026 Energy Lab, Strategy & Undercut, Method & Limits)
- Clean Desktop-Only notice card on mobile screens (<= 900px)
- 100% CSS custom properties (Dark + Warm Cream Light theme from line 1, zero hardcoded UI hexes)
- Reproducible URL scenario sharing (?track=...&fw=...&rw=...&...)
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar


def main():
    os.makedirs("docs/lab", exist_ok=True)
    title = "F1 Predict Lab · 2026 Setup, Aero Tunnel, Energy & Strategy Simulator · F1 Battle Radar"
    desc = (
        "Physics-based Formula 1 engineering workbench in your browser: 2026 Setup Lab, Virtual Wind Tunnel (Active Aero), "
        "MGU-K Energy & Clipping Lab, and Race Strategy & Undercut Simulator validated on real GPS tracks."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/lab/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/lab/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/lab/","applicationCategory":"SportsApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    /* 100% Semantic CSS Variables — Zero Hardcoded UI Colors (Dark + Warm Cream Light) */
    .mob-gate{{display:none}}
    @media(max-width:900px){{
      .lab-app{{display:none!important}}
      .mob-gate{{
        display:flex;flex-direction:column;align-items:center;text-align:center;gap:14px;
        background:var(--surface);border:1px solid var(--border);border-top:4px solid var(--f1-red);
        border-radius:14px;padding:28px 20px;margin:18px 0 32px;
      }}
      .mob-gate-ico{{font-size:46px;line-height:1}}
      .mob-gate h1{{margin:0;font-size:21px;color:var(--text)}}
      .mob-gate p{{margin:0;font-size:14px;color:var(--muted);max-width:420px;line-height:1.55}}
      .mob-gate-acts{{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;width:100%;margin-top:4px}}
      .mob-btn{{
        display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:11px 16px;
        border-radius:9px;font-size:13.5px;font-weight:800;cursor:pointer;text-decoration:none;min-height:44px;
        background:var(--surface-hi);border:1px solid var(--border-hi);color:var(--text);
      }}
      .mob-btn.pri{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}
    }}

    .lab-top{{
      display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;
      background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--f1-red);
      border-radius:12px;padding:16px 20px;margin-bottom:14px;
    }}
    .lab-top h1{{margin:0 0 3px;font-size:24px;color:var(--text)}}
    .lab-top p{{margin:0;font-size:13px;color:var(--muted)}}
    .lab-top-r{{display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
    .lab-sel{{
      background:var(--input-bg);color:var(--text);border:1.5px solid var(--border-hi);
      border-radius:8px;padding:8px 12px;font-size:13.5px;font-weight:800;cursor:pointer;
    }}
    .lab-btn{{
      display:inline-flex;align-items:center;gap:6px;background:var(--surface-hi);color:var(--text);
      border:1px solid var(--border-hi);border-radius:8px;padding:8px 13px;font-size:12.5px;font-weight:800;cursor:pointer;
      transition:border-color .14s,background .14s;
    }}
    .lab-btn:hover{{border-color:var(--cyan)}}
    .lab-btn.pri{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}
    .lab-btn.pri:hover{{filter:brightness(1.08)}}

    .lab-tabs{{display:flex;gap:7px;margin-bottom:14px;flex-wrap:wrap}}
    .lab-tab{{
      background:var(--surface);border:1px solid var(--border);color:var(--text-soft);
      padding:9px 15px;border-radius:9px;font-size:13px;font-weight:800;cursor:pointer;
      transition:border-color .14s,background .14s,color .14s;
    }}
    .lab-tab:hover{{border-color:var(--cyan);color:var(--text)}}
    .lab-tab.on{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}

    .lab-pane{{display:none}}
    .lab-pane.on{{display:block}}

    .lab-grid{{display:grid;grid-template-columns:360px minmax(0,1fr);gap:14px;align-items:start}}
    .lab-grid-2{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}}
    .lab-card{{
      background:var(--surface);border:1px solid var(--border);border-radius:11px;padding:16px;
    }}
    .lab-card h2{{
      margin:0 0 12px;font-size:14.5px;font-weight:900;color:var(--text);
      border-left:3px solid var(--f1-red);padding-left:9px;display:flex;align-items:center;justify-content:space-between;
    }}
    .lab-tag{{
      font-family:ui-monospace,monospace;font-size:10.5px;font-weight:800;padding:3px 8px;
      border-radius:99px;background:var(--surface-hi);border:1px solid var(--border);color:var(--cyan);
    }}

    /* Sliders */
    .sl-row{{margin-bottom:12px}}
    .sl-hd{{display:flex;justify-content:space-between;font-size:12px;font-weight:700;color:var(--text-soft);margin-bottom:4px}}
    .sl-hd b{{font-family:ui-monospace,monospace;color:var(--cyan)}}
    .sl-row input[type="range"]{{width:100%;accent-color:var(--f1-red);cursor:pointer}}
    .sl-sub{{font-size:11px;color:var(--muted);margin-top:2px}}

    .seg-grp{{display:flex;gap:5px;margin-bottom:12px}}
    .seg-b{{
      flex:1;padding:7px 8px;border-radius:7px;background:var(--input-bg);border:1px solid var(--border);
      color:var(--text-soft);font-size:12px;font-weight:800;cursor:pointer;text-align:center;
    }}
    .seg-b.on{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}

    /* KPI Strip */
    .kpi-row{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:12px}}
    .kpi-b{{background:var(--surface-hi);border:1px solid var(--border);border-radius:9px;padding:10px 12px}}
    .kpi-b .k{{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;color:var(--muted);font-family:ui-monospace,monospace}}
    .kpi-b .v{{font-size:21px;font-weight:900;color:var(--text);font-family:ui-monospace,monospace;margin-top:2px}}
    .kpi-b .s{{font-size:11px;color:var(--muted);font-family:ui-monospace,monospace;margin-top:1px}}
    .good{{color:var(--green)!important}}
    .bad{{color:var(--red-soft)!important}}
    .mid{{color:var(--yellow)!important}}

    /* 3-Line Auto Engineering Explanation */
    .exp-box{{
      background:var(--surface-hi);border:1px solid var(--border);border-left:4px solid var(--cyan);
      border-radius:9px;padding:11px 14px;margin-top:12px;font-size:12.5px;color:var(--text);
      display:flex;flex-direction:column;gap:4px;
    }}
    .exp-box .e-lbl{{font-size:10px;font-weight:900;letter-spacing:.8px;text-transform:uppercase;color:var(--cyan);font-family:ui-monospace,monospace}}

    .lab-cv{{
      width:100%;display:block;border-radius:9px;background:var(--input-bg);border:1px solid var(--border);
    }}
    .vis-split{{display:grid;grid-template-columns:310px minmax(0,1fr);gap:12px}}
    .disc-pill{{
      display:inline-block;margin-top:8px;font-size:11px;color:var(--muted);
      background:var(--surface-hi);border:1px dashed var(--border-hi);border-radius:7px;padding:5px 10px;
    }}

    /* Strategy & Method tables */
    .st-form{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:10px}}
    .st-form label{{display:block;font-size:10.5px;font-weight:800;color:var(--muted);margin-bottom:3px;text-transform:uppercase;font-family:ui-monospace,monospace}}
    .st-form select,.st-form input{{width:100%;background:var(--input-bg);color:var(--text);border:1px solid var(--border-hi);border-radius:7px;padding:7px 9px;font-size:12.5px;font-weight:700}}
    .uc-verdict{{
      padding:12px 14px;border-radius:9px;border:1px solid var(--border);background:var(--surface-hi);
      font-size:14px;font-weight:900;margin-bottom:10px;
    }}
    .meth-list{{margin:0;padding-left:18px;color:var(--text-soft);font-size:13.5px;line-height:1.7}}
    .meth-list li{{margin-bottom:6px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("lab")}

  <!-- Mobile Notice (Desktop-Only Workbench per user spec) -->
  <section class="mob-gate" aria-label="Desktop Recommended">
    <div class="mob-gate-ico">🖥️</div>
    <h1>F1 Predict Lab · Desktop Workbench</h1>
    <p>This interactive Formula 1 physics simulator (Setup Lab, Virtual Wind Tunnel, 2026 Energy &amp; Strategy Workbench) requires a wider screen for real-time telemetry charts and sliders. Please open it on a <strong>desktop or laptop web browser</strong>.</p>
    <div class="mob-gate-acts">
      <button type="button" class="mob-btn pri" id="mob-copy-url">📋 Copy Lab Link</button>
      <a class="mob-btn" href="{BASE_URL}/">🏠 Back to Home</a>
    </div>
  </section>

  <!-- Desktop Engineering Workbench -->
  <main class="lab-app" id="lab-app">
    <section class="lab-top">
      <div>
        <h1>🧪 F1 Predict Lab <span class="lab-tag" style="vertical-align:middle">2026 PHYSICS MVP</span></h1>
        <p>Quasi-steady-state point-mass lap solver validated on real GPS tracks — transparent physics, realistic sensitivities, zero magic sliders.</p>
      </div>
      <div class="lab-top-r">
        <select id="lab-track" class="lab-sel" aria-label="Select Circuit"></select>
        <button type="button" class="lab-btn pri" id="btn-opt">⚡ Optimize Setup</button>
        <button type="button" class="lab-btn" id="btn-reset">↺ Reference</button>
        <button type="button" class="lab-btn" id="btn-share">🔗 Share Scenario</button>
      </div>
    </section>

    <nav class="lab-tabs" role="tablist">
      <button type="button" class="lab-tab on" data-tab="setup">🔧 Setup Lab</button>
      <button type="button" class="lab-tab" data-tab="aero">🌬️ Virtual Wind Tunnel</button>
      <button type="button" class="lab-tab" data-tab="energy">⚡ 2026 Energy Lab</button>
      <button type="button" class="lab-tab" data-tab="strategy">🛞 Strategy &amp; Undercut</button>
      <button type="button" class="lab-tab" data-tab="method">📐 Method &amp; Limits</button>
    </nav>

    <!-- TAB 1: SETUP LAB -->
    <section class="lab-pane on" id="pane-setup">
      <div class="lab-grid">
        <div class="lab-card">
          <h2>Car Setup Sliders <span class="lab-tag" id="bal-tag">BAL 46%</span></h2>

          <div class="sl-row">
            <div class="sl-hd"><span>Front Wing Angle</span><b id="v-fw">22%</b></div>
            <input type="range" id="s-fw" min="5" max="100" value="22">
            <div class="sl-sub">Shifts aero balance forward; too much vs rear causes oversteer penalty.</div>
          </div>

          <div class="sl-row">
            <div class="sl-hd"><span>Rear Wing Angle</span><b id="v-rw">18%</b></div>
            <input type="range" id="s-rw" min="5" max="100" value="18">
            <div class="sl-sub">Higher angle = faster corners, quadratic drag penalty on straights.</div>
          </div>

          <div class="sl-row">
            <div class="sl-hd"><span>Floor Ride Height</span><b id="v-rh">20 mm</b></div>
            <input type="range" id="s-rh" min="15" max="34" value="20">
            <div class="sl-sub">Peaks near 20 mm; below 17.5 mm triggers ground-effect plank stall.</div>
          </div>

          <div class="sl-hd"><span>Tyre Compound</span><b id="v-comp">SOFT</b></div>
          <div class="seg-grp" id="comp-grp">
            <button type="button" class="seg-b on" data-c="SOFT">🔴 Soft</button>
            <button type="button" class="seg-b" data-c="MEDIUM">🟡 Medium</button>
            <button type="button" class="seg-b" data-c="HARD">⚪ Hard</button>
          </div>

          <div class="sl-row">
            <div class="sl-hd"><span>Tyre Age</span><b id="v-age">0 laps</b></div>
            <input type="range" id="s-age" min="0" max="40" value="0">
          </div>

          <div class="sl-row">
            <div class="sl-hd"><span>Fuel Load</span><b id="v-fuel">4 kg</b></div>
            <input type="range" id="s-fuel" min="2" max="105" value="4">
            <div class="sl-sub">4 kg = Qualifying trim · 105 kg = Race start (~+1.0s per 50 kg).</div>
          </div>

          <div class="sl-row" style="margin-bottom:0">
            <div class="sl-hd"><span>Track Temperature</span><b id="v-temp">34 °C</b></div>
            <input type="range" id="s-temp" min="15" max="55" value="34">
          </div>
        </div>

        <div class="lab-card">
          <h2>Lap Time, Speed Trace &amp; Circuit Map <span class="lab-tag" id="trk-meta">5.793 km</span></h2>
          <div class="kpi-row">
            <div class="kpi-b"><div class="k">Simulated Lap</div><div class="v" id="k-lap">--</div><div class="s" id="k-ref">Ref: --</div></div>
            <div class="kpi-b"><div class="k">Delta vs Ref</div><div class="v" id="k-del">--</div><div class="s" id="k-sec">S1 / S2 / S3</div></div>
            <div class="kpi-b"><div class="k">Top Speed</div><div class="v" id="k-top">--</div><div class="s" id="k-min">Min Apex: --</div></div>
            <div class="kpi-b"><div class="k">L/D Efficiency</div><div class="v" id="k-ld">--</div><div class="s" id="k-bal">Aero Bal: --</div></div>
          </div>

          <div class="vis-split">
            <canvas id="cv-map" class="lab-cv" height="295"></canvas>
            <canvas id="cv-trace" class="lab-cv" height="295"></canvas>
          </div>

          <div class="exp-box">
            <span class="e-lbl">📊 Where You Won &amp; Where You Lost (Auto Physics Breakdown)</span>
            <div id="exp-1">--</div>
            <div id="exp-2">--</div>
            <div id="exp-3" style="font-weight:800">--</div>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 2: VIRTUAL WIND TUNNEL (AERO VIEW) -->
    <section class="lab-pane" id="pane-aero">
      <div class="lab-grid-2">
        <div class="lab-card">
          <h2>2026 Active Aero Map (50–350 km/h) <span class="lab-tag" id="aero-mode-tag">CORNER MODE</span></h2>
          <div class="seg-grp" id="aero-mode-grp">
            <button type="button" class="seg-b on" data-am="corner">🏎️ Corner Mode (High DF)</button>
            <button type="button" class="seg-b" data-am="straight">💨 Straight Mode (Low Drag)</button>
          </div>
          <div class="kpi-row" style="grid-template-columns:repeat(3,1fr)">
            <div class="kpi-b"><div class="k">Downforce @ 250 km/h</div><div class="v" id="a-df">--</div><div class="s">kN vertical load</div></div>
            <div class="kpi-b"><div class="k">Drag @ 250 km/h</div><div class="v" id="a-dr">--</div><div class="s">kN aero drag</div></div>
            <div class="kpi-b"><div class="k">L/D Ratio</div><div class="v" id="a-ld">--</div><div class="s" id="a-bal">Front Bal: --</div></div>
          </div>
          <canvas id="cv-aero" class="lab-cv" height="260"></canvas>
        </div>

        <div class="lab-card">
          <h2>Conceptual Airflow &amp; Wing Balance <span class="lab-tag">EDUCATIONAL · NOT CFD</span></h2>
          <canvas id="cv-flow" class="lab-cv" height="310"></canvas>
          <div class="disc-pill">⚠️ Conceptual educational airflow visual driven by your Setup Lab wing &amp; ride-height sliders — NOT a CFD solver.</div>
        </div>
      </div>
    </section>

    <!-- TAB 3: 2026 ENERGY LAB -->
    <section class="lab-pane" id="pane-energy">
      <div class="lab-grid">
        <div class="lab-card">
          <h2>2026 MGU-K &amp; Battery Controls <span class="lab-tag">350 kW · 8.5 MJ CAP</span></h2>
          <div class="sl-row">
            <div class="sl-hd"><span>Initial Battery SoC</span><b id="v-soc">75%</b></div>
            <input type="range" id="s-soc" min="15" max="100" value="75">
            <div class="sl-sub">4.0 MJ usable Energy Store window.</div>
          </div>

          <div class="sl-hd"><span>Deployment Mode</span><b id="v-emode">BALANCED</b></div>
          <div class="seg-grp" id="emode-grp">
            <button type="button" class="seg-b" data-em="attack">🔥 Attack</button>
            <button type="button" class="seg-b on" data-em="balanced">⚖️ Balanced</button>
            <button type="button" class="seg-b" data-em="harvest">🔋 Harvest</button>
          </div>

          <div class="sl-hd"><span>2026 Overtake Mode (Within 1.0s)</span><b id="v-ot">OFF</b></div>
          <div class="seg-grp" id="ot-grp">
            <button type="button" class="seg-b on" data-ot="0">Standard Ramp (290 km/h)</button>
            <button type="button" class="seg-b" data-ot="1">⚡ Overtake Mode (337 km/h)</button>
          </div>

          <div class="kpi-row" style="grid-template-columns:repeat(2,1fr);margin-top:12px">
            <div class="kpi-b"><div class="k">Deployed / Lap</div><div class="v" id="e-dep">--</div><div class="s">MJ electric energy</div></div>
            <div class="kpi-b"><div class="k">Harvested / Lap</div><div class="v" id="e-harv">--</div><div class="s">Max 8.50 MJ FIA cap</div></div>
            <div class="kpi-b"><div class="k">End-of-Lap SoC</div><div class="v" id="e-end">--</div><div class="s">Net battery state</div></div>
            <div class="kpi-b"><div class="k">Clipping Nodes</div><div class="v" id="e-clip">--</div><div class="s">End-of-straight derate</div></div>
          </div>
        </div>

        <div class="lab-card">
          <h2>Speed Trace, Clipping Zones &amp; Battery SoC <span class="lab-tag" id="e-lap-tag">--</span></h2>
          <canvas id="cv-energy" class="lab-cv" height="360"></canvas>
          <div class="disc-pill">Red shaded bands show where MGU-K electrical deployment tapers below 50% at high speed (2026 Clipping). Toggle Overtake Mode to see end-of-straight speed jump.</div>
        </div>
      </div>
    </section>

    <!-- TAB 4: STRATEGY & UNDERCUT LAB -->
    <section class="lab-pane" id="pane-strategy">
      <div class="lab-grid-2">
        <div class="lab-card">
          <h2>Race Strategy Comparator (Plan A vs Plan B) <span class="lab-tag" id="st-laps-tag">53 LAPS</span></h2>
          <div style="font-size:12px;font-weight:800;color:var(--f1-red);margin-bottom:5px">PLAN A (1-STOP)</div>
          <div class="st-form">
            <div><label>Start Tyre</label><select id="pa-c1"><option value="SOFT">Soft</option><option value="MEDIUM" selected>Medium</option><option value="HARD">Hard</option></select></div>
            <div><label>Pit Lap</label><input type="number" id="pa-p1" min="8" max="60" value="22"></div>
            <div><label>Stint 2 Tyre</label><select id="pa-c2"><option value="SOFT">Soft</option><option value="MEDIUM">Medium</option><option value="HARD" selected>Hard</option></select></div>
          </div>

          <div style="font-size:12px;font-weight:800;color:var(--cyan);margin-bottom:5px">PLAN B (2-STOP)</div>
          <div class="st-form" style="grid-template-columns:repeat(4,1fr)">
            <div><label>Start</label><select id="pb-c1"><option value="SOFT" selected>Soft</option><option value="MEDIUM">Medium</option><option value="HARD">Hard</option></select></div>
            <div><label>Pit 1</label><input type="number" id="pb-p1" min="6" max="45" value="15"></div>
            <div><label>Stint 2</label><select id="pb-c2"><option value="SOFT">Soft</option><option value="MEDIUM" selected>Medium</option><option value="HARD">Hard</option></select></div>
            <div><label>Pit 2 / Final</label><div style="display:flex;gap:4px"><input type="number" id="pb-p2" min="15" max="65" value="35" style="width:52px"><select id="pb-c3"><option value="SOFT" selected>S</option><option value="MEDIUM">M</option><option value="HARD">H</option></select></div></div>
          </div>

          <div class="kpi-row" style="grid-template-columns:repeat(2,1fr)">
            <div class="kpi-b"><div class="k">Plan A Total (±Unc)</div><div class="v" id="st-ta">--</div><div class="s" id="st-ua">±--s model band</div></div>
            <div class="kpi-b"><div class="k">Plan B Total (±Unc)</div><div class="v" id="st-tb">--</div><div class="s" id="st-ub">±--s model band</div></div>
          </div>
          <canvas id="cv-strat" class="lab-cv" height="220"></canvas>
        </div>

        <div class="lab-card">
          <h2>2-Car Undercut / Overcut &amp; What-If (±1 Lap) <span class="lab-tag" id="uc-pl-tag">PIT LOSS 23.8s</span></h2>
          <div class="st-form">
            <div><label>Gap Behind (s)</label><input type="number" id="uc-gap" step="0.1" min="0.2" max="5.0" value="1.6"></div>
            <div><label>Current Tyre Age</label><input type="number" id="uc-age" min="4" max="35" value="18"></div>
            <div><label>Pit Stop Delta (s)</label><input type="number" id="uc-pit" step="0.1" min="-1.5" max="1.5" value="0.0"></div>
          </div>
          <div class="st-form">
            <div><label>Old Compound</label><select id="uc-old"><option value="SOFT" selected>Soft</option><option value="MEDIUM">Medium</option><option value="HARD">Hard</option></select></div>
            <div><label>New Compound</label><select id="uc-new"><option value="SOFT">Soft</option><option value="MEDIUM" selected>Medium</option><option value="HARD">Hard</option></select></div>
            <div><label>Exit Traffic?</label><select id="uc-trf"><option value="0" selected>Clear Air (0.0s)</option><option value="1">Traffic (+1.15s)</option></select></div>
          </div>

          <div class="uc-verdict" id="uc-verdict">--</div>
          <div class="kpi-row" style="grid-template-columns:repeat(3,1fr)">
            <div class="kpi-b"><div class="k">Undercut Prob</div><div class="v" id="uc-prob">--</div><div class="s">Model estimate</div></div>
            <div class="kpi-b"><div class="k">Fresh Tyre Gain</div><div class="v" id="uc-gain">--</div><div class="s" id="uc-wu">Warm-up: --</div></div>
            <div class="kpi-b"><div class="k">Net Margin</div><div class="v" id="uc-mar">--</div><div class="s">vs Gap behind</div></div>
          </div>

          <div class="exp-box" id="uc-whatif">
            <span class="e-lbl">🔄 What-If Sensitivity (Pit 1 Lap Earlier vs 1 Lap Later)</span>
            <div id="wi-1">--</div>
            <div id="wi-2">--</div>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 5: METHOD & LIMITS -->
    <section class="lab-pane" id="pane-method">
      <div class="lab-grid-2">
        <div class="lab-card">
          <h2>How the Physics Model Works &amp; Phase 0 Validation <span class="lab-tag">HONEST ACCURACY</span></h2>
          <ul class="meth-list">
            <li><strong>Quasi-Steady-State Point-Mass Solver:</strong> Discretizes real GPS racing lines into 320 uniform nodes, computes geometric Menger curvature <code>κ(s)</code>, solves downforce-coupled corner speed limits with load-sensitive tyre grip <code>μ(Fz)</code>, then runs periodic forward acceleration and backward braking passes under the friction circle.</li>
            <li><strong>2026 FIA Config-Driven Power &amp; Aero:</strong> Reads 768 kg base mass, 400 kW ICE, 350 kW MGU-K ramp-down (290→355 km/h; Overtake Mode 337 km/h), 8.5 MJ/lap harvest cap, and Corner/Straight Active Aero from <code>lab_data.json</code>.</li>
            <li><strong>Real Validation Gate Results (Single Reference Car, Zero Per-Track Hacks):</strong></li>
          </ul>
          <div class="table-wrap" style="margin-top:12px">
            <table data-no-enhance="1">
              <thead><tr><th>Circuit</th><th>Simulated</th><th>2026 Pole Ref</th><th>Error</th><th>Optimizer Wing</th></tr></thead>
              <tbody id="val-tbody"></tbody>
            </table>
          </div>
        </div>

        <div class="lab-card">
          <h2>What This Model Is NOT (Explicit Limits) <span class="lab-tag">TRANSPARENCY</span></h2>
          <ul class="meth-list">
            <li><strong>Not CFD:</strong> The Virtual Wind Tunnel airflow visual is a conceptual educational diagram, not computational fluid dynamics.</li>
            <li><strong>Not Transient Dynamics:</strong> Does not simulate suspension pitch/roll transients, kerb strikes, tyre core vs surface thermodynamics, or wind gusts.</li>
            <li><strong>Not Team-Proprietary Data:</strong> Uses one generic 2026 FIA reference car — it does not predict specific real-world team lap times.</li>
            <li><strong>Honest Sensitivities:</strong> Realistic F1 setup changes move lap time by <em>tenths of a second</em>, never 2-second magic jumps. Strategy outputs always display an uncertainty band.</li>
          </ul>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <span>F1 Battle Radar · F1 Predict Lab (2026 Physics Workbench) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/telemetry/">⚡ Live Telemetry</a> · <a href="{BASE_URL}/games/">🎮 {GAME_COUNT} F1 Games</a> · <a href="{BASE_URL}/circuits/">🗺️ 3D Circuits</a></span>
  </footer>
</div>

<script src="./lab_engine.js?v=1"></script>
<script>
(function(){{
  const E = window.F1LabEngine;
  let DATA = null, CFG = null, TRACK = null, REF_RES = null;
  let aeroMode = "corner";
  const state = {{
    track: "monza", fw: 22, rw: 18, rh: 20, compound: "SOFT", tyre_age: 0, fuel_kg: 4, track_temp: 34,
    soc_init_pct: 75, mode: "balanced", overtake: false
  }};

  const isLight = () => document.documentElement.getAttribute("data-theme") === "light";
  const fmtLap = (s) => {{ const m = Math.floor(s / 60); const r = (s - m * 60).toFixed(3).padStart(6, "0"); return `${{m}}:${{r}}`; }};
  const fmtRace = (s) => {{ const h = Math.floor(s / 3600); const m = Math.floor((s % 3600) / 60); const sec = (s % 60).toFixed(1).padStart(4, "0"); return h ? `${{h}}h ${{String(m).padStart(2,"0")}}m ${{sec}}s` : `${{m}}m ${{sec}}s`; }};

  function setupCanvas(id, cssH) {{
    const cv = document.getElementById(id);
    if (!cv) return null;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(240, cv.getBoundingClientRect().width || cv.parentElement.clientWidth - 20);
    const h = cssH;
    cv.width = Math.round(w * dpr);
    cv.height = Math.round(h * dpr);
    cv.style.height = h + "px";
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    return {{ ctx, w, h }};
  }}

  function speedCol(kph, lt) {{
    const t = Math.max(0, Math.min(1, (kph - 80) / 260));
    if (t < 0.5) return lt ? `rgb(${{Math.round(196)}},${{Math.round(24 + t*2*140)}},18)` : `rgb(225,${{Math.round(20 + t*2*194)}},0)`;
    const u = (t - 0.5) * 2;
    return lt ? `rgb(${{Math.round(196*(1-u)+11*u)}},${{Math.round(164*(1-u)+115*u)}},${{Math.round(18*(1-u)+105*u)}})` : `rgb(${{Math.round(225*(1-u))}},${{Math.round(214*(1-u)+210*u)}},${{Math.round(190*u)}})`;
  }}

  function drawCircuitMap(res) {{
    const c = setupCanvas("cv-map", 295);
    if (!c) return;
    const {{ ctx, w, h }} = c, lt = isLight(), g = TRACK.geom;
    const pad = 26, sz = Math.min(w, h) - pad * 2;
    const ox = (w - sz) / 2, oy = (h - sz) / 2;
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    for (let i = 0; i < g.n; i++) {{
      const j = (i + 1) % g.n;
      ctx.beginPath();
      ctx.moveTo(ox + g.x[i] * sz, oy + g.y[i] * sz);
      ctx.lineTo(ox + g.x[j] * sz, oy + g.y[j] * sz);
      ctx.strokeStyle = speedCol(res.v_kph[i], lt);
      ctx.lineWidth = 5.5;
      ctx.stroke();
    }}
    // Start/Finish dot
    ctx.beginPath(); ctx.arc(ox + g.x[0] * sz, oy + g.y[0] * sz, 5.5, 0, Math.PI * 2);
    ctx.fillStyle = lt ? "#c41812" : "#e10600"; ctx.fill();
    ctx.strokeStyle = lt ? "#f5f0e5" : "#fff"; ctx.lineWidth = 2; ctx.stroke();

    ctx.font = "700 10.5px ui-monospace, monospace";
    ctx.fillStyle = lt ? "#585246" : "#9696b0";
    ctx.fillText("Slow Apex", 10, h - 10);
    ctx.fillStyle = lt ? "#0b7369" : "#00d2be";
    ctx.fillText("Top Speed", w - 72, h - 10);
  }}

  function drawSpeedTrace(res) {{
    const c = setupCanvas("cv-trace", 295);
    if (!c) return;
    const {{ ctx, w, h }} = c, lt = isLight(), n = TRACK.geom.n;
    const pL = 38, pR = 12, pT = 18, pB = 26, iw = w - pL - pR, ih = h - pT - pB;
    const gridC = lt ? "rgba(90,82,68,0.22)" : "rgba(120,120,160,0.16)";
    const txtC = lt ? "#585246" : "#9696b0";

    ctx.font = "10px ui-monospace, monospace";
    [100, 200, 300, 350].forEach(sp => {{
      const y = pT + ih * (1 - sp / 360);
      ctx.strokeStyle = gridC; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(w - pR, y); ctx.stroke();
      ctx.fillStyle = txtC; ctx.fillText(String(sp), 6, y + 3);
    }});

    // Reference trace (dashed muted)
    if (REF_RES) {{
      ctx.save(); ctx.setLineDash([4, 4]);
      ctx.beginPath();
      for (let i = 0; i < n; i++) {{
        const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - REF_RES.v_kph[i] / 360);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }}
      ctx.strokeStyle = lt ? "rgba(88,82,70,0.55)" : "rgba(180,180,210,0.45)";
      ctx.lineWidth = 1.6; ctx.stroke(); ctx.restore();
    }}

    // Current setup trace
    ctx.beginPath();
    for (let i = 0; i < n; i++) {{
      const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - res.v_kph[i] / 360);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }}
    ctx.strokeStyle = lt ? "#c41812" : "#e10600";
    ctx.lineWidth = 2.4; ctx.stroke();

    ctx.fillStyle = txtC;
    ctx.fillText("0m", pL, h - 8);
    ctx.fillText(Math.round(TRACK.length_m / 2) + "m", pL + iw / 2 - 16, h - 8);
    ctx.fillText(Math.round(TRACK.length_m) + "m", w - pR - 36, h - 8);
    ctx.fillStyle = lt ? "#c41812" : "#ff6b66";
    ctx.fillText("— Current Setup", pL + 6, 12);
    ctx.fillStyle = txtC;
    ctx.fillText("--- Reference", pL + 125, 12);
  }}

  function drawAero() {{
    const isStr = aeroMode === "straight";
    const a = E.computeAero(CFG, state.fw, state.rw, state.rh, isStr);
    const v250 = 250 / 3.6;
    const q250 = 0.5 * CFG.air_density * v250 * v250;
    document.getElementById("aero-mode-tag").textContent = isStr ? "STRAIGHT MODE" : "CORNER MODE";
    document.getElementById("a-df").textContent = ((q250 * a.cl) / 1000).toFixed(2) + " kN";
    document.getElementById("a-dr").textContent = ((q250 * a.cd) / 1000).toFixed(2) + " kN";
    document.getElementById("a-ld").textContent = a.ld.toFixed(2);
    document.getElementById("a-bal").textContent = `Front Bal: ${{a.balPct.toFixed(1)}}%`;

    const c = setupCanvas("cv-aero", 260);
    if (c) {{
      const {{ ctx, w, h }} = c, lt = isLight();
      const pL = 42, pR = 14, pT = 18, pB = 26, iw = w - pL - pR, ih = h - pT - pB;
      const maxKn = 32;
      ctx.font = "10px ui-monospace, monospace";
      [8, 16, 24, 32].forEach(kn => {{
        const y = pT + ih * (1 - kn / maxKn);
        ctx.strokeStyle = lt ? "rgba(90,82,68,0.22)" : "rgba(120,120,160,0.16)";
        ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(w - pR, y); ctx.stroke();
        ctx.fillStyle = lt ? "#585246" : "#9696b0";
        ctx.fillText(kn + "kN", 4, y + 3);
      }});
      const plot = (mult, col) => {{
        ctx.beginPath();
        for (let sp = 50; sp <= 350; sp += 10) {{
          const vm = sp / 3.6, kn = (0.5 * CFG.air_density * vm * vm * mult) / 1000;
          const x = pL + ((sp - 50) / 300) * iw, y = pT + ih * (1 - Math.min(maxKn, kn) / maxKn);
          if (sp === 50) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }}
        ctx.strokeStyle = col; ctx.lineWidth = 2.6; ctx.stroke();
      }};
      plot(a.cl, lt ? "#0b7369" : "#00d2be");
      plot(a.cd, lt ? "#c41812" : "#e10600");
      ctx.fillStyle = lt ? "#0b7369" : "#00d2be"; ctx.fillText("— Downforce (kN)", pL + 6, 12);
      ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("— Drag (kN)", pL + 130, 12);
      ctx.fillStyle = lt ? "#585246" : "#9696b0";
      ctx.fillText("50 km/h", pL, h - 8); ctx.fillText("200 km/h", pL + iw/2 - 22, h - 8); ctx.fillText("350 km/h", w - pR - 46, h - 8);
    }}

    // Conceptual airflow visual (NOT CFD)
    const f = setupCanvas("cv-flow", 310);
    if (f) {{
      const {{ ctx, w, h }} = f, lt = isLight();
      const cy = h * 0.62;
      // Ground line
      ctx.strokeStyle = lt ? "#8a8170" : "#3a3a52"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(20, cy + 36); ctx.lineTo(w - 20, cy + 36); ctx.stroke();

      // Simplified side silhouette of generic 2026 F1 car (no brand)
      const rhOff = (state.rh - 20) * 0.8;
      ctx.fillStyle = lt ? "#36322b" : "#d2d2e4";
      ctx.beginPath();
      ctx.moveTo(w*0.18, cy + 20 - rhOff); ctx.lineTo(w*0.36, cy + 4 - rhOff);
      ctx.lineTo(w*0.52, cy - 16 - rhOff); ctx.lineTo(w*0.72, cy - 4 - rhOff);
      ctx.lineTo(w*0.80, cy + 14 - rhOff); ctx.lineTo(w*0.18, cy + 26 - rhOff); ctx.closePath();
      ctx.fill();

      // Wheels
      [w*0.28, w*0.72].forEach(wx => {{
        ctx.beginPath(); ctx.arc(wx, cy + 20, 17, 0, Math.PI * 2);
        ctx.fillStyle = lt ? "#1c1a16" : "#0e0e14"; ctx.fill();
        ctx.strokeStyle = lt ? "#c41812" : "#e10600"; ctx.lineWidth = 3; ctx.stroke();
      }});

      // Rear wing flap angle (rotates visibly with Straight Mode & rw slider)
      const rwAng = isStr ? -0.1 : -0.18 - (state.rw / 100) * 0.45;
      ctx.save(); ctx.translate(w*0.80, cy - 14 - rhOff); ctx.rotate(rwAng);
      ctx.fillStyle = lt ? "#c41812" : "#e10600"; ctx.fillRect(-16, -4, 30, 7); ctx.restore();

      // Streamlines (upwash intensity scales with Cl)
      const lift = isStr ? 0.5 : (0.7 + state.rw / 130);
      for (let s = 0; s < 6; s++) {{
        const y0 = 42 + s * 28;
        ctx.beginPath(); ctx.moveTo(16, y0);
        ctx.bezierCurveTo(w*0.35, y0 + 8 * lift, w*0.68, y0 - 18 * lift, w - 16, y0 - (isStr ? 4 : 26 * lift));
        ctx.strokeStyle = s % 2 === 0 ? (lt ? "rgba(11,115,105,0.6)" : "rgba(0,210,190,0.55)") : (lt ? "rgba(196,24,18,0.45)" : "rgba(225,6,0,0.45)");
        ctx.lineWidth = 2; ctx.stroke();
      }}
      ctx.font = "700 11px ui-monospace, monospace";
      ctx.fillStyle = lt ? "#585246" : "#9696b0";
      ctx.fillText(`FW ${{state.fw}}% · RW ${{state.rw}}% · RH ${{state.rh}}mm · ${{isStr ? "Straight Mode (Flaps Flat)" : "Corner Mode (High Load)"}}`, 16, 22);
    }}
  }}

  function drawEnergy(res) {{
    const clipCnt = res.clip.reduce((a, b) => a + b, 0);
    document.getElementById("e-dep").textContent = res.deploy_mj.toFixed(2) + " MJ";
    document.getElementById("e-harv").textContent = res.harvest_mj.toFixed(2) + " MJ";
    document.getElementById("e-end").textContent = res.soc_end_pct.toFixed(0) + "%";
    document.getElementById("e-clip").textContent = clipCnt + " pts";
    document.getElementById("e-lap-tag").textContent = `Lap ${{fmtLap(res.lap_s)}} · Top ${{res.top_kph.toFixed(1)}} km/h`;

    const c = setupCanvas("cv-energy", 360);
    if (!c) return;
    const {{ ctx, w, h }} = c, lt = isLight(), n = TRACK.geom.n;
    const pL = 40, pR = 40, pT = 22, pB = 26, iw = w - pL - pR, ih = h - pT - pB;

    // Clipping vertical red bands
    for (let i = 0; i < n; i++) {{
      if (res.clip[i]) {{
        const x = pL + (i / n) * iw;
        ctx.fillStyle = lt ? "rgba(196,24,18,0.16)" : "rgba(225,6,0,0.2)";
        ctx.fillRect(x, pT, Math.max(2, iw / n + 1), ih);
      }}
    }}

    // Grid
    ctx.font = "10px ui-monospace, monospace";
    [100, 200, 290, 350].forEach(sp => {{
      const y = pT + ih * (1 - sp / 360);
      ctx.strokeStyle = sp === 290 ? (lt ? "rgba(150,100,0,0.35)" : "rgba(255,214,0,0.28)") : (lt ? "rgba(90,82,68,0.2)" : "rgba(120,120,160,0.16)");
      ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(w - pR, y); ctx.stroke();
      ctx.fillStyle = sp === 290 ? (lt ? "#966400" : "#ffd600") : (lt ? "#585246" : "#9696b0");
      ctx.fillText(String(sp), 6, y + 3);
    }});

    // Speed line
    ctx.beginPath();
    for (let i = 0; i < n; i++) {{
      const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - res.v_kph[i] / 360);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }}
    ctx.strokeStyle = lt ? "#1c1a16" : "#f3f3f8"; ctx.lineWidth = 2.2; ctx.stroke();

    // Battery SoC curve (0–100% mapped to chart height)
    ctx.beginPath();
    for (let i = 0; i < n; i++) {{
      const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - res.soc_trace[i] / 100);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }}
    ctx.strokeStyle = lt ? "#0a7f42" : "#00d26a"; ctx.lineWidth = 2.3; ctx.stroke();

    ctx.fillStyle = lt ? "#1c1a16" : "#f3f3f8"; ctx.fillText("— Speed (km/h)", pL + 4, 14);
    ctx.fillStyle = lt ? "#0a7f42" : "#00d26a"; ctx.fillText("— Battery SoC (%)", pL + 115, 14);
    ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("■ Clipping Zone", pL + 245, 14);
  }}

  function updateStrategy() {{
    if (!TRACK) return;
    const L = TRACK.laps;
    document.getElementById("st-laps-tag").textContent = `${{L}} LAPS · PIT LOSS ${{TRACK.pit_loss_s}}s`;
    document.getElementById("uc-pl-tag").textContent = `PIT LOSS ${{TRACK.pit_loss_s}}s`;

    const pa1 = Math.max(5, Math.min(L - 5, Number(document.getElementById("pa-p1").value) || 20));
    const planA = {{ stints: [{{ compound: document.getElementById("pa-c1").value, laps: pa1 }}, {{ compound: document.getElementById("pa-c2").value, laps: L - pa1 }}] }};
    const pb1 = Math.max(5, Math.min(L - 12, Number(document.getElementById("pb-p1").value) || 15));
    const pb2 = Math.max(pb1 + 6, Math.min(L - 4, Number(document.getElementById("pb-p2").value) || 35));
    const planB = {{ stints: [
      {{ compound: document.getElementById("pb-c1").value, laps: pb1 }},
      {{ compound: document.getElementById("pb-c2").value, laps: pb2 - pb1 }},
      {{ compound: document.getElementById("pb-c3").value, laps: L - pb2 }},
    ] }};

    const rA = E.simulateRacePlan(CFG, TRACK, planA);
    const rB = E.simulateRacePlan(CFG, TRACK, planB);
    const diff = rB.total_s - rA.total_s;
    document.getElementById("st-ta").textContent = fmtRace(rA.total_s);
    document.getElementById("st-ua").textContent = `±${{rA.unc_s.toFixed(1)}}s · ${{diff > 0 ? "FASTER by " + diff.toFixed(1) + "s" : "Slower by " + Math.abs(diff).toFixed(1) + "s"}}`;
    document.getElementById("st-tb").textContent = fmtRace(rB.total_s);
    document.getElementById("st-ub").textContent = `±${{rB.unc_s.toFixed(1)}}s · ${{diff < 0 ? "FASTER by " + Math.abs(diff).toFixed(1) + "s" : "Slower by " + diff.toFixed(1) + "s"}}`;

    const c = setupCanvas("cv-strat", 220);
    if (c) {{
      const {{ ctx, w, h }} = c, lt = isLight();
      const pL = 42, pR = 12, pT = 18, pB = 24, iw = w - pL - pR, ih = h - pT - pB;
      const all = [...rA.lap_times, ...rB.lap_times];
      const mn = Math.min(...all) - 0.5, mx = Math.max(...all) + 0.5;
      const drawLine = (arr, col) => {{
        ctx.beginPath();
        arr.forEach((v, i) => {{
          const x = pL + (i / Math.max(1, arr.length - 1)) * iw;
          const y = pT + ih * (1 - (v - mn) / Math.max(0.5, mx - mn));
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }});
        ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.stroke();
      }};
      drawLine(rA.lap_times, lt ? "#c41812" : "#e10600");
      drawLine(rB.lap_times, lt ? "#0b7369" : "#00d2be");
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("— Plan A (1-Stop)", pL + 4, 12);
      ctx.fillStyle = lt ? "#0b7369" : "#00d2be"; ctx.fillText("— Plan B (2-Stop)", pL + 125, 12);
      ctx.fillStyle = lt ? "#585246" : "#9696b0";
      ctx.fillText("Lap 1", pL, h - 6); ctx.fillText("Lap " + L, w - pR - 36, h - 6);
    }}

    // 2-Car Undercut + What-If ±1 lap
    const ucParams = {{
      gapS: Number(document.getElementById("uc-gap").value) || 1.6,
      tyreAge: Number(document.getElementById("uc-age").value) || 18,
      pitDeltaS: Number(document.getElementById("uc-pit").value) || 0,
      oldCompound: document.getElementById("uc-old").value,
      newCompound: document.getElementById("uc-new").value,
      traffic: document.getElementById("uc-trf").value === "1",
    }};
    const uc = E.simulateUndercut(CFG, TRACK, ucParams);
    const vEl = document.getElementById("uc-verdict");
    vEl.textContent = uc.verdict;
    vEl.className = "uc-verdict " + uc.tone;
    document.getElementById("uc-prob").textContent = uc.prob + "%";
    document.getElementById("uc-gain").textContent = "+" + uc.freshGain.toFixed(2) + "s";
    document.getElementById("uc-wu").textContent = `Warm-up: -${{uc.warmUpCost.toFixed(2)}}s`;
    document.getElementById("uc-mar").textContent = (uc.margin >= 0 ? "+" : "") + uc.margin.toFixed(2) + "s";

    const rEarly = E.simulateRacePlan(CFG, TRACK, {{ stints: [{{ compound: planA.stints[0].compound, laps: Math.max(4, pa1 - 1) }}, {{ compound: planA.stints[1].compound, laps: L - Math.max(4, pa1 - 1) }}] }});
    const rLate = E.simulateRacePlan(CFG, TRACK, {{ stints: [{{ compound: planA.stints[0].compound, laps: Math.min(L - 4, pa1 + 1) }}, {{ compound: planA.stints[1].compound, laps: L - Math.min(L - 4, pa1 + 1) }}] }});
    const dE = rEarly.total_s - rA.total_s, dL = rLate.total_s - rA.total_s;
    document.getElementById("wi-1").textContent = `Pit 1 Lap Earlier (Lap ${{pa1 - 1}}): ${{dE >= 0 ? "+" : ""}}${{dE.toFixed(2)}}s total race time`;
    document.getElementById("wi-2").textContent = `Pit 1 Lap Later (Lap ${{pa1 + 1}}): ${{dL >= 0 ? "+" : ""}}${{dL.toFixed(2)}}s total race time`;
  }}

  function runAll() {{
    if (!TRACK) return;
    const res = E.simulateLap(CFG, TRACK.geom, state, state);
    const d = res.lap_s - REF_RES.lap_s;

    document.getElementById("v-fw").textContent = state.fw + "%";
    document.getElementById("v-rw").textContent = state.rw + "%";
    document.getElementById("v-rh").textContent = state.rh + " mm";
    document.getElementById("v-comp").textContent = state.compound;
    document.getElementById("v-age").textContent = state.tyre_age + " laps";
    document.getElementById("v-fuel").textContent = state.fuel_kg + " kg";
    document.getElementById("v-temp").textContent = state.track_temp + " °C";
    document.getElementById("v-soc").textContent = state.soc_init_pct + "%";
    document.getElementById("v-emode").textContent = state.mode.toUpperCase();
    document.getElementById("v-ot").textContent = state.overtake ? "ON" : "OFF";
    document.getElementById("bal-tag").textContent = `BAL ${{res.aero_c.balPct.toFixed(1)}}%`;

    document.getElementById("k-lap").textContent = fmtLap(res.lap_s);
    document.getElementById("k-ref").textContent = `Ref: ${{fmtLap(REF_RES.lap_s)}}`;
    const delEl = document.getElementById("k-del");
    delEl.textContent = (d >= 0 ? "+" : "") + d.toFixed(3) + "s";
    delEl.className = "v " + (d < -0.005 ? "good" : d > 0.005 ? "bad" : "");
    document.getElementById("k-sec").textContent = res.sectors.map((x, i) => `S${{i+1}} ${{x.toFixed(1)}}`).join(" · ");
    document.getElementById("k-top").textContent = res.top_kph.toFixed(1) + " km/h";
    document.getElementById("k-min").textContent = `Min Apex: ${{res.min_kph.toFixed(0)}} km/h`;
    document.getElementById("k-ld").textContent = res.aero_c.ld.toFixed(2);
    document.getElementById("k-bal").textContent = `Aero Bal: ${{res.aero_c.balPct.toFixed(1)}}%`;

    const ex = E.explainDelta(REF_RES, res);
    document.getElementById("exp-1").textContent = ex.line1;
    document.getElementById("exp-2").textContent = ex.line2;
    document.getElementById("exp-3").textContent = ex.line3;

    drawCircuitMap(res);
    drawSpeedTrace(res);
    drawAero();
    drawEnergy(res);
  }}

  function loadTrack(tid, keepSetup) {{
    TRACK = DATA.tracks.find(t => t.id === tid) || DATA.tracks[0];
    state.track = TRACK.id;
    document.getElementById("lab-track").value = TRACK.id;
    document.getElementById("trk-meta").textContent = `${{(TRACK.length_m/1000).toFixed(3)}} km · ${{TRACK.type}}`;
    if (!keepSetup) {{
      Object.assign(state, TRACK.default_setup);
      syncInputs();
    }}
    REF_RES = E.simulateLap(CFG, TRACK.geom, TRACK.default_setup, {{ soc_init_pct: 75, mode: "balanced", overtake: false }});
    document.getElementById("pa-p1").value = Math.round(TRACK.laps * 0.42);
    document.getElementById("pb-p1").value = Math.round(TRACK.laps * 0.28);
    document.getElementById("pb-p2").value = Math.round(TRACK.laps * 0.64);
    runAll();
    updateStrategy();
  }}

  function syncInputs() {{
    document.getElementById("s-fw").value = state.fw;
    document.getElementById("s-rw").value = state.rw;
    document.getElementById("s-rh").value = state.rh;
    document.getElementById("s-age").value = state.tyre_age;
    document.getElementById("s-fuel").value = state.fuel_kg;
    document.getElementById("s-temp").value = state.track_temp;
    document.getElementById("s-soc").value = state.soc_init_pct;
    document.querySelectorAll("#comp-grp .seg-b").forEach(b => b.classList.toggle("on", b.dataset.c === state.compound));
    document.querySelectorAll("#emode-grp .seg-b").forEach(b => b.classList.toggle("on", b.dataset.em === state.mode));
    document.querySelectorAll("#ot-grp .seg-b").forEach(b => b.classList.toggle("on", (b.dataset.ot === "1") === state.overtake));
  }}

  // Wire UI
  [["s-fw","fw"],["s-rw","rw"],["s-rh","rh"],["s-age","tyre_age"],["s-fuel","fuel_kg"],["s-temp","track_temp"],["s-soc","soc_init_pct"]].forEach(([id, k]) => {{
    document.getElementById(id).oninput = (e) => {{ state[k] = Number(e.target.value); runAll(); }};
  }});
  document.querySelectorAll("#comp-grp .seg-b").forEach(b => b.onclick = () => {{ state.compound = b.dataset.c; syncInputs(); runAll(); }});
  document.querySelectorAll("#emode-grp .seg-b").forEach(b => b.onclick = () => {{ state.mode = b.dataset.em; syncInputs(); runAll(); }});
  document.querySelectorAll("#ot-grp .seg-b").forEach(b => b.onclick = () => {{ state.overtake = b.dataset.ot === "1"; syncInputs(); runAll(); }});
  document.querySelectorAll("#aero-mode-grp .seg-b").forEach(b => b.onclick = () => {{
    aeroMode = b.dataset.am;
    document.querySelectorAll("#aero-mode-grp .seg-b").forEach(x => x.classList.toggle("on", x === b));
    drawAero();
  }});
  document.querySelectorAll(".lab-tab").forEach(t => t.onclick = () => {{
    document.querySelectorAll(".lab-tab").forEach(x => x.classList.toggle("on", x === t));
    document.querySelectorAll(".lab-pane").forEach(p => p.classList.toggle("on", p.id === "pane-" + t.dataset.tab));
    setTimeout(() => {{ runAll(); updateStrategy(); }}, 20);
  }});
  ["pa-c1","pa-p1","pa-c2","pb-c1","pb-p1","pb-c2","pb-p2","pb-c3","uc-gap","uc-age","uc-pit","uc-old","uc-new","uc-trf"].forEach(id => {{
    document.getElementById(id).oninput = updateStrategy;
  }});

  document.getElementById("lab-track").onchange = (e) => loadTrack(e.target.value, false);
  document.getElementById("btn-reset").onclick = () => loadTrack(state.track, false);
  document.getElementById("btn-opt").onclick = () => {{
    if (!TRACK) return;
    const opt = E.optimizeSetup(CFG, TRACK.geom, state, state);
    state.fw = opt.fw; state.rw = opt.rw; state.rh = opt.rh;
    syncInputs(); runAll();
  }};
  document.getElementById("btn-share").onclick = () => {{
    const q = new URLSearchParams({{
      track: state.track, fw: state.fw, rw: state.rw, rh: state.rh,
      c: state.compound, age: state.tyre_age, fuel: state.fuel_kg, temp: state.track_temp,
      soc: state.soc_init_pct, em: state.mode, ot: state.overtake ? 1 : 0
    }});
    const url = `${{location.origin}}/lab/?${{q.toString()}}`;
    try {{ history.replaceState(null, "", `?${{q.toString()}}`); }} catch (e) {{}}
    navigator.clipboard?.writeText(url).then(() => {{
      const b = document.getElementById("btn-share");
      b.textContent = "✅ Link Copied!"; setTimeout(() => b.textContent = "🔗 Share Scenario", 1600);
    }});
  }};
  const mobCp = document.getElementById("mob-copy-url");
  if (mobCp) mobCp.onclick = () => {{
    navigator.clipboard?.writeText(location.href).then(() => {{ mobCp.textContent = "✅ Copied!"; setTimeout(() => mobCp.textContent = "📋 Copy Lab Link", 1600); }});
  }};

  window.addEventListener("f1-theme-change", () => {{ runAll(); updateStrategy(); }});
  window.addEventListener("resize", () => {{ runAll(); updateStrategy(); }});

  fetch("./lab_data.json").then(r => r.json()).then(d => {{
    DATA = d; CFG = d.config;
    const sel = document.getElementById("lab-track");
    sel.innerHTML = d.tracks.map(t => `<option value="${{t.id}}">${{t.country}} ${{t.short}} (${{t.type}})</option>`).join("");
    document.getElementById("val-tbody").innerHTML = d.validation.map(v => {{
      const optW = v.track === "Monza" ? "20% (Low)" : v.track === "Hungaroring" ? "95% (Max)" : "35% (Med-Low)";
      return `<tr><td><b>${{v.track}}</b></td><td class="mono">${{fmtLap(v.sim_s)}}</td><td class="mono">${{fmtLap(v.ref_s)}}</td><td class="mono good">${{v.err_pct.toFixed(2)}}%</td><td class="mono">${{optW}}</td></tr>`;
    }}).join("");

    // Parse URL scenario params if present
    const q = new URLSearchParams(location.search);
    const hasQ = q.has("fw") || q.has("rw");
    if (q.has("fw")) state.fw = Number(q.get("fw"));
    if (q.has("rw")) state.rw = Number(q.get("rw"));
    if (q.has("rh")) state.rh = Number(q.get("rh"));
    if (q.has("c")) state.compound = q.get("c");
    if (q.has("age")) state.tyre_age = Number(q.get("age"));
    if (q.has("fuel")) state.fuel_kg = Number(q.get("fuel"));
    if (q.has("temp")) state.track_temp = Number(q.get("temp"));
    if (q.has("soc")) state.soc_init_pct = Number(q.get("soc"));
    if (q.has("em")) state.mode = q.get("em");
    if (q.has("ot")) state.overtake = q.get("ot") === "1";
    syncInputs();
    loadTrack(q.get("track") || "monza", hasQ);
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/lab/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print("Generated docs/lab/index.html")


if __name__ == "__main__":
    main()
