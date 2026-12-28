#!/usr/bin/env python3
"""Generate the 2027 F1 Race Weekend Predictor & Private Friend Leagues under docs/predict/index.html.
Features:
- Full Weekend Picks: P1, P2, P3, Pole, Fastest Lap, Safety Car, Driver of the Day,
  First Retirement, Winning Margin, Pit-Stop Count, and 2x Confidence Multiplier
- Season WDC & WCC Championship Predictions
- Serverless Private Friend Leagues (shareable pick codes & URL invites, head-to-head scoring,
  season points & accuracy leaderboard)
- Shared F1Gamification XP + 1080x1920 / 1080x1350 Share Card PNG export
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
    drivers = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    latest_yr = max(r["year"] for r in results)
    active_map = {}
    active_teams = set()
    for r in results:
        if r["year"] == latest_yr:
            tm = constructors.get(r["constructorId"], r["constructorId"])
            active_map[r["driverId"]] = tm
            active_teams.add(tm)
    grid_drivers = sorted(
        [(did, drivers.get(did, did), tm) for did, tm in active_map.items()],
        key=lambda x: (x[2], x[1]),
    )

    drv_opts = '<option value="">— Select Driver —</option>' + "".join(
        f'<option value="{html.escape(name)}">{html.escape(name)} ({html.escape(tm)})</option>'
        for _, name, tm in grid_drivers
    )
    team_opts = '<option value="">— Select Constructor —</option>' + "".join(
        f'<option value="{html.escape(tm)}">{html.escape(tm)}</option>'
        for tm in sorted(active_teams)
    )
    gp_opts = "".join(
        f'<option value="R{g["r"]:02d}">R{g["r"]:02d} · {g["flag"]} {html.escape(g["gp"])} ({html.escape(g["dates"])})</option>'
        for g in CALENDAR_2027
    )

    title = "2027 F1 Race Weekend Predictor & Friend Leagues · F1 Battle Radar"
    desc = (
        "Lock in your 2027 Formula 1 Grand Prix predictions (Podium, Pole, Fastest Lap, Safety Car, "
        "Driver of the Day, Margin & 2x Confidence), create private friend leagues, and track season accuracy."
    )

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
    .pr-grid{{display:grid;grid-template-columns:1.15fr 1fr;gap:18px;align-items:start}}
    @media(max-width:920px){{.pr-grid{{grid-template-columns:1fr}}}}
    .pr-card{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:18px;margin-bottom:16px}}
    .pr-card h2{{margin:0 0 14px;font-size:16px;border-left:3px solid var(--f1-red);padding-left:10px}}
    .fld-grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}
    @media(max-width:600px){{.fld-grid{{grid-template-columns:1fr}}}}
    .fld{{margin-bottom:10px}}
    .fld label{{display:block;font-size:11px;font-weight:800;text-transform:uppercase;color:var(--muted);margin-bottom:4px;font-family:ui-monospace,monospace}}
    .fld select,.fld input,.fld textarea{{width:100%;background:var(--input-bg);color:var(--text);border:1px solid var(--border-hi);border-radius:7px;padding:8px 10px;font-size:13px;outline:none}}
    .fld select:focus,.fld input:focus,.fld textarea:focus{{border-color:var(--cyan)}}
    .pr-actions{{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}}
    .pr-btn{{background:var(--f1-red);color:#fff;border:none;border-radius:7px;padding:9px 15px;font-weight:800;font-size:13px;cursor:pointer}}
    .pr-btn.sec{{background:var(--surface-hi);color:var(--text);border:1px solid var(--border-hi)}}
    .pr-btn:hover{{filter:brightness(1.08)}}
    .saved-item{{background:var(--surface-hi);border:1px solid var(--border);border-radius:8px;padding:11px 13px;margin-bottom:9px;font-size:12.5px}}
    .saved-item strong{{color:var(--text);font-size:13.5px}}
    .saved-meta{{color:var(--cyan);font-family:ui-monospace,monospace;font-size:11.5px;margin-top:4px}}
    .lg-tbl{{width:100%;border-collapse:collapse;font-size:13px;margin-top:10px}}
    .lg-tbl th,.lg-tbl td{{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left}}
    .lg-tbl th{{font-size:11px;text-transform:uppercase;color:var(--muted);font-family:ui-monospace,monospace}}
    .stat-row{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}}
    .stat-tile{{background:var(--input-bg);border:1px solid var(--border);border-radius:8px;padding:10px;text-align:center}}
    .stat-tile b{{display:block;font-size:20px;color:var(--yellow)}}
    .stat-tile span{{font-size:10.5px;color:var(--muted);text-transform:uppercase}}
    footer{{margin-top:32px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("predict")}

  <h1>🔮 2027 F1 Weekend Predictor &amp; Friend Leagues</h1>
  <p class="lead">Lock in podium, pole, fastest lap, Safety Car, Driver of the Day, margin &amp; 2× confidence calls — then invite friends via shareable league links and score rounds head-to-head.</p>

  <div class="pr-grid">
    <div>
      <section class="pr-card">
        <h2>🏁 Lock Your Weekend Picks (+30 XP)</h2>
        <div class="fld-grid">
          <div class="fld"><label for="pr-player">Your Driver / Handle</label><input id="pr-player" placeholder="e.g. MaxFan44" maxlength="24"></div>
          <div class="fld"><label for="pr-gp">Select 2027 Grand Prix</label><select id="pr-gp">{gp_opts}</select></div>
        </div>
        <div class="fld-grid">
          <div class="fld"><label for="pr-p1">🥇 Race Winner (P1 · 25 pts)</label><select id="pr-p1">{drv_opts}</select></div>
          <div class="fld"><label for="pr-p2">🥈 Second Place (P2 · 18 pts)</label><select id="pr-p2">{drv_opts}</select></div>
          <div class="fld"><label for="pr-p3">🥉 Third Place (P3 · 15 pts)</label><select id="pr-p3">{drv_opts}</select></div>
          <div class="fld"><label for="pr-pole">⚡ Pole Position (10 pts)</label><select id="pr-pole">{drv_opts}</select></div>
          <div class="fld"><label for="pr-fl">🟣 Fastest Lap (5 pts)</label><select id="pr-fl">{drv_opts}</select></div>
          <div class="fld"><label for="pr-dotd">🌟 Driver of the Day (5 pts)</label><select id="pr-dotd">{drv_opts}</select></div>
          <div class="fld"><label for="pr-dnf">💥 First Retirement (5 pts)</label><select id="pr-dnf">{drv_opts}</select></div>
          <div class="fld"><label for="pr-sc">🟡 Safety Car Deployed? (5 pts)</label>
            <select id="pr-sc"><option value="Yes">Yes — Safety Car</option><option value="No">No — Green Flag Race</option></select>
          </div>
          <div class="fld"><label for="pr-margin">⏱️ Winning Margin (5 pts)</label>
            <select id="pr-margin"><option value="<2s">Under 2.0s</option><option value="2-5s">2.0s – 5.0s</option><option value="5-10s">5.0s – 10.0s</option><option value=">10s">Over 10.0s</option></select>
          </div>
          <div class="fld"><label for="pr-stops">🔧 Winning Pit-Stop Strategy (5 pts)</label>
            <select id="pr-stops"><option value="1-stop">1-Stop</option><option value="2-stop">2-Stop</option><option value="3+">3+ Stops</option></select>
          </div>
        </div>
        <div class="fld"><label for="pr-mult">🔥 Confidence Multiplier</label>
          <select id="pr-mult"><option value="1">1× Standard Points</option><option value="2">2× Double-Down Joker (2× Round Points!)</option></select>
        </div>
        <div class="pr-actions">
          <button class="pr-btn" id="pr-save">💾 Save Prediction</button>
          <button class="pr-btn sec" id="pr-copy">📋 Copy Share Text</button>
          <button class="pr-btn sec" id="pr-card">📸 Share Card PNG</button>
        </div>
        <div id="pr-msg" style="margin-top:10px;font-size:12.5px;color:var(--green);min-height:18px"></div>
      </section>

      <section class="pr-card">
        <h2>🏆 2027 Season Championship Picks</h2>
        <div class="fld-grid">
          <div class="fld"><label for="pr-wdc">Drivers' Champion (WDC)</label><select id="pr-wdc">{drv_opts}</select></div>
          <div class="fld"><label for="pr-wcc">Constructors' Champion (WCC)</label><select id="pr-wcc">{team_opts}</select></div>
        </div>
        <button class="pr-btn sec" id="pr-save-champ">💾 Save Championship Picks</button>
      </section>
    </div>

    <div>
      <section class="pr-card">
        <h2>👥 Private Friend League (Serverless Share Links)</h2>
        <div class="stat-row">
          <div class="stat-tile"><b id="st-pts">0</b><span>Season Pts</span></div>
          <div class="stat-tile"><b id="st-acc">0%</b><span>Accuracy</span></div>
          <div class="stat-tile"><b id="st-mem">1</b><span>League Size</span></div>
        </div>
        <div class="fld-grid">
          <div class="fld"><label for="lg-name">League Name</label><input id="lg-name" value="Paddock Friends 2027" maxlength="32"></div>
          <div class="fld"><label>Invite / Share Your Picks</label><button class="pr-btn" id="lg-invite" style="width:100%">🔗 Copy League Invite Link</button></div>
        </div>
        <div class="fld">
          <label for="lg-import">Import a Friend's Invite Link or Picks Code</label>
          <div style="display:flex;gap:6px">
            <input id="lg-import" placeholder="Paste friend's ?entry=... URL or code">
            <button class="pr-btn sec" id="lg-add">➕ Add</button>
          </div>
        </div>
        <table class="lg-tbl" aria-label="Friend League Standings">
          <thead><tr><th>#</th><th>Player</th><th>Rounds</th><th>Pts</th><th>Acc</th></tr></thead>
          <tbody id="lg-tbody"></tbody>
        </table>
        <p style="font-size:11.5px;color:var(--muted);margin:10px 0 0">💡 Runs 100% client-side with zero sign-up: share your invite link with friends to compare picks head-to-head and score rounds once results are in.</p>
      </section>

      <section class="pr-card">
        <h2>✅ Score Completed Round (Official Result)</h2>
        <p style="font-size:12.5px;color:var(--muted);margin:0 0 10px">Enter the actual P1–P3, Pole, Fastest Lap &amp; SC for the selected round to calculate everyone's league points.</p>
        <div class="fld-grid">
          <div class="fld"><label for="res-p1">Actual P1</label><select id="res-p1">{drv_opts}</select></div>
          <div class="fld"><label for="res-p2">Actual P2</label><select id="res-p2">{drv_opts}</select></div>
          <div class="fld"><label for="res-p3">Actual P3</label><select id="res-p3">{drv_opts}</select></div>
          <div class="fld"><label for="res-pole">Actual Pole</label><select id="res-pole">{drv_opts}</select></div>
          <div class="fld"><label for="res-fl">Actual Fastest Lap</label><select id="res-fl">{drv_opts}</select></div>
          <div class="fld"><label for="res-sc">Actual Safety Car</label><select id="res-sc"><option value="Yes">Yes</option><option value="No">No</option></select></div>
        </div>
        <button class="pr-btn sec" id="res-save">🏁 Save Official Result &amp; Recalculate League</button>
      </section>

      <section class="pr-card">
        <h2>📋 Your Saved 2027 Predictions</h2>
        <div id="pr-list"><p style="color:var(--muted)">No saved predictions yet — pick Round 1 Bahrain to start!</p></div>
      </section>
    </div>
  </div>

  <footer>
    <span>F1 Battle Radar · 2027 F1 Predictor &amp; Leagues · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/calendar/">📅 2027 Calendar</a> · <a href="{BASE_URL}/career/">🏎️ Engineer Career</a> · <a href="{BASE_URL}/games/daily/">📅 Daily Challenge</a></span>
  </footer>
</div>
<script src="../games/paddock-gamification.js"></script>
<script>
(function(){{
  const KEY = 'f1predict_2027_picks_v1';
  const META_KEY = 'f1predict_2027_meta_v2';
  const RES_KEY = 'f1predict_2027_results_v1';
  const LG_KEY = 'f1predict_2027_league_v1';
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  const jLoad = (k, def) => {{ try {{ return JSON.parse(localStorage.getItem(k) || 'null') ?? def; }} catch {{ return def; }} }};
  const jSave = (k, v) => localStorage.setItem(k, JSON.stringify(v));

  const gpSel = document.getElementById('pr-gp');
  const fields = ['p1', 'p2', 'p3', 'pole', 'fl', 'dotd', 'dnf', 'sc', 'margin', 'stops', 'mult'];

  function scorePick(pick, res) {{
    if (!pick || !res || !res.p1) return {{ pts: 0, hits: 0, checks: 0 }};
    let pts = 0, hits = 0, checks = 6;
    if (pick.p1 && pick.p1 === res.p1) {{ pts += 25; hits++; }}
    if (pick.p2 && pick.p2 === res.p2) {{ pts += 18; hits++; }}
    if (pick.p3 && pick.p3 === res.p3) {{ pts += 15; hits++; }}
    if (pick.pole && pick.pole === res.pole) {{ pts += 10; hits++; }}
    if (pick.fl && pick.fl === res.fl) {{ pts += 5; hits++; }}
    if (pick.sc && pick.sc === res.sc) {{ pts += 5; hits++; }}
    const mult = Number(pick.mult || 1) === 2 ? 2 : 1;
    return {{ pts: pts * mult, hits, checks }};
  }}

  function scoreMember(picksObj, resultsObj) {{
    let pts = 0, hits = 0, checks = 0;
    for (const [rd, pk] of Object.entries(picksObj || {{}})) {{
      if (resultsObj[rd]) {{
        const sc = scorePick(pk, resultsObj[rd]);
        pts += sc.pts; hits += sc.hits; checks += sc.checks;
      }}
    }}
    return {{ pts, rounds: Object.keys(picksObj || {{}}).length, acc: checks ? Math.round((hits / checks) * 100) : 0 }};
  }}

  function renderLeague() {{
    const meta = jLoad(META_KEY, {{ player: 'You', league: 'Paddock Friends 2027', wdc: '', wcc: '' }});
    const myPicks = jLoad(KEY, {{}});
    const results = jLoad(RES_KEY, {{}});
    const friends = jLoad(LG_KEY, []);

    const rows = [
      {{ name: (meta.player || 'You') + ' (You)', ...scoreMember(myPicks, results), isMe: true }},
      ...friends.map(f => ({{ name: f.player || 'Friend', ...scoreMember(f.picks || {{}}, results), isMe: false }})),
    ];
    rows.sort((a, b) => b.pts - a.pts || b.rounds - a.rounds);

    const me = rows.find(r => r.isMe) || {{ pts: 0, acc: 0 }};
    document.getElementById('st-pts').textContent = String(me.pts);
    document.getElementById('st-acc').textContent = `${{me.acc}}%`;
    document.getElementById('st-mem').textContent = String(rows.length);

    document.getElementById('lg-tbody').innerHTML = rows.map((r, i) => `<tr>
      <td><b>${{i + 1}}</b></td>
      <td>${{esc(r.name)}}</td>
      <td>${{r.rounds}}</td>
      <td style="color:var(--yellow);font-weight:800">${{r.pts}}</td>
      <td style="color:var(--cyan)">${{r.acc}}%</td>
    </tr>`).join('');
  }}

  function renderSaved() {{
    const all = jLoad(KEY, {{}});
    const results = jLoad(RES_KEY, {{}});
    const keys = Object.keys(all).sort();
    const box = document.getElementById('pr-list');
    if (!keys.length) {{
      box.innerHTML = '<p style="color:var(--muted)">No saved predictions yet — pick Round 1 Bahrain to start!</p>';
      return;
    }}
    box.innerHTML = keys.map(k => {{
      const p = all[k];
      const sc = results[k] ? scorePick(p, results[k]) : null;
      const badge = sc ? `<span style="float:right;color:var(--green);font-weight:900">+${{sc.pts}} pts</span>` : (Number(p.mult) === 2 ? `<span style="float:right;color:var(--yellow);font-weight:900">2× JOKER</span>` : '');
      return `<div class="saved-item">
        ${{badge}}<strong>${{esc(p.gpLabel || k)}}</strong>
        <div class="saved-meta">🥇 ${{esc(p.p1||'—')}} · 🥈 ${{esc(p.p2||'—')}} · 🥉 ${{esc(p.p3||'—')}}</div>
        <div style="color:var(--text-soft);margin-top:3px">⚡ Pole: ${{esc(p.pole||'—')}} · 🟣 FL: ${{esc(p.fl||'—')}} · 🟡 SC: ${{esc(p.sc||'—')}} · ⏱️ ${{esc(p.margin||'—')}} · 🔧 ${{esc(p.stops||'—')}}</div>
      </div>`;
    }}).join('');
  }}

  function loadRound() {{
    const all = jLoad(KEY, {{}});
    const cur = all[gpSel.value] || {{}};
    fields.forEach(f => {{
      const el = document.getElementById('pr-' + f);
      if (el) el.value = cur[f] || (f === 'sc' ? 'Yes' : f === 'margin' ? '2-5s' : f === 'stops' ? '2-stop' : f === 'mult' ? '1' : '');
    }});
    const res = jLoad(RES_KEY, {{}})[gpSel.value] || {{}};
    ['p1', 'p2', 'p3', 'pole', 'fl', 'sc'].forEach(f => {{
      const el = document.getElementById('res-' + f);
      if (el) el.value = res[f] || (f === 'sc' ? 'Yes' : '');
    }});
  }}

  function importCode(raw) {{
    let code = (raw || '').trim();
    if (!code) return false;
    if (code.includes('entry=')) {{
      try {{ code = new URL(code).searchParams.get('entry') || code; }} catch (e) {{}}
    }}
    try {{
      const obj = JSON.parse(decodeURIComponent(escape(atob(code))));
      if (!obj || !obj.player || !obj.picks) return false;
      const friends = jLoad(LG_KEY, []).filter(f => f.player !== obj.player);
      friends.push({{ player: obj.player, picks: obj.picks }});
      jSave(LG_KEY, friends);
      renderLeague();
      return obj.player;
    }} catch (e) {{
      return false;
    }}
  }}

  // Hydrate meta & check URL ?entry= invite
  const initMeta = jLoad(META_KEY, {{ player: '', league: 'Paddock Friends 2027', wdc: '', wcc: '' }});
  document.getElementById('pr-player').value = initMeta.player || '';
  document.getElementById('lg-name').value = initMeta.league || 'Paddock Friends 2027';
  document.getElementById('pr-wdc').value = initMeta.wdc || '';
  document.getElementById('pr-wcc').value = initMeta.wcc || '';

  const urlEntry = new URLSearchParams(location.search).get('entry');
  if (urlEntry) {{
    const who = importCode(urlEntry);
    if (who) document.getElementById('pr-msg').textContent = `👥 Imported ${{who}}'s picks into your Friend League!`;
  }}

  gpSel.onchange = loadRound;
  document.getElementById('pr-save').onclick = () => {{
    const meta = jLoad(META_KEY, {{}});
    meta.player = document.getElementById('pr-player').value.trim() || 'You';
    meta.league = document.getElementById('lg-name').value.trim() || 'Paddock Friends 2027';
    jSave(META_KEY, meta);
    const all = jLoad(KEY, {{}});
    const rec = {{ gpLabel: gpSel.options[gpSel.selectedIndex].text }};
    fields.forEach(f => rec[f] = document.getElementById('pr-' + f).value);
    all[gpSel.value] = rec;
    jSave(KEY, all);
    if (window.F1Gamification) window.F1Gamification.awardXP(30, {{ played: true, correct: true, strategy: true }});
    renderSaved(); renderLeague();
    document.getElementById('pr-msg').textContent = `✅ Saved prediction for ${{rec.gpLabel}} (+30 XP)!`;
  }};

  document.getElementById('pr-save-champ').onclick = () => {{
    const meta = jLoad(META_KEY, {{}});
    meta.wdc = document.getElementById('pr-wdc').value;
    meta.wcc = document.getElementById('pr-wcc').value;
    jSave(META_KEY, meta);
    document.getElementById('pr-msg').textContent = `🏆 Saved 2027 Championship picks: ${{meta.wdc || '—'}} / ${{meta.wcc || '—'}}`;
  }};

  document.getElementById('res-save').onclick = () => {{
    const results = jLoad(RES_KEY, {{}});
    results[gpSel.value] = {{
      p1: document.getElementById('res-p1').value,
      p2: document.getElementById('res-p2').value,
      p3: document.getElementById('res-p3').value,
      pole: document.getElementById('res-pole').value,
      fl: document.getElementById('res-fl').value,
      sc: document.getElementById('res-sc').value,
    }};
    jSave(RES_KEY, results);
    renderSaved(); renderLeague();
    document.getElementById('pr-msg').textContent = `🏁 Scored ${{gpSel.value}} across your Friend League!`;
  }};

  document.getElementById('lg-invite').onclick = () => {{
    const meta = jLoad(META_KEY, {{ player: 'You', league: 'Paddock Friends 2027' }});
    meta.player = document.getElementById('pr-player').value.trim() || meta.player || 'Player';
    meta.league = document.getElementById('lg-name').value.trim() || meta.league;
    jSave(META_KEY, meta);
    const payload = {{ player: meta.player, league: meta.league, picks: jLoad(KEY, {{}}) }};
    const code = btoa(unescape(encodeURIComponent(JSON.stringify(payload))));
    const url = `${{location.origin}}/predict/?entry=${{encodeURIComponent(code)}}`;
    navigator.clipboard?.writeText(url).then(() => {{
      document.getElementById('pr-msg').textContent = '🔗 Copied Friend League invite link! Send it to friends to compare picks.';
    }});
  }};

  document.getElementById('lg-add').onclick = () => {{
    const inp = document.getElementById('lg-import');
    const who = importCode(inp.value);
    if (who) {{
      inp.value = '';
      document.getElementById('pr-msg').textContent = `👥 Added ${{who}} to your Friend League!`;
    }} else {{
      document.getElementById('pr-msg').textContent = '⚠️ Invalid invite link or code.';
    }}
  }};

  document.getElementById('pr-copy').onclick = () => {{
    const lbl = gpSel.options[gpSel.selectedIndex].text;
    const g = id => document.getElementById('pr-' + id).value || '?';
    const txt = `🔮 2027 F1 Prediction — ${{lbl}}\\n🥇 P1: ${{g('p1')}} | 🥈 P2: ${{g('p2')}} | 🥉 P3: ${{g('p3')}}\\n⚡ Pole: ${{g('pole')}} | 🟣 FL: ${{g('fl')}} | 🟡 SC: ${{g('sc')}} | ⏱️ ${{g('margin')}}\\nJoin my league: https://f1predict.vafa.one/predict/`;
    navigator.clipboard?.writeText(txt).then(() => {{
      document.getElementById('pr-msg').textContent = '📋 Copied prediction card to clipboard!';
    }});
  }};

  document.getElementById('pr-card').onclick = () => {{
    if (!window.F1Gamification) return;
    const lbl = gpSel.options[gpSel.selectedIndex].text.split('(')[0].trim();
    const g = id => document.getElementById('pr-' + id).value || 'TBD';
    window.F1Gamification.openShareCardModal({{
      gameTitle: '2027 GP PREDICTION',
      subtitle: lbl,
      scoreBig: `P1 ${{g('p1').split(' ').pop().toUpperCase()}}`,
      rankLabel: `P2 ${{g('p2').split(' ').pop().toUpperCase()}} · P3 ${{g('p3').split(' ').pop().toUpperCase()}}`,
      gridLines: [`⚡ POLE: ${{g('pole')}}`, `🟣 FL: ${{g('fl')}} · 🟡 SC: ${{g('sc')}}`],
      url: 'https://f1predict.vafa.one/predict/',
    }});
  }};

  loadRound();
  renderSaved();
  renderLeague();
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/predict/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/predict/index.html with Friend Leagues ({len(CALENDAR_2027)} rounds, {len(grid_drivers)} active drivers).")


if __name__ == "__main__":
    main()
