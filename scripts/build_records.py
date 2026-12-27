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
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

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
    for r in results:
        yr, rd, did = r["year"], r["round"], r["driverId"]
        if r.get("points"):
            pts_by_yr_rd[(yr, rd)][did] += float(r["points"])
        team_by_yr_drv[(yr, did)] = constructors.get(r["constructorId"], {}).get("name", r["constructorId"])

    races_by_yr = defaultdict(list)
    for r in races.values():
        races_by_yr[r["year"]].append(r)

    champ_data = {}
    for yr, rlist in sorted(races_by_yr.items()):
        rlist.sort(key=lambda x: x["round"])
        cum = defaultdict(float)
        frames = []
        for rc in rlist:
            rd = rc["round"]
            for did, p in pts_by_yr_rd[(yr, rd)].items():
                cum[did] += p
            for did, p in sprint_pts_by_yr_rd[(yr, rd)].items():
                cum[did] += p
            top8 = sorted(cum.items(), key=lambda x: -x[1])[:8]
            if not top8:
                continue
            gp = rc.get("grandPrixId", "").replace("-", " ").title()
            frames.append({
                "r": rd,
                "gp": gp,
                "top": [
                    [did, drivers.get(did, {}).get("name", did), team_by_yr_drv.get((yr, did), ""), round(p, 1)]
                    for did, p in top8
                ],
            })
        if frames:
            # Prepend Round 0 (Pre-Season) where every driver starts at 0 pts
            top_ids = []
            for fr in frames:
                for row in fr["top"]:
                    if row[0] not in top_ids:
                        top_ids.append(row[0])
                    if len(top_ids) >= 8:
                        break
                if len(top_ids) >= 8:
                    break
            pre = {
                "r": 0,
                "gp": "Pre-Season",
                "top": [
                    [did, drivers.get(did, {}).get("name", did), team_by_yr_drv.get((yr, did), ""), 0.0]
                    for did in top_ids
                ],
            }
            champ_data[str(yr)] = [pre] + frames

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
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:#9a9ab4;margin:0 0 18px;font-size:14px}}
    h2{{font-size:17px;margin:26px 0 12px;color:#fff;border-left:3px solid #e10600;padding-left:10px}}
    .race-panel{{background:#181824;border:1px solid #2b2b40;border-radius:10px;padding:18px;margin-bottom:22px}}
    .rc-controls{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:14px}}
    .rc-controls select,.rc-btn{{background:#0e0e16;color:#fff;border:1px solid #32324c;border-radius:6px;padding:7px 11px;font-size:12.5px;font-weight:700;cursor:pointer}}
    .rc-btn.primary{{background:#e10600;border-color:#e10600}}
    .rc-btn:hover{{border-color:#00d2be}}
    .rc-slider{{flex:1;min-width:160px;accent-color:#e10600}}
    .rc-round{{font-family:ui-monospace,monospace;font-size:13px;font-weight:800;color:#ffd600;margin-bottom:10px}}
    .bar-list{{position:relative;height:384px;overflow:hidden}}
    .cr-row{{position:absolute;left:0;right:0;top:0;height:42px;display:grid;grid-template-columns:195px 1fr 78px;gap:10px;align-items:center;transition:transform .42s cubic-bezier(.22,1,.36,1),opacity .28s ease;will-change:transform}}
    @media(max-width:640px){{.cr-row{{grid-template-columns:135px 1fr 60px;font-size:12px}}}}
    .cr-name{{font-weight:800;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
    .cr-sub{{font-size:10.5px;color:#8e8ea8;display:block;font-weight:600}}
    .cr-track{{height:24px;background:#101018;border-radius:5px;overflow:hidden;border:1px solid #242438}}
    .cr-fill{{height:100%;border-radius:5px;will-change:width}}
    .cr-pts{{font-family:ui-monospace,monospace;font-weight:900;color:#00d2be;text-align:right;font-variant-numeric:tabular-nums}}
    .rec-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:16px}}
    @media(max-width:540px){{.rec-grid{{grid-template-columns:1fr}}}}
    .rec-card{{background:#181824;border:1px solid #2b2b40;border-radius:10px;padding:16px}}
    .rec-card h3{{margin:0 0 10px;font-size:15px;color:#fff}}
    table{{width:100%;border-collapse:collapse;font-size:12.5px}}
    th,td{{padding:7px 9px;border-bottom:1px solid #232336;text-align:left}}
    th{{font-size:10.5px;text-transform:uppercase;color:#9a9ab4}}
    .mono,.num{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .num{{font-weight:800;color:#00d2be}}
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
      <select id="rc-spd" title="Animation Speed">
        <option value="0.55">0.5× Smooth</option>
        <option value="0.95" selected>1× Normal</option>
        <option value="1.8">2× Fast</option>
      </select>
      <button class="rc-btn" data-yr="2021">🔥 2021 VER vs HAM</button>
      <button class="rc-btn" data-yr="2008">🌧️ 2008 HAM vs MAS</button>
      <button class="rc-btn" data-yr="2012">⚡ 2012 VET vs ALO</button>
      <button class="rc-btn" data-yr="2025">🏁 2025</button>
      <button class="rc-btn" data-yr="2026">🚀 2026</button>
      <input type="range" class="rc-slider" id="rc-sl" min="0" max="22" step="0.02" value="0">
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
    <span><a href="{BASE_URL}/compare/">⚔️ Driver Comparator</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/games/">20 F1 Games</a></span>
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

  let ALL = null, yr = "2021", prog = 0, rafId = null, lastTs = 0;
  let rowNodes = new Map(), seasonDrivers = new Map();
  const ROW_H = 48;
  const yrSel = document.getElementById('rc-yr');
  const spdSel = document.getElementById('rc-spd');
  const sl = document.getElementById('rc-sl');
  const lbl = document.getElementById('rc-lbl');
  const bars = document.getElementById('rc-bars');
  const playBtn = document.getElementById('rc-play');

  function stop() {{
    if (rafId) {{ cancelAnimationFrame(rafId); rafId = null; }}
    playBtn.textContent = '▶ Play';
  }}

  function buildSeasonRows(frames) {{
    bars.innerHTML = '';
    rowNodes.clear();
    seasonDrivers.clear();
    for (const fr of frames) {{
      for (const [did, name, tm] of fr.top) {{
        if (!seasonDrivers.has(did)) seasonDrivers.set(did, {{ did, name, tm }});
      }}
    }}
    let initIdx = 0;
    for (const [did, info] of seasonDrivers.entries()) {{
      const el = document.createElement('div');
      el.className = 'cr-row';
      el.style.transform = `translateY(${{Math.min(initIdx, 8) * ROW_H}}px)`;
      el.style.opacity = initIdx < 8 ? '1' : '0';
      el.innerHTML = `<div class="cr-name"><span class="cr-crown"></span><a href="${{BASE}}/drivers/${{did}}/" style="color:#fff">${{esc(info.name)}}</a><span class="cr-sub">${{esc(info.tm)}}</span></div>
        <div class="cr-track"><div class="cr-fill" style="width:0%;background:${{colOf(info.tm)}}"></div></div>
        <div class="cr-pts">0 pts</div>`;
      bars.appendChild(el);
      rowNodes.set(did, {{
        el,
        crown: el.querySelector('.cr-crown'),
        fill: el.querySelector('.cr-fill'),
        pts: el.querySelector('.cr-pts'),
      }});
      initIdx++;
    }}
  }}

  function renderAt(p) {{
    const frames = ALL[yr] || [];
    if (!frames.length) return;
    const maxIdx = frames.length - 1;
    prog = Math.max(0, Math.min(maxIdx, p));
    sl.max = String(maxIdx);
    sl.value = prog.toFixed(2);

    const i0 = Math.floor(prog);
    const i1 = Math.min(maxIdx, i0 + 1);
    const frac = prog - i0;
    const f0 = frames[i0], f1 = frames[i1];

    const map0 = new Map(f0.top.map(r => [r[0], r[3]]));
    const map1 = new Map(f1.top.map(r => [r[0], r[3]]));

    const scored = [];
    for (const did of seasonDrivers.keys()) {{
      const p0 = map0.has(did) ? map0.get(did) : 0;
      const p1 = map1.has(did) ? map1.get(did) : p0;
      const val = p0 + (p1 - p0) * frac;
      scored.push([did, val]);
    }}
    scored.sort((a, b) => b[1] - a[1]);

    const leaderPts = scored[0]?.[1] || 0;
    const scaleMax = Math.max(leaderPts, 25);
    const activeFrame = frac > 0.5 ? f1 : f0;
    const totalRounds = maxIdx;
    lbl.textContent = activeFrame.r === 0
      ? `${{yr}} Season · Pre-Season Grid (0 pts — Ready for Lights Out)`
      : `${{yr}} Season · Round ${{activeFrame.r}} / ${{totalRounds}} — ${{activeFrame.gp}} GP`;

    scored.forEach(([did, val], rank) => {{
      const node = rowNodes.get(did);
      if (!node) return;
      const visible = rank < 8;
      node.el.style.transform = `translateY(${{(visible ? rank : 8) * ROW_H}}px)`;
      node.el.style.opacity = visible ? '1' : '0';
      node.el.style.pointerEvents = visible ? 'auto' : 'none';
      const pct = leaderPts <= 0.01 ? 0 : Math.max(1.5, (val / scaleMax) * 100);
      node.fill.style.width = pct.toFixed(2) + '%';
      const shown = Math.abs(val - Math.round(val)) < 0.05 ? String(Math.round(val)) : val.toFixed(1);
      node.pts.textContent = `${{shown}} pts`;
      node.crown.textContent = (rank === 0 && val > 0) ? '👑 ' : '';
    }});
  }}

  function setYear(y) {{
    stop();
    yr = String(y);
    yrSel.value = yr;
    const frames = ALL[yr] || [];
    buildSeasonRows(frames);
    renderAt(0);
  }}

  function tick(ts) {{
    if (!lastTs) lastTs = ts;
    const dt = Math.min(0.08, (ts - lastTs) / 1000);
    lastTs = ts;
    const speed = parseFloat(spdSel.value) || 0.95;
    const frames = ALL[yr] || [];
    const maxIdx = Math.max(0, frames.length - 1);
    const nextP = prog + dt * speed;
    if (nextP >= maxIdx) {{
      renderAt(maxIdx);
      stop();
      return;
    }}
    renderAt(nextP);
    rafId = requestAnimationFrame(tick);
  }}

  yrSel.onchange = () => setYear(yrSel.value);
  sl.oninput = () => {{ stop(); renderAt(parseFloat(sl.value) || 0); }};
  document.querySelectorAll('[data-yr]').forEach(b => b.onclick = () => {{ setYear(b.dataset.yr); playBtn.click(); }});
  playBtn.onclick = () => {{
    if (rafId) {{ stop(); return; }}
    const frames = ALL[yr] || [];
    if (prog >= frames.length - 1) renderAt(0);
    playBtn.textContent = '⏸ Pause';
    lastTs = 0;
    rafId = requestAnimationFrame(tick);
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
