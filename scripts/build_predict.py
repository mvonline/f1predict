#!/usr/bin/env python3
"""Generate the 2027 F1 Race Weekend Predictor under docs/predict/index.html.
Lets fans pick P1, P2, P3, Pole Position, Fastest Lap, and Safety Car for every 2027 Grand Prix,
saves picks locally, and generates a 1-click shareable prediction card.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar
from build_calendar import CALENDAR_2027

F1DB = "data/f1db"


def main():
    os.makedirs("docs/predict", exist_ok=True)
    # Active 2026 grid drivers from F1DB
    drivers = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    latest_yr = max(r["year"] for r in results)
    active_map = {}
    for r in results:
        if r["year"] == latest_yr:
            active_map[r["driverId"]] = constructors.get(r["constructorId"], r["constructorId"])
    grid_drivers = sorted(
        [(did, drivers.get(did, did), tm) for did, tm in active_map.items()],
        key=lambda x: (x[2], x[1]),
    )

    drv_opts = '<option value="">— Select Driver —</option>' + "".join(
        f'<option value="{html.escape(name)}">{html.escape(name)} ({html.escape(tm)})</option>'
        for _, name, tm in grid_drivers
    )
    gp_opts = "".join(
        f'<option value="R{g["r"]:02d}">R{g["r"]:02d} · {g["flag"]} {html.escape(g["gp"])} ({html.escape(g["dates"])})</option>'
        for g in CALENDAR_2027
    )

    title = "2027 F1 Race Weekend Predictor · Pick Podium, Pole & Fastest Lap · F1 Battle Radar"
    desc = "Make your 2027 Formula 1 Grand Prix predictions: P1, P2, P3, Pole Position, Fastest Lap & Safety Car — save your picks and share with friends!"

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/predict/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/predict/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/predict/","applicationCategory":"GameApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 18px;font-size:14px}}
    .pr-grid{{display:grid;grid-template-columns:1.1fr 1fr;gap:18px;align-items:start}}
    @media(max-width:860px){{.pr-grid{{grid-template-columns:1fr}}}}
    .pr-card{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:18px}}
    .pr-card h2{{margin:0 0 14px;font-size:16px;border-left:3px solid var(--f1-red);padding-left:10px}}
    .fld{{margin-bottom:12px}}
    .fld label{{display:block;font-size:11.5px;font-weight:800;text-transform:uppercase;color:var(--muted);margin-bottom:5px;font-family:ui-monospace,monospace}}
    .fld select{{width:100%;background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:7px;padding:9px 11px;font-size:13.5px;outline:none}}
    .fld select:focus{{border-color:var(--cyan)}}
    .pr-actions{{display:flex;flex-wrap:wrap;gap:9px;margin-top:16px}}
    .pr-btn{{background:var(--f1-red);color:#fff;border:none;border-radius:7px;padding:10px 18px;font-weight:800;font-size:13.5px;cursor:pointer}}
    .pr-btn.sec{{background:var(--surface-hi);border:1px solid var(--border-hi)}}
    .pr-btn:hover{{filter:brightness(1.08)}}
    .saved-item{{background:var(--surface-hi);border:1px solid var(--border);border-radius:8px;padding:12px 14px;margin-bottom:10px;font-size:12.5px}}
    .saved-item strong{{color:#fff;font-size:13.5px}}
    .saved-meta{{color:var(--cyan);font-family:ui-monospace,monospace;font-size:11.5px;margin-top:4px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("predict")}

  <h1>🔮 2027 F1 Race Weekend Predictor</h1>
  <p class="lead">Lock in your Grand Prix predictions for the 2027 Formula 1 season — Podium (P1–P3), Pole Position, Fastest Lap &amp; Safety Car — and share your picks!</p>

  <div class="pr-grid">
    <section class="pr-card">
      <h2>🏁 Lock Your Weekend Picks</h2>
      <div class="fld"><label for="pr-gp">Select 2027 Grand Prix</label><select id="pr-gp">{gp_opts}</select></div>
      <div class="fld"><label for="pr-p1">🥇 Race Winner (P1)</label><select id="pr-p1">{drv_opts}</select></div>
      <div class="fld"><label for="pr-p2">🥈 Second Place (P2)</label><select id="pr-p2">{drv_opts}</select></div>
      <div class="fld"><label for="pr-p3">🥉 Third Place (P3)</label><select id="pr-p3">{drv_opts}</select></div>
      <div class="fld"><label for="pr-pole">⚡ Pole Position</label><select id="pr-pole">{drv_opts}</select></div>
      <div class="fld"><label for="pr-fl">🟣 Fastest Lap</label><select id="pr-fl">{drv_opts}</select></div>
      <div class="fld"><label for="pr-sc">🟡 Safety Car Deployed?</label>
        <select id="pr-sc"><option value="Yes">Yes — Safety Car</option><option value="No">No — Green Flag Race</option></select>
      </div>
      <div class="pr-actions">
        <button class="pr-btn" id="pr-save">💾 Save Prediction</button>
        <button class="pr-btn sec" id="pr-copy">📋 Copy Share Text</button>
      </div>
      <div id="pr-msg" style="margin-top:10px;font-size:12.5px;color:var(--green);min-height:18px"></div>
    </section>

    <section class="pr-card">
      <h2>📋 Your Saved 2027 Predictions</h2>
      <div id="pr-list"><p style="color:var(--muted)">No saved predictions yet — pick Round 1 Bahrain to start!</p></div>
    </section>
  </div>

  <footer>
    <span>F1 Battle Radar · 2027 F1 Predictor · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/calendar/">📅 2027 Calendar</a> · <a href="{BASE_URL}/games/">🎮 {GAME_COUNT} F1 Games</a> · <a href="{BASE_URL}/standings/">📊 Standings</a></span>
  </footer>
</div>
<script>
(function(){{
  const KEY = 'f1predict_2027_picks_v1';
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  const load = () => {{ try {{ return JSON.parse(localStorage.getItem(KEY) || '{{}}'); }} catch {{ return {{}}; }} }};
  const save = obj => localStorage.setItem(KEY, JSON.stringify(obj));

  const gpSel = document.getElementById('pr-gp');
  const fields = ['p1', 'p2', 'p3', 'pole', 'fl', 'sc'];

  function renderSaved() {{
    const all = load();
    const keys = Object.keys(all).sort();
    const box = document.getElementById('pr-list');
    if (!keys.length) {{
      box.innerHTML = '<p style="color:var(--muted)">No saved predictions yet — pick Round 1 Bahrain to start!</p>';
      return;
    }}
    box.innerHTML = keys.map(k => {{
      const p = all[k];
      return `<div class="saved-item">
        <strong>${{esc(p.gpLabel || k)}}</strong>
        <div class="saved-meta">🥇 ${{esc(p.p1||'—')}} · 🥈 ${{esc(p.p2||'—')}} · 🥉 ${{esc(p.p3||'—')}}</div>
        <div style="color:var(--text-soft);margin-top:3px">⚡ Pole: ${{esc(p.pole||'—')}} · 🟣 FL: ${{esc(p.fl||'—')}} · 🟡 SC: ${{esc(p.sc||'—')}}</div>
      </div>`;
    }}).join('');
  }}

  function loadRound() {{
    const all = load();
    const cur = all[gpSel.value] || {{}};
    fields.forEach(f => {{
      const el = document.getElementById('pr-' + f);
      if (el) el.value = cur[f] || (f === 'sc' ? 'Yes' : '');
    }});
  }}

  gpSel.onchange = loadRound;
  document.getElementById('pr-save').onclick = () => {{
    const all = load();
    const rec = {{ gpLabel: gpSel.options[gpSel.selectedIndex].text }};
    fields.forEach(f => rec[f] = document.getElementById('pr-' + f).value);
    all[gpSel.value] = rec;
    save(all);
    renderSaved();
    document.getElementById('pr-msg').textContent = `✅ Saved prediction for ${{rec.gpLabel}}!`;
  }};
  document.getElementById('pr-copy').onclick = () => {{
    const lbl = gpSel.options[gpSel.selectedIndex].text;
    const p1 = document.getElementById('pr-p1').value || '?';
    const p2 = document.getElementById('pr-p2').value || '?';
    const p3 = document.getElementById('pr-p3').value || '?';
    const pole = document.getElementById('pr-pole').value || '?';
    const fl = document.getElementById('pr-fl').value || '?';
    const sc = document.getElementById('pr-sc').value;
    const txt = `🔮 My 2027 F1 Prediction — ${{lbl}}\\n🥇 P1: ${{p1}}\\n🥈 P2: ${{p2}}\\n🥉 P3: ${{p3}}\\n⚡ Pole: ${{pole}} | 🟣 FL: ${{fl}} | 🟡 SC: ${{sc}}\\nMake yours: https://f1predict.vafa.one/predict/`;
    navigator.clipboard.writeText(txt).then(() => {{
      document.getElementById('pr-msg').textContent = '📋 Copied prediction card to clipboard!';
    }});
  }};

  loadRound();
  renderSaved();
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/predict/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/predict/index.html ({len(CALENDAR_2027)} rounds, {len(grid_drivers)} active drivers).")


if __name__ == "__main__":
    main()
