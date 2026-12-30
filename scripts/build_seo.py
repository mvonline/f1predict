#!/usr/bin/env python3
"""Generate static SEO artifacts for f1predict.vafa.one:
- docs/robots.txt
- docs/sitemap.xml (Homepage + /races/ + /classic/ + /circuits/ + 78 circuits + 77 seasons 1950-2026 + 89 GP reports)
- docs/races/index.html (Complete 1950-2026 Formula 1 Grand Prix Archive with interactive search + season directory)
- docs/races/archive_1950_2026.json (Compact searchable dataset of all 1,172+ F1 GPs 1950-2026)
- docs/races/season/<year>/index.html (77 pre-rendered season archive pages from 1950 to 2026)
- docs/races/<year>-<slug>-gp/index.html (89 pre-rendered 2023-2026 GP telemetry report pages with SportsEvent JSON-LD)
"""
import html
import json
import os
import re
from collections import Counter
from datetime import datetime, timezone
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import THEME_HEAD, CF_BEACON, nav_bar as shared_nav_bar

BASE_URL = "https://f1predict.vafa.one"
F1_PTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# CF_BEACON imported from site_layout

CIRCUIT_SESSION_MATCH = {
    "albert_park": ["melbourne"], "americas": ["austin"], "bahrain": ["sakhir"],
    "baku": ["baku"], "catalunya": ["catalunya", "barcelona"], "hungaroring": ["hungaroring", "budapest"],
    "imola": ["imola"], "interlagos": ["interlagos", "são paulo", "sao paulo"], "istanbul": ["istanbul"],
    "jeddah": ["jeddah"], "losail": ["lusail", "losail"], "madring": ["madring"],
    "marina_bay": ["singapore", "marina bay"], "miami": ["miami"],
    "monaco": ["monte carlo", "monaco"], "monza": ["monza"],
    "portimao": ["portimao", "portimão", "algarve"],
    "red_bull_ring": ["spielberg", "red bull ring"],
    "ricard": ["paul ricard", "le castellet"], "rodriguez": ["mexico city"],
    "sepang": ["kuala lumpur", "sepang"], "shanghai": ["shanghai"],
    "silverstone": ["silverstone"], "sochi": ["sochi"],
    "spa": ["spa-francorchamps", "spa"], "suzuka": ["suzuka"],
    "vegas": ["las vegas"], "villeneuve": ["montreal"],
    "yas_marina": ["yas marina", "abu dhabi"], "zandvoort": ["zandvoort"],
}

TOP_NAV_CSS = """
  .top-nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:0 0 14px;border-bottom:2px solid #e10600;margin-bottom:18px}
  .top-nav .brand{display:flex;align-items:center;gap:8px;color:#fff;font-weight:900;letter-spacing:1px;font-size:14px;text-decoration:none}
  .top-nav .brand-dot{width:8px;height:20px;background:#e10600;transform:skewX(-16deg);display:inline-block}
  .top-nav .nav-links{display:flex;flex-wrap:wrap;gap:6px}
  .top-nav .nav-link{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:5px 10px;border-radius:5px;font-size:12px;font-weight:600;text-decoration:none}
  .top-nav .nav-link:hover,.top-nav .nav-link.active{border-color:#e10600;color:#fff;text-decoration:none}
  .top-nav .nav-link.active{background:rgba(225,6,0,.16)}
"""


def top_nav_html(active: str = "races") -> str:
    return shared_nav_bar(active)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "gp"


def circuit_slug(cid: str) -> str:
    return cid.replace("_", "-").lower()


def find_circuit_id_for_session(circuit_name: str) -> str:
    cn = (circuit_name or "").lower()
    for cid, pats in CIRCUIT_SESSION_MATCH.items():
        if any(p in cn for p in pats):
            return cid
    return ""


def analyze_race(sk: int):
    p = f"docs/demos/race_{sk}.json"
    if not os.path.exists(p):
        return None
    with open(p) as f:
        bundle = json.load(f)
    frames = bundle.get("frames", [])
    final_rows = []
    start_pos = {}
    overtakes = 0
    alerts = 0
    sc_laps = set()
    max_lap = bundle.get("total_laps") or 0
    for fr in frames:
        k = fr.get("k")
        d = fr.get("d", {})
        if k == "overtake":
            overtakes += 1
        elif k == "alert":
            alerts += 1
        elif k == "status":
            lap = d.get("lap") or 0
            if lap > max_lap:
                max_lap = lap
            if d.get("flag") in ("SC", "RED"):
                sc_laps.add(lap)
            st = d.get("standings")
            if st:
                final_rows = st
                for r in st:
                    if r["driver"] not in start_pos:
                        start_pos[r["driver"]] = r["pos"]
    return {
        "final_rows": final_rows,
        "start_pos": start_pos,
        "overtakes": overtakes,
        "alerts": alerts,
        "sc_laps": len(sc_laps),
        "total_laps": max_lap,
    }


def render_race_page(s: dict, slug: str, stats: dict, season_links: list, race_date: str = "", locality: str = "") -> str:
    sk = s["session_key"]
    year = s["year"]
    circuit = s["circuit"]
    country = s.get("country") or ""
    url = f"{BASE_URL}/races/{slug}/"
    replay_url = f"{BASE_URL}/?session={sk}"
    cid = find_circuit_id_for_session(circuit)
    circuit_wiki_btn = (
        f' <a class="cta-sec" href="{BASE_URL}/circuits/{circuit_slug(cid)}/">🗺️ 3D Circuit Wiki &amp; History</a>'
        if cid
        else ""
    )

    rows = stats["final_rows"]
    p1 = rows[0]["code"] if len(rows) > 0 else "TBD"
    p2 = rows[1]["code"] if len(rows) > 1 else "TBD"
    p3 = rows[2]["code"] if len(rows) > 2 else "TBD"

    title = f"{year} {circuit} GP ({country}) · F1 Battle Radar Telemetry, Result & Overtakes"
    desc = (
        f"Full F1 telemetry replay, ML overtake predictions, undercut radar, and race result for the "
        f"{year} {circuit} Grand Prix ({country}). Podium: {p1}, {p2}, {p3}. "
        f"{stats['overtakes']} overtakes across {stats['total_laps']} laps."
    )

    ld_event = {
        "@context": "https://schema.org",
        "@type": "SportsEvent",
        "name": f"{year} {circuit} Grand Prix",
        "sport": "Formula 1",
        "startDate": race_date or f"{year}-01-01",
        "endDate": race_date or f"{year}-01-01",
        "url": url,
        "description": desc,
        "image": f"{BASE_URL}/og-card.png",
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": {
            "@type": "Place",
            "name": f"{circuit} Circuit",
            "address": {"@type": "PostalAddress", "addressLocality": locality or circuit, "addressCountry": country or circuit},
        },
        "competitor": [{"@type": "Person", "name": r["code"]} for r in rows[:3]],
        "organizer": {"@type": "Organization", "name": "F1 Battle Radar", "url": BASE_URL},
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Races (1950–2026)", "item": f"{BASE_URL}/races/"},
            {"@type": "ListItem", "position": 3, "name": f"{year} Season", "item": f"{BASE_URL}/races/season/{year}/"},
            {"@type": "ListItem", "position": 4, "name": f"{year} {circuit} GP", "item": url},
        ],
    }

    table_rows = []
    for r in rows:
        pos = r["pos"]
        pts = F1_PTS[pos - 1] if 1 <= pos <= 10 else 0
        sp = stats["start_pos"].get(r["driver"], pos)
        delta = sp - pos
        d_txt = f"+{delta}" if delta > 0 else (str(delta) if delta < 0 else "0")
        gap = "WINNER" if pos == 1 else (
            f"+{r['gap_to_leader_s']:.1f}s" if r.get("gap_to_leader_s") is not None else "+1 LAP"
        )
        stops = max(0, len(r.get("stints") or []) - 1)
        strat = " → ".join((st.get("compound") or "?")[0] for st in (r.get("stints") or []))
        table_rows.append(
            f"<tr><td><b>{pos}</b></td><td><a href='{replay_url}&amp;driver={r['driver']}'>{html.escape(r['code'])}</a></td>"
            f"<td>{d_txt}</td><td>{gap}</td><td>{stops}</td><td>{strat or '--'}</td><td>{pts}</td></tr>"
        )

    other_links = " ".join(
        f"<a class='chip' href='{BASE_URL}/races/{sl}/'>{html.escape(lbl)}</a>"
        for sl, lbl in season_links
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_event, separators=(",", ":"))}</script>
  <script type="application/ld+json">{json.dumps(ld_crumb, separators=(",", ":"))}</script>
  <style>
    body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
    .crumb{{font-size:12px;color:var(--muted);margin-bottom:12px}}
    h1{{margin:0 0 8px;font-size:26px}} h2{{font-size:16px;margin:24px 0 10px;color:#fff;border-left:3px solid var(--f1-red);padding-left:8px}}
    .cta-row{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 18px}}
    .cta{{display:inline-block;background:var(--f1-red);color:#fff;font-weight:800;padding:11px 18px;border-radius:6px}}
    .cta:hover{{text-decoration:none;filter:brightness(1.08)}}
    .cta-sec{{display:inline-block;background:var(--surface);border:1px solid var(--border);color:var(--cyan);font-weight:700;padding:11px 16px;border-radius:6px}}
    .cta-sec:hover{{border-color:var(--cyan);text-decoration:none}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:14px 0}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:6px;padding:12px}}
    .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase}} .kpi .v{{font-size:20px;font-weight:800;margin-top:4px}}
    table{{width:100%;border-collapse:collapse;background:var(--surface);border-radius:6px;overflow:hidden;font-family:ui-monospace,monospace;font-size:12.5px}}
    th,td{{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left}} th{{color:var(--muted);font-size:11px;text-transform:uppercase}}
    .chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}}
    .chip{{background:var(--surface);border:1px solid var(--border);padding:4px 9px;border-radius:4px;font-size:12px;color:var(--text)}}
    {TOP_NAV_CSS}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {top_nav_html("races")}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/races/">Races</a> / <a href="{BASE_URL}/races/season/{year}/">{year} Season</a> / {year} {html.escape(circuit)} GP</nav>
  <h1>{year} {html.escape(circuit)} Grand Prix{f" ({html.escape(country)})" if country else ""}</h1>
  <p style="color:var(--text-soft);margin:0">{html.escape(desc)}</p>
  <div class="cta-row"><a class="cta" href="{replay_url}">▶ Launch Interactive Telemetry &amp; ML Replay</a>{circuit_wiki_btn}</div>

  <div class="kpis">
    <div class="kpi"><div class="k">Podium</div><div class="v">🥇 {p1} · 🥈 {p2} · 🥉 {p3}</div></div>
    <div class="kpi"><div class="k">Race Distance</div><div class="v">{stats['total_laps']} Laps</div></div>
    <div class="kpi"><div class="k">Confirmed Overtakes</div><div class="v" style="color:var(--f1-red)">{stats['overtakes']}</div></div>
    <div class="kpi"><div class="k">ML Battle Alerts</div><div class="v" style="color:var(--cyan)">{stats['alerts']}</div></div>
    <div class="kpi"><div class="k">Safety Car / Red Laps</div><div class="v">{stats['sc_laps']}</div></div>
  </div>

  <h2>Race Classification (Click any driver to spotlight in replay)</h2>
  <table>
    <thead><tr><th>Pos</th><th>Driver</th><th>±</th><th>Gap</th><th>Stops</th><th>Tyres</th><th>Pts</th></tr></thead>
    <tbody>{"".join(table_rows)}</tbody>
  </table>

  <h2>More {year} Season Grand Prix Replays</h2>
  <div class="chips">{other_links}</div>
  <footer style="margin-top:32px;padding-top:14px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px"><span>F1 Battle Radar · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span><span><a href="{BASE_URL}/races/">All Races (1950–2026)</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/circuits/">3D Circuits</a></span></footer>
</div>
{CF_BEACON}
</body>
</html>
"""


def render_season_page(year: int, races: list, all_years: list) -> str:
    url = f"{BASE_URL}/races/season/{year}/"
    idx = all_years.index(year)
    prev_yr = all_years[idx + 1] if idx + 1 < len(all_years) else None
    next_yr = all_years[idx - 1] if idx - 1 >= 0 else None

    dw = Counter()
    cw = Counter()
    replay_cnt = 0
    for r in races:
        for w in [x.strip() for x in r["winner"].split("/")]:
            dw[w] += 1
        cw[r["constructor"]] += 1
        if r.get("replay_url"):
            replay_cnt += 1

    top_drv, top_drv_w = dw.most_common(1)[0] if dw else ("TBD", 0)
    top_con, top_con_w = cw.most_common(1)[0] if cw else ("TBD", 0)

    title = f"{year} Formula 1 Season Results, Winners & Circuits · F1 Battle Radar Archive"
    desc = (
        f"Complete {year} Formula 1 World Championship race results ({len(races)} Grands Prix). "
        f"Most wins: {top_drv} ({top_drv_w}) & {top_con} ({top_con_w}). "
        f"Browse every round, circuit wiki link, pole position, fastest lap, and telemetry replays."
    )

    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Races (1950–2026)", "item": f"{BASE_URL}/races/"},
            {"@type": "ListItem", "position": 3, "name": f"{year} F1 Season", "item": url},
        ],
    }

    rows = []
    for r in sorted(races, key=lambda x: x["round"]):
        c_href = f"{BASE_URL}/circuits/{circuit_slug(r['cid'])}/"
        pole_html = (
            f'<a href="{BASE_URL}/drivers/{r["pole_id"]}/">{html.escape(r["pole"])}</a>'
            if r.get("pole") and r.get("pole_id")
            else (html.escape(r["pole"]) if r.get("pole") else "—")
        )
        win_parts = []
        for wn, wid in zip([x.strip() for x in r["winner"].split("/")], r.get("winner_ids") or []):
            win_parts.append(f'<a href="{BASE_URL}/drivers/{wid}/"><b>{html.escape(wn)}</b></a>' if wid else f'<b>{html.escape(wn)}</b>')
        win_html = " / ".join(win_parts) if win_parts else f'<b>{html.escape(r["winner"])}</b>'
        fl = html.escape(r["fl"]) if r.get("fl") else "—"
        gp_full_url = f"{BASE_URL}/races/gp/{year}-r{r['round']:02d}/"
        action_bits = [f'<a class="act-btn rep" href="{gp_full_url}">Full Results</a>']
        if r.get("replay_url"):
            action_bits.append(f'<a class="act-btn live" href="{r["replay_url"]}">▶ Replay</a>')
        act_html = " ".join(action_bits)

        con_html = (
            f'<a href="{BASE_URL}/constructors/{r["con_id"]}/">{html.escape(r["constructor"])}</a>'
            if r.get("con_id")
            else html.escape(r["constructor"])
        )
        rows.append(
            f"<tr>"
            f"<td><b>R{r['round']}</b></td>"
            f"<td class='mono'>{html.escape(r['date'])}</td>"
            f"<td><a href='{gp_full_url}'><b>{html.escape(r['raceName'])}</b></a></td>"
            f"<td><a href='{c_href}'>{html.escape(r['circuitName'])}</a></td>"
            f"<td>{win_html}</td>"
            f"<td>{con_html}</td>"
            f"<td>{pole_html}</td>"
            f"<td class='mono'>{html.escape(str(r.get('laps') or '—'))}</td>"
            f"<td class='mono'>{html.escape(r.get('time') or '—')}</td>"
            f"<td class='mono'>{fl}</td>"
            f"<td class='acts'>{act_html}</td>"
            f"</tr>"
        )

    nav_prev = f'<a class="s-nav" href="{BASE_URL}/races/season/{prev_yr}/">← {prev_yr} Season</a>' if prev_yr else '<span></span>'
    nav_next = f'<a class="s-nav" href="{BASE_URL}/races/season/{next_yr}/">{next_yr} Season →</a>' if next_yr else '<span></span>'

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_crumb, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    .crumb{{font-size:12px;color:var(--muted);margin-bottom:10px}}
    .head-row{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px}}
    h1{{margin:0;font-size:28px}}
    .s-nav-pair{{display:flex;gap:8px}}
    .s-nav{{background:var(--surface);border:1px solid var(--border);padding:6px 12px;border-radius:5px;font-size:12.5px;font-weight:700;color:var(--text)}}
    .s-nav:hover{{border-color:var(--f1-red);color:#fff;text-decoration:none}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:14px 0 20px}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 15px}}
    .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase}} .kpi .v{{font-size:20px;font-weight:800;margin-top:4px}}
    .table-wrap{{overflow-x:auto;border:1px solid var(--border);border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:var(--surface);font-size:12.5px}}
    th,td{{padding:9px 10px;border-bottom:1px solid var(--border);text-align:left;vertical-align:middle}}
    th{{background:var(--surface-hi);color:var(--muted);font-size:11px;text-transform:uppercase;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}} tr:hover td{{background:var(--surface-hi)}}
    .mono{{font-family:ui-monospace,monospace;font-size:11.5px;white-space:nowrap}}
    .acts{{white-space:nowrap}}
    .act-btn{{display:inline-block;padding:3px 8px;border-radius:4px;font-size:11px;font-weight:700;text-decoration:none}}
    .act-btn.live{{background:var(--f1-red);color:#fff}}
    .act-btn.classic{{background:var(--border);color:var(--cyan);border:1px solid var(--border-hi)}}
    .act-btn.rep{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi)}}
    .act-btn.wiki{{background:var(--surface);color:var(--muted);border:1px solid var(--border)}}
    .act-btn:hover{{filter:brightness(1.12);text-decoration:none}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {top_nav_html("races")}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/races/">Races (1950–2026)</a> / {year} Season</nav>
  <div class="head-row">
    <h1>🏁 {year} Formula 1 World Championship Season</h1>
    <div class="s-nav-pair">{nav_prev}{nav_next}</div>
  </div>
  <div class="kpis">
    <div class="kpi"><div class="k">Grands Prix</div><div class="v" style="color:var(--f1-red)">{len(races)}</div></div>
    <div class="kpi"><div class="k">Most Wins (Driver)</div><div class="v" style="font-size:16px">{html.escape(top_drv)} ({top_drv_w})</div></div>
    <div class="kpi"><div class="k">Most Wins (Constructor)</div><div class="v" style="font-size:16px">{html.escape(top_con)} ({top_con_w})</div></div>
    <div class="kpi"><div class="k">Interactive Replays</div><div class="v" style="color:var(--cyan)">{replay_cnt}</div></div>
  </div>

  <div class="table-wrap">
    <table>
      <thead><tr><th>Rd</th><th>Date</th><th>Grand Prix</th><th>Circuit</th><th>Winner</th><th>Constructor</th><th>Pole</th><th>Laps</th><th>Time</th><th>Fastest Lap</th><th>Action</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
  </div>
  <footer style="margin-top:32px;padding-top:14px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px"><span>F1 Battle Radar · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span><span><a href="{BASE_URL}/races/">All Seasons (1950–2026)</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/circuits/">3D Circuits</a></span></footer>
</div>
{CF_BEACON}
</body>
</html>
"""


def main():
    with open("docs/demos/sessions.json") as f:
        sessions = json.load(f)["sessions"]

    classic_sessions = []
    if os.path.exists("docs/classic/demos/sessions.json"):
        with open("docs/classic/demos/sessions.json") as f:
            classic_sessions = json.load(f).get("sessions", [])

    # 1. Build 2023-2026 GP report pages
    sessions_sorted = sorted(sessions, key=lambda x: (x["year"], x["session_key"]))
    by_year = {}
    used_slugs = set()
    main_lookup = {}  # (year, cid) -> (session_key, slug)
    for s in sessions_sorted:
        base = f"{s['year']}-{slugify(s['circuit'])}-gp"
        slug = base if base not in used_slugs else f"{base}-{s['session_key']}"
        used_slugs.add(slug)
        by_year.setdefault(s["year"], []).append((s, slug))
        cid = find_circuit_id_for_session(s["circuit"])
        if cid:
            main_lookup[(s["year"], cid)] = (s["session_key"], slug)

    classic_lookup = {}  # (year, cid) -> session_key
    for cs in classic_sessions:
        cid = find_circuit_id_for_session(cs["circuit"])
        if cid:
            classic_lookup[(cs["year"], cid)] = cs["session_key"]

    os.makedirs("docs/races", exist_ok=True)
    os.makedirs("docs/races/season", exist_ok=True)

    sitemap_urls = [
        (f"{BASE_URL}/", "1.0", "daily"),
        (f"{BASE_URL}/telemetry/", "1.0", "daily"),
        (f"{BASE_URL}/lab/", "0.95", "weekly"),
        (f"{BASE_URL}/standings/", "0.95", "weekly"),
        (f"{BASE_URL}/games/", "0.95", "weekly"),
        (f"{BASE_URL}/compare/", "0.95", "weekly"),
        (f"{BASE_URL}/records/", "0.95", "weekly"),
        (f"{BASE_URL}/glossary/", "0.95", "weekly"),
        (f"{BASE_URL}/predict/", "0.9", "weekly"),
        (f"{BASE_URL}/simulator/", "0.9", "weekly"),
        (f"{BASE_URL}/query/", "0.95", "weekly"),
        (f"{BASE_URL}/sounds/", "0.9", "weekly"),
        (f"{BASE_URL}/wheel/", "0.9", "weekly"),
        (f"{BASE_URL}/on-this-day/", "0.9", "daily"),
        (f"{BASE_URL}/atlas/", "0.9", "weekly"),
        (f"{BASE_URL}/strategy/", "0.9", "weekly"),
        (f"{BASE_URL}/chain/", "0.9", "weekly"),
        (f"{BASE_URL}/evolution/", "0.9", "weekly"),
        (f"{BASE_URL}/tierlist/", "0.9", "weekly"),
        (f"{BASE_URL}/calendar/", "0.95", "weekly"),
        (f"{BASE_URL}/weekend/", "0.95", "weekly"),
        (f"{BASE_URL}/academy/", "0.95", "weekly"),
        (f"{BASE_URL}/career/", "0.95", "weekly"),
        (f"{BASE_URL}/sitemap/", "0.8", "weekly"),
        (f"{BASE_URL}/races/", "0.9", "weekly"),
        (f"{BASE_URL}/drivers/", "0.9", "weekly"),
        (f"{BASE_URL}/constructors/", "0.9", "weekly"),
        (f"{BASE_URL}/circuits/", "0.9", "weekly"),
    ]
    if os.path.exists("data/circuits_sitemap_urls.json"):
        with open("data/circuits_sitemap_urls.json") as cf:
            for cu in json.load(cf):
                if cu != f"{BASE_URL}/circuits/":
                    sitemap_urls.append((cu, "0.8", "monthly"))
    if os.path.exists("data/constructors_sitemap_urls.json"):
        with open("data/constructors_sitemap_urls.json") as cnf:
            for cnu in json.load(cnf):
                if cnu != f"{BASE_URL}/constructors/":
                    sitemap_urls.append((cnu, "0.8", "monthly"))
    if os.path.exists("data/drivers_sitemap_urls.json"):
        with open("data/drivers_sitemap_urls.json") as df:
            for du in json.load(df):
                if du != f"{BASE_URL}/drivers/":
                    sitemap_urls.append((du, "0.75", "monthly"))
    if os.path.exists("data/gp_sitemap_urls.json"):
        with open("data/gp_sitemap_urls.json") as gf:
            for gu in json.load(gf):
                sitemap_urls.append((gu, "0.75", "monthly"))
    if os.path.exists("data/games_sitemap_urls.json"):
        with open("data/games_sitemap_urls.json") as gmf:
            for gmu in json.load(gmf):
                if gmu == f"{BASE_URL}/games/":
                    continue
                if gmu.endswith("/games/daily/"):
                    sitemap_urls.append((gmu, "0.95", "daily"))
                else:
                    sitemap_urls.append((gmu, "0.85", "weekly"))

    # Race dates/localities for SportsEvent JSON-LD from the archive dataset
    archive_by_slug = {}
    archive_path = "docs/races/archive_1950_2026.json"
    if os.path.exists(archive_path):
        for rec in json.load(open(archive_path, encoding="utf-8")):
            if rec[12]:
                archive_by_slug[rec[12].rstrip("/").split("/")[-1]] = rec
    featured_sections = []
    gp_page_count = 0
    for yr in sorted(by_year.keys(), reverse=True):
        season_links = [(sl, s["circuit"]) for s, sl in by_year[yr]]
        cards = []
        for s, slug in by_year[yr]:
            stats = analyze_race(s["session_key"])
            if not stats:
                continue
            out_dir = os.path.join("docs", "races", slug)
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, "index.html"), "w") as out:
                rec = archive_by_slug.get(slug)
                out.write(render_race_page(s, slug, stats, season_links,
                                           race_date=rec[2] if rec else "",
                                           locality=s["circuit"]))
            sitemap_urls.append((f"{BASE_URL}/races/{slug}/", "0.8", "monthly"))
            gp_page_count += 1
            p1 = stats["final_rows"][0]["code"] if stats["final_rows"] else "--"
            cards.append(
                f"<a class='card' href='{BASE_URL}/races/{slug}/'>"
                f"<strong>{html.escape(s['circuit'])} GP</strong>"
                f"<span class='sub'>{html.escape(s.get('country') or '')} · 🏆 {p1} · {stats['overtakes']} overtakes</span>"
                f"</a>"
            )
        featured_sections.append(f"<h3>{yr} Season Telemetry Replays ({len(cards)} Races)</h3><div class='grid'>{''.join(cards)}</div>")

    # 2. Load complete 1950-2026 history from data/circuits_raw.json + exact F1DB driver IDs
    raw = json.load(open("data/circuits_raw.json", encoding="utf-8"))
    circuit_meta = {c["circuitId"]: c for c in raw["circuits"]}

    f1db_drivers = json.load(open("data/f1db/f1db-drivers.json", encoding="utf-8"))
    drv_name_to_id = {}
    for d in f1db_drivers:
        drv_name_to_id[d["name"].lower()] = d["id"]
        if d.get("fullName"):
            drv_name_to_id[d["fullName"].lower()] = d["id"]
    f1db_results = json.load(open("data/f1db/f1db-races-race-results.json", encoding="utf-8"))
    f1db_cons = json.load(open("data/f1db/f1db-constructors.json", encoding="utf-8"))
    con_name_to_id = {c["name"].lower(): c["id"] for c in f1db_cons}
    win_ids_by_yr_rd = {}
    win_con_by_yr_rd = {}
    pole_id_by_yr_rd = {}
    for fr in f1db_results:
        k = (fr["year"], fr["round"])
        if fr.get("positionNumber") == 1:
            win_ids_by_yr_rd.setdefault(k, []).append(fr["driverId"])
            win_con_by_yr_rd[k] = fr["constructorId"]
        if fr.get("polePosition"):
            pole_id_by_yr_rd[k] = fr["driverId"]

    all_races = []
    races_by_season = {}
    for cid, rlist in raw["races_by_circuit"].items():
        cinfo = circuit_meta.get(cid, {})
        cname = cinfo.get("circuitName", cid)
        country = (cinfo.get("Location") or {}).get("country") or ""
        for r in rlist:
            yr = r["year"]
            rd = r["round"]
            rep_url = None
            report_url = None
            is_classic = False
            if (yr, cid) in main_lookup:
                sk, rslug = main_lookup[(yr, cid)]
                rep_url = f"{BASE_URL}/?session={sk}"
                report_url = f"{BASE_URL}/races/{rslug}/"
                is_classic = (yr <= 2022)
            elif (yr, cid) in classic_lookup:
                sk = classic_lookup[(yr, cid)]
                rep_url = f"{BASE_URL}/?session={sk}"
                is_classic = True

            fl_obj = r.get("fastest_lap")
            fl_str = f"{fl_obj['time']} ({fl_obj['driver']})" if fl_obj and fl_obj.get("time") else ""
            w_names = [x.strip() for x in (r.get("winner") or "").split("/") if x.strip()]
            f1db_wids = win_ids_by_yr_rd.get((yr, rd), [])
            w_ids = []
            for idx_w, wn in enumerate(w_names):
                wid = drv_name_to_id.get(wn.lower()) or (f1db_wids[idx_w] if idx_w < len(f1db_wids) else "")
                w_ids.append(wid)
            pole_name = (r.get("pole") or {}).get("driver") or ""
            pole_id = pole_id_by_yr_rd.get((yr, rd)) or drv_name_to_id.get(pole_name.lower(), "")

            rec = {
                "year": yr,
                "round": rd,
                "date": r.get("date") or "",
                "raceName": r.get("raceName") or "",
                "cid": cid,
                "circuitName": cname,
                "country": country,
                "winner": r.get("winner") or "",
                "winner_ids": w_ids,
                "constructor": r.get("constructor") or "",
                "con_id": win_con_by_yr_rd.get((yr, rd)) or con_name_to_id.get((r.get("constructor") or "").lower(), ""),
                "pole": pole_name,
                "pole_id": pole_id,
                "laps": r.get("laps") or "",
                "time": r.get("time") or "",
                "fl": fl_str,
                "replay_url": rep_url,
                "report_url": report_url,
                "is_classic": is_classic,
            }
            all_races.append(rec)
            races_by_season.setdefault(yr, []).append(rec)

    all_races.sort(key=lambda x: (x["year"], x["round"]), reverse=True)
    all_years = sorted(races_by_season.keys(), reverse=True)

    # Save compact searchable JSON for /races/index.html (includes driver wiki IDs!)
    compact_races = [
        [
            r["year"], r["round"], r["date"], r["raceName"], r["cid"], r["circuitName"],
            r["winner"], r["constructor"], r["pole"], r["laps"], r["time"],
            r["replay_url"] or "", r["report_url"] or "", 1 if r["is_classic"] else 0,
            r["winner_ids"], r["pole_id"], r["con_id"],
        ]
        for r in all_races
    ]
    with open("docs/races/archive_1950_2026.json", "w", encoding="utf-8") as out:
        json.dump(compact_races, out, separators=(",", ":"), ensure_ascii=False)

    # 3. Generate all 77 Season Archive pages (/races/season/1950/ .. /2026/)
    season_cards_by_decade = {}
    for yr in all_years:
        sr = races_by_season[yr]
        s_dir = os.path.join("docs", "races", "season", str(yr))
        os.makedirs(s_dir, exist_ok=True)
        with open(os.path.join(s_dir, "index.html"), "w", encoding="utf-8") as out:
            out.write(render_season_page(yr, sr, all_years))
        sitemap_urls.append((f"{BASE_URL}/races/season/{yr}/", "0.75", "monthly"))

        dw = Counter()
        for r in sr:
            for w in [x.strip() for x in r["winner"].split("/")]:
                dw[w] += 1
        top_d, top_c = dw.most_common(1)[0] if dw else ("TBD", 0)
        has_live = any(r["replay_url"] and not r["is_classic"] for r in sr)
        has_cls = any(r["is_classic"] for r in sr)
        tag = '<span class="s-tag live">📡 LIVE REPLAYS</span>' if has_live else ('<span class="s-tag cls">📼 CLASSIC REPLAYS</span>' if has_cls else '')
        dec = f"{(yr // 10) * 10}s"
        season_cards_by_decade.setdefault(dec, []).append(
            f'<a class="s-card" href="{BASE_URL}/races/season/{yr}/">'
            f'<div class="s-top"><strong>{yr} Season</strong>{tag}</div>'
            f'<span class="sub">{len(sr)} GPs · 🏆 {html.escape(top_d)} ({top_c})</span>'
            f"</a>"
        )

    decade_blocks = []
    for dec in sorted(season_cards_by_decade.keys(), reverse=True):
        decade_blocks.append(f"<h3>{dec}</h3><div class='s-grid'>{''.join(season_cards_by_decade[dec])}</div>")

    # 4. Write upgraded docs/races/index.html (1950-2026 Complete Archive)
    races_index = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Formula 1 Complete Grand Prix Archive (1950–2026 · 1,172+ Races) · F1 Battle Radar</title>
  <meta name="description" content="Complete Formula 1 World Championship archive from 1950 to 2026: all {len(all_races)} Grands Prix across {len(all_years)} seasons, 89 live telemetry replays (2023–2026), 37 classic replays (2021–2022), and full historical winners.">
  <link rel="canonical" href="{BASE_URL}/races/">
  <meta property="og:title" content="Formula 1 Complete Grand Prix Archive (1950–2026) · F1 Battle Radar">
  <meta property="og:description" content="All {len(all_races)} Formula 1 World Championship races (1950–2026) across {len(all_years)} seasons with interactive telemetry replays and circuit wiki links.">
  <meta property="og:url" content="{BASE_URL}/races/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    h1{{margin:0 0 8px;font-size:30px}}
    h2{{margin:28px 0 12px;font-size:18px;border-left:3px solid var(--f1-red);padding-left:10px}}
    h3{{margin:18px 0 8px;font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:.7px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:16px 0 22px}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 15px}}
    .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase}} .kpi .v{{font-size:24px;font-weight:900;margin-top:3px}}
    .filters{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px;margin-bottom:14px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .filters input,.filters select{{background:var(--bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:8px 11px;font-size:13px}}
    .filters input{{flex:1 1 240px;min-width:200px}}
    .f-btn{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi);border-radius:6px;padding:7px 11px;font-size:12px;font-weight:700;cursor:pointer}}
    .f-btn.on{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .count-bar{{font-size:12.5px;color:var(--muted);margin:0 0 10px;font-family:ui-monospace,monospace}}
    .table-wrap{{overflow-x:auto;border:1px solid var(--border);border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:var(--surface);font-size:12.5px}}
    th,td{{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left;vertical-align:middle}}
    th{{background:var(--surface-hi);color:var(--muted);font-size:11px;text-transform:uppercase;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}} tr:hover td{{background:var(--surface-hi)}}
    .mono{{font-family:ui-monospace,monospace;font-size:11.5px;white-space:nowrap}}
    .act-btn{{display:inline-block;padding:3px 7px;border-radius:4px;font-size:11px;font-weight:700;text-decoration:none;margin-right:4px}}
    .act-btn.live{{background:var(--f1-red);color:#fff}}
    .act-btn.cls{{background:var(--border);color:var(--cyan);border:1px solid var(--border-hi)}}
    .act-btn.rep{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi)}}
    .act-btn:hover{{filter:brightness(1.12);text-decoration:none}}
    .pager{{display:flex;gap:8px;align-items:center;margin-top:12px}}
    .s-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:9px}}
    .s-card{{display:block;background:var(--surface);border:1px solid var(--border);border-radius:6px;padding:11px 12px;color:#fff}}
    .s-card:hover{{border-color:var(--f1-red);text-decoration:none}}
    .s-top{{display:flex;justify-content:space-between;align-items:center;gap:6px}}
    .s-tag{{font-size:9.5px;font-weight:800;padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace}}
    .s-tag.live{{background:rgba(225,6,0,.18);color:var(--red-soft);border:1px solid rgba(225,6,0,.4)}}
    .s-tag.cls{{background:rgba(0,210,190,.14);color:var(--cyan);border:1px solid rgba(0,210,190,.35)}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}}
    .card{{display:block;background:var(--surface);border:1px solid var(--border);border-radius:6px;padding:12px;color:#fff}}
    .card:hover{{border-color:var(--f1-red);text-decoration:none}}
    .sub{{display:block;font-size:12px;color:var(--muted);margin-top:4px;font-family:ui-monospace,monospace}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {top_nav_html("races")}
  <h1>🏁 Formula 1 Grand Prix Complete Archive (1950–2026)</h1>
  <p style="color:var(--text-soft);max-width:900px">Every single Formula 1 World Championship race since the inaugural 1950 British Grand Prix — <strong>{len(all_races):,} Grands Prix across {len(all_years)} seasons</strong>. Includes 1-click interactive telemetry replays for <strong>2023–2026 ({gp_page_count} races)</strong> and <strong>Classic 2021–2022 ({len(classic_sessions)} races)</strong>, plus full winners, poles, and 3D circuit wiki links back to 1950.</p>

  <section class="kpis">
    <div class="kpi"><div class="k">Total F1 Grands Prix</div><div class="v" style="color:var(--f1-red)">{len(all_races):,}</div></div>
    <div class="kpi"><div class="k">Seasons Covered</div><div class="v">{len(all_years)} <span style="font-size:13px;color:var(--muted)">(1950–2026)</span></div></div>
    <div class="kpi"><div class="k">Live Telemetry Replays</div><div class="v" style="color:var(--cyan)">{gp_page_count} <span style="font-size:13px;color:var(--muted)">(2023–2026)</span></div></div>
    <div class="kpi"><div class="k">Classic Replays</div><div class="v" style="color:var(--yellow)">{len(classic_sessions)} <span style="font-size:13px;color:var(--muted)">(2021–2022)</span></div></div>
  </section>

  <h2>🔍 Search All {len(all_races):,} Formula 1 Races (1950–2026)</h2>
  <div class="filters">
    <input type="search" id="rq" placeholder="Search driver, constructor, GP, circuit, or year (e.g. Senna, Fangio, Spa, 1976, Ferrari)..." autocomplete="off">
    <select id="rdec">
      <option value="all">All Decades (1950–2026)</option>
      <option value="2020">2020s (2020–2026)</option>
      <option value="2010">2010s (2010–2019)</option>
      <option value="2000">2000s (2000–2009)</option>
      <option value="1990">1990s (1990–1999)</option>
      <option value="1980">1980s (1980–1989)</option>
      <option value="1970">1970s (1970–1979)</option>
      <option value="1960">1960s (1960–1969)</option>
      <option value="1950">1950s (1950–1959)</option>
    </select>
    <button class="f-btn" id="rrep">📡 Only Interactive Replays</button>
  </div>
  <div class="count-bar" id="rcount">Loading 1950–2026 race database...</div>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Year</th><th>Rd</th><th>Grand Prix</th><th>Circuit</th><th>Winner</th><th>Constructor</th><th>Pole</th><th>Laps</th><th>Time</th><th>Action</th></tr></thead>
      <tbody id="rtbody"></tbody>
    </table>
  </div>
  <div class="pager">
    <button class="f-btn" id="rprev">← Prev</button>
    <span class="count-bar" id="rpage" style="margin:0"></span>
    <button class="f-btn" id="rnext">Next →</button>
  </div>

  <h2>📅 Browse by Season (All {len(all_years)} Seasons: 1950–2026)</h2>
  {"".join(decade_blocks)}

  <h2>📡 Featured Interactive Telemetry Reports (2023–2026)</h2>
  {"".join(featured_sections)}
  <footer style="margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px"><span>F1 Battle Radar · 1950–2026 Complete Archive · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span><span><a href="{BASE_URL}/calendar/">2027 Calendar</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/circuits/">3D Circuits</a></span></footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  let ALL = [], FILTERED = [], page = 0, onlyRep = false;
  const PER = 50;
  const qEl = document.getElementById('rq');
  const decEl = document.getElementById('rdec');
  const repBtn = document.getElementById('rrep');
  const tbody = document.getElementById('rtbody');
  const cntEl = document.getElementById('rcount');
  const pgEl = document.getElementById('rpage');

  function esc(s) {{ return String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}

  function render() {{
    const total = FILTERED.length;
    const pages = Math.max(1, Math.ceil(total / PER));
    if (page >= pages) page = pages - 1;
    const slice = FILTERED.slice(page * PER, (page + 1) * PER);
    cntEl.textContent = `Showing ${{slice.length}} of ${{total}} matching Formula 1 Grands Prix (1950–2026)`;
    pgEl.textContent = `Page ${{page + 1}} / ${{pages}}`;
    document.getElementById('rprev').disabled = page <= 0;
    document.getElementById('rnext').disabled = page >= pages - 1;

    tbody.innerHTML = slice.map(r => {{
      const [yr, rd, dt, name, cid, cname, win, con, pole, laps, tm, repUrl, repPage, isCls, wIds, poleId, conId] = r;
      const cSlug = cid.replace(/_/g, '-');
      const gpUrl = `${{BASE}}/races/gp/${{yr}}-r${{String(rd).padStart(2,'0')}}/`;
      const wNames = String(win || '').split('/').map(x => x.trim()).filter(Boolean);
      const winHtml = wNames.map((wn, i) => {{
        const wid = (wIds && wIds[i]) ? wIds[i] : '';
        return wid ? `<a href="${{BASE}}/drivers/${{wid}}/"><b>${{esc(wn)}}</b></a>` : `<b>${{esc(wn)}}</b>`;
      }}).join(' / ');
      const conHtml = conId ? `<a href="${{BASE}}/constructors/${{conId}}/">${{esc(con)}}</a>` : esc(con);
      const poleHtml = pole ? (poleId ? `<a href="${{BASE}}/drivers/${{poleId}}/">${{esc(pole)}}</a>` : esc(pole)) : '—';
      let acts = `<a class="act-btn rep" href="${{gpUrl}}">Full Results</a>`;
      if (repUrl) acts += `<a class="act-btn live" href="${{repUrl}}">▶ Replay</a>`;
      return `<tr>` +
        `<td><a href="${{BASE}}/races/season/${{yr}}/"><b>${{yr}}</b></a></td>` +
        `<td class="mono">R${{rd}}</td>` +
        `<td><a href="${{gpUrl}}"><b>${{esc(name)}}</b></a></td>` +
        `<td><a href="${{BASE}}/circuits/${{cSlug}}/">${{esc(cname)}}</a></td>` +
        `<td>${{winHtml}}</td>` +
        `<td>${{conHtml}}</td>` +
        `<td>${{poleHtml}}</td>` +
        `<td class="mono">${{esc(laps || '—')}}</td>` +
        `<td class="mono">${{esc(tm || '—')}}</td>` +
        `<td style="white-space:nowrap">${{acts}}</td>` +
      `</tr>`;
    }}).join('');
  }}

  function apply() {{
    const q = qEl.value.trim().toLowerCase();
    const dec = decEl.value;
    FILTERED = ALL.filter(r => {{
      if (onlyRep && !r[11]) return false;
      if (dec !== 'all' && Math.floor(r[0] / 10) * 10 !== Number(dec)) return false;
      if (q) {{
        const hay = `${{r[0]}} ${{r[3]}} ${{r[5]}} ${{r[6]}} ${{r[7]}} ${{r[8]}}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }}
      return true;
    }});
    page = 0;
    render();
  }}

  fetch('./archive_1950_2026.json').then(r => r.json()).then(data => {{
    ALL = data;
    apply();
  }});
  qEl.addEventListener('input', apply);
  decEl.addEventListener('change', apply);
  repBtn.addEventListener('click', () => {{ onlyRep = !onlyRep; repBtn.classList.toggle('on', onlyRep); apply(); }});
  document.getElementById('rprev').addEventListener('click', () => {{ if (page > 0) {{ page--; render(); }} }});
  document.getElementById('rnext').addEventListener('click', () => {{ page++; render(); }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/races/index.html", "w", encoding="utf-8") as out:
        out.write(races_index)

    # 5. Write docs/robots.txt & docs/sitemap.xml
    with open("docs/robots.txt", "w") as out:
        out.write(
            f"# LLM content guide: {BASE_URL}/llms.txt\n"
            "User-agent: GPTBot\n"
            "User-agent: OAI-SearchBot\n"
            "User-agent: ChatGPT-User\n"
            "User-agent: ClaudeBot\n"
            "User-agent: PerplexityBot\n"
            "Allow: /\n\n"
            "User-agent: *\nAllow: /\n\n"
            f"Sitemap: {BASE_URL}/sitemap.xml\n"
        )

    # Deduplicate sitemap URLs while preserving order
    seen_sm = set()
    dedup_sm = []
    for u, pr, cf in sitemap_urls:
        if u not in seen_sm:
            seen_sm.add(u)
            dedup_sm.append((u, pr, cf))
    sitemap_urls = dedup_sm

    url_xml = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>"
        for u, pr, cf in sitemap_urls
    )
    with open("docs/sitemap.xml", "w") as out:
        out.write(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{url_xml}\n"
            "</urlset>\n"
        )

    print(
        f"Generated docs/robots.txt, docs/sitemap.xml ({len(sitemap_urls)} URLs), "
        f"docs/races/index.html (1950-2026 · {len(all_races)} GPs), "
        f"{len(all_years)} season pages, and {gp_page_count} GP report pages."
    )


if __name__ == "__main__":
    main()
