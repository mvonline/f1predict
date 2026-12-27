#!/usr/bin/env python3
"""Generate the F1 All-Time Records Hall of Fame + Animated Championship Points Race (1950-2026)
under docs/records/:
- docs/records/championship_races.json (Round-by-round WDC cumulative points for every season 1950-2026)
- docs/records/index.html (Interactive Animated Championship Chart Race + All-Time F1 Records Tables)
"""
import html
import json
import os
import sys
from collections import defaultdict
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar

F1DB = "data/f1db"


def parse_date(s: str):
    if not s or len(s) < 10:
        return None
    try:
        return date(int(s[:4]), int(s[5:7]), int(s[8:10]))
    except Exception:
        return None


def fmt_age(days: int) -> str:
    yrs = days // 365
    rem = days % 365
    return f"{yrs}y {rem}d"


def main():
    os.makedirs("docs/records", exist_ok=True)
    drivers = {d["id"]: d for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    constructors = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    races = {r["id"]: r for r in json.load(open(f"{F1DB}/f1db-races.json", encoding="utf-8"))}
    circuits = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-circuits.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    sprints_path = f"{F1DB}/f1db-races-sprint-race-results.json"
    sprints = json.load(open(sprints_path, encoding="utf-8")) if os.path.exists(sprints_path) else []

    # 1. Build Round-by-Round Championship Points Race (1950-2026)
    pts_by_yr_rd = defaultdict(lambda: defaultdict(float))  # (yr, rd) -> {driverId: pts}
    sprint_pts_by_yr_rd = defaultdict(lambda: defaultdict(float))
    for s in sprints:
        if s.get("points"):
            sprint_pts_by_yr_rd[(s["year"], s["round"])][s["driverId"]] += float(s["points"])

    team_by_yr_drv = {}
    drvs_by_yr = defaultdict(list)
    seen_yd = set()
    for r in results:
        yr, rd, did = r["year"], r["round"], r["driverId"]
        if (yr, did) not in seen_yd:
            seen_yd.add((yr, did))
            drvs_by_yr[yr].append(did)
        if r.get("points"):
            pts_by_yr_rd[(yr, rd)][did] += float(r["points"])
        team_by_yr_drv[(yr, did)] = constructors.get(r["constructorId"], {}).get("name", r["constructorId"])

    races_by_yr = defaultdict(list)
    for r in races.values():
        races_by_yr[r["year"]].append(r)

    champ_data = {}
    for yr, rlist in sorted(races_by_yr.items()):
        rlist.sort(key=lambda x: x["round"])
        all_drvs = drvs_by_yr.get(yr, [])
        if not all_drvs:
            continue
        drv_idx = {did: i for i, did in enumerate(all_drvs)}
        cum = defaultdict(float)
        frames = [[0, "Pre-Season", {}]]
        for rc in rlist:
            rd = rc["round"]
            for did, p in pts_by_yr_rd[(yr, rd)].items():
                cum[did] += p
            for did, p in sprint_pts_by_yr_rd[(yr, rd)].items():
                cum[did] += p
            gp = rc.get("grandPrixId", "").replace("-", " ").title()
            snap = {str(drv_idx[did]): round(p, 1) for did, p in cum.items() if did in drv_idx and p > 0}
            frames.append([rd, gp, snap])
        # Order initial driver roster by final season points desc (looks super clean on Pre-Season too)
        champ_data[str(yr)] = {
            "d": [[did, drivers.get(did, {}).get("name", did), team_by_yr_drv.get((yr, did), "")] for did in all_drvs],
            "f": frames,
        }

    with open("docs/records/championship_races.json", "w", encoding="utf-8") as out:
        json.dump(champ_data, out, separators=(",", ":"), ensure_ascii=False)

    # 2. Compute All-Time F1 Records (1950-2026)
    # Youngest & oldest winners, consecutive wins, most wins at single circuit
    first_win_age = {}
    last_win_age = {}
    wins_at_circuit = defaultdict(int)
    races_sorted = sorted(races.values(), key=lambda x: (x["year"], x["round"]))
    winner_by_race = {}
    for r in results:
        if r.get("positionNumber") == 1:
            winner_by_race[r["raceId"]] = r["driverId"]
            rc = races.get(r["raceId"])
            if not rc:
                continue
            wins_at_circuit[(r["driverId"], rc["circuitId"])] += 1
            d_obj = drivers.get(r["driverId"])
            dob = parse_date(d_obj.get("dateOfBirth") if d_obj else "")
            rdate = parse_date(rc.get("date") or "")
            if dob and rdate:
                age_d = (rdate - dob).days
                if r["driverId"] not in first_win_age or age_d < first_win_age[r["driverId"]][0]:
                    first_win_age[r["driverId"]] = (age_d, rc["year"], rc["round"], rc["grandPrixId"])
                if r["driverId"] not in last_win_age or age_d > last_win_age[r["driverId"]][0]:
                    last_win_age[r["driverId"]] = (age_d, rc["year"], rc["round"], rc["grandPrixId"])

    # Consecutive race wins streak
    best_streak = defaultdict(lambda: [0, 0, 0])  # did -> [len, startYr, endYr]
    cur_did, cur_len, cur_sy = None, 0, 0
    for rc in races_sorted:
        w = winner_by_race.get(rc["id"])
        if not w:
            cur_did, cur_len = None, 0
            continue
        if w == cur_did:
            cur_len += 1
        else:
            cur_did, cur_len, cur_sy = w, 1, rc["year"]
        if cur_len > best_streak[w][0]:
            best_streak[w] = [cur_len, cur_sy, rc["year"]]

    youngest = sorted(first_win_age.items(), key=lambda x: x[1][0])[:10]
    oldest = sorted(last_win_age.items(), key=lambda x: -x[1][0])[:10]
    streaks = sorted(best_streak.items(), key=lambda x: -x[1][0])[:10]
    circuit_kings = sorted(wins_at_circuit.items(), key=lambda x: -x[1])[:12]

    most_pods_no_win = sorted(
        [d for d in drivers.values() if (d.get("totalRaceWins") or 0) == 0 and (d.get("totalPodiums") or 0) > 0],
        key=lambda x: (-(x.get("totalPodiums") or 0), -(x.get("totalRaceStarts") or 0)),
    )[:10]
    most_starts_no_pod = sorted(
        [d for d in drivers.values() if (d.get("totalPodiums") or 0) == 0 and (d.get("totalRaceStarts") or 0) > 0],
        key=lambda x: -(x.get("totalRaceStarts") or 0),
    )[:10]
    most_wins_drv = sorted(drivers.values(), key=lambda x: (-(x.get("totalRaceWins") or 0), -(x.get("totalChampionshipWins") or 0)))[:12]
    most_wins_tm = sorted(constructors.values(), key=lambda x: (-(x.get("totalRaceWins") or 0), -(x.get("totalChampionshipWins") or 0)))[:12]

    def drv_link(did: str) -> str:
        name = drivers.get(did, {}).get("name", did)
        return f'<a href="{BASE_URL}/drivers/{did}/"><b>{html.escape(name)}</b></a>'

    def tm_link(cid: str) -> str:
        name = constructors.get(cid, {}).get("name", cid)
        return f'<a href="{BASE_URL}/constructors/{cid}/"><b>{html.escape(name)}</b></a>'

    yr_opts = "".join(f'<option value="{y}"{" selected" if y == 2021 else ""}>{y}</option>' for y in sorted(races_by_yr.keys(), reverse=True))

    title = "F1 All-Time Records & Interactive Championship Chart Race (1950–2026) · F1 Battle Radar"
    desc = (
        "Complete Formula 1 Hall of Fame records (1950–2026): youngest winners, consecutive wins, circuit kings, "
        "most podiums without a win, plus animated round-by-round Championship Points Race for every F1 season!"
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/records/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/records/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":f"{BASE_URL}/records/","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 18px;font-size:14px}}
    h2{{font-size:17px;margin:26px 0 12px;color:#fff;border-left:3px solid var(--f1-red);padding-left:10px}}
    .race-panel{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:18px;margin-bottom:22px}}
    .rc-controls{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:14px}}
    .rc-controls select,.rc-btn{{background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:7px 11px;font-size:12.5px;font-weight:700;cursor:pointer}}
    .rc-btn.primary{{background:var(--f1-red);border-color:var(--f1-red)}}
    .rc-btn:hover{{border-color:var(--cyan)}}
    .rc-slider{{flex:1;min-width:160px;accent-color:var(--f1-red)}}
    .rc-round{{font-family:ui-monospace,monospace;font-size:13px;font-weight:800;color:var(--yellow);margin-bottom:10px}}
    .bar-list{{position:relative;min-height:360px;overflow:hidden}}
    .cr-row{{position:absolute;left:0;right:0;top:0;height:36px;display:grid;grid-template-columns:34px 205px 1fr 76px;gap:8px;align-items:center;transition:transform .45s cubic-bezier(.22,1,.36,1);will-change:transform}}
    @media(max-width:640px){{.cr-row{{grid-template-columns:28px 135px 1fr 58px;font-size:12px}}}}
    .cr-pos{{font-family:ui-monospace,monospace;font-size:11.5px;font-weight:800;color:var(--muted);text-align:right}}
    .cr-name{{font-weight:800;font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.2}}
    .cr-sub{{font-size:10px;color:var(--muted);display:block;font-weight:600}}
    .cr-track{{height:20px;background:var(--input-bg);border-radius:5px;overflow:hidden;border:1px solid var(--border)}}
    .cr-fill{{height:100%;border-radius:5px;transition:width .55s cubic-bezier(.22,1,.36,1);will-change:width}}
    .cr-pts{{font-family:ui-monospace,monospace;font-weight:900;color:var(--cyan);text-align:right;font-variant-numeric:tabular-nums}}
    .rec-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:16px}}
    @media(max-width:540px){{.rec-grid{{grid-template-columns:1fr}}}}
    .rec-card{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:16px}}
    .rec-card h3{{margin:0 0 10px;font-size:15px;color:#fff}}
    table{{width:100%;border-collapse:collapse;font-size:12.5px}}
    th,td{{padding:7px 9px;border-bottom:1px solid var(--border);text-align:left}}
    th{{font-size:10.5px;text-transform:uppercase;color:var(--muted)}}
    .mono,.num{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .num{{font-weight:800;color:var(--cyan)}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("records")}

  <h1>🏆 F1 All-Time Records &amp; Championship Chart Race (1950–2026)</h1>
  <p class="lead">Replay the round-by-round World Championship points battle for any season since 1950, and explore Formula 1's greatest all-time records.</p>

  <section class="race-panel">
    <h2 style="margin-top:0">📈 Animated Championship Points Race (1950–2026)</h2>
    <div class="rc-controls">
      <select id="rc-yr" title="Select Season">{yr_opts}</select>
      <button class="rc-btn primary" id="rc-play">▶ Play</button>
      <select id="rc-spd" title="Pause per race">
        <option value="1600">0.6× Slow (1.6s)</option>
        <option value="1100" selected>1× Normal (1.1s)</option>
        <option value="650">1.7× Fast (0.65s)</option>
      </select>
      <button class="rc-btn" data-yr="2021">🔥 2021 VER vs HAM</button>
      <button class="rc-btn" data-yr="2008">🌧️ 2008 HAM vs MAS</button>
      <button class="rc-btn" data-yr="2012">⚡ 2012 VET vs ALO</button>
      <button class="rc-btn" data-yr="2025">🏁 2025</button>
      <button class="rc-btn" data-yr="2026">🚀 2026</button>
      <input type="range" class="rc-slider" id="rc-sl" min="0" max="22" step="1" value="0">
    </div>
    <div class="rc-round" id="rc-lbl">Loading championship data...</div>
    <div class="bar-list" id="rc-bars"></div>
  </section>

  <h2>🏛️ Formula 1 Hall of Fame · All-Time Records</h2>
  <div class="rec-grid">
    <div class="rec-card">
      <h3>🥇 Most Grand Prix Wins (Drivers)</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Wins</th><th>WDC</th><th>Podiums</th><th>Starts</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(d['id'])}</td><td class='num'>{d.get('totalRaceWins') or 0}</td><td class='mono'>{d.get('totalChampionshipWins') or 0}</td><td class='mono'>{d.get('totalPodiums') or 0}</td><td class='mono'>{d.get('totalRaceStarts') or 0}</td></tr>" for i, d in enumerate(most_wins_drv))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>🏭 Most Grand Prix Wins (Constructors)</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Constructor</th><th>Wins</th><th>WCC</th><th>Podiums</th><th>Poles</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{tm_link(c['id'])}</td><td class='num'>{c.get('totalRaceWins') or 0}</td><td class='mono'>{c.get('totalChampionshipWins') or 0}</td><td class='mono'>{c.get('totalPodiums') or 0}</td><td class='mono'>{c.get('totalPolePositions') or 0}</td></tr>" for i, c in enumerate(most_wins_tm))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>🔥 Longest Consecutive GP Win Streaks</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Streak</th><th>Season(s)</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(did)}</td><td class='num'>{st[0]} in a row</td><td class='mono'>{st[1] if st[1]==st[2] else f'{st[1]}–{st[2]}'}</td></tr>" for i, (did, st) in enumerate(streaks))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>🗺️ Most Wins at a Single Circuit</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Circuit</th><th>Wins</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(did)}</td><td>{html.escape(circuits.get(cid, cid))}</td><td class='num'>{cnt}</td></tr>" for i, ((did, cid), cnt) in enumerate(circuit_kings))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>👶 Youngest Grand Prix Winners</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Age</th><th>First Win</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(did)}</td><td class='num'>{fmt_age(v[0])}</td><td class='mono'><a href='{BASE_URL}/races/gp/{v[1]}-r{v[2]:02d}/'>{v[1]} {html.escape(v[3].replace('-',' ').title())}</a></td></tr>" for i, (did, v) in enumerate(youngest))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>🎩 Oldest Grand Prix Winners</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Age</th><th>Last Win</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(did)}</td><td class='num'>{fmt_age(v[0])}</td><td class='mono'><a href='{BASE_URL}/races/gp/{v[1]}-r{v[2]:02d}/'>{v[1]} {html.escape(v[3].replace('-',' ').title())}</a></td></tr>" for i, (did, v) in enumerate(oldest))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>😢 Most Podiums Without a Win</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Podiums</th><th>Starts</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(d['id'])}</td><td class='num'>{d.get('totalPodiums') or 0}</td><td class='mono'>{d.get('totalRaceStarts') or 0}</td></tr>" for i, d in enumerate(most_pods_no_win))}
      </tbody></table></div>
    </div>

    <div class="rec-card">
      <h3>🛣️ Most Race Starts Without a Podium</h3>
      <div class="table-wrap"><table><thead><tr><th>#</th><th>Driver</th><th>Starts</th><th>Points</th></tr></thead><tbody>
        {"".join(f"<tr><td class='mono'>{i+1}</td><td>{drv_link(d['id'])}</td><td class='num'>{d.get('totalRaceStarts') or 0}</td><td class='mono'>{d.get('totalPoints') or 0:g}</td></tr>" for i, d in enumerate(most_starts_no_pod))}
      </tbody></table></div>
    </div>
  </div>

  <footer>
    <span>F1 Battle Radar · All-Time F1 Records (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/compare/">⚔️ Driver Comparator</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/games/">{GAME_COUNT} F1 Games</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const COLORS = {{
    "Ferrari":"#E80020","Red Bull":"#3671C6","Mercedes":"#00D2BE","McLaren":"#FF8700",
    "Williams":"#64C4FF","Renault":"#FFF500","Lotus":"#D4AF37","Aston Martin":"#229971",
    "Alpine":"#0093CC","Brawn":"#B8FF00","Benetton":"#00A8E8","Brabham":"#D0D0E4",
  }};
  const colOf = t => {{ for (const [k, v] of Object.entries(COLORS)) if ((t||'').includes(k)) return v; return "#e10600"; }};
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

  let ALL = null, yr = "2021", roundIdx = 0, stepTimer = null;
  let rowNodes = [];
  const ROW_H = 40;
  const yrSel = document.getElementById('rc-yr');
  const spdSel = document.getElementById('rc-spd');
  const sl = document.getElementById('rc-sl');
  const lbl = document.getElementById('rc-lbl');
  const bars = document.getElementById('rc-bars');
  const playBtn = document.getElementById('rc-play');

  function stop() {{
    if (stepTimer) {{ clearTimeout(stepTimer); stepTimer = null; }}
    playBtn.textContent = '▶ Play';
  }}

  function buildSeasonRows(sObj) {{
    bars.innerHTML = '';
    rowNodes = [];
    const drvs = sObj.d || [];
    bars.style.height = (drvs.length * ROW_H + 8) + 'px';
    drvs.forEach(([did, name, tm], i) => {{
      const el = document.createElement('div');
      el.className = 'cr-row';
      el.style.transform = `translateY(${{i * ROW_H}}px)`;
      el.innerHTML = `<div class="cr-pos">P${{i + 1}}</div>
        <div class="cr-name"><span class="cr-crown"></span><a href="${{BASE}}/drivers/${{did}}/" style="color:#fff">${{esc(name)}}</a><span class="cr-sub">${{esc(tm)}}</span></div>
        <div class="cr-track"><div class="cr-fill" style="width:0%;background:${{colOf(tm)}}"></div></div>
        <div class="cr-pts">0 pts</div>`;
      bars.appendChild(el);
      rowNodes.push({{
        i,
        el,
        pos: el.querySelector('.cr-pos'),
        crown: el.querySelector('.cr-crown'),
        fill: el.querySelector('.cr-fill'),
        pts: el.querySelector('.cr-pts'),
      }});
    }});
  }}

  function fmtPts(v) {{
    return Number.isInteger(v) ? String(v) : String(Math.round(v * 10) / 10);
  }}

  function renderRound(idx) {{
    const sObj = ALL[yr];
    if (!sObj || !sObj.f.length) return;
    const frames = sObj.f;
    const maxIdx = frames.length - 1;
    roundIdx = Math.max(0, Math.min(maxIdx, idx));
    sl.max = String(maxIdx);
    sl.value = String(roundIdx);

    const [rNum, gpName, snap] = frames[roundIdx];
    const scored = rowNodes.map(n => [n, snap[String(n.i)] || 0]);
    scored.sort((a, b) => (b[1] - a[1]) || (a[0].i - b[0].i));

    const leaderPts = scored[0]?.[1] || 0;
    const scaleMax = Math.max(leaderPts, 25);
    lbl.textContent = rNum === 0
      ? `${{yr}} Season · Pre-Season Grid (${{rowNodes.length}} Drivers · 0 pts)`
      : `${{yr}} Season · Round ${{rNum}} / ${{maxIdx}} — ${{gpName}} GP (${{rowNodes.length}} Drivers)`;

    scored.forEach(([node, val], rank) => {{
      node.el.style.transform = `translateY(${{rank * ROW_H}}px)`;
      node.pos.textContent = `P${{rank + 1}}`;
      node.pos.style.color = rank === 0 && val > 0 ? '#ffd600' : '#8e8ea8';
      const pct = val <= 0 ? 0 : Math.max(1.5, (val / scaleMax) * 100);
      node.fill.style.width = pct.toFixed(2) + '%';
      node.pts.textContent = `${{fmtPts(val)}} pts`;
      node.crown.textContent = (rank === 0 && val > 0) ? '👑 ' : '';
    }});
  }}

  function setYear(y) {{
    stop();
    yr = String(y);
    yrSel.value = yr;
    const sObj = ALL[yr];
    if (!sObj) return;
    buildSeasonRows(sObj);
    renderRound(0);
  }}

  function scheduleNext() {{
    const sObj = ALL[yr];
    const maxIdx = sObj ? Math.max(0, sObj.f.length - 1) : 0;
    const holdMs = Number(spdSel.value) || 1100;
    stepTimer = setTimeout(() => {{
      if (roundIdx >= maxIdx) {{ stop(); return; }}
      renderRound(roundIdx + 1);
      if (roundIdx < maxIdx) scheduleNext();
      else stop();
    }}, holdMs);
  }}

  yrSel.onchange = () => setYear(yrSel.value);
  sl.oninput = () => {{ stop(); renderRound(Number(sl.value) || 0); }};
  document.querySelectorAll('[data-yr]').forEach(b => b.onclick = () => {{ setYear(b.dataset.yr); playBtn.click(); }});
  playBtn.onclick = () => {{
    if (stepTimer) {{ stop(); return; }}
    const sObj = ALL[yr];
    if (sObj && roundIdx >= sObj.f.length - 1) renderRound(0);
    playBtn.textContent = '⏸ Pause';
    scheduleNext();
  }};

  fetch('./championship_races.json').then(r => r.json()).then(d => {{
    ALL = d;
    setYear("2021");
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/records/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/records/index.html ({len(champ_data)} seasons chart race + 8 all-time record tables).")


if __name__ == "__main__":
    main()
