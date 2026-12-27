#!/usr/bin/env python3
"""Generate 'On This Day in F1 History' sub-page under docs/on-this-day/index.html.
Reads existing docs/on_this_day.json (all 1950-2026 Grands Prix & F1 driver birthdays).
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar


def main():
    os.makedirs("docs/on-this-day", exist_ok=True)
    title = "On This Day in F1 History (1950–2026) · Races & Driver Birthdays · F1 Battle Radar"
    desc = "Explore every Formula 1 Grand Prix raced and every F1 driver born on any calendar date from 1950 to 2026 — interactive daily F1 history archive."

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/on-this-day/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/on-this-day/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebPage","name":title,"url":f"{BASE_URL}/on-this-day/","description":desc}, separators=(",", ":"))}</script>
  <style>
    /* Mobile-First & Theme-Aware Styles */
    h1{{margin:0 0 6px;font-size:22px;line-height:1.22}}
    .lead{{color:var(--muted);margin:0 0 14px;font-size:13.5px;line-height:1.5}}

    .otd-chips{{
      display:flex;flex-wrap:nowrap;gap:8px;margin:0 -12px 14px;padding:2px 12px 6px;
      overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none;
    }}
    .otd-chips::-webkit-scrollbar{{display:none}}
    .otd-pre{{
      flex:0 0 auto;background:var(--surface);border:1px solid var(--border);color:var(--text);
      padding:8px 13px;border-radius:99px;font-size:12.5px;font-weight:700;cursor:pointer;
      white-space:nowrap;min-height:38px;transition:border-color .15s,background .15s;
    }}
    .otd-pre:hover,.otd-pre.on{{border-color:var(--f1-red);background:rgba(225,6,0,.14)}}

    .otd-bar{{
      display:flex;flex-wrap:wrap;align-items:center;gap:8px;
      background:var(--surface);border:1px solid var(--border);border-radius:12px;
      padding:12px;margin-bottom:14px;
    }}
    .otd-nav-grp{{display:flex;align-items:center;gap:6px;flex:1 1 220px}}
    .otd-sel{{
      flex:1;background:var(--bg);color:var(--text);border:1.5px solid var(--border);
      border-radius:8px;padding:9px 10px;font-size:15px;font-weight:700;min-height:44px;
    }}
    .otd-btn{{
      background:var(--surface-hi);border:1px solid var(--border);color:var(--text);
      padding:9px 12px;border-radius:8px;font-size:13px;font-weight:800;cursor:pointer;
      min-height:44px;white-space:nowrap;transition:border-color .15s,background .15s;
    }}
    .otd-btn:hover{{border-color:var(--cyan)}}
    .otd-btn.red{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .otd-btn.red:hover{{filter:brightness(1.08)}}
    .otd-act-grp{{display:flex;flex-wrap:wrap;gap:6px;width:100%}}
    .otd-act-grp .otd-btn{{flex:1}}

    .kpis{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-bottom:16px}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:11px 12px}}
    .kpi .k{{font-size:10.5px;font-weight:800;text-transform:uppercase;letter-spacing:.6px;color:var(--muted);font-family:ui-monospace,monospace}}
    .kpi .v{{font-size:22px;font-weight:900;color:var(--text);margin-top:2px}}

    .otd-sec-h{{
      display:flex;align-items:center;justify-content:space-between;gap:8px;
      margin:18px 0 10px;font-size:17px;font-weight:900;border-left:3px solid var(--f1-red);padding-left:10px;
    }}
    .otd-grid{{display:grid;grid-template-columns:1fr;gap:10px}}
    .otd-card{{
      background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--f1-red);
      border-radius:10px;padding:13px 14px;display:flex;flex-direction:column;gap:6px;
      transition:transform .14s,border-color .14s;
    }}
    .otd-card.bday{{border-left-color:var(--yellow)}}
    .otd-card:hover{{transform:translateY(-2px);border-color:var(--cyan)}}
    .otd-c-top{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
    .otd-yr{{
      font-family:ui-monospace,monospace;font-size:11.5px;font-weight:900;
      padding:3px 8px;border-radius:99px;background:rgba(225,6,0,.14);color:var(--f1-red);
    }}
    .otd-card.bday .otd-yr{{background:rgba(255,214,0,.16);color:#c28a00}}
    .otd-c-title{{font-size:15.5px;font-weight:900;color:var(--text);text-decoration:none}}
    .otd-c-title:hover{{color:var(--cyan)}}
    .otd-c-meta{{font-size:12.5px;color:var(--muted);display:flex;flex-wrap:wrap;align-items:center;gap:8px}}
    .otd-c-meta a{{font-weight:700}}
    .otd-empty{{
      background:var(--surface);border:1px dashed var(--border);border-radius:10px;
      padding:18px;text-align:center;color:var(--muted);font-size:13.5px;
    }}

    @media(min-width:720px){{
      h1{{font-size:28px}}
      .lead{{font-size:14px}}
      .otd-chips{{flex-wrap:wrap;margin:0 0 16px;padding:0;overflow:visible}}
      .otd-act-grp{{width:auto}}
      .otd-act-grp .otd-btn{{flex:0 0 auto}}
      .otd-grid{{grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}
    }}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("on-this-day")}

  <h1 id="otd-h1">📅 On This Day in F1 History</h1>
  <p class="lead">Browse every official Formula 1 Grand Prix raced and every F1 driver born on any date of the year from 1950 to 2026.</p>

  <div class="otd-chips">
    <button type="button" class="otd-pre" data-d="05-13">🏁 May 13 · 1st GP (1950)</button>
    <button type="button" class="otd-pre" data-d="03-21">🇧🇷 Mar 21 · Ayrton Senna</button>
    <button type="button" class="otd-pre" data-d="12-12">🔥 Dec 12 · Abu Dhabi 2021</button>
    <button type="button" class="otd-pre" data-d="09-30">🦁 Sep 30 · Max Verstappen</button>
    <button type="button" class="otd-pre" data-d="01-07">🇬🇧 Jan 7 · Lewis Hamilton</button>
    <button type="button" class="otd-pre" data-d="01-03">👑 Jan 3 · Michael Schumacher</button>
    <button type="button" class="otd-pre" data-d="07-29">🇪🇸 Jul 29 · Fernando Alonso</button>
  </div>

  <section class="otd-bar">
    <div class="otd-nav-grp">
      <button type="button" class="otd-btn" id="otd-prev" aria-label="Previous Day">←</button>
      <select class="otd-sel" id="otd-m" aria-label="Month"></select>
      <select class="otd-sel" id="otd-d" aria-label="Day"></select>
      <button type="button" class="otd-btn" id="otd-next" aria-label="Next Day">→</button>
    </div>
    <div class="otd-act-grp">
      <button type="button" class="otd-btn" id="otd-today">📅 Today</button>
      <button type="button" class="otd-btn red" id="otd-rand">🎲 Random Historic Day</button>
    </div>
  </section>

  <section class="kpis">
    <div class="kpi"><div class="k">Races on Date</div><div class="v" id="k-races">–</div></div>
    <div class="kpi"><div class="k">Driver Birthdays</div><div class="v" id="k-bdays">–</div></div>
    <div class="kpi"><div class="k">World Champions</div><div class="v" id="k-wdc">–</div></div>
  </section>

  <div class="otd-sec-h">🏁 Grands Prix Raced on <span id="lbl-r-date">This Day</span></div>
  <section class="otd-grid" id="otd-races"><div class="otd-empty">Loading F1 race history...</div></section>

  <div class="otd-sec-h">🎂 F1 Driver Birthdays on <span id="lbl-b-date">This Day</span></div>
  <section class="otd-grid" id="otd-bdays"><div class="otd-empty">Loading driver birthdays...</div></section>

  <footer>
    <span>F1 Battle Radar · On This Day in F1 History (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/races/">🏁 Races Archive</a> · <a href="{BASE_URL}/drivers/">🏎️ Drivers Wiki</a> · <a href="{BASE_URL}/games/">🎮 {GAME_COUNT} F1 Games</a></span>
  </footer>
</div>
<script>
(function(){{
  const MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const DAYS_IN_M = [31,29,31,30,31,30,31,31,30,31,30,31];
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  const mSel = document.getElementById('otd-m');
  const dSel = document.getElementById('otd-d');
  let OTD = null, curM = 1, curD = 1;

  MONTHS.forEach((name, i) => {{
    const o = document.createElement('option');
    o.value = String(i + 1);
    o.textContent = name;
    mSel.appendChild(o);
  }});

  function fillDays(m, keepD) {{
    const max = DAYS_IN_M[m - 1];
    dSel.innerHTML = '';
    for (let i = 1; i <= max; i++) {{
      const o = document.createElement('option');
      o.value = String(i);
      o.textContent = String(i);
      dSel.appendChild(o);
    }}
    dSel.value = String(Math.min(keepD, max));
  }}

  function render(m, d, pushUrl) {{
    curM = m; curD = d;
    mSel.value = String(m);
    fillDays(m, d);
    const key = `${{String(m).padStart(2,'0')}}-${{String(d).padStart(2,'0')}}`;
    const dateLabel = `${{MONTHS[m - 1]}} ${{d}}`;
    document.getElementById('otd-h1').textContent = `📅 On This Day in F1 History — ${{dateLabel}}`;
    document.getElementById('lbl-r-date').textContent = dateLabel;
    document.getElementById('lbl-b-date').textContent = dateLabel;
    document.querySelectorAll('.otd-pre').forEach(b => b.classList.toggle('on', b.dataset.d === key));
    if (pushUrl) {{
      try {{ history.replaceState(null, '', `?date=${{key}}`); }} catch (e) {{}}
    }}
    if (!OTD) return;
    const rec = OTD[key] || {{ r: [], b: [] }};
    const races = rec.r || [];
    const bdays = rec.b || [];
    const wdcs = bdays.filter(x => (x[4] || 0) > 0).length;

    document.getElementById('k-races').textContent = String(races.length);
    document.getElementById('k-bdays').textContent = String(bdays.length);
    document.getElementById('k-wdc').textContent = String(wdcs);

    const rEl = document.getElementById('otd-races');
    rEl.innerHTML = races.length ? races.map(([yr, rd, gp, wid, wn]) => {{
      const gpUrl = `/races/gp/${{yr}}-r${{String(rd).padStart(2,'0')}}/`;
      return `<article class="otd-card">
        <div class="otd-c-top">
          <span class="otd-yr">${{yr}} · Round ${{rd}}</span>
          <a href="${{gpUrl}}" style="font-size:12px;font-weight:800">Full Report →</a>
        </div>
        <a class="otd-c-title" href="${{gpUrl}}">🏁 ${{yr}} ${{esc(gp)}}</a>
        <div class="otd-c-meta">${{wn ? `🏆 Winner: <a href="/drivers/${{esc(wid)}}/">${{esc(wn)}}</a>` : 'Official World Championship Grand Prix'}}</div>
      </article>`;
    }}).join('') : '<div class="otd-empty">No official World Championship Grands Prix were held on this date. Try <b>Random Historic Day</b>!</div>';

    const bEl = document.getElementById('otd-bdays');
    bEl.innerHTML = bdays.length ? bdays.map(([did, dn, by, w, wdc]) => {{
      const badges = [];
      if (wdc) badges.push(`🏆 ${{wdc}}× World Champion`);
      if (w) badges.push(`🥇 ${{w}} GP Win${{w > 1 ? 's' : ''}}`);
      if (!badges.length) badges.push('Formula 1 Driver');
      return `<article class="otd-card bday">
        <div class="otd-c-top">
          <span class="otd-yr">Born ${{by}}</span>
          <a href="/drivers/${{esc(did)}}/" style="font-size:12px;font-weight:800">Driver Profile →</a>
        </div>
        <a class="otd-c-title" href="/drivers/${{esc(did)}}/">🎂 ${{esc(dn)}}</a>
        <div class="otd-c-meta">${{badges.join(' · ')}}</div>
      </article>`;
    }}).join('') : '<div class="otd-empty">No Formula 1 World Championship drivers were born on this date.</div>';
  }}

  function stepDay(delta) {{
    const dt = new Date(2024, curM - 1, curD + delta);
    render(dt.getMonth() + 1, dt.getDate(), true);
  }}

  mSel.onchange = () => render(Number(mSel.value), Number(dSel.value), true);
  dSel.onchange = () => render(Number(mSel.value), Number(dSel.value), true);
  document.getElementById('otd-prev').onclick = () => stepDay(-1);
  document.getElementById('otd-next').onclick = () => stepDay(1);
  document.getElementById('otd-today').onclick = () => {{
    const n = new Date();
    render(n.getMonth() + 1, n.getDate(), true);
  }};
  document.getElementById('otd-rand').onclick = () => {{
    if (!OTD) return;
    const ks = Object.keys(OTD).filter(k => (OTD[k].r || []).length > 0);
    const pick = ks[Math.floor(Math.random() * ks.length)];
    const [m, d] = pick.split('-').map(Number);
    render(m, d, true);
  }};
  document.querySelectorAll('.otd-pre').forEach(b => b.onclick = () => {{
    const [m, d] = b.dataset.d.split('-').map(Number);
    render(m, d, true);
  }});

  fetch('/on_this_day.json').then(r => r.json()).then(d => {{
    OTD = d;
    const q = new URLSearchParams(location.search).get('date');
    if (q && /^\d{{2}}-\d{{2}}$/.test(q)) {{
      const [m, day] = q.split('-').map(Number);
      if (m >= 1 && m <= 12 && day >= 1 && day <= DAYS_IN_M[m - 1]) {{
        render(m, day, false);
        return;
      }}
    }}
    const now = new Date();
    render(now.getMonth() + 1, now.getDate(), false);
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/on-this-day/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print("Generated docs/on-this-day/index.html")


if __name__ == "__main__":
    main()
