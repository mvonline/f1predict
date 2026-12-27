#!/usr/bin/env python3
"""Generate static SEO artifacts for f1predict.vafa.one:
- docs/robots.txt
- docs/sitemap.xml
- docs/races/index.html (2023-2026 Grand Prix directory)
- docs/races/<year>-<slug>-gp/index.html (89 pre-rendered GP pages with SportsEvent JSON-LD)
"""
import html
import json
import os
import re
from datetime import datetime, timezone

BASE_URL = "https://f1predict.vafa.one"
F1_PTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

CF_BEACON = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"8062e42f3ebc4730af98e3300bcddc65\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "gp"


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


def render_race_page(s: dict, slug: str, stats: dict, season_links: list) -> str:
    sk = s["session_key"]
    year = s["year"]
    circuit = s["circuit"]
    country = s.get("country") or ""
    url = f"{BASE_URL}/races/{slug}/"
    replay_url = f"{BASE_URL}/?session={sk}"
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
        "url": url,
        "description": desc,
        "image": f"{BASE_URL}/og-card.png",
        "eventStatus": "https://schema.org/EventScheduled",
        "location": {
            "@type": "Place",
            "name": f"{circuit} Circuit",
            "address": {"@type": "PostalAddress", "addressCountry": country or circuit},
        },
        "competitor": [
            {"@type": "Person", "name": r["code"]} for r in rows[:3]
        ],
        "organizer": {
            "@type": "Organization",
            "name": "F1 Battle Radar",
            "url": BASE_URL,
        },
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "Races", "item": f"{BASE_URL}/races/"},
            {"@type": "ListItem", "position": 3, "name": f"{year} {circuit} GP", "item": url},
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
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,sans-serif;line-height:1.55}}
    .wrap{{max-width:960px;margin:0 auto;padding:24px 18px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    .crumb{{font-size:12px;color:#8e8ea8;margin-bottom:12px}}
    h1{{margin:0 0 8px;font-size:26px}} h2{{font-size:16px;margin:24px 0 10px;color:#fff;border-left:3px solid #e10600;padding-left:8px}}
    .cta{{display:inline-block;background:#e10600;color:#fff;font-weight:800;padding:11px 18px;border-radius:6px;margin:14px 0 18px}}
    .cta:hover{{text-decoration:none;filter:brightness(1.08)}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:14px 0}}
    .kpi{{background:#181824;border:1px solid #28283a;border-radius:6px;padding:12px}}
    .kpi .k{{font-size:11px;color:#8e8ea8;text-transform:uppercase}} .kpi .v{{font-size:20px;font-weight:800;margin-top:4px}}
    table{{width:100%;border-collapse:collapse;background:#181824;border-radius:6px;overflow:hidden;font-family:ui-monospace,monospace;font-size:12.5px}}
    th,td{{padding:8px 10px;border-bottom:1px solid #242436;text-align:left}} th{{color:#8e8ea8;font-size:11px;text-transform:uppercase}}
    .chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}}
    .chip{{background:#181824;border:1px solid #2a2a3e;padding:4px 9px;border-radius:4px;font-size:12px;color:#d6d6e6}}
    .top-nav{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:0 0 14px;border-bottom:2px solid #e10600;margin-bottom:16px}}
    .top-nav .brand{{display:flex;align-items:center;gap:8px;color:#fff;font-weight:900;letter-spacing:1px;font-size:14px;text-decoration:none}}
    .top-nav .brand-dot{{width:8px;height:20px;background:#e10600;transform:skewX(-16deg);display:inline-block}}
    .top-nav .nav-links{{display:flex;flex-wrap:wrap;gap:6px}}
    .top-nav .nav-link{{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:5px 10px;border-radius:5px;font-size:12px;font-weight:600;text-decoration:none}}
    .top-nav .nav-link:hover,.top-nav .nav-link.active{{border-color:#e10600;color:#fff;text-decoration:none}}
    .top-nav .nav-link.active{{background:rgba(225,6,0,.16)}}
  </style>
</head>
<body>
<div class="wrap">
  <header class="top-nav"><a class="brand" href="{BASE_URL}/"><span class="brand-dot"></span><span>F1 BATTLE RADAR</span></a><nav class="nav-links"><a class="nav-link" href="{BASE_URL}/">⚡ Live Telemetry</a><a class="nav-link active" href="{BASE_URL}/races/">🏁 2023–2026 Races</a><a class="nav-link" href="{BASE_URL}/classic/">📼 Classic 2021–2022</a><a class="nav-link" href="{BASE_URL}/circuits/">🗺️ F1 Circuits Wiki</a></nav></header>
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/races/">Races</a> / {year} {html.escape(circuit)} GP</nav>
  <h1>{year} {html.escape(circuit)} Grand Prix{f" ({html.escape(country)})" if country else ""}</h1>
  <p style="color:#b8b8cc;margin:0">{html.escape(desc)}</p>
  <a class="cta" href="{replay_url}">▶ Launch Interactive Telemetry &amp; ML Replay</a>

  <div class="kpis">
    <div class="kpi"><div class="k">Podium</div><div class="v">🥇 {p1} · 🥈 {p2} · 🥉 {p3}</div></div>
    <div class="kpi"><div class="k">Race Distance</div><div class="v">{stats['total_laps']} Laps</div></div>
    <div class="kpi"><div class="k">Confirmed Overtakes</div><div class="v" style="color:#e10600">{stats['overtakes']}</div></div>
    <div class="kpi"><div class="k">ML Battle Alerts</div><div class="v" style="color:#00d2be">{stats['alerts']}</div></div>
    <div class="kpi"><div class="k">Safety Car / Red Laps</div><div class="v">{stats['sc_laps']}</div></div>
  </div>

  <h2>Race Classification (Click any driver to spotlight in replay)</h2>
  <table>
    <thead><tr><th>Pos</th><th>Driver</th><th>±</th><th>Gap</th><th>Stops</th><th>Tyres</th><th>Pts</th></tr></thead>
    <tbody>{"".join(table_rows)}</tbody>
  </table>

  <h2>More {year} Season Grand Prix Replays</h2>
  <div class="chips">{other_links}</div>
</div>
{CF_BEACON}
</body>
</html>
"""


def main():
    with open("docs/demos/sessions.json") as f:
        sessions = json.load(f)["sessions"]

    sessions_sorted = sorted(sessions, key=lambda x: (x["year"], x["session_key"]))
    by_year = {}
    slug_map = {}
    used_slugs = set()
    for s in sessions_sorted:
        base = f"{s['year']}-{slugify(s['circuit'])}-gp"
        slug = base if base not in used_slugs else f"{base}-{s['session_key']}"
        used_slugs.add(slug)
        slug_map[s["session_key"]] = slug
        by_year.setdefault(s["year"], []).append((s, slug))

    os.makedirs("docs/races", exist_ok=True)
    sitemap_urls = [
        (f"{BASE_URL}/", "1.0", "daily"),
        (f"{BASE_URL}/races/", "0.9", "weekly"),
        (f"{BASE_URL}/classic/", "0.8", "monthly"),
        (f"{BASE_URL}/circuits/", "0.9", "weekly"),
    ]
    # Include all generated F1 Circuits Wiki pages in sitemap.xml
    if os.path.exists("data/circuits_sitemap_urls.json"):
        with open("data/circuits_sitemap_urls.json") as cf:
            for cu in json.load(cf):
                if cu != f"{BASE_URL}/circuits/":
                    sitemap_urls.append((cu, "0.8", "monthly"))

    index_sections = []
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
                out.write(render_race_page(s, slug, stats, season_links))
            sitemap_urls.append((f"{BASE_URL}/races/{slug}/", "0.8", "monthly"))
            p1 = stats["final_rows"][0]["code"] if stats["final_rows"] else "--"
            cards.append(
                f"<a class='card' href='{BASE_URL}/races/{slug}/'>"
                f"<strong>{html.escape(s['circuit'])} GP</strong>"
                f"<span class='sub'>{html.escape(s.get('country') or '')} · 🏆 {p1} · {stats['overtakes']} overtakes</span>"
                f"</a>"
            )
        index_sections.append(f"<h2>{yr} Formula 1 Season ({len(cards)} Races)</h2><div class='grid'>{''.join(cards)}</div>")

    # Write docs/races/index.html
    races_index = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>F1 2023–2026 Grand Prix Archive &amp; Telemetry Replays · F1 Battle Radar</title>
  <meta name="description" content="Browse all 89 Formula 1 Grand Prix telemetry replays (2023–2026) with ML overtake predictions, undercut radar, energy clipping, and full race results.">
  <link rel="canonical" href="{BASE_URL}/races/">
  <meta property="og:title" content="F1 2023–2026 Grand Prix Archive · F1 Battle Radar">
  <meta property="og:description" content="89 full Formula 1 races (2023–2026) with ML battle predictions, pit strategy simulator, and live telemetry replay.">
  <meta property="og:url" content="{BASE_URL}/races/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <style>
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,sans-serif}}
    .wrap{{max-width:1040px;margin:0 auto;padding:24px 18px}}
    a{{color:#00d2be;text-decoration:none}} h1{{margin:0 0 8px}}
    h2{{margin:26px 0 10px;font-size:17px;border-left:3px solid #e10600;padding-left:8px}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}}
    .card{{display:block;background:#181824;border:1px solid #28283a;border-radius:6px;padding:12px;color:#fff}}
    .card:hover{{border-color:#e10600}}
    .sub{{display:block;font-size:12px;color:#9a9ab0;margin-top:4px;font-family:ui-monospace,monospace}}
    .top-nav{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:0 0 14px;border-bottom:2px solid #e10600;margin-bottom:18px}}
    .top-nav .brand{{display:flex;align-items:center;gap:8px;color:#fff;font-weight:900;letter-spacing:1px;font-size:14px;text-decoration:none}}
    .top-nav .brand-dot{{width:8px;height:20px;background:#e10600;transform:skewX(-16deg);display:inline-block}}
    .top-nav .nav-links{{display:flex;flex-wrap:wrap;gap:6px}}
    .top-nav .nav-link{{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:5px 10px;border-radius:5px;font-size:12px;font-weight:600;text-decoration:none}}
    .top-nav .nav-link:hover,.top-nav .nav-link.active{{border-color:#e10600;color:#fff;text-decoration:none}}
    .top-nav .nav-link.active{{background:rgba(225,6,0,.16)}}
  </style>
</head>
<body>
<div class="wrap">
  <header class="top-nav"><a class="brand" href="{BASE_URL}/"><span class="brand-dot"></span><span>F1 BATTLE RADAR</span></a><nav class="nav-links"><a class="nav-link" href="{BASE_URL}/">⚡ Live Telemetry</a><a class="nav-link active" href="{BASE_URL}/races/">🏁 2023–2026 Races</a><a class="nav-link" href="{BASE_URL}/classic/">📼 Classic 2021–2022</a><a class="nav-link" href="{BASE_URL}/circuits/">🗺️ F1 Circuits Wiki</a></nav></header>
  <h1>Formula 1 Grand Prix Telemetry Archive (2023–2026)</h1>
  <p style="color:#b8b8cc">Every race includes pre-rendered classification results, overtake counts, and a 1-click launch into the interactive F1 Battle Radar telemetry dashboard.</p>
  {"".join(index_sections)}
</div>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/races/index.html", "w") as out:
        out.write(races_index)

    # Write docs/robots.txt
    with open("docs/robots.txt", "w") as out:
        out.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n")

    # Write docs/sitemap.xml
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

    print(f"Generated docs/robots.txt, docs/sitemap.xml ({len(sitemap_urls)} URLs), docs/races/index.html, and {len(sitemap_urls)-2} race pages.")


if __name__ == "__main__":
    main()
