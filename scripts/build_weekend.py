#!/usr/bin/env python3
"""Generate the dedicated Grand Prix Race Weekend Hub under docs/weekend/index.html.
Features live countdown to the next 2027 Grand Prix (plus round switcher for all 24 races)
and the 3-stage Before / During / After weekend experience.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar
from build_calendar import CALENDAR_2027


def main():
    os.makedirs("docs/weekend", exist_ok=True)
    schedule = [
        {
            "r": ev["r"],
            "gp": ev["gp"],
            "circuit": ev["circuit"],
            "flag": ev["flag"],
            "slug": ev["cid"].replace("_", "-"),
            "date": ev.get("date", "2027-03-14"),
            "dates": ev.get("dates", ""),
            "sprint": bool(ev.get("sprint")),
        }
        for ev in CALENDAR_2027
    ]
    schedule_json = json.dumps(schedule, ensure_ascii=False)

    title = "F1 Race Weekend Hub · Live Next Grand Prix Countdown & Guide · F1 Battle Radar"
    desc = (
        "Your Formula 1 Race Weekend Hub: live countdown to the next Grand Prix, pre-race predictions "
        "& setup challenges, live Battle Radar telemetry, strategy tools, and post-race analysis."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/weekend/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/weekend/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebPage","name":title,"url":f"{BASE_URL}/weekend/","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 18px;font-size:14px;max-width:820px}}
    .rwh-hero{{background:linear-gradient(135deg,rgba(225,6,0,.13),rgba(0,210,190,.09)),var(--surface);border:1px solid var(--border-hi);border-left:4px solid var(--f1-red);border-radius:12px;padding:22px 24px;margin-bottom:20px}}
    .rwh-top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px;margin-bottom:16px}}
    .rwh-kicker{{font-family:ui-monospace,monospace;font-size:11px;font-weight:900;letter-spacing:.9px;color:var(--cyan);text-transform:uppercase}}
    .rwh-title{{margin:4px 0 0;font-size:26px;font-weight:900}}
    .rwh-timer{{display:flex;gap:8px;align-items:center;font-family:ui-monospace,monospace}}
    .rwh-tcell{{background:var(--input-bg);border:1px solid var(--border-hi);border-radius:8px;padding:8px 12px;text-align:center;min-width:60px}}
    .rwh-tcell b{{display:block;font-size:20px;color:#fff}}
    .rwh-tcell span{{font-size:9.5px;color:var(--cyan);letter-spacing:.8px}}
    .rwh-sel-row{{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding-top:12px;border-top:1px solid var(--border)}}
    .rwh-sel{{background:var(--input-bg);color:var(--text);border:1px solid var(--border-hi);border-radius:7px;padding:8px 12px;font-size:13px;font-weight:700;cursor:pointer;min-width:260px}}
    .rwh-stages{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:24px}}
    @media(max-width:860px){{.rwh-stages{{grid-template-columns:1fr}}}}
    .rwh-stage{{background:var(--surface);border:1px solid var(--border);border-top:3px solid var(--cyan);border-radius:11px;padding:18px;display:flex;flex-direction:column;gap:10px}}
    .rwh-stage.s1{{border-top-color:var(--yellow)}}
    .rwh-stage.s2{{border-top-color:var(--f1-red)}}
    .rwh-stage.s3{{border-top-color:var(--green)}}
    .rwh-stage h2{{margin:0;font-size:15px;text-transform:uppercase;letter-spacing:.6px}}
    .rwh-stage p{{margin:0;font-size:13.5px;color:var(--text-soft);flex:1}}
    .rwh-links{{display:flex;flex-wrap:wrap;gap:7px;padding-top:8px;border-top:1px solid var(--border)}}
    .ql{{background:var(--surface-hi);border:1px solid var(--border);color:var(--text-soft);padding:6px 11px;border-radius:6px;font-size:12px;font-weight:700;text-decoration:none}}
    .ql:hover{{border-color:var(--cyan);color:#fff;text-decoration:none}}
    .ql.go{{background:rgba(225,6,0,.18);border-color:rgba(225,6,0,.55);color:#fff}}
    footer{{margin-top:32px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("calendar")}

  <h1>🏁 Grand Prix Race Weekend Hub</h1>
  <p class="lead">Everything you need before, during, and after a Formula 1 Grand Prix weekend — live countdown, predictions, 3D circuit guide, setup challenge, live Battle Radar, and post-race strategy replays.</p>

  <section class="rwh-hero" aria-label="Next Grand Prix Countdown">
    <div class="rwh-top">
      <div>
        <div class="rwh-kicker" id="rwh-kicker">🏁 NEXT GRAND PRIX</div>
        <h2 class="rwh-title" id="rwh-title">🇧🇭 2027 Bahrain Grand Prix · Sakhir</h2>
      </div>
      <div class="rwh-timer">
        <div class="rwh-tcell"><b id="rwh-d">--</b><span>DAYS</span></div>
        <div class="rwh-tcell"><b id="rwh-h">--</b><span>HRS</span></div>
        <div class="rwh-tcell"><b id="rwh-m">--</b><span>MIN</span></div>
        <div class="rwh-tcell"><b id="rwh-s">--</b><span>SEC</span></div>
      </div>
    </div>
    <div class="rwh-sel-row">
      <label for="rwh-sel" style="font-size:12px;font-weight:800;color:var(--muted);text-transform:uppercase">Preview Any 2027 Round:</label>
      <select id="rwh-sel" class="rwh-sel"></select>
      <a class="ql" href="/calendar/">📅 Full 2027 Schedule &amp; .ics</a>
    </div>
  </section>

  <section class="rwh-stages">
    <article class="rwh-stage s1">
      <h2>1 · Before the Race</h2>
      <p>Lock your weekend podium &amp; league picks, dial in a 2026/27 setup for this circuit in Predict Lab, explore elevation &amp; braking zones in 3D, and play today's Daily Challenge.</p>
      <div class="rwh-links">
        <a class="ql go" href="/predict/">🔮 Lock Predictions</a>
        <a class="ql" id="rwh-lab" href="/lab/?track=bahrain">🧪 Setup Challenge</a>
        <a class="ql" id="rwh-cir" href="/circuits/bahrain/">🗺️ 3D Circuit Guide</a>
        <a class="ql" href="/games/daily/">📅 Daily Challenge</a>
      </div>
    </article>

    <article class="rwh-stage s2">
      <h2>2 · During the Weekend</h2>
      <p>Track live overtake probabilities, pit-window undercut/overcut deltas, tyre degradation cliffs, and FIA stewarding rules as sessions unfold.</p>
      <div class="rwh-links">
        <a class="ql go" href="/telemetry/">⚡ Live Battle Radar</a>
        <a class="ql" href="/strategy/">🧠 Strategy Calculator</a>
        <a class="ql" href="/games/steward/">⚖️ Steward Verdict</a>
        <a class="ql" href="/games/radio/">📻 Team Radio Quiz</a>
      </div>
    </article>

    <article class="rwh-stage s3">
      <h2>3 · After the Flag</h2>
      <p>Score your Friend Prediction League, review championship standings, replay decisive pit-wall moments in Rewrite F1 History, and diagnose real telemetry traces.</p>
      <div class="rwh-links">
        <a class="ql go" href="/races/">🏁 Race Archive</a>
        <a class="ql" href="/standings/">🏆 Standings</a>
        <a class="ql" href="/games/rewrite/">⏳ Rewrite History</a>
        <a class="ql" href="/games/telemetry/">📈 Telemetry Detective</a>
      </div>
    </article>
  </section>

  <footer>
    <span>F1 Battle Radar · Race Weekend Hub · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/">🏠 Home</a> · <a href="{BASE_URL}/career/">🎧 Engineer Career</a> · <a href="{BASE_URL}/academy/">🎓 F1 Academy</a> · <a href="{BASE_URL}/games/">🎮 38 Games</a></span>
  </footer>
</div>
<script>
(function(){{
  const SCHEDULE = {schedule_json};
  const nowMs = Date.now();
  let curIdx = SCHEDULE.findIndex(ev => Date.parse(ev.date + 'T15:00:00Z') > nowMs - 86400000);
  if (curIdx < 0) curIdx = 0;

  const sel = document.getElementById('rwh-sel');
  sel.innerHTML = SCHEDULE.map((ev, i) => `<option value="${{i}}" ${{i === curIdx ? 'selected' : ''}}>R${{String(ev.r).padStart(2,'0')}} · ${{ev.flag}} ${{ev.gp}} (${{ev.dates || ev.date}})</option>`).join('');

  let targetMs = Date.parse(SCHEDULE[curIdx].date + 'T15:00:00Z');
  function applyRound(idx) {{
    curIdx = idx;
    const ev = SCHEDULE[idx];
    targetMs = Date.parse(ev.date + 'T15:00:00Z');
    document.getElementById('rwh-title').textContent = `${{ev.flag}} 2027 R${{String(ev.r).padStart(2,'0')}} · ${{ev.gp}} (${{ev.circuit}})`;
    document.getElementById('rwh-kicker').textContent = `🏁 RACE WEEKEND HUB · ${{ev.sprint ? 'SPRINT WEEKEND · ' : ''}}${{ev.dates || ev.date}}`;
    document.getElementById('rwh-lab').href = `/lab/?track=${{ev.slug}}`;
    document.getElementById('rwh-cir').href = `/circuits/${{ev.slug}}/`;
    tick();
  }}

  function tick() {{
    const d = Math.max(0, Math.floor((targetMs - Date.now()) / 1000));
    document.getElementById('rwh-d').textContent = String(Math.floor(d / 86400)).padStart(2, '0');
    document.getElementById('rwh-h').textContent = String(Math.floor((d % 86400) / 3600)).padStart(2, '0');
    document.getElementById('rwh-m').textContent = String(Math.floor((d % 3600) / 60)).padStart(2, '0');
    document.getElementById('rwh-s').textContent = String(d % 60).padStart(2, '0');
  }}

  sel.onchange = () => applyRound(Number(sel.value));
  applyRound(curIdx);
  setInterval(tick, 1000);
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/weekend/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/weekend/index.html ({len(schedule)} rounds).")


if __name__ == "__main__":
    main()
