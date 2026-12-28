#!/usr/bin/env python3
"""Generate F1 Predict Lab v0.2 (/lab/ -> docs/lab/index.html):
- 3-Column Persistent Engineering Cockpit (Setup Left · Active View Center · Live Telemetry Right)
- Live 60fps Circuit Replay (Play/Pause, 1x/2x/4x, Top-Down vs Chase Zoom)
- 60-Second Guided Demo with 4 narrated interactive steps
- Virtual Wind Tunnel with Wind Speed slider & animated airflow particles (Not CFD)
- 2026 Energy Lab (Clipping & Overtake Mode) + Strategy & Undercut + Method & Limits
- Desktop-only notice card on mobile screens (<= 900px)
- 100% CSS custom properties (Dark + Warm Cream Light from line 1, zero hardcoded UI hexes)
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar


def main():
    os.makedirs("docs/lab", exist_ok=True)
    title = "F1 Predict Lab v0.2 · 2026 Setup, Live Replay, Aero Tunnel, Energy & Strategy · F1 Battle Radar"
    desc = (
        "Interactive 2026 Formula 1 engineering cockpit in your browser: persistent Setup & Live Telemetry panels, "
        "60fps Circuit Replay, Virtual Wind Tunnel, MGU-K Energy & Clipping Lab, Strategy & Undercut, and Guided Demo."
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
      display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
      background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--f1-red);
      border-radius:11px;padding:12px 16px;margin-bottom:10px;
    }}
    .lab-top-l{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
    .lab-top h1{{margin:0;font-size:20px;color:var(--text)}}
    .sim-pill{{
      font-family:ui-monospace,monospace;font-size:10px;font-weight:900;letter-spacing:.7px;
      padding:3px 8px;border-radius:99px;background:var(--surface-hi);border:1px solid var(--border-hi);
      color:var(--yellow);text-transform:uppercase;
    }}
    .lab-top-r{{display:flex;align-items:center;gap:7px;flex-wrap:wrap}}
    .lab-sel{{
      background:var(--input-bg);color:var(--text);border:1.5px solid var(--border-hi);
      border-radius:7px;padding:7px 10px;font-size:12.5px;font-weight:800;cursor:pointer;
    }}
    .lab-btn{{
      display:inline-flex;align-items:center;gap:5px;background:var(--surface-hi);color:var(--text);
      border:1px solid var(--border-hi);border-radius:7px;padding:7px 11px;font-size:12px;font-weight:800;cursor:pointer;
      transition:border-color .14s,background .14s;white-space:nowrap;
    }}
    .lab-btn:hover{{border-color:var(--cyan)}}
    .lab-btn.pri{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}
    .lab-btn.demo{{border-color:var(--cyan);color:var(--cyan)}}
    .lab-btn.demo.on{{background:var(--cyan);color:var(--on-accent)}}

    /* Guided Demo Banner */
    .demo-bar{{
      display:none;align-items:center;justify-content:space-between;gap:12px;
      background:var(--surface);border:1.5px solid var(--cyan);border-radius:10px;
      padding:10px 14px;margin-bottom:10px;
    }}
    .demo-bar.on{{display:flex}}
    .demo-step{{font-family:ui-monospace,monospace;font-size:11px;font-weight:900;color:var(--cyan);text-transform:uppercase}}
    .demo-txt{{font-size:13px;font-weight:700;color:var(--text)}}
    /* Weekly Engineering Lab Challenge Bar */
    .ch-bar{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--yellow);border-radius:10px;padding:10px 14px;margin-bottom:10px}}
    .ch-bar.won{{border-left-color:var(--green);background:rgba(0,210,106,.08)}}
    .ch-l{{display:flex;flex-direction:column;gap:3px;min-width:260px}}
    .ch-kicker{{font-family:ui-monospace,monospace;font-size:10.5px;font-weight:900;color:var(--yellow);letter-spacing:.7px;text-transform:uppercase}}
    .ch-desc{{font-size:12.5px;color:var(--text-soft)}}
    .ch-chips{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
    .ch-chip{{font-family:ui-monospace,monospace;font-size:11px;font-weight:800;padding:4px 8px;border-radius:6px;background:var(--input-bg);border:1px solid var(--border);color:var(--muted)}}
    .ch-chip.ok{{border-color:var(--green);color:var(--green);background:rgba(0,210,106,.12)}}

    /* 3-Column Persistent Engineering Cockpit */
    .cockpit{{display:grid;grid-template-columns:285px minmax(0,1fr) 265px;gap:12px;align-items:start}}
    @media(max-width:1280px){{.cockpit{{grid-template-columns:260px minmax(0,1fr) 235px}}}}

    .lab-card{{
      background:var(--surface);border:1px solid var(--border);border-radius:11px;padding:13px 14px;
    }}
    .lab-card h2{{
      margin:0 0 10px;font-size:13px;font-weight:900;color:var(--text);letter-spacing:.3px;
      border-left:3px solid var(--f1-red);padding-left:8px;display:flex;align-items:center;justify-content:space-between;gap:6px;
    }}
    .lab-tag{{
      font-family:ui-monospace,monospace;font-size:10px;font-weight:800;padding:2px 7px;
      border-radius:99px;background:var(--surface-hi);border:1px solid var(--border);color:var(--cyan);white-space:nowrap;
    }}

    /* Left Setup Sliders */
    .sl-row{{margin-bottom:9px}}
    .sl-hd{{display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--text-soft);margin-bottom:2px}}
    .sl-hd b{{font-family:ui-monospace,monospace;color:var(--cyan)}}
    .sl-row input[type="range"]{{width:100%;accent-color:var(--f1-red);cursor:pointer;margin:0}}
    .seg-grp{{display:flex;gap:4px;margin:4px 0 9px}}
    .seg-b{{
      flex:1;padding:5px 4px;border-radius:6px;background:var(--input-bg);border:1px solid var(--border);
      color:var(--text-soft);font-size:11px;font-weight:800;cursor:pointer;text-align:center;
    }}
    .seg-b.on{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}

    .exp-box{{
      background:var(--surface-hi);border:1px solid var(--border);border-left:3px solid var(--cyan);
      border-radius:8px;padding:9px 10px;margin-top:8px;font-size:11.5px;color:var(--text);
      display:flex;flex-direction:column;gap:3px;line-height:1.4;
    }}
    .exp-box .e-lbl{{font-size:9.5px;font-weight:900;letter-spacing:.7px;text-transform:uppercase;color:var(--cyan);font-family:ui-monospace,monospace}}

    /* Center View Tabs */
    .lab-tabs{{display:flex;gap:6px;margin-bottom:10px;flex-wrap:wrap}}
    .lab-tab{{
      background:var(--surface);border:1px solid var(--border);color:var(--text-soft);
      padding:7px 12px;border-radius:8px;font-size:12px;font-weight:800;cursor:pointer;
      transition:border-color .14s,background .14s;
    }}
    .lab-tab:hover{{border-color:var(--cyan);color:var(--text)}}
    .lab-tab.on{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}
    .lab-pane{{display:none}}
    .lab-pane.on{{display:block}}

    .play-bar{{
      display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;
      background:var(--surface-hi);border:1px solid var(--border);border-radius:8px;padding:7px 10px;margin-bottom:10px;
    }}
    .play-grp{{display:flex;align-items:center;gap:5px}}
    .p-btn{{
      background:var(--input-bg);border:1px solid var(--border-hi);color:var(--text);
      padding:4px 9px;border-radius:6px;font-size:11.5px;font-weight:800;cursor:pointer;font-family:ui-monospace,monospace;
    }}
    .p-btn.on{{background:var(--f1-red);border-color:var(--f1-red);color:var(--on-accent)}}

    .lab-cv{{width:100%;display:block;border-radius:8px;background:var(--input-bg);border:1px solid var(--border)}}
    .disc-pill{{
      display:inline-block;margin-top:8px;font-size:11px;color:var(--muted);
      background:var(--surface-hi);border:1px dashed var(--border-hi);border-radius:7px;padding:5px 9px;
    }}

    /* Right Persistent Live Telemetry Panel */
    .tel-big{{
      display:grid;grid-template-columns:1fr 78px;gap:8px;margin-bottom:10px;
    }}
    .tel-spd{{
      background:var(--surface-hi);border:1px solid var(--border);border-radius:9px;padding:10px 12px;text-align:center;
    }}
    .tel-spd .v{{font-family:ui-monospace,monospace;font-size:32px;font-weight:900;line-height:1;color:var(--text)}}
    .tel-spd .k{{font-size:10px;color:var(--muted);font-family:ui-monospace,monospace;margin-top:3px}}
    .tel-gear{{
      background:var(--f1-red);color:var(--on-accent);border-radius:9px;padding:8px;text-align:center;
      display:flex;flex-direction:column;justify-content:center;
    }}
    .tel-gear .v{{font-family:ui-monospace,monospace;font-size:30px;font-weight:900;line-height:1}}
    .tel-gear .k{{font-size:9.5px;font-weight:800;opacity:.9;font-family:ui-monospace,monospace}}

    .bar-row{{margin-bottom:8px}}
    .bar-hd{{display:flex;justify-content:space-between;font-size:11px;font-weight:800;font-family:ui-monospace,monospace;color:var(--text-soft);margin-bottom:3px}}
    .bar-trk{{height:8px;border-radius:99px;background:var(--input-bg);border:1px solid var(--border);overflow:hidden}}
    .bar-fill{{height:100%;border-radius:99px;transition:width .06s linear}}

    .tel-grid{{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-top:10px}}
    .tel-k{{background:var(--surface-hi);border:1px solid var(--border);border-radius:8px;padding:7px 9px}}
    .tel-k .k{{font-size:9.5px;font-weight:800;text-transform:uppercase;color:var(--muted);font-family:ui-monospace,monospace}}
    .tel-k .v{{font-size:14.5px;font-weight:900;color:var(--text);font-family:ui-monospace,monospace;margin-top:2px}}
    .good{{color:var(--green)!important}}
    .bad{{color:var(--red-soft)!important}}
    .mid{{color:var(--yellow)!important}}

    /* Strategy & Aero helpers */
    .kpi-3{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:10px}}
    .st-form{{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin-bottom:8px}}
    .st-form label{{display:block;font-size:10px;font-weight:800;color:var(--muted);margin-bottom:2px;text-transform:uppercase;font-family:ui-monospace,monospace}}
    .st-form select,.st-form input{{width:100%;background:var(--input-bg);color:var(--text);border:1px solid var(--border-hi);border-radius:6px;padding:6px 8px;font-size:12px;font-weight:700}}
    .uc-verdict{{padding:10px 12px;border-radius:8px;border:1px solid var(--border);background:var(--surface-hi);font-size:13px;font-weight:900;margin-bottom:8px}}
    .meth-list{{margin:0;padding-left:18px;color:var(--text-soft);font-size:13px;line-height:1.65}}
    .meth-list li{{margin-bottom:5px}}

    /* Help Popup Modal (Theme-Aware) */
    .hlp-ov{{
      position:fixed;inset:0;z-index:9999;background:rgba(8,9,16,.72);backdrop-filter:blur(5px);
      display:none;align-items:center;justify-content:center;padding:18px;
    }}
    .hlp-ov.open{{display:flex}}
    .hlp-box{{
      width:100%;max-width:740px;max-height:86vh;overflow-y:auto;
      background:var(--surface);border:1.5px solid var(--border-hi);border-top:4px solid var(--f1-red);
      border-radius:14px;padding:20px 22px;box-shadow:0 24px 60px rgba(0,0,0,.45);
    }}
    .hlp-hd{{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-bottom:12px;border-bottom:1px solid var(--border);margin-bottom:14px}}
    .hlp-hd h2{{margin:0;font-size:18px;color:var(--text);border:none;padding:0}}
    .hlp-x{{
      width:34px;height:34px;border-radius:8px;background:var(--surface-hi);border:1px solid var(--border-hi);
      color:var(--text);font-size:18px;font-weight:900;cursor:pointer;
    }}
    .hlp-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
    .hlp-card{{background:var(--surface-hi);border:1px solid var(--border);border-radius:10px;padding:12px 14px}}
    .hlp-card.full{{grid-column:1 / -1}}
    .hlp-card h3{{margin:0 0 6px;font-size:13.5px;color:var(--cyan)}}
    .hlp-card p,.hlp-card li{{margin:0;font-size:12.5px;color:var(--text-soft);line-height:1.55}}
    .hlp-card ul{{margin:0;padding-left:16px}}
    .hlp-card li{{margin-bottom:3px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("lab")}

  <!-- Desktop-Only Mobile Notice (<= 900px) -->
  <section class="mob-gate" aria-label="Desktop Recommended">
    <div class="mob-gate-ico">🖥️</div>
    <h1>F1 Predict Lab · Desktop Workbench</h1>
    <p>This 3-column Formula 1 physics cockpit (Setup Sliders, 60fps Circuit Replay, Virtual Wind Tunnel, 2026 Energy &amp; Strategy) is built for desktop screens. Please open it on a <strong>desktop or laptop web browser</strong>.</p>
    <div class="mob-gate-acts">
      <button type="button" class="mob-btn pri" id="mob-copy-url">📋 Copy Lab Link</button>
      <a class="mob-btn" href="{BASE_URL}/">🏠 Back to Home</a>
    </div>
  </section>

  <!-- Desktop 3-Column Engineering Cockpit -->
  <main class="lab-app" id="lab-app">
    <section class="lab-top">
      <div class="lab-top-l">
        <h1>🧪 F1 Predict Lab</h1>
        <span class="sim-pill">⚠️ SIMULATED DATA · 2026 REF CAR</span>
        <span class="lab-tag" id="trk-meta">5.793 km</span>
      </div>
      <div class="lab-top-r">
        <select id="lab-track" class="lab-sel" aria-label="Select Circuit"></select>
        <button type="button" class="lab-btn demo" id="btn-demo">▶ Guided Demo</button>
        <button type="button" class="lab-btn pri" id="btn-opt">⚡ Optimize</button>
        <button type="button" class="lab-btn" id="btn-reset">↺ Reset</button>
        <button type="button" class="lab-btn" id="btn-share">🔗 Share</button>
        <button type="button" class="lab-btn" id="btn-help" title="How to use F1 Predict Lab">❓ Help</button>
      </div>
    </section>

    <div class="demo-bar" id="demo-bar">
      <div>
        <div class="demo-step" id="demo-step">GUIDED DEMO · STEP 1/4</div>
        <div class="demo-txt" id="demo-txt">Increasing Rear Wing on Monza to show corner speed vs straight-line drag...</div>
      </div>
      <button type="button" class="lab-btn pri" id="btn-demo-stop">⏹ Take Control</button>
    </div>

    <section class="ch-bar" id="ch-bar" aria-label="Weekly Engineering Lab Challenge">
      <div class="ch-l">
        <div class="ch-kicker" id="ch-title">🏆 WEEKLY ENGINEERING CHALLENGE (+150 XP)</div>
        <div class="ch-desc" id="ch-desc">Tune the car setup manually to hit every engineering target below.</div>
      </div>
      <div class="ch-chips" id="ch-chips"></div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">
        <select id="ch-sel" class="lab-sel" aria-label="Select Engineering Challenge"></select>
        <button type="button" class="lab-btn pri" id="btn-ch-load">🎯 Load Challenge</button>
        <button type="button" class="lab-btn" id="btn-ch-card" style="display:none">📸 Share Card</button>
      </div>
    </section>

    <div class="cockpit">
      <!-- LEFT COLUMN: PERSISTENT SETUP PANEL -->
      <aside class="lab-card" aria-label="Persistent Setup Panel">
        <h2>Car Setup <span class="lab-tag" id="bal-tag">BAL 46%</span></h2>

        <div class="sl-row">
          <div class="sl-hd"><span>Front Wing</span><b id="v-fw">22%</b></div>
          <input type="range" id="s-fw" min="5" max="100" value="22">
        </div>
        <div class="sl-row">
          <div class="sl-hd"><span>Rear Wing</span><b id="v-rw">18%</b></div>
          <input type="range" id="s-rw" min="5" max="100" value="18">
        </div>
        <div class="sl-row">
          <div class="sl-hd"><span>Ride Height</span><b id="v-rh">20 mm</b></div>
          <input type="range" id="s-rh" min="15" max="34" value="20">
        </div>
        <div class="sl-row">
          <div class="sl-hd"><span>Brake Balance (Front)</span><b id="v-bb">56%</b></div>
          <input type="range" id="s-bb" min="50" max="64" value="56">
        </div>

        <div class="sl-hd"><span>Tyre Compound</span><b id="v-comp">SOFT</b></div>
        <div class="seg-grp" id="comp-grp">
          <button type="button" class="seg-b on" data-c="SOFT">🔴 Soft</button>
          <button type="button" class="seg-b" data-c="MEDIUM">🟡 Med</button>
          <button type="button" class="seg-b" data-c="HARD">⚪ Hard</button>
        </div>

        <div class="sl-row">
          <div class="sl-hd"><span>Tyre Age</span><b id="v-age">0 laps</b></div>
          <input type="range" id="s-age" min="0" max="40" value="0">
        </div>

        <div class="sl-hd"><span>Track Wetness</span><b id="v-wet">DRY</b></div>
        <div class="seg-grp" id="wet-grp">
          <button type="button" class="seg-b on" data-w="dry">☀️ Dry</button>
          <button type="button" class="seg-b" data-w="damp">🌦️ Damp</button>
          <button type="button" class="seg-b" data-w="wet">🌧️ Wet</button>
        </div>

        <div class="sl-row">
          <div class="sl-hd"><span>Fuel Load</span><b id="v-fuel">4 kg</b></div>
          <input type="range" id="s-fuel" min="2" max="105" value="4">
        </div>
        <div class="sl-row" style="margin-bottom:4px">
          <div class="sl-hd"><span>Track Temp</span><b id="v-temp">34 °C</b></div>
          <input type="range" id="s-temp" min="15" max="55" value="34">
        </div>

        <div class="exp-box">
          <span class="e-lbl">📊 Where You Won &amp; Lost</span>
          <div id="exp-1">--</div>
          <div id="exp-2">--</div>
          <div id="exp-3" style="font-weight:800">--</div>
        </div>
      </aside>

      <!-- CENTER COLUMN: ACTIVE VIEW WORKSPACE -->
      <section>
        <nav class="lab-tabs" role="tablist">
          <button type="button" class="lab-tab on" data-tab="circuit">🏁 Circuit Live</button>
          <button type="button" class="lab-tab" data-tab="aero">🌬️ Wind Tunnel</button>
          <button type="button" class="lab-tab" data-tab="energy">⚡ 2026 Energy</button>
          <button type="button" class="lab-tab" data-tab="strategy">🛞 Strategy</button>
          <button type="button" class="lab-tab" data-tab="method">📐 Method</button>
        </nav>

        <!-- VIEW 1: CIRCUIT LIVE REPLAY -->
        <div class="lab-pane on" id="pane-circuit">
          <div class="lab-card">
            <div class="play-bar">
              <div class="play-grp">
                <button type="button" class="p-btn on" id="p-play">⏸ Pause</button>
                <button type="button" class="p-btn on" data-spd="1">1×</button>
                <button type="button" class="p-btn" data-spd="2">2×</button>
                <button type="button" class="p-btn" data-spd="4">4×</button>
              </div>
              <div class="play-grp">
                <button type="button" class="p-btn on" data-cam="top">🗺️ Top View</button>
                <button type="button" class="p-btn" data-cam="chase">🎯 Chase Zoom</button>
              </div>
            </div>
            <canvas id="cv-map" class="lab-cv" height="300"></canvas>
            <div style="height:10px"></div>
            <canvas id="cv-trace" class="lab-cv" height="190"></canvas>
          </div>
        </div>

        <!-- VIEW 2: VIRTUAL WIND TUNNEL -->
        <div class="lab-pane" id="pane-aero">
          <div class="lab-card">
            <h2>2026 Active Aero Tunnel <span class="lab-tag" id="aero-mode-tag">CORNER MODE</span></h2>
            <div class="seg-grp" id="aero-mode-grp">
              <button type="button" class="seg-b on" data-am="corner">🏎️ Corner Mode (High DF)</button>
              <button type="button" class="seg-b" data-am="straight">💨 Straight Mode (Low Drag)</button>
            </div>
            <div class="sl-row">
              <div class="sl-hd"><span>Tunnel Wind Speed</span><b id="v-wind">250 km/h</b></div>
              <input type="range" id="s-wind" min="80" max="350" value="250">
            </div>
            <div class="kpi-3">
              <div class="tel-k"><div class="k">Downforce</div><div class="v" id="a-df">--</div></div>
              <div class="tel-k"><div class="k">Aero Drag</div><div class="v" id="a-dr">--</div></div>
              <div class="tel-k"><div class="k">L/D Efficiency</div><div class="v" id="a-ld">--</div></div>
            </div>
            <canvas id="cv-flow" class="lab-cv" height="235"></canvas>
            <div style="height:10px"></div>
            <canvas id="cv-aero" class="lab-cv" height="175"></canvas>
            <div class="disc-pill">⚠️ Conceptual educational airflow visual driven by your Setup Lab wing &amp; ride-height sliders — NOT a CFD solver.</div>
          </div>
        </div>

        <!-- VIEW 3: 2026 ENERGY LAB -->
        <div class="lab-pane" id="pane-energy">
          <div class="lab-card">
            <h2>2026 MGU-K Energy &amp; Clipping <span class="lab-tag">350 kW · 8.5 MJ CAP</span></h2>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:8px">
              <div class="sl-row" style="margin:0">
                <div class="sl-hd"><span>Initial Battery SoC</span><b id="v-soc">75%</b></div>
                <input type="range" id="s-soc" min="15" max="100" value="75">
              </div>
              <div>
                <div class="sl-hd"><span>2026 Overtake Mode</span><b id="v-ot">OFF</b></div>
                <div class="seg-grp" id="ot-grp" style="margin:3px 0 0">
                  <button type="button" class="seg-b on" data-ot="0">Standard (290)</button>
                  <button type="button" class="seg-b" data-ot="1">⚡ Overtake (337)</button>
                </div>
              </div>
            </div>
            <div class="seg-grp" id="emode-grp">
              <button type="button" class="seg-b" data-em="attack">🔥 Attack Mode</button>
              <button type="button" class="seg-b on" data-em="balanced">⚖️ Balanced</button>
              <button type="button" class="seg-b" data-em="harvest">🔋 Harvest Mode</button>
            </div>
            <div class="kpi-3" style="grid-template-columns:repeat(4,1fr)">
              <div class="tel-k"><div class="k">Deployed</div><div class="v" id="e-dep">--</div></div>
              <div class="tel-k"><div class="k">Harvested</div><div class="v" id="e-harv">--</div></div>
              <div class="tel-k"><div class="k">End SoC</div><div class="v" id="e-end">--</div></div>
              <div class="tel-k"><div class="k">Clipping</div><div class="v" id="e-clip">--</div></div>
            </div>
            <canvas id="cv-energy" class="lab-cv" height="300"></canvas>
            <div class="disc-pill">Red bands mark 2026 electrical Clipping where MGU-K output drops below 50% at high speed.</div>
          </div>
        </div>

        <!-- VIEW 4: STRATEGY & UNDERCUT -->
        <div class="lab-pane" id="pane-strategy">
          <div class="lab-card" style="margin-bottom:12px">
            <h2>Race Strategy (Plan A vs Plan B) <span class="lab-tag" id="st-laps-tag">53 LAPS</span></h2>
            <div class="st-form">
              <div><label>Plan A Start</label><select id="pa-c1"><option value="SOFT">Soft</option><option value="MEDIUM" selected>Medium</option><option value="HARD">Hard</option></select></div>
              <div><label>Plan A Pit Lap</label><input type="number" id="pa-p1" min="8" max="60" value="22"></div>
              <div><label>Plan A Stint 2</label><select id="pa-c2"><option value="SOFT">Soft</option><option value="MEDIUM">Medium</option><option value="HARD" selected>Hard</option></select></div>
            </div>
            <div class="st-form" style="grid-template-columns:repeat(4,1fr)">
              <div><label>Plan B Start</label><select id="pb-c1"><option value="SOFT" selected>Soft</option><option value="MEDIUM">Medium</option><option value="HARD">Hard</option></select></div>
              <div><label>Pit 1</label><input type="number" id="pb-p1" min="6" max="45" value="15"></div>
              <div><label>Stint 2</label><select id="pb-c2"><option value="SOFT">Soft</option><option value="MEDIUM" selected>Medium</option><option value="HARD">Hard</option></select></div>
              <div><label>Pit 2 / End</label><div style="display:flex;gap:3px"><input type="number" id="pb-p2" min="15" max="65" value="35" style="width:48px"><select id="pb-c3"><option value="SOFT" selected>S</option><option value="MEDIUM">M</option><option value="HARD">H</option></select></div></div>
            </div>
            <div class="kpi-3" style="grid-template-columns:1fr 1fr">
              <div class="tel-k"><div class="k">Plan A (1-Stop)</div><div class="v" id="st-ta">--</div><div style="font-size:10.5px;color:var(--muted)" id="st-ua">--</div></div>
              <div class="tel-k"><div class="k">Plan B (2-Stop)</div><div class="v" id="st-tb">--</div><div style="font-size:10.5px;color:var(--muted)" id="st-ub">--</div></div>
            </div>
            <canvas id="cv-strat" class="lab-cv" height="175"></canvas>
          </div>

          <div class="lab-card">
            <h2>2-Car Undercut &amp; What-If (±1 Lap) <span class="lab-tag" id="uc-pl-tag">PIT LOSS</span></h2>
            <div class="st-form">
              <div><label>Gap Behind (s)</label><input type="number" id="uc-gap" step="0.1" min="0.2" max="5.0" value="1.6"></div>
              <div><label>Tyre Age</label><input type="number" id="uc-age" min="4" max="35" value="18"></div>
              <div><label>Exit Traffic</label><select id="uc-trf"><option value="0" selected>Clear (0s)</option><option value="1">Traffic (+1.15s)</option></select></div>
            </div>
            <div class="st-form">
              <div><label>Old Compound</label><select id="uc-old"><option value="SOFT" selected>Soft</option><option value="MEDIUM">Medium</option><option value="HARD">Hard</option></select></div>
              <div><label>New Compound</label><select id="uc-new"><option value="SOFT">Soft</option><option value="MEDIUM" selected>Medium</option><option value="HARD">Hard</option></select></div>
              <div><label>Pit Delta (s)</label><input type="number" id="uc-pit" step="0.1" min="-1.5" max="1.5" value="0.0"></div>
            </div>
            <div class="uc-verdict" id="uc-verdict">--</div>
            <div class="kpi-3">
              <div class="tel-k"><div class="k">Undercut Prob</div><div class="v" id="uc-prob">--</div></div>
              <div class="tel-k"><div class="k">Fresh Gain</div><div class="v" id="uc-gain">--</div></div>
              <div class="tel-k"><div class="k">Net Margin</div><div class="v" id="uc-mar">--</div></div>
            </div>
            <div class="exp-box">
              <span class="e-lbl">🔄 What-If Sensitivity (Plan A ±1 Lap)</span>
              <div id="wi-1">--</div>
              <div id="wi-2">--</div>
            </div>
          </div>
        </div>

        <!-- VIEW 5: METHOD & LIMITS -->
        <div class="lab-pane" id="pane-method">
          <div class="lab-card">
            <h2>Physics Method, Phase 0 Validation &amp; Limits <span class="lab-tag">TRANSPARENCY</span></h2>
            <ul class="meth-list">
              <li><strong>Quasi-Steady-State Point-Mass Solver:</strong> 320 uniform nodes extracted from real GPS tracks with geometric Menger curvature, load-sensitive tyre grip <code>μ(Fz)</code>, brake-balance lockup model, and friction-circle forward/backward passes.</li>
              <li><strong>Not CFD / Not Team Data:</strong> Uses one generic 2026 FIA reference car (768 kg, 400 kW ICE, 350 kW MGU-K, 8.5 MJ harvest cap). Does not simulate suspension transients, wind gusts, or team-proprietary aero maps.</li>
            </ul>
            <div class="table-wrap" style="margin-top:10px">
              <table data-no-enhance="1">
                <thead><tr><th>Circuit</th><th>Simulated</th><th>2026 Pole Ref</th><th>Error</th><th>Optimizer Wing</th></tr></thead>
                <tbody id="val-tbody"></tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      <!-- RIGHT COLUMN: PERSISTENT LIVE TELEMETRY PANEL -->
      <aside class="lab-card" aria-label="Persistent Live Telemetry Panel">
        <h2>Live Telemetry <span class="lab-tag" id="tel-clip-tag">OK</span></h2>

        <div class="tel-big">
          <div class="tel-spd"><div class="v" id="t-spd">0</div><div class="k">KM/H</div></div>
          <div class="tel-gear"><div class="v" id="t-gear">1</div><div class="k">GEAR</div></div>
        </div>

        <div class="bar-row">
          <div class="bar-hd"><span>RPM</span><span id="t-rpm">0</span></div>
          <div class="bar-trk"><div class="bar-fill" id="b-rpm" style="width:0%;background:var(--cyan)"></div></div>
        </div>
        <div class="bar-row">
          <div class="bar-hd"><span>THROTTLE</span><span id="t-thr">0%</span></div>
          <div class="bar-trk"><div class="bar-fill" id="b-thr" style="width:0%;background:var(--green)"></div></div>
        </div>
        <div class="bar-row">
          <div class="bar-hd"><span>BRAKE</span><span id="t-brk">0%</span></div>
          <div class="bar-trk"><div class="bar-fill" id="b-brk" style="width:0%;background:var(--f1-red)"></div></div>
        </div>
        <div class="bar-row">
          <div class="bar-hd"><span>BATTERY SoC</span><span id="t-soc">75%</span></div>
          <div class="bar-trk"><div class="bar-fill" id="b-soc" style="width:75%;background:var(--yellow)"></div></div>
        </div>

        <div class="tel-grid">
          <div class="tel-k"><div class="k">Sim Lap</div><div class="v" id="k-lap">--</div></div>
          <div class="tel-k"><div class="k">Delta Ref</div><div class="v" id="k-del">--</div></div>
          <div class="tel-k"><div class="k">Top Speed</div><div class="v" id="k-top">--</div></div>
          <div class="tel-k"><div class="k">Tyre Temp</div><div class="v" id="t-tt">--</div></div>
          <div class="tel-k"><div class="k">L/D Ratio</div><div class="v" id="k-ld">--</div></div>
          <div class="tel-k"><div class="k">Fuel / Age</div><div class="v" id="t-fa">--</div></div>
        </div>
        <div style="margin-top:9px;font-family:ui-monospace,monospace;font-size:11px;color:var(--muted);text-align:center" id="k-sec">S1 -- · S2 -- · S3 --</div>
      </aside>
    </div>
  </main>

  <!-- Comprehensive Help Popup Modal -->
  <div class="hlp-ov" id="lab-help-ov" role="dialog" aria-modal="true" aria-label="F1 Predict Lab Help Guide">
    <div class="hlp-box">
      <div class="hlp-hd">
        <h2>❓ Quick Guide — How to Use F1 Predict Lab</h2>
        <button type="button" class="hlp-x" id="hlp-close" aria-label="Close Help">×</button>
      </div>
      <div class="hlp-grid">
        <div class="hlp-card">
          <h3>🔧 1. Setup Panel (Left)</h3>
          <ul>
            <li><b>Front / Rear Wing:</b> More wing = faster corners, slower top speed (quadratic drag). Keep them balanced (~46% Front) to avoid understeer/oversteer loss.</li>
            <li><b>Ride Height:</b> Peaks near <b>20 mm</b>. Dropping below 17.5 mm triggers ground-effect plank stall.</li>
            <li><b>Brake Balance:</b> Optimal ~<b>56% Front</b>; extreme bias causes front lockup under heavy braking.</li>
            <li><b>Tyres, Wetness &amp; Fuel:</b> Softs are fastest but degrade earlier; Wet tarmac drastically cuts slick grip; +50 kg fuel costs ~1.0s/lap.</li>
          </ul>
        </div>
        <div class="hlp-card">
          <h3>🏁 2. Circuit Live &amp; Telemetry (Right)</h3>
          <ul>
            <li>Watch the car drive the real GPS racing line at simulated physical speed.</li>
            <li>Use <b>Play/Pause</b>, <b>1× / 2× / 4×</b> speed, and switch between <b>Top View</b> and <b>Chase Zoom</b>.</li>
            <li>The right panel updates live: <b>Speed, Gear (1–8), RPM, Throttle/Brake, Tyre Temp, Battery SoC</b> and <b>⚡ CLIPPING</b> alerts.</li>
            <li>Check <b>Where You Won &amp; Lost</b> at the bottom-left for an instant 3-line corner vs straight breakdown.</li>
          </ul>
        </div>
        <div class="hlp-card">
          <h3>🌬️ 3. Virtual Wind Tunnel</h3>
          <ul>
            <li>Toggle <b>2026 Corner Mode</b> (high downforce) vs <b>Straight Mode</b> (flat flaps, lower drag).</li>
            <li>Drag <b>Tunnel Wind Speed (80–350 km/h)</b> to inspect exact Downforce (kN), Drag (kN) and L/D ratio.</li>
            <li>The airflow animation is an educational diagram — <b>not CFD</b>.</li>
          </ul>
        </div>
        <div class="hlp-card">
          <h3>⚡ 4. 2026 Energy &amp; 🛞 Strategy</h3>
          <ul>
            <li><b>Energy Lab:</b> Test 350 kW MGU-K modes (Attack / Balanced / Harvest) and <b>Overtake Mode</b> (extends boost to 337 km/h to fight red Clipping zones).</li>
            <li><b>Strategy:</b> Compare 1-Stop vs 2-Stop race times (± uncertainty band), simulate a <b>2-Car Undercut</b>, and test <b>What-If ±1 Pit Lap</b>.</li>
          </ul>
        </div>
        <div class="hlp-card full">
          <h3>🚀 Pro Shortcuts</h3>
          <p>Click <b>▶ Guided Demo</b> for a hands-free 4-step tour · Click <b>⚡ Optimize</b> to let the physics solver find the best wing level for any of the 25 F1 circuits · Click <b>🔗 Share</b> to copy a reproducible URL with your exact setup!</p>
        </div>
      </div>
    </div>
  </div>

  <footer>
    <span>F1 Battle Radar · F1 Predict Lab v0.2 (2026 Physics Cockpit) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/telemetry/">⚡ Live Telemetry</a> · <a href="{BASE_URL}/games/">🎮 F1 Games</a> · <a href="{BASE_URL}/circuits/">🗺️ 3D Circuits</a></span>
  </footer>
</div>

<script src="./lab_engine.js?v=2"></script>
<script>
(function(){{
  const E = window.F1LabEngine;
  let DATA = null, CFG = null, TRACK = null, REF_RES = null, CUR_RES = null;
  let aeroMode = "corner", windKph = 250;
  let playing = true, playSpeed = 1, camMode = "top", playT = 0, lastTs = 0, flowPhase = 0;
  let demoTimer = null, demoActive = false;

  const state = {{
    track: "monza", fw: 22, rw: 18, rh: 20, brake_bal: 56, wetness: "dry",
    compound: "SOFT", tyre_age: 0, fuel_kg: 4, track_temp: 34,
    soc_init_pct: 75, mode: "balanced", overtake: false
  }};

  const isLight = () => document.documentElement.getAttribute("data-theme") === "light";
  const fmtLap = (s) => {{ const m = Math.floor(s / 60); const r = (s - m * 60).toFixed(3).padStart(6, "0"); return `${{m}}:${{r}}`; }};
  const fmtRace = (s) => {{ const h = Math.floor(s / 3600); const m = Math.floor((s % 3600) / 60); const sec = (s % 60).toFixed(1).padStart(4, "0"); return h ? `${{h}}h ${{String(m).padStart(2,"0")}}m ${{sec}}s` : `${{m}}m ${{sec}}s`; }};

  function setupCanvas(id, cssH) {{
    const cv = document.getElementById(id);
    if (!cv || cv.offsetParent === null) return null;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(240, cv.getBoundingClientRect().width || 500);
    const h = cssH;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {{
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + "px";
    }}
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    return {{ ctx, w, h }};
  }}

  function speedCol(kph, lt) {{
    const t = Math.max(0, Math.min(1, (kph - 80) / 255));
    if (t < 0.5) return lt ? `rgb(196,${{Math.round(24 + t*2*140)}},18)` : `rgb(225,${{Math.round(20 + t*2*194)}},0)`;
    const u = (t - 0.5) * 2;
    return lt ? `rgb(${{Math.round(196*(1-u)+11*u)}},${{Math.round(164*(1-u)+115*u)}},${{Math.round(18*(1-u)+105*u)}})` : `rgb(${{Math.round(225*(1-u))}},${{Math.round(214*(1-u)+210*u)}},${{Math.round(190*u)}})`;
  }}

  function curNodeIdx() {{
    if (!CUR_RES) return 0;
    const t = playT % CUR_RES.lap_s;
    const ct = CUR_RES.cum_t;
    let lo = 0, hi = ct.length - 1;
    while (lo < hi) {{
      const mid = (lo + hi + 1) >> 1;
      if (ct[mid] <= t) lo = mid; else hi = mid - 1;
    }}
    return lo;
  }}

  function drawCircuitMap(idx) {{
    const c = setupCanvas("cv-map", 300);
    if (!c || !CUR_RES) return;
    const {{ ctx, w, h }} = c, lt = isLight(), g = TRACK.geom;
    const pad = 26, sz = Math.min(w, h) - pad * 2;
    let ox = (w - sz) / 2, oy = (h - sz) / 2, sc = sz;

    if (camMode === "chase") {{
      sc = sz * 2.3;
      ox = w * 0.5 - g.x[idx] * sc;
      oy = h * 0.5 - g.y[idx] * sc;
    }}

    ctx.lineCap = "round"; ctx.lineJoin = "round";
    for (let i = 0; i < g.n; i++) {{
      const j = (i + 1) % g.n;
      ctx.beginPath();
      ctx.moveTo(ox + g.x[i] * sc, oy + g.y[i] * sc);
      ctx.lineTo(ox + g.x[j] * sc, oy + g.y[j] * sc);
      ctx.strokeStyle = speedCol(CUR_RES.v_kph[i], lt);
      ctx.lineWidth = camMode === "chase" ? 9 : 5.5;
      ctx.stroke();
    }}
    // Start/Finish marker
    ctx.beginPath(); ctx.arc(ox + g.x[0] * sc, oy + g.y[0] * sc, 5, 0, Math.PI * 2);
    ctx.fillStyle = lt ? "#1c1a16" : "#fff"; ctx.fill();

    // Animated Live Car Dot
    const cx = ox + g.x[idx] * sc, cy = oy + g.y[idx] * sc;
    ctx.beginPath(); ctx.arc(cx, cy, 12, 0, Math.PI * 2);
    ctx.fillStyle = lt ? "rgba(196,24,18,0.22)" : "rgba(225,6,0,0.28)"; ctx.fill();
    ctx.beginPath(); ctx.arc(cx, cy, 6.5, 0, Math.PI * 2);
    ctx.fillStyle = lt ? "#c41812" : "#e10600"; ctx.fill();
    ctx.strokeStyle = lt ? "#f5f0e5" : "#fff"; ctx.lineWidth = 2.2; ctx.stroke();

    ctx.font = "700 10.5px ui-monospace, monospace";
    ctx.fillStyle = lt ? "#585246" : "#9696b0";
    ctx.fillText(`${{TRACK.short}} · ${{Math.round(CUR_RES.v_kph[idx])}} km/h · G${{CUR_RES.gear[idx]}}`, 10, 16);
  }}

  function drawSpeedTrace(idx) {{
    const c = setupCanvas("cv-trace", 190);
    if (!c || !CUR_RES) return;
    const {{ ctx, w, h }} = c, lt = isLight(), n = TRACK.geom.n;
    const pL = 36, pR = 12, pT = 18, pB = 22, iw = w - pL - pR, ih = h - pT - pB;
    const gridC = lt ? "rgba(90,82,68,0.22)" : "rgba(120,120,160,0.16)";
    const txtC = lt ? "#585246" : "#9696b0";

    ctx.font = "10px ui-monospace, monospace";
    [100, 200, 300, 350].forEach(sp => {{
      const y = pT + ih * (1 - sp / 360);
      ctx.strokeStyle = gridC; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(pL, y); ctx.lineTo(w - pR, y); ctx.stroke();
      ctx.fillStyle = txtC; ctx.fillText(String(sp), 4, y + 3);
    }});

    if (REF_RES) {{
      ctx.save(); ctx.setLineDash([4, 4]);
      ctx.beginPath();
      for (let i = 0; i < n; i++) {{
        const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - REF_RES.v_kph[i] / 360);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }}
      ctx.strokeStyle = lt ? "rgba(88,82,70,0.5)" : "rgba(180,180,210,0.45)";
      ctx.lineWidth = 1.5; ctx.stroke(); ctx.restore();
    }}

    ctx.beginPath();
    for (let i = 0; i < n; i++) {{
      const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - CUR_RES.v_kph[i] / 360);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }}
    ctx.strokeStyle = lt ? "#c41812" : "#e10600"; ctx.lineWidth = 2.2; ctx.stroke();

    // Synced Playhead Line
    const px = pL + (idx / (n - 1)) * iw;
    ctx.strokeStyle = lt ? "#0b7369" : "#00d2be"; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(px, pT); ctx.lineTo(px, pT + ih); ctx.stroke();

    ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("— Current", pL + 4, 12);
    ctx.fillStyle = txtC; ctx.fillText("--- Reference", pL + 84, 12);
  }}

  function drawAero() {{
    if (!CFG) return;
    const isStr = aeroMode === "straight";
    const a = E.computeAero(CFG, state.fw, state.rw, state.rh, isStr);
    const vm = windKph / 3.6, q = 0.5 * CFG.air_density * vm * vm;
    document.getElementById("aero-mode-tag").textContent = isStr ? "STRAIGHT MODE" : "CORNER MODE";
    document.getElementById("v-wind").textContent = windKph + " km/h";
    document.getElementById("a-df").textContent = ((q * a.cl) / 1000).toFixed(2) + " kN";
    document.getElementById("a-dr").textContent = ((q * a.cd) / 1000).toFixed(2) + " kN";
    document.getElementById("a-ld").textContent = a.ld.toFixed(2);

    // Animated airflow streamlines (Educational, NOT CFD)
    const f = setupCanvas("cv-flow", 235);
    if (f) {{
      const {{ ctx, w, h }} = f, lt = isLight(), cy = h * 0.65;
      ctx.strokeStyle = lt ? "#8a8170" : "#3a3a52"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(16, cy + 32); ctx.lineTo(w - 16, cy + 32); ctx.stroke();

      const rhOff = (state.rh - 20) * 0.7;
      ctx.fillStyle = lt ? "#36322b" : "#d2d2e4";
      ctx.beginPath();
      ctx.moveTo(w*0.20, cy + 16 - rhOff); ctx.lineTo(w*0.38, cy + 2 - rhOff);
      ctx.lineTo(w*0.54, cy - 14 - rhOff); ctx.lineTo(w*0.72, cy - 4 - rhOff);
      ctx.lineTo(w*0.80, cy + 12 - rhOff); ctx.lineTo(w*0.20, cy + 22 - rhOff); ctx.closePath(); ctx.fill();

      [w*0.30, w*0.72].forEach(wx => {{
        ctx.beginPath(); ctx.arc(wx, cy + 17, 15, 0, Math.PI * 2);
        ctx.fillStyle = lt ? "#1c1a16" : "#0e0e14"; ctx.fill();
        ctx.strokeStyle = lt ? "#c41812" : "#e10600"; ctx.lineWidth = 2.8; ctx.stroke();
      }});

      const rwAng = isStr ? -0.08 : -0.18 - (state.rw / 100) * 0.45;
      ctx.save(); ctx.translate(w*0.80, cy - 12 - rhOff); ctx.rotate(rwAng);
      ctx.fillStyle = lt ? "#c41812" : "#e10600"; ctx.fillRect(-15, -3.5, 28, 6); ctx.restore();

      const lift = isStr ? 0.45 : (0.7 + state.rw / 130);
      ctx.save(); ctx.setLineDash([14, 10]); ctx.lineDashOffset = -flowPhase;
      for (let s = 0; s < 5; s++) {{
        const y0 = 36 + s * 24;
        ctx.beginPath(); ctx.moveTo(14, y0);
        ctx.bezierCurveTo(w*0.36, y0 + 7 * lift, w*0.66, y0 - 16 * lift, w - 14, y0 - (isStr ? 4 : 24 * lift));
        ctx.strokeStyle = s % 2 === 0 ? (lt ? "rgba(11,115,105,0.7)" : "rgba(0,210,190,0.65)") : (lt ? "rgba(196,24,18,0.5)" : "rgba(225,6,0,0.5)");
        ctx.lineWidth = 2; ctx.stroke();
      }}
      ctx.restore();
      ctx.font = "700 10.5px ui-monospace, monospace"; ctx.fillStyle = lt ? "#585246" : "#9696b0";
      ctx.fillText(`Wind ${{windKph}} km/h · FW ${{state.fw}}% · RW ${{state.rw}}% · ${{isStr ? "Straight Mode" : "Corner Mode"}}`, 12, 18);
    }}

    const c = setupCanvas("cv-aero", 175);
    if (c) {{
      const {{ ctx, w, h }} = c, lt = isLight();
      const pL = 40, pR = 12, pT = 16, pB = 22, iw = w - pL - pR, ih = h - pT - pB, maxKn = 32;
      const plot = (mult, col) => {{
        ctx.beginPath();
        for (let sp = 50; sp <= 350; sp += 10) {{
          const v = sp / 3.6, kn = (0.5 * CFG.air_density * v * v * mult) / 1000;
          const x = pL + ((sp - 50) / 300) * iw, y = pT + ih * (1 - Math.min(maxKn, kn) / maxKn);
          if (sp === 50) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }}
        ctx.strokeStyle = col; ctx.lineWidth = 2.4; ctx.stroke();
      }};
      plot(a.cl, lt ? "#0b7369" : "#00d2be");
      plot(a.cd, lt ? "#c41812" : "#e10600");
      const wx = pL + ((windKph - 50) / 300) * iw;
      ctx.strokeStyle = lt ? "#966400" : "#ffd600"; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(wx, pT); ctx.lineTo(wx, pT + ih); ctx.stroke();
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillStyle = lt ? "#0b7369" : "#00d2be"; ctx.fillText("— Downforce (kN)", pL + 4, 12);
      ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("— Drag (kN)", pL + 125, 12);
    }}
  }}

  function drawEnergy(idx) {{
    if (!CUR_RES) return;
    const clipCnt = CUR_RES.clip.reduce((a, b) => a + b, 0);
    document.getElementById("e-dep").textContent = CUR_RES.deploy_mj.toFixed(2) + " MJ";
    document.getElementById("e-harv").textContent = CUR_RES.harvest_mj.toFixed(2) + " MJ";
    document.getElementById("e-end").textContent = CUR_RES.soc_end_pct.toFixed(0) + "%";
    document.getElementById("e-clip").textContent = clipCnt + " pts";

    const c = setupCanvas("cv-energy", 300);
    if (!c) return;
    const {{ ctx, w, h }} = c, lt = isLight(), n = TRACK.geom.n;
    const pL = 36, pR = 14, pT = 20, pB = 22, iw = w - pL - pR, ih = h - pT - pB;

    for (let i = 0; i < n; i++) {{
      if (CUR_RES.clip[i]) {{
        ctx.fillStyle = lt ? "rgba(196,24,18,0.16)" : "rgba(225,6,0,0.2)";
        ctx.fillRect(pL + (i / n) * iw, pT, Math.max(2, iw / n + 1), ih);
      }}
    }}
    ctx.beginPath();
    for (let i = 0; i < n; i++) {{
      const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - CUR_RES.v_kph[i] / 360);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }}
    ctx.strokeStyle = lt ? "#1c1a16" : "#f3f3f8"; ctx.lineWidth = 2.1; ctx.stroke();

    ctx.beginPath();
    for (let i = 0; i < n; i++) {{
      const x = pL + (i / (n - 1)) * iw, y = pT + ih * (1 - CUR_RES.soc_trace[i] / 100);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }}
    ctx.strokeStyle = lt ? "#0a7f42" : "#00d26a"; ctx.lineWidth = 2.2; ctx.stroke();

    const px = pL + (idx / (n - 1)) * iw;
    ctx.strokeStyle = lt ? "#0b7369" : "#00d2be"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(px, pT); ctx.lineTo(px, pT + ih); ctx.stroke();

    ctx.font = "10px ui-monospace, monospace";
    ctx.fillStyle = lt ? "#1c1a16" : "#f3f3f8"; ctx.fillText("— Speed (km/h)", pL + 4, 13);
    ctx.fillStyle = lt ? "#0a7f42" : "#00d26a"; ctx.fillText("— Battery SoC (%)", pL + 110, 13);
    ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("■ Clipping", pL + 235, 13);
  }}

  function updateStrategy() {{
    if (!TRACK) return;
    const L = TRACK.laps;
    document.getElementById("st-laps-tag").textContent = `${{L}} LAPS · PIT ${{TRACK.pit_loss_s}}s`;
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

    const c = setupCanvas("cv-strat", 175);
    if (c) {{
      const {{ ctx, w, h }} = c, lt = isLight();
      const pL = 36, pR = 12, pT = 16, pB = 20, iw = w - pL - pR, ih = h - pT - pB;
      const all = [...rA.lap_times, ...rB.lap_times], mn = Math.min(...all) - 0.5, mx = Math.max(...all) + 0.5;
      const dl = (arr, col) => {{
        ctx.beginPath();
        arr.forEach((v, i) => {{
          const x = pL + (i / Math.max(1, arr.length - 1)) * iw, y = pT + ih * (1 - (v - mn) / Math.max(0.5, mx - mn));
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }});
        ctx.strokeStyle = col; ctx.lineWidth = 2.2; ctx.stroke();
      }};
      dl(rA.lap_times, lt ? "#c41812" : "#e10600");
      dl(rB.lap_times, lt ? "#0b7369" : "#00d2be");
      ctx.font = "10px ui-monospace, monospace";
      ctx.fillStyle = lt ? "#c41812" : "#ff6b66"; ctx.fillText("— Plan A (1-Stop)", pL + 4, 12);
      ctx.fillStyle = lt ? "#0b7369" : "#00d2be"; ctx.fillText("— Plan B (2-Stop)", pL + 125, 12);
    }}

    const uc = E.simulateUndercut(CFG, TRACK, {{
      gapS: Number(document.getElementById("uc-gap").value) || 1.6,
      tyreAge: Number(document.getElementById("uc-age").value) || 18,
      pitDeltaS: Number(document.getElementById("uc-pit").value) || 0,
      oldCompound: document.getElementById("uc-old").value,
      newCompound: document.getElementById("uc-new").value,
      traffic: document.getElementById("uc-trf").value === "1",
    }});
    const vEl = document.getElementById("uc-verdict");
    vEl.textContent = uc.verdict; vEl.className = "uc-verdict " + uc.tone;
    document.getElementById("uc-prob").textContent = uc.prob + "%";
    document.getElementById("uc-gain").textContent = "+" + uc.freshGain.toFixed(2) + "s";
    document.getElementById("uc-mar").textContent = (uc.margin >= 0 ? "+" : "") + uc.margin.toFixed(2) + "s";

    const rE = E.simulateRacePlan(CFG, TRACK, {{ stints: [{{ compound: planA.stints[0].compound, laps: Math.max(4, pa1 - 1) }}, {{ compound: planA.stints[1].compound, laps: L - Math.max(4, pa1 - 1) }}] }});
    const rL = E.simulateRacePlan(CFG, TRACK, {{ stints: [{{ compound: planA.stints[0].compound, laps: Math.min(L - 4, pa1 + 1) }}, {{ compound: planA.stints[1].compound, laps: L - Math.min(L - 4, pa1 + 1) }}] }});
    document.getElementById("wi-1").textContent = `Pit Lap ${{pa1 - 1}} (-1): ${{(rE.total_s - rA.total_s) >= 0 ? "+" : ""}}${{(rE.total_s - rA.total_s).toFixed(2)}}s`;
    document.getElementById("wi-2").textContent = `Pit Lap ${{pa1 + 1}} (+1): ${{(rL.total_s - rA.total_s) >= 0 ? "+" : ""}}${{(rL.total_s - rA.total_s).toFixed(2)}}s`;
  }}

  function updateLiveTelemetry(idx) {{
    if (!CUR_RES) return;
    const spd = Math.round(CUR_RES.v_kph[idx]);
    const g = CUR_RES.gear[idx], rpm = CUR_RES.rpm[idx];
    const thr = Math.round(CUR_RES.throttle[idx]), brk = Math.round(CUR_RES.brake[idx]);
    const soc = Math.round(CUR_RES.soc_trace[idx]), tt = Math.round(CUR_RES.tyre_temp[idx]);
    document.getElementById("t-spd").textContent = String(spd);
    document.getElementById("t-gear").textContent = String(g);
    document.getElementById("t-rpm").textContent = rpm.toLocaleString();
    document.getElementById("b-rpm").style.width = Math.min(100, (rpm / 12500) * 100) + "%";
    document.getElementById("t-thr").textContent = thr + "%";
    document.getElementById("b-thr").style.width = thr + "%";
    document.getElementById("t-brk").textContent = brk + "%";
    document.getElementById("b-brk").style.width = brk + "%";
    document.getElementById("t-soc").textContent = soc + "%";
    document.getElementById("b-soc").style.width = soc + "%";
    document.getElementById("t-tt").textContent = tt + "°C";
    const cl = document.getElementById("tel-clip-tag");
    if (CUR_RES.clip[idx]) {{ cl.textContent = "⚡ CLIPPING"; cl.style.color = "var(--f1-red)"; }}
    else {{ cl.textContent = state.overtake ? "OVERTAKE" : "LIVE"; cl.style.color = "var(--cyan)"; }}
  }}

  function runAll() {{
    if (!TRACK) return;
    CUR_RES = E.simulateLap(CFG, TRACK.geom, state, state);
    const d = CUR_RES.lap_s - REF_RES.lap_s;

    document.getElementById("v-fw").textContent = state.fw + "%";
    document.getElementById("v-rw").textContent = state.rw + "%";
    document.getElementById("v-rh").textContent = state.rh + " mm";
    document.getElementById("v-bb").textContent = state.brake_bal + "%";
    document.getElementById("v-comp").textContent = state.compound;
    document.getElementById("v-age").textContent = state.tyre_age + " laps";
    document.getElementById("v-wet").textContent = state.wetness.toUpperCase();
    document.getElementById("v-fuel").textContent = state.fuel_kg + " kg";
    document.getElementById("v-temp").textContent = state.track_temp + " °C";
    document.getElementById("v-soc").textContent = state.soc_init_pct + "%";
    document.getElementById("v-ot").textContent = state.overtake ? "ON" : "OFF";
    document.getElementById("bal-tag").textContent = `BAL ${{CUR_RES.aero_c.balPct.toFixed(1)}}%`;

    document.getElementById("k-lap").textContent = fmtLap(CUR_RES.lap_s);
    const delEl = document.getElementById("k-del");
    delEl.textContent = (d >= 0 ? "+" : "") + d.toFixed(3) + "s";
    delEl.className = "v " + (d < -0.005 ? "good" : d > 0.005 ? "bad" : "");
    document.getElementById("k-top").textContent = CUR_RES.top_kph.toFixed(0) + " km/h";
    document.getElementById("k-ld").textContent = CUR_RES.aero_c.ld.toFixed(2);
    document.getElementById("t-fa").textContent = `${{state.fuel_kg}}kg / ${{state.tyre_age}}L`;
    document.getElementById("k-sec").textContent = CUR_RES.sectors.map((x, i) => `S${{i+1}} ${{x.toFixed(2)}}`).join(" · ");

    const ex = E.explainDelta(REF_RES, CUR_RES);
    document.getElementById("exp-1").textContent = ex.line1;
    if (typeof evalLabChallenge === "function") evalLabChallenge();
    document.getElementById("exp-2").textContent = ex.line2;
    document.getElementById("exp-3").textContent = ex.line3;

    const idx = curNodeIdx();
    updateLiveTelemetry(idx);
    drawCircuitMap(idx);
    drawSpeedTrace(idx);
    drawAero();
    drawEnergy(idx);
  }}

  function setTab(name) {{
    document.querySelectorAll(".lab-tab").forEach(x => x.classList.toggle("on", x.dataset.tab === name));
    document.querySelectorAll(".lab-pane").forEach(p => p.classList.toggle("on", p.id === "pane-" + name));
    setTimeout(() => {{ runAll(); updateStrategy(); }}, 20);
  }}

  // Guided Demo (4-Step 60s Interactive Tour)
  function stopDemo() {{
    demoActive = false;
    if (demoTimer) {{ clearTimeout(demoTimer); demoTimer = null; }}
    document.getElementById("demo-bar").classList.remove("on");
    document.getElementById("btn-demo").classList.remove("on");
  }}
  function startDemo() {{
    stopDemo();
    demoActive = true;
    document.getElementById("demo-bar").classList.add("on");
    document.getElementById("btn-demo").classList.add("on");
    const steps = [
      () => {{
        document.getElementById("demo-step").textContent = "GUIDED DEMO · STEP 1/4 · SETUP TRADEOFF";
        document.getElementById("demo-txt").textContent = "Cranking Rear Wing from 18% → 72% on Monza: faster corners, but heavy straight-line drag costs net lap time!";
        loadTrack("monza", false); setTab("circuit");
        state.rw = 72; state.fw = 68; syncInputs(); runAll();
      }},
      () => {{
        document.getElementById("demo-step").textContent = "GUIDED DEMO · STEP 2/4 · 2026 ACTIVE AERO";
        document.getElementById("demo-txt").textContent = "Switching Virtual Wind Tunnel to Straight Mode: flaps flatten to shed ~22% drag at 320 km/h!";
        setTab("aero"); windKph = 320; document.getElementById("s-wind").value = 320;
        aeroMode = "straight";
        document.querySelectorAll("#aero-mode-grp .seg-b").forEach(b => b.classList.toggle("on", b.dataset.am === "straight"));
        drawAero();
      }},
      () => {{
        document.getElementById("demo-step").textContent = "GUIDED DEMO · STEP 3/4 · 2026 ENERGY & OVERTAKE";
        document.getElementById("demo-txt").textContent = "Activating 2026 Overtake Mode (337 km/h ramp): extends 350 kW MGU-K boost to fight end-of-straight clipping!";
        setTab("energy"); state.rw = 18; state.fw = 22; state.soc_init_pct = 85; state.mode = "attack"; state.overtake = true;
        syncInputs(); runAll();
      }},
      () => {{
        document.getElementById("demo-step").textContent = "GUIDED DEMO · STEP 4/4 · 2-CAR UNDERCUT";
        document.getElementById("demo-txt").textContent = "Testing a 1.3s gap Undercut on 20-lap worn Softs: fresh tyre pace overcomes warm-up cost to jump ahead!";
        setTab("strategy");
        document.getElementById("uc-gap").value = "1.3"; document.getElementById("uc-age").value = "20";
        updateStrategy();
      }},
    ];
    let si = 0;
    function nextStep() {{
      if (!demoActive) return;
      if (si >= steps.length) {{ stopDemo(); return; }}
      steps[si++]();
      demoTimer = setTimeout(nextStep, 9000);
    }}
    nextStep();
  }}

  function syncInputs() {{
    document.getElementById("s-fw").value = state.fw;
    document.getElementById("s-rw").value = state.rw;
    document.getElementById("s-rh").value = state.rh;
    document.getElementById("s-bb").value = state.brake_bal;
    document.getElementById("s-age").value = state.tyre_age;
    document.getElementById("s-fuel").value = state.fuel_kg;
    document.getElementById("s-temp").value = state.track_temp;
    document.getElementById("s-soc").value = state.soc_init_pct;
    document.querySelectorAll("#comp-grp .seg-b").forEach(b => b.classList.toggle("on", b.dataset.c === state.compound));
    document.querySelectorAll("#wet-grp .seg-b").forEach(b => b.classList.toggle("on", b.dataset.w === state.wetness));
    document.querySelectorAll("#emode-grp .seg-b").forEach(b => b.classList.toggle("on", b.dataset.em === state.mode));
    document.querySelectorAll("#ot-grp .seg-b").forEach(b => b.classList.toggle("on", (b.dataset.ot === "1") === state.overtake));
  }}

  function loadTrack(tid, keepSetup) {{
    TRACK = DATA.tracks.find(t => t.id === tid) || DATA.tracks[0];
    state.track = TRACK.id;
    document.getElementById("lab-track").value = TRACK.id;
    document.getElementById("trk-meta").textContent = `${{(TRACK.length_m/1000).toFixed(3)}} km · ${{TRACK.type}}`;
    if (!keepSetup) {{
      Object.assign(state, TRACK.default_setup, {{ brake_bal: 56, wetness: "dry" }});
      syncInputs();
    }}
    REF_RES = E.simulateLap(CFG, TRACK.geom, {{ ...TRACK.default_setup, brake_bal: 56, wetness: "dry" }}, {{ soc_init_pct: 75, mode: "balanced", overtake: false }});
    document.getElementById("pa-p1").value = Math.round(TRACK.laps * 0.42);
    document.getElementById("pb-p1").value = Math.round(TRACK.laps * 0.28);
    document.getElementById("pb-p2").value = Math.round(TRACK.laps * 0.64);
    playT = 0;
    runAll();
    updateStrategy();
  }}

  // 60fps animation loop (physics decoupled; UI telemetry updates smoothly)
  function tick(ts) {{
    if (!lastTs) lastTs = ts;
    const dt = Math.min(0.08, (ts - lastTs) / 1000);
    lastTs = ts;
    if (CUR_RES && playing) {{
      playT = (playT + dt * playSpeed) % CUR_RES.lap_s;
      const idx = curNodeIdx();
      updateLiveTelemetry(idx);
      drawCircuitMap(idx);
      drawSpeedTrace(idx);
      drawEnergy(idx);
    }}
    flowPhase = (flowPhase + dt * (windKph * 0.55)) % 48;
    if (document.getElementById("pane-aero").classList.contains("on")) drawAero();
    requestAnimationFrame(tick);
  }}

  // Wire controls
  [["s-fw","fw"],["s-rw","rw"],["s-rh","rh"],["s-bb","brake_bal"],["s-age","tyre_age"],["s-fuel","fuel_kg"],["s-temp","track_temp"],["s-soc","soc_init_pct"]].forEach(([id, k]) => {{
    document.getElementById(id).oninput = (e) => {{ stopDemo(); state[k] = Number(e.target.value); runAll(); }};
  }});
  document.getElementById("s-wind").oninput = (e) => {{ windKph = Number(e.target.value); drawAero(); }};
  document.querySelectorAll("#comp-grp .seg-b").forEach(b => b.onclick = () => {{ stopDemo(); state.compound = b.dataset.c; syncInputs(); runAll(); }});
  document.querySelectorAll("#wet-grp .seg-b").forEach(b => b.onclick = () => {{ stopDemo(); state.wetness = b.dataset.w; syncInputs(); runAll(); }});
  document.querySelectorAll("#emode-grp .seg-b").forEach(b => b.onclick = () => {{ stopDemo(); state.mode = b.dataset.em; syncInputs(); runAll(); }});
  document.querySelectorAll("#ot-grp .seg-b").forEach(b => b.onclick = () => {{ stopDemo(); state.overtake = b.dataset.ot === "1"; syncInputs(); runAll(); }});
  document.querySelectorAll("#aero-mode-grp .seg-b").forEach(b => b.onclick = () => {{
    aeroMode = b.dataset.am;
    document.querySelectorAll("#aero-mode-grp .seg-b").forEach(x => x.classList.toggle("on", x === b));
    drawAero();
  }});
  document.querySelectorAll(".lab-tab").forEach(t => t.onclick = () => setTab(t.dataset.tab));
  document.getElementById("p-play").onclick = (e) => {{
    playing = !playing;
    e.target.textContent = playing ? "⏸ Pause" : "▶ Play";
    e.target.classList.toggle("on", playing);
  }};
  document.querySelectorAll("[data-spd]").forEach(b => b.onclick = () => {{
    playSpeed = Number(b.dataset.spd);
    document.querySelectorAll("[data-spd]").forEach(x => x.classList.toggle("on", x === b));
  }});
  document.querySelectorAll("[data-cam]").forEach(b => b.onclick = () => {{
    camMode = b.dataset.cam;
    document.querySelectorAll("[data-cam]").forEach(x => x.classList.toggle("on", x === b));
  }});
  ["pa-c1","pa-p1","pa-c2","pb-c1","pb-p1","pb-c2","pb-p2","pb-c3","uc-gap","uc-age","uc-pit","uc-old","uc-new","uc-trf"].forEach(id => {{
    document.getElementById(id).oninput = updateStrategy;
  }});

  document.getElementById("lab-track").onchange = (e) => {{ stopDemo(); loadTrack(e.target.value, false); }};
  document.getElementById("btn-reset").onclick = () => {{ stopDemo(); loadTrack(state.track, false); }};
  document.getElementById("btn-demo").onclick = () => demoActive ? stopDemo() : startDemo();
  document.getElementById("btn-demo-stop").onclick = stopDemo;
  // Weekly Engineering Lab Challenges (integrated with F1Gamification XP & Share Cards)
  const LAB_CHALLENGES = [
    {{ id: "monza-speed", title: "Monza Temple of Speed", track: "monza", wetness: "dry", fuel: 4, age: 0, comp: "SOFT", deltaTarget: -0.25, minTop: 342, desc: "Beat baseline lap by -0.25s AND reach 342+ km/h top speed at Monza." }},
    {{ id: "hungary-quali", title: "Hungaroring Qualifying Master", track: "hungaroring", wetness: "dry", fuel: 4, age: 0, comp: "SOFT", deltaTarget: -0.20, balMin: 43, balMax: 50, desc: "Beat baseline lap by -0.20s at Hungaroring while keeping aero balance 43–50%." }},
    {{ id: "silverstone-wet", title: "Silverstone Wet-Weather Setup", track: "silverstone", wetness: "wet", fuel: 15, age: 4, comp: "SOFT", deltaTarget: -0.25, desc: "Switch to WET track conditions at Silverstone and beat baseline by -0.25s." }},
    {{ id: "baku-efficiency", title: "Baku Low-Drag Efficiency", track: "baku", wetness: "dry", fuel: 4, age: 0, comp: "SOFT", deltaTarget: -0.20, minTop: 336, desc: "Hit 336+ km/h down Baku's straight while beating baseline lap by -0.20s." }},
    {{ id: "spa-race-stint", title: "Spa Heavy-Fuel Race Pace", track: "spa", wetness: "dry", fuel: 85, age: 15, comp: "MEDIUM", deltaTarget: -0.15, desc: "Run 85 kg fuel & 15-lap Mediums at Spa and beat baseline lap by -0.15s." }},
    {{ id: "monaco-precision", title: "Monaco High-Downforce Precision", track: "monaco", wetness: "dry", fuel: 4, age: 0, comp: "SOFT", deltaTarget: -0.20, balMin: 43, balMax: 51, desc: "Maximize Monaco cornering to beat baseline by -0.20s with 43–51% aero balance." }},
  ];
  const CH_DONE_KEY = "f1lab_challenges_done_v1";
  const weekIdx = Math.floor(Date.now() / (7 * 86400000)) % LAB_CHALLENGES.length;
  let activeCh = LAB_CHALLENGES[weekIdx];
  let chUsedOpt = false;
  function loadChDone() {{ try {{ return JSON.parse(localStorage.getItem(CH_DONE_KEY) || "{{}}"); }} catch (e) {{ return {{}}; }} }}
  function saveChDone(o) {{ try {{ localStorage.setItem(CH_DONE_KEY, JSON.stringify(o)); }} catch (e) {{}} }}

  const chSel = document.getElementById("ch-sel");
  if (chSel) {{
    chSel.innerHTML = LAB_CHALLENGES.map((c, i) => `<option value="${{c.id}}" ${{i === weekIdx ? "selected" : ""}}>${{i === weekIdx ? "★ Weekly: " : ""}}${{c.title}}</option>`).join("");
    chSel.onchange = () => {{
      activeCh = LAB_CHALLENGES.find(c => c.id === chSel.value) || LAB_CHALLENGES[0];
      chUsedOpt = false;
      evalLabChallenge();
    }};
  }}
  const chLoadBtn = document.getElementById("btn-ch-load");
  if (chLoadBtn) chLoadBtn.onclick = () => {{
    stopDemo();
    chUsedOpt = false;
    state.wetness = activeCh.wetness;
    state.fuel_kg = activeCh.fuel;
    state.tyre_age = activeCh.age;
    state.compound = activeCh.comp;
    loadTrack(activeCh.track, false);
    state.wetness = activeCh.wetness;
    state.fuel_kg = activeCh.fuel;
    state.tyre_age = activeCh.age;
    state.compound = activeCh.comp;
    syncInputs();
    REF_RES = E.simulateLap(CFG, TRACK.geom, state, state);
    runAll();
  }};

  function evalLabChallenge() {{
    const bar = document.getElementById("ch-bar");
    if (!bar || !TRACK || !CUR_RES || !REF_RES) return;
    const ch = activeCh;
    const doneMap = loadChDone();
    document.getElementById("ch-title").textContent = `🏆 ${{ch.title.toUpperCase()}} (+150 XP)${{doneMap[ch.id] ? " · COMPLETED ✓" : ""}}`;
    document.getElementById("ch-desc").textContent = ch.desc;

    const delta = CUR_RES.lap_s - REF_RES.lap_s;
    const onTrack = state.track === ch.track && state.wetness === ch.wetness;
    const checks = [
      {{ lbl: `Track: ${{ch.track.toUpperCase()}} (${{ch.wetness.toUpperCase()}})`, ok: onTrack }},
      {{ lbl: `Delta ${{delta.toFixed(2)}}s / ${{ch.deltaTarget.toFixed(2)}}s`, ok: onTrack && delta <= ch.deltaTarget }},
    ];
    if (ch.minTop) checks.push({{ lbl: `Top ${{CUR_RES.top_kph.toFixed(0)}} / ${{ch.minTop}} km/h`, ok: onTrack && CUR_RES.top_kph >= ch.minTop }});
    if (ch.balMin) checks.push({{ lbl: `Bal ${{CUR_RES.aero_c.balPct.toFixed(1)}}% (${{ch.balMin}}–${{ch.balMax}}%)`, ok: onTrack && CUR_RES.aero_c.balPct >= ch.balMin && CUR_RES.aero_c.balPct <= ch.balMax }});

    document.getElementById("ch-chips").innerHTML = checks.map(c => `<span class="ch-chip ${{c.ok ? "ok" : ""}}">${{c.ok ? "✓" : "○"}} ${{c.lbl}}</span>`).join("");
    const allOk = checks.every(c => c.ok) && !chUsedOpt;
    bar.classList.toggle("won", allOk || Boolean(doneMap[ch.id]));
    const cardBtn = document.getElementById("btn-ch-card");
    if (cardBtn) cardBtn.style.display = (allOk || doneMap[ch.id]) ? "inline-flex" : "none";

    if (allOk && !doneMap[ch.id]) {{
      doneMap[ch.id] = {{ lap: fmtLap(CUR_RES.lap_s), delta: delta.toFixed(3), top: Math.round(CUR_RES.top_kph) }};
      saveChDone(doneMap);
      if (window.F1Gamification) {{
        window.F1Gamification.awardXP(150, {{ played: true, correct: true, strategy: true, telemetry: true, rain: ch.wetness === "wet" }});
        window.F1Gamification.showToast(`🏆 Lab Challenge Cleared: <b>${{ch.title}} (+150 XP)</b>`, "#00d26a");
      }}
    }}
  }}
  const chCardBtn = document.getElementById("btn-ch-card");
  if (chCardBtn) chCardBtn.onclick = () => {{
    if (!window.F1Gamification || !CUR_RES) return;
    window.F1Gamification.openShareCardModal({{
      gameTitle: activeCh.title,
      subtitle: "F1 PREDICT LAB CHALLENGE",
      scoreBig: fmtLap(CUR_RES.lap_s),
      rankLabel: `${{CUR_RES.top_kph.toFixed(0)}} KM/H · L/D ${{CUR_RES.aero_c.ld.toFixed(2)}}`,
      gridLines: [`FW ${{state.fw}}% · RW ${{state.rw}}% · RH ${{state.rh}}mm`, `✅ ENGINEERING TARGET CLEARED`],
      url: "https://f1predict.vafa.one/lab/",
    }});
  }};

  document.getElementById("btn-opt").onclick = () => {{
    if (!TRACK) return;
    stopDemo();
    chUsedOpt = true;
    const opt = E.optimizeSetup(CFG, TRACK.geom, state, state);
    state.fw = opt.fw; state.rw = opt.rw; state.rh = opt.rh; state.brake_bal = opt.brake_bal;
    syncInputs(); runAll();
  }};
  document.getElementById("btn-share").onclick = () => {{
    const q = new URLSearchParams({{
      track: state.track, fw: state.fw, rw: state.rw, rh: state.rh, bb: state.brake_bal, w: state.wetness,
      c: state.compound, age: state.tyre_age, fuel: state.fuel_kg, temp: state.track_temp,
      soc: state.soc_init_pct, em: state.mode, ot: state.overtake ? 1 : 0
    }});
    const url = `${{location.origin}}/lab/?${{q.toString()}}`;
    try {{ history.replaceState(null, "", `?${{q.toString()}}`); }} catch (e) {{}}
    navigator.clipboard?.writeText(url).then(() => {{
      const b = document.getElementById("btn-share");
      b.textContent = "✅ Copied!"; setTimeout(() => b.textContent = "🔗 Share", 1500);
    }});
  }};
  const mobCp = document.getElementById("mob-copy-url");
  if (mobCp) mobCp.onclick = () => {{
    navigator.clipboard?.writeText(location.href).then(() => {{ mobCp.textContent = "✅ Copied!"; setTimeout(() => mobCp.textContent = "📋 Copy Lab Link", 1500); }});
  }};

  // Help Modal wiring
  const hlpOv = document.getElementById("lab-help-ov");
  const openHelp = () => hlpOv.classList.add("open");
  const closeHelp = () => hlpOv.classList.remove("open");
  document.getElementById("btn-help").onclick = openHelp;
  document.getElementById("hlp-close").onclick = closeHelp;
  hlpOv.onclick = (e) => {{ if (e.target === hlpOv) closeHelp(); }};
  window.addEventListener("keydown", (e) => {{ if (e.key === "Escape") closeHelp(); }});

  window.addEventListener("f1-theme-change", () => {{ runAll(); updateStrategy(); }});
  window.addEventListener("resize", () => {{ runAll(); updateStrategy(); }});

  fetch("./lab_data.json").then(r => r.json()).then(d => {{
    DATA = d; CFG = d.config;
    document.getElementById("lab-track").innerHTML = d.tracks.map(t => `<option value="${{t.id}}">${{t.country}} ${{t.short}}</option>`).join("");
    document.getElementById("val-tbody").innerHTML = d.validation.slice(0, 8).map(v => {{
      return `<tr><td><b>${{v.track}}</b></td><td class="mono">${{fmtLap(v.sim_s)}}</td><td class="mono">${{fmtLap(v.ref_s)}}</td><td class="mono ${{v.err_pct <= 2.5 ? "good" : "mid"}}">${{v.err_pct.toFixed(2)}}%</td><td class="mono">${{v.top_kph}} km/h</td></tr>`;
    }}).join("");

    const q = new URLSearchParams(location.search);
    const hasQ = q.has("fw") || q.has("rw") || q.has("soc");
    if (q.has("fw")) state.fw = Number(q.get("fw"));
    if (q.has("rw")) state.rw = Number(q.get("rw"));
    if (q.has("rh")) state.rh = Number(q.get("rh"));
    if (q.has("bb")) state.brake_bal = Number(q.get("bb"));
    if (q.has("w")) state.wetness = q.get("w");
    if (q.has("c")) state.compound = q.get("c");
    if (q.has("age")) state.tyre_age = Number(q.get("age"));
    if (q.has("fuel")) state.fuel_kg = Number(q.get("fuel"));
    if (q.has("temp")) state.track_temp = Number(q.get("temp"));
    if (q.has("soc")) state.soc_init_pct = Number(q.get("soc"));
    if (q.has("em")) state.mode = q.get("em");
    if (q.has("ot")) state.overtake = q.get("ot") === "1";
    syncInputs();
    loadTrack(q.get("track") || "monza", hasQ);
    if (q.get("tab")) setTab(q.get("tab"));
    requestAnimationFrame(tick);
  }});
}})();
</script>
{CF_BEACON}
<script src="../games/paddock-gamification.js"></script>
</body>
</html>
"""
    with open("docs/lab/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print("Generated F1 Predict Lab v0.2 at docs/lab/index.html")


if __name__ == "__main__":
    main()
