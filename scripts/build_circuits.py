#!/usr/bin/env python3
"""Generate the Formula 1 Circuits Wiki static site under docs/circuits/:
- docs/circuits/index.html (Interactive directory of all 78 active & historic F1 circuits)
- docs/circuits/<slug>/index.html (78 individual circuit encyclopedia pages with
  winners across all years, records, layout change timelines, facts, SVG track maps,
  and 1-click links to F1 Battle Radar telemetry replays)
"""
import html
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from circuits_wiki_active import ACTIVE_AND_MODERN
from circuits_wiki_historic import HISTORIC_CLASSIC

BASE_URL = "https://f1predict.vafa.one"
RAW_PATH = "data/circuits_raw.json"

CF_BEACON = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"8062e42f3ebc4730af98e3300bcddc65\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)

COUNTRY_FLAG = {
    "Australia": "🇦🇺",
    "Austria": "🇦🇹",
    "Azerbaijan": "🇦🇿",
    "Bahrain": "🇧🇭",
    "Belgium": "🇧🇪",
    "Brazil": "🇧🇷",
    "Canada": "🇨🇦",
    "China": "🇨🇳",
    "France": "🇫🇷",
    "Germany": "🇩🇪",
    "Hungary": "🇭🇺",
    "India": "🇮🇳",
    "Italy": "🇮🇹",
    "Japan": "🇯🇵",
    "Korea": "🇰🇷",
    "Malaysia": "🇲🇾",
    "Mexico": "🇲🇽",
    "Monaco": "🇲🇨",
    "Morocco": "🇲🇦",
    "Netherlands": "🇳🇱",
    "Portugal": "🇵🇹",
    "Qatar": "🇶🇦",
    "Russia": "🇷🇺",
    "Saudi Arabia": "🇸🇦",
    "Singapore": "🇸🇬",
    "South Africa": "🇿🇦",
    "Spain": "🇪🇸",
    "Sweden": "🇸🇪",
    "Switzerland": "🇨🇭",
    "Turkey": "🇹🇷",
    "UAE": "🇦🇪",
    "United Arab Emirates": "🇦🇪",
    "UK": "🇬🇧",
    "United Kingdom": "🇬🇧",
    "USA": "🇺🇸",
    "United States": "🇺🇸",
    "Argentina": "🇦🇷",
}

# Map Jolpica circuitId -> substring matching docs/demos/sessions.json circuit names
CIRCUIT_SESSION_MATCH = {
    "albert_park": ["melbourne"],
    "americas": ["austin"],
    "bahrain": ["sakhir"],
    "baku": ["baku"],
    "catalunya": ["catalunya"],
    "hungaroring": ["hungaroring"],
    "imola": ["imola"],
    "interlagos": ["interlagos"],
    "istanbul": ["istanbul"],
    "jeddah": ["jeddah"],
    "losail": ["lusail", "losail"],
    "madring": ["madring"],
    "marina_bay": ["singapore", "marina bay"],
    "miami": ["miami"],
    "monaco": ["monte carlo", "monaco"],
    "monza": ["monza"],
    "portimao": ["portimao", "portimão", "algarve"],
    "red_bull_ring": ["spielberg", "red bull ring"],
    "ricard": ["paul ricard", "le castellet"],
    "rodriguez": ["mexico city"],
    "sepang": ["kuala lumpur", "sepang"],
    "shanghai": ["shanghai"],
    "silverstone": ["silverstone"],
    "sochi": ["sochi"],
    "spa": ["spa-francorchamps", "spa"],
    "suzuka": ["suzuka"],
    "vegas": ["las vegas"],
    "villeneuve": ["montreal"],
    "yas_marina": ["yas marina"],
    "zandvoort": ["zandvoort"],
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "circuit"


def circuit_slug(cid: str) -> str:
    return cid.replace("_", "-").lower()


def load_replay_sessions():
    """Load 2023-2026 (main) and 2021-2022 (classic) sessions + track JSON paths."""
    main_sessions = []
    if os.path.exists("docs/demos/sessions.json"):
        main_sessions = json.load(open("docs/demos/sessions.json")).get("sessions", [])
    classic_sessions = []
    if os.path.exists("docs/classic/demos/sessions.json"):
        classic_sessions = json.load(open("docs/classic/demos/sessions.json")).get("sessions", [])

    # Build race-page slugs matching build_seo.py
    main_sorted = sorted(main_sessions, key=lambda x: (x["year"], x["session_key"]))
    used = set()
    main_with_slug = []
    for s in main_sorted:
        base = f"{s['year']}-{slugify(s['circuit'])}-gp"
        sl = base if base not in used else f"{base}-{s['session_key']}"
        used.add(sl)
        s_copy = dict(s)
        s_copy["race_slug"] = sl
        s_copy["track_file"] = f"docs/demos/track_{s['session_key']}.json"
        s_copy["is_classic"] = False
        main_with_slug.append(s_copy)

    classic_with_info = []
    for s in sorted(classic_sessions, key=lambda x: (x["year"], x["session_key"])):
        s_copy = dict(s)
        s_copy["race_slug"] = None
        s_copy["track_file"] = f"docs/classic/demos/track_{s['session_key']}.json"
        s_copy["is_classic"] = True
        classic_with_info.append(s_copy)

    return main_with_slug + classic_with_info


def match_sessions_for_circuit(cid: str, all_sessions: list) -> list:
    patterns = CIRCUIT_SESSION_MATCH.get(cid, [])
    if not patterns:
        return []
    matched = []
    for s in all_sessions:
        cname = (s.get("circuit") or "").lower()
        if any(p in cname for p in patterns):
            matched.append(s)
    matched.sort(key=lambda x: (x["year"], x["session_key"]), reverse=True)
    return matched


def build_track_svg(track_file: str, w: int = 340, h: int = 200, pad: int = 18, mini: bool = False) -> str:
    if not track_file or not os.path.exists(track_file):
        return ""
    try:
        pts = json.load(open(track_file))
    except Exception:
        return ""
    if not pts or len(pts) < 10:
        return ""
    # Subsample if huge
    step = max(1, len(pts) // 180)
    sampled = pts[::step]
    xs = [p["x"] for p in sampled]
    ys = [p["y"] for p in sampled]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    dx = max(max_x - min_x, 1e-6)
    dy = max(max_y - min_y, 1e-6)
    scale = min((w - 2 * pad) / dx, (h - 2 * pad) / dy)
    ox = (w - dx * scale) / 2.0
    oy = (h - dy * scale) / 2.0

    coords = []
    for p in sampled:
        px = ox + (p["x"] - min_x) * scale
        py = oy + (p["y"] - min_y) * scale
        coords.append(f"{px:.1f},{py:.1f}")
    poly = " ".join(coords)
    sx = ox + (sampled[0]["x"] - min_x) * scale
    sy = oy + (sampled[0]["y"] - min_y) * scale

    if mini:
        return (
            f'<svg class="mini-track" viewBox="0 0 {w} {h}" aria-hidden="true">'
            f'<polygon points="{poly}" fill="none" stroke="#e10600" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
            f"</svg>"
        )
    return (
        f'<svg class="hero-track" viewBox="0 0 {w} {h}" role="img" aria-label="Circuit track layout map">'
        f'<polygon points="{poly}" fill="none" stroke="#2c2c42" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<polygon points="{poly}" fill="none" stroke="#e10600" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5" fill="#00d2be" stroke="#0e0e14" stroke-width="2"/>'
        f"</svg>"
    )


def nav_bar(active: str = "circuits") -> str:
    links = [
        (f"{BASE_URL}/", "⚡ Live Telemetry", "live"),
        (f"{BASE_URL}/races/", "🏁 2023–2026 Races", "races"),
        (f"{BASE_URL}/classic/", "📼 Classic 2021–2022", "classic"),
        (f"{BASE_URL}/circuits/", "🗺️ F1 Circuits Wiki", "circuits"),
    ]
    items = []
    for href, label, key in links:
        cls = "nav-link active" if key == active else "nav-link"
        items.append(f'<a class="{cls}" href="{href}">{label}</a>')
    return (
        '<header class="top-nav">'
        f'<a class="brand" href="{BASE_URL}/"><span class="brand-dot"></span><span>F1 BATTLE RADAR</span></a>'
        f'<nav class="nav-links" aria-label="Primary Navigation">{"".join(items)}</nav>'
        "</header>"
    )


SHARED_NAV_CSS = """
  .top-nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid #e10600;margin-bottom:20px}
  .brand{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}
  .brand:hover{text-decoration:none}
  .brand-dot{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}
  .nav-links{display:flex;flex-wrap:wrap;gap:6px}
  .nav-link{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none;transition:border-color .15s,color .15s}
  .nav-link:hover{border-color:#e10600;color:#fff;text-decoration:none}
  .nav-link.active{border-color:#e10600;background:rgba(225,6,0,.16);color:#fff}
"""


def render_circuit_page(c: dict, wiki: dict, races: list, sessions: list, related: list) -> str:
    cid = c["circuitId"]
    slug = circuit_slug(cid)
    name = c["circuitName"]
    loc = c.get("Location", {})
    locality = loc.get("locality") or ""
    country = loc.get("country") or ""
    lat = loc.get("lat") or ""
    lng = loc.get("long") or ""
    flag = COUNTRY_FLAG.get(country, "🏁")
    wiki_url = c.get("url") or ""
    url = f"{BASE_URL}/circuits/{slug}/"

    is_active = wiki["status"] == "active"
    status_badge = (
        '<span class="badge active">🟢 ACTIVE · 2026 F1 CALENDAR</span>'
        if is_active
        else '<span class="badge historic">🏛 HISTORIC / FORMER F1 CIRCUIT</span>'
    )

    total_gps = len(races)
    years = [r["year"] for r in races]
    first_yr = min(years) if years else wiki.get("opened")
    last_yr = max(years) if years else wiki.get("opened")
    span_str = f"{first_yr}–{last_yr}" if first_yr and last_yr and first_yr != last_yr else str(first_yr or "2026")

    # Compute driver wins, constructor wins, pole leaders
    driver_wins = Counter()
    driver_win_years = {}
    constructor_wins = Counter()
    pole_counts = Counter()
    for r in races:
        for w in [x.strip() for x in r["winner"].split("/")]:
            driver_wins[w] += 1
            driver_win_years.setdefault(w, []).append(r["year"])
        constructor_wins[r["constructor"]] += 1
        if r.get("pole") and r["pole"].get("driver"):
            pole_counts[r["pole"]["driver"]] += 1

    top_drv_name, top_drv_cnt = driver_wins.most_common(1)[0] if driver_wins else ("TBD", 0)
    top_con_name, top_con_cnt = constructor_wins.most_common(1)[0] if constructor_wins else ("TBD", 0)
    top_pole_name, top_pole_cnt = pole_counts.most_common(1)[0] if pole_counts else ("--", 0)

    lr = wiki["lap_record"]
    lr_str = f"{lr['time']} ({lr['driver']}, {lr['year']})"

    # Track SVG from latest available session
    track_svg = ""
    for s in sessions:
        if os.path.exists(s["track_file"]):
            track_svg = build_track_svg(s["track_file"], w=340, h=200)
            if track_svg:
                break

    title = f"{name} · F1 Circuit Wiki, Winners ({span_str}), Lap Records & Layout History"
    desc = (
        f"Complete Formula 1 encyclopedia for {name} ({locality}, {country}). "
        f"{total_gps} F1 Championship GPs ({span_str}), {wiki['length_km']} km, {wiki['turns']} turns. "
        f"Lap record: {lr_str}. Most wins: {top_drv_name} ({top_drv_cnt}). Full winners list, layout changes & facts."
    )

    ld_place = {
        "@context": "https://schema.org",
        "@type": "SportsActivityLocation",
        "name": name,
        "url": url,
        "description": wiki["summary"],
        "address": {
            "@type": "PostalAddress",
            "addressLocality": locality,
            "addressCountry": country,
        },
    }
    if lat and lng:
        ld_place["geo"] = {"@type": "GeoCoordinates", "latitude": lat, "longitude": lng}
    if wiki_url:
        ld_place["sameAs"] = wiki_url

    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "F1 Circuits Wiki", "item": f"{BASE_URL}/circuits/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }

    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f"Who has the most Formula 1 wins at {name}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": (
                        f"{top_drv_name} holds the record with {top_drv_cnt} wins at {name}, "
                        f"while {top_con_name} leads among constructors with {top_con_cnt} victories."
                        if top_drv_cnt > 0
                        else f"{name} makes its Formula 1 debut in 2026."
                    ),
                },
            },
            {
                "@type": "Question",
                "name": f"What is the official F1 lap record at {name}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"The official F1 race lap record at {name} is {lr['time']}, set by {lr['driver']} in {lr['year']} ({lr['car']}).",
                },
            },
            {
                "@type": "Question",
                "name": f"How long is {name} and how many turns does it have?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"{name} is {wiki['length_km']} km long with {wiki['turns']} turns ({wiki['direction']}, {wiki['type']}). It has hosted {total_gps} Formula 1 World Championship Grands Prix ({span_str}).",
                },
            },
        ],
    }

    # Replay links block
    replay_html = ""
    if sessions:
        chips = []
        for s in sessions:
            if s["is_classic"]:
                href = f"{BASE_URL}/classic/?session={s['session_key']}"
                lbl = f"▶ {s['year']} Replay (Classic)"
                chips.append(f'<a class="replay-chip classic" href="{href}">{html.escape(lbl)}</a>')
            else:
                rp_href = f"{BASE_URL}/races/{s['race_slug']}/"
                live_href = f"{BASE_URL}/?session={s['session_key']}"
                chips.append(
                    f'<span class="replay-pair">'
                    f'<a class="replay-chip" href="{live_href}">▶ {s["year"]} Live Telemetry</a>'
                    f'<a class="replay-sub" href="{rp_href}" title="View {s["year"]} race summary & classification">Report</a>'
                    f"</span>"
                )
        replay_html = (
            '<section class="card-panel replay-box">'
            '<h2>📡 Interactive F1 Battle Radar Telemetry Replays</h2>'
            '<p class="muted" style="margin:0 0 10px;font-size:13px">Launch real telemetry replay, ML overtake predictions, undercut radar, and lap-by-lap charts for this circuit:</p>'
            f'<div class="replay-chips">{"".join(chips)}</div>'
            "</section>"
        )

    # Driver & Constructor leaderboards
    drv_rows = []
    for drv, cnt in driver_wins.most_common(8):
        yrs_list = sorted(driver_win_years[drv])
        yrs_txt = ", ".join(str(y) for y in yrs_list)
        drv_rows.append(
            f"<tr><td><b>{html.escape(drv)}</b></td><td class='num'>{cnt}</td><td class='yrs'>{yrs_txt}</td></tr>"
        )
    con_rows = []
    for con, cnt in constructor_wins.most_common(8):
        con_rows.append(f"<tr><td><b>{html.escape(con)}</b></td><td class='num'>{cnt}</td></tr>")

    # Signature corners
    corners_html = "".join(
        f'<span class="corner-chip">{html.escape(cn)}</span>'
        for cn in wiki.get("signature_corners", [])
    )

    # Layout changes timeline
    layout_items = []
    for lc in wiki.get("layout_changes", []):
        layout_items.append(
            f'<div class="tl-item">'
            f'<div class="tl-year">{html.escape(str(lc["year"]))}</div>'
            f'<div class="tl-body">{html.escape(lc["change"])}</div>'
            f"</div>"
        )

    # Facts list
    facts_items = "".join(f"<li>{html.escape(ft)}</li>" for ft in wiki.get("facts", []))

    # Chronological Winners Table (1950-2026)
    race_rows = []
    for r in races:
        pole_txt = html.escape(r["pole"]["driver"]) if r.get("pole") else "—"
        fl = r.get("fastest_lap")
        fl_txt = (
            f"{html.escape(fl['time'])} <span class='sub-drv'>({html.escape(fl['driver'])})</span>"
            if fl and fl.get("time")
            else "—"
        )
        race_rows.append(
            f"<tr>"
            f"<td><b>{r['year']}</b></td>"
            f"<td>{html.escape(r['raceName'])}</td>"
            f"<td><b>{html.escape(r['winner'])}</b></td>"
            f"<td>{html.escape(r['constructor'])}</td>"
            f"<td>{pole_txt}</td>"
            f"<td>{html.escape(str(r.get('laps') or '—'))}</td>"
            f"<td class='mono'>{html.escape(r.get('time') or '—')}</td>"
            f"<td class='mono'>{fl_txt}</td>"
            f"</tr>"
        )
    winners_table_html = (
        f'<div class="table-wrap"><table>'
        f"<thead><tr><th>Year</th><th>Grand Prix</th><th>Winner</th><th>Constructor</th><th>Pole</th><th>Laps</th><th>Time</th><th>Fastest Lap</th></tr></thead>"
        f"<tbody>{''.join(race_rows)}</tbody></table></div>"
        if race_rows
        else '<p class="muted">Inaugural Formula 1 World Championship Grand Prix scheduled for 2026 — check back after lights out!</p>'
    )

    # Related circuits chips
    rel_chips = "".join(
        f'<a class="chip" href="{BASE_URL}/circuits/{circuit_slug(rc["circuitId"])}/">'
        f'{COUNTRY_FLAG.get(rc["Location"]["country"], "🏁")} {html.escape(rc["circuitName"])}</a>'
        for rc in related
    )

    maps_link = (
        f' · <a href="https://www.google.com/maps?q={lat},{lng}" target="_blank" rel="noopener">📍 {lat}, {lng}</a>'
        if lat and lng
        else ""
    )
    wiki_ref = (
        f' · <a href="{html.escape(wiki_url)}" target="_blank" rel="noopener">Wikipedia ↗</a>'
        if wiki_url
        else ""
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_place, separators=(",", ":"))}</script>
  <script type="application/ld+json">{json.dumps(ld_crumb, separators=(",", ":"))}</script>
  <script type="application/ld+json">{json.dumps(ld_faq, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.6}}
    .wrap{{max-width:1100px;margin:0 auto;padding:12px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {SHARED_NAV_CSS}
    .crumb{{font-size:12px;color:#8e8ea8;margin-bottom:14px}}
    .hero{{display:grid;grid-template-columns:1fr auto;gap:20px;align-items:center;background:#161622;border:1px solid #28283c;border-radius:10px;padding:22px}}
    @media(max-width:780px){{.hero{{grid-template-columns:1fr}}}}
    .badge{{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.7px;padding:4px 10px;border-radius:99px;margin-bottom:10px;font-family:ui-monospace,monospace}}
    .badge.active{{background:rgba(0,210,106,.14);color:#00e075;border:1px solid rgba(0,210,106,.38)}}
    .badge.historic{{background:rgba(255,214,0,.12);color:#ffd600;border:1px solid rgba(255,214,0,.35)}}
    h1{{margin:0 0 6px;font-size:30px;line-height:1.2}}
    .loc-line{{font-size:13.5px;color:#a8a8be;margin:0 0 12px}}
    .summary{{color:#d8d8e8;margin:0;font-size:15px}}
    .hero-track-box{{background:#101018;border:1px solid #262638;border-radius:8px;padding:10px;text-align:center}}
    .hero-track{{width:280px;max-width:100%;height:auto;display:block}}
    .track-cap{{font-size:10.5px;color:#8e8ea8;margin-top:4px;font-family:ui-monospace,monospace}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:18px 0}}
    .kpi{{background:#181824;border:1px solid #28283a;border-radius:8px;padding:13px 14px}}
    .kpi .k{{font-size:11px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.6px}}
    .kpi .v{{font-size:19px;font-weight:800;margin-top:4px;color:#fff}}
    .kpi .s{{font-size:11.5px;color:#9a9ab4;margin-top:2px}}
    h2{{font-size:17px;margin:26px 0 12px;color:#fff;border-left:3px solid #e10600;padding-left:10px}}
    .card-panel{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:16px 18px;margin:18px 0}}
    .card-panel h2{{margin-top:0}}
    .muted{{color:#9a9ab4}}
    .replay-chips{{display:flex;flex-wrap:wrap;gap:8px}}
    .replay-pair{{display:inline-flex;border-radius:6px;overflow:hidden;border:1px solid #303048}}
    .replay-chip{{display:inline-block;background:#e10600;color:#fff;font-weight:700;font-size:12.5px;padding:7px 12px;text-decoration:none}}
    .replay-chip:hover{{filter:brightness(1.1);text-decoration:none}}
    .replay-chip.classic{{background:#282840;border:1px solid #3c3c5c;border-radius:6px;color:#00d2be}}
    .replay-sub{{display:inline-block;background:#1e1e30;color:#d0d0e6;font-size:12px;padding:7px 10px;text-decoration:none;border-left:1px solid #303048}}
    .replay-sub:hover{{background:#2a2a42;color:#fff;text-decoration:none}}
    .two-col{{display:grid;grid-template-columns:1.25fr 1fr;gap:16px;margin:18px 0}}
    @media(max-width:780px){{.two-col{{grid-template-columns:1fr}}}}
    .table-wrap{{overflow-x:auto;border:1px solid #28283c;border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:#161622;font-size:13px}}
    th,td{{padding:9px 11px;border-bottom:1px solid #232336;text-align:left;vertical-align:top}}
    th{{background:#1c1c2c;color:#9a9ab4;font-size:11px;text-transform:uppercase;letter-spacing:.5px;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}}
    tr:hover td{{background:#1c1c2b}}
    .num{{font-family:ui-monospace,monospace;font-weight:800;color:#00d2be;white-space:nowrap}}
    .yrs{{font-size:11.5px;color:#9a9ab4;font-family:ui-monospace,monospace}}
    .mono{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .sub-drv{{color:#9a9ab4;font-family:system-ui,sans-serif;font-size:11.5px}}
    .corners{{display:flex;flex-wrap:wrap;gap:8px}}
    .corner-chip{{background:#1c1c2c;border:1px solid #32324c;padding:6px 11px;border-radius:6px;font-size:12.5px;color:#e6e6f4;font-weight:600}}
    .timeline{{border-left:2px solid #e10600;margin-left:8px;padding-left:18px;display:flex;flex-direction:column;gap:14px}}
    .tl-item{{position:relative}}
    .tl-item::before{{content:"";position:absolute;left:-24px;top:5px;width:10px;height:10px;border-radius:50%;background:#e10600;border:2px solid #0e0e14}}
    .tl-year{{font-family:ui-monospace,monospace;font-weight:800;color:#00d2be;font-size:13px}}
    .tl-body{{color:#d8d8e8;font-size:14px;margin-top:2px}}
    .facts-list{{margin:0;padding-left:20px;color:#d8d8e8}}
    .facts-list li{{margin-bottom:8px}}
    .chips{{display:flex;flex-wrap:wrap;gap:7px;margin-top:8px}}
    .chip{{background:#181824;border:1px solid #2b2b40;padding:6px 11px;border-radius:5px;font-size:12.5px;color:#d8d8ea}}
    .chip:hover{{border-color:#e10600;color:#fff;text-decoration:none}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  {nav_bar("circuits")}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/circuits/">F1 Circuits Wiki</a> / {html.escape(name)}</nav>

  <section class="hero">
    <div>
      {status_badge}
      <h1>{flag} {html.escape(name)}</h1>
      <p class="loc-line">{html.escape(locality)}, {html.escape(country)} · {html.escape(wiki["continent"])} · Opened {wiki["opened"]}{maps_link}{wiki_ref}</p>
      <p class="summary">{html.escape(wiki["summary"])}</p>
    </div>
    {f'<div class="hero-track-box">{track_svg}<div class="track-cap">GPS Track Layout · Cyan dot = Start/Finish</div></div>' if track_svg else ''}
  </section>

  <section class="kpis" aria-label="Circuit Key Facts">
    <div class="kpi"><div class="k">F1 GPs Hosted</div><div class="v" style="color:#e10600">{total_gps}</div><div class="s">{html.escape(span_str)}</div></div>
    <div class="kpi"><div class="k">Circuit Length</div><div class="v">{wiki["length_km"]:.3f} km</div><div class="s">{wiki["turns"]} turns · {html.escape(wiki["direction"])}</div></div>
    <div class="kpi"><div class="k">Circuit Type</div><div class="v" style="font-size:16px">{html.escape(wiki["type"])}</div><div class="s">Opened {wiki["opened"]}</div></div>
    <div class="kpi"><div class="k">Official Lap Record</div><div class="v" style="color:#00d2be">{html.escape(lr["time"])}</div><div class="s">{html.escape(lr["driver"])} ({lr["year"]}, {html.escape(lr["car"])})</div></div>
    <div class="kpi"><div class="k">Most Wins (Driver)</div><div class="v" style="font-size:16px">{html.escape(top_drv_name)}</div><div class="s">{top_drv_cnt} victories · Poles leader: {html.escape(top_pole_name)} ({top_pole_cnt})</div></div>
    <div class="kpi"><div class="k">Most Wins (Team)</div><div class="v" style="font-size:16px">{html.escape(top_con_name)}</div><div class="s">{top_con_cnt} constructor wins</div></div>
  </section>

  {replay_html}

  <section class="two-col">
    <div>
      <h2>🏆 Most Wins by Driver</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Driver</th><th>Wins</th><th>Years</th></tr></thead>
          <tbody>{"".join(drv_rows) if drv_rows else '<tr><td colspan="3" class="muted">Debuting in 2026</td></tr>'}</tbody>
        </table>
      </div>
    </div>
    <div>
      <h2>🏎 Most Wins by Constructor</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Constructor</th><th>Wins</th></tr></thead>
          <tbody>{"".join(con_rows) if con_rows else '<tr><td colspan="2" class="muted">Debuting in 2026</td></tr>'}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="card-panel">
    <h2>🎯 Signature Corners &amp; Track Sections</h2>
    <div class="corners">{corners_html}</div>
  </section>

  <section class="card-panel">
    <h2>📐 Layout Changes &amp; Historical Evolution</h2>
    <div class="timeline">{"".join(layout_items)}</div>
  </section>

  <section class="card-panel">
    <h2>📚 Key Records, Trivia &amp; Milestones</h2>
    <ul class="facts-list">{facts_items}</ul>
  </section>

  <section>
    <h2>🏁 All Formula 1 World Championship Winners at {html.escape(name)} ({total_gps})</h2>
    {winners_table_html}
  </section>

  <section style="margin-top:28px">
    <h2>🗺️ Explore More Formula 1 Circuits</h2>
    <div class="chips">{rel_chips}</div>
  </section>

  <footer>
    <span>F1 Battle Radar · F1 Circuits Encyclopedia (1950–2026) · Historical results via Jolpica/Ergast F1 API</span>
    <span><a href="{BASE_URL}/circuits/">All 78 F1 Circuits</a> · <a href="{BASE_URL}/races/">2023–2026 Races</a> · <a href="{BASE_URL}/classic/">Classic 2021–2022</a></span>
  </footer>
</div>
{CF_BEACON}
</body>
</html>
"""


def render_directory_page(entries: list) -> str:
    total_circuits = len(entries)
    active_count = sum(1 for e in entries if e["wiki"]["status"] == "active")
    historic_count = total_circuits - active_count
    total_gps = sum(len(e["races"]) for e in entries)

    # Sort default: Active first, then most GPs hosted
    entries_sorted = sorted(
        entries,
        key=lambda e: (0 if e["wiki"]["status"] == "active" else 1, -len(e["races"]), e["circuit"]["circuitName"]),
    )

    cards_html = []
    for e in entries_sorted:
        c = e["circuit"]
        w = e["wiki"]
        races = e["races"]
        cid = c["circuitId"]
        slug = circuit_slug(cid)
        name = c["circuitName"]
        loc = c["Location"]
        country = loc.get("country") or ""
        locality = loc.get("locality") or ""
        flag = COUNTRY_FLAG.get(country, "🏁")
        gp_cnt = len(races)
        years = [r["year"] for r in races]
        first_yr = min(years) if years else w["opened"]
        last_yr = max(years) if years else w["opened"]
        span = f"{first_yr}–{last_yr}" if first_yr != last_yr else str(first_yr)

        dw = Counter()
        for r in races:
            for dr in [x.strip() for x in r["winner"].split("/")]:
                dw[dr] += 1
        top_drv, top_cnt = dw.most_common(1)[0] if dw else ("2026 Debut", 0)
        top_str = f"🏆 {top_drv} ({top_cnt})" if top_cnt > 0 else "🆕 2026 Debut"

        has_replay = len(e["sessions"]) > 0
        mini_svg = ""
        for s in e["sessions"]:
            if os.path.exists(s["track_file"]):
                mini_svg = build_track_svg(s["track_file"], w=96, h=60, pad=6, mini=True)
                if mini_svg:
                    break

        st = w["status"]
        badge = '<span class="pill active">ACTIVE</span>' if st == "active" else '<span class="pill historic">HISTORIC</span>'
        replay_pill = '<span class="pill replay">📡 REPLAY</span>' if has_replay else ""
        search_blob = f"{name} {locality} {country} {w['continent']} {top_drv} {st}".lower()

        cards_html.append(
            f'<a class="c-card" href="{BASE_URL}/circuits/{slug}/" '
            f'data-status="{st}" data-continent="{html.escape(w["continent"])}" '
            f'data-gps="{gp_cnt}" data-len="{w["length_km"]}" data-last="{last_yr}" '
            f'data-name="{html.escape(name.lower())}" data-search="{html.escape(search_blob)}">'
            f'<div class="c-top"><div class="c-badges">{badge}{replay_pill}</div>{mini_svg}</div>'
            f'<div class="c-name">{flag} {html.escape(name)}</div>'
            f'<div class="c-loc">{html.escape(locality)}, {html.escape(country)}</div>'
            f'<div class="c-meta"><span><b>{gp_cnt}</b> GPs ({span})</span><span>{w["length_km"]:.2f} km · {w["turns"]} turns</span></div>'
            f'<div class="c-win">{html.escape(top_str)}</div>'
            f"</a>"
        )

    # All-time superlatives
    most_gps_c = max(entries, key=lambda e: len(e["races"]))
    longest_c = max(entries, key=lambda e: e["wiki"]["length_km"])
    shortest_c = min(entries, key=lambda e: e["wiki"]["length_km"])
    most_turns_c = max(entries, key=lambda e: e["wiki"]["turns"])

    title = f"Formula 1 Circuits Wiki · All {total_circuits} Active & Historic F1 Tracks (1950–2026)"
    desc = (
        f"Complete encyclopedia of all {total_circuits} Formula 1 World Championship circuits "
        f"({active_count} active 2026 tracks & {historic_count} historic venues). "
        f"Explore {total_gps}+ race winners, lap records, layout changes, and interactive telemetry replays."
    )

    ld_list = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Formula 1 Circuits Wiki (1950–2026)",
        "url": f"{BASE_URL}/circuits/",
        "description": desc,
    }

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/circuits/">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/circuits/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_list, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{max-width:1240px;margin:0 auto;padding:12px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {SHARED_NAV_CSS}
    h1{{margin:0 0 8px;font-size:30px}}
    h2{{font-size:18px;margin:30px 0 12px;border-left:3px solid #e10600;padding-left:10px}}
    .lead{{color:#b8b8cc;max-width:860px;margin:0 0 18px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:16px 0 22px}}
    .kpi{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:13px 15px}}
    .kpi .k{{font-size:11px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.6px}}
    .kpi .v{{font-size:24px;font-weight:900;margin-top:3px}}
    .filters{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:14px;margin-bottom:18px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .filters input,.filters select{{background:#0e0e14;color:#fff;border:1px solid #303048;border-radius:6px;padding:8px 11px;font-size:13px}}
    .filters input{{flex:1 1 220px;min-width:190px}}
    .f-group{{display:flex;flex-wrap:wrap;gap:6px}}
    .f-btn{{background:#1e1e30;color:#c8c8de;border:1px solid #303048;border-radius:6px;padding:7px 11px;font-size:12px;font-weight:700;cursor:pointer}}
    .f-btn:hover{{border-color:#e10600;color:#fff}}
    .f-btn.on{{background:#e10600;border-color:#e10600;color:#fff}}
    .count-bar{{font-size:12.5px;color:#9a9ab4;margin:0 0 12px;font-family:ui-monospace,monospace}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(275px,1fr));gap:12px}}
    .c-card{{display:flex;flex-direction:column;background:#161622;border:1px solid #28283c;border-radius:8px;padding:14px;color:#fff;text-decoration:none;transition:border-color .15s,transform .12s}}
    .c-card:hover{{border-color:#e10600;transform:translateY(-2px);text-decoration:none}}
    .c-top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;min-height:26px;margin-bottom:8px}}
    .c-badges{{display:flex;flex-wrap:wrap;gap:5px}}
    .pill{{font-size:10px;font-weight:800;padding:2px 7px;border-radius:4px;font-family:ui-monospace,monospace;letter-spacing:.5px}}
    .pill.active{{background:rgba(0,210,106,.15);color:#00e075;border:1px solid rgba(0,210,106,.35)}}
    .pill.historic{{background:rgba(255,214,0,.12);color:#ffd600;border:1px solid rgba(255,214,0,.3)}}
    .pill.replay{{background:rgba(0,210,190,.12);color:#00d2be;border:1px solid rgba(0,210,190,.3)}}
    .mini-track{{width:64px;height:40px;flex-shrink:0;opacity:.9}}
    .c-name{{font-size:15.5px;font-weight:800;line-height:1.25}}
    .c-loc{{font-size:12.5px;color:#9a9ab4;margin-top:3px}}
    .c-meta{{display:flex;justify-content:space-between;gap:8px;margin-top:10px;padding-top:9px;border-top:1px solid #242436;font-size:11.5px;color:#c2c2d6;font-family:ui-monospace,monospace}}
    .c-win{{font-size:12px;color:#00d2be;margin-top:6px;font-weight:600}}
    .super-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}}
    .super-card{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:13px 15px}}
    .super-card .k{{font-size:11px;color:#8e8ea8;text-transform:uppercase}}
    .super-card .v{{font-size:17px;font-weight:800;margin:4px 0 2px}}
    .super-card .s{{font-size:12px;color:#9a9ab4}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  {nav_bar("circuits")}
  <h1>🗺️ Formula 1 Circuits Wiki (1950–2026)</h1>
  <p class="lead">The complete encyclopedia of every Formula 1 World Championship circuit in history — both all <strong>{active_count} active 2026 calendar tracks</strong> and all <strong>{historic_count} historic / former venues</strong>. Every page features full year-by-year winners, driver &amp; constructor win records, official lap records, layout evolution timelines, and direct telemetry replay links.</p>

  <section class="kpis">
    <div class="kpi"><div class="k">Total F1 Circuits</div><div class="v">{total_circuits}</div></div>
    <div class="kpi"><div class="k">Active (2026 Calendar)</div><div class="v" style="color:#00e075">{active_count}</div></div>
    <div class="kpi"><div class="k">Historic / Former</div><div class="v" style="color:#ffd600">{historic_count}</div></div>
    <div class="kpi"><div class="k">Championship GPs</div><div class="v" style="color:#e10600">{total_gps:,}</div></div>
  </section>

  <section class="filters" aria-label="Filter circuits">
    <input type="search" id="q" placeholder="Search circuit, country, city, or top winner (e.g. Spa, Monza, Senna, Japan)..." autocomplete="off">
    <div class="f-group" id="status-btns">
      <button class="f-btn on" data-st="all">All ({total_circuits})</button>
      <button class="f-btn" data-st="active">🟢 Active ({active_count})</button>
      <button class="f-btn" data-st="historic">🏛 Historic ({historic_count})</button>
    </div>
    <select id="sel-cont" aria-label="Filter by continent">
      <option value="all">All Continents</option>
      <option value="Europe">Europe</option>
      <option value="Asia">Asia</option>
      <option value="North America">North America</option>
      <option value="South America">South America</option>
      <option value="Middle East">Middle East</option>
      <option value="Oceania">Oceania</option>
      <option value="Africa">Africa</option>
    </select>
    <select id="sel-sort" aria-label="Sort circuits">
      <option value="active_gps">Sort: Active First, Most GPs</option>
      <option value="gps">Sort: Most GPs Hosted</option>
      <option value="recent">Sort: Most Recent GP</option>
      <option value="len_desc">Sort: Longest Track</option>
      <option value="len_asc">Sort: Shortest Track</option>
      <option value="az">Sort: A → Z</option>
    </select>
  </section>

  <div class="count-bar" id="count-bar">Showing {total_circuits} of {total_circuits} Formula 1 circuits</div>
  <div class="grid" id="grid">{"".join(cards_html)}</div>

  <h2>📊 All-Time Formula 1 Circuit Superlatives</h2>
  <div class="super-grid">
    <div class="super-card">
      <div class="k">Most Championship GPs Hosted</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(most_gps_c['circuit']['circuitId'])}/">{html.escape(most_gps_c['circuit']['circuitName'])}</a></div>
      <div class="s">{len(most_gps_c['races'])} Grands Prix (every season since 1950 except 1980)</div>
    </div>
    <div class="super-card">
      <div class="k">Longest Circuit Ever</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(longest_c['circuit']['circuitId'])}/">{html.escape(longest_c['circuit']['circuitName'])}</a></div>
      <div class="s">{longest_c['wiki']['length_km']:.3f} km per lap (1957 Italian public roads)</div>
    </div>
    <div class="super-card">
      <div class="k">Shortest Circuit Ever</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(shortest_c['circuit']['circuitId'])}/">{html.escape(shortest_c['circuit']['circuitName'])}</a></div>
      <div class="s">{shortest_c['wiki']['length_km']:.3f} km ({shortest_c['circuit']['Location']['country']})</div>
    </div>
    <div class="super-card">
      <div class="k">Most Wins by One Driver at One Track</div>
      <div class="v"><a href="{BASE_URL}/circuits/silverstone/">Silverstone Circuit</a></div>
      <div class="s">Lewis Hamilton — 9 British GP victories</div>
    </div>
    <div class="super-card">
      <div class="k">Highest Altitude Circuit</div>
      <div class="v"><a href="{BASE_URL}/circuits/rodriguez/">Autódromo Hermanos Rodríguez</a></div>
      <div class="s">2,285 meters (7,500 ft) above sea level in Mexico City</div>
    </div>
    <div class="super-card">
      <div class="k">Most Corners (Modern Calendar)</div>
      <div class="v"><a href="{BASE_URL}/circuits/jeddah/">Jeddah Corniche Circuit</a></div>
      <div class="s">27 corners at 250+ km/h average speed (Historic max: {most_turns_c['circuit']['circuitName']})</div>
    </div>
  </div>

  <footer>
    <span>F1 Battle Radar · Complete F1 Circuits Encyclopedia (1950–2026)</span>
    <span><a href="{BASE_URL}/">Live Telemetry</a> · <a href="{BASE_URL}/races/">2023–2026 Races</a> · <a href="{BASE_URL}/classic/">Classic 2021–2022</a></span>
  </footer>
</div>
<script>
(function(){{
  const grid = document.getElementById('grid');
  const cards = Array.from(grid.children);
  const qEl = document.getElementById('q');
  const contEl = document.getElementById('sel-cont');
  const sortEl = document.getElementById('sel-sort');
  const countEl = document.getElementById('count-bar');
  const stBtns = Array.from(document.querySelectorAll('#status-btns .f-btn'));
  let activeSt = 'all';

  function apply() {{
    const q = qEl.value.trim().toLowerCase();
    const cont = contEl.value;
    const sort = sortEl.value;

    const visible = [];
    for (const c of cards) {{
      const okSt = activeSt === 'all' || c.dataset.status === activeSt;
      const okCont = cont === 'all' || c.dataset.continent === cont;
      const okQ = !q || c.dataset.search.includes(q);
      const show = okSt && okCont && okQ;
      c.style.display = show ? '' : 'none';
      if (show) visible.push(c);
    }}

    const cmp = {{
      active_gps: (a,b) => (a.dataset.status === b.dataset.status ? Number(b.dataset.gps) - Number(a.dataset.gps) : (a.dataset.status === 'active' ? -1 : 1)),
      gps: (a,b) => Number(b.dataset.gps) - Number(a.dataset.gps),
      recent: (a,b) => Number(b.dataset.last) - Number(a.dataset.last) || Number(b.dataset.gps) - Number(a.dataset.gps),
      len_desc: (a,b) => Number(b.dataset.len) - Number(a.dataset.len),
      len_asc: (a,b) => Number(a.dataset.len) - Number(b.dataset.len),
      az: (a,b) => a.dataset.name.localeCompare(b.dataset.name),
    }}[sort];
    visible.sort(cmp);
    for (const c of visible) grid.appendChild(c);
    countEl.textContent = `Showing ${{visible.length}} of ${{cards.length}} Formula 1 circuits`;
  }}

  stBtns.forEach(btn => btn.addEventListener('click', () => {{
    stBtns.forEach(b => b.classList.remove('on'));
    btn.classList.add('on');
    activeSt = btn.dataset.st;
    apply();
  }}));
  qEl.addEventListener('input', apply);
  contEl.addEventListener('change', apply);
  sortEl.addEventListener('change', apply);
}})();
</script>
{CF_BEACON}
</body>
</html>
"""


def main():
    if not os.path.exists(RAW_PATH):
        raise SystemExit(f"Missing {RAW_PATH}. Run scripts/fetch_circuits_data.py first.")

    raw = json.load(open(RAW_PATH, encoding="utf-8"))
    wiki_map = {**ACTIVE_AND_MODERN, **HISTORIC_CLASSIC}
    all_sessions = load_replay_sessions()

    entries = []
    for c in raw["circuits"]:
        cid = c["circuitId"]
        if cid not in wiki_map:
            raise SystemExit(f"Missing encyclopedia entry for circuitId={cid}")
        races = raw["races_by_circuit"].get(cid, [])
        sessions = match_sessions_for_circuit(cid, all_sessions)
        entries.append({
            "circuit": c,
            "wiki": wiki_map[cid],
            "races": races,
            "sessions": sessions,
        })

    os.makedirs("docs/circuits", exist_ok=True)

    # Render directory
    with open("docs/circuits/index.html", "w", encoding="utf-8") as out:
        out.write(render_directory_page(entries))

    # Render each circuit page
    sitemap_entries = [f"{BASE_URL}/circuits/"]
    for e in entries:
        c = e["circuit"]
        w = e["wiki"]
        cid = c["circuitId"]
        slug = circuit_slug(cid)

        # Pick related circuits: same country first, then same continent (active prioritized)
        same_country = [
            x["circuit"] for x in entries
            if x["circuit"]["circuitId"] != cid
            and x["circuit"]["Location"]["country"] == c["Location"]["country"]
        ]
        same_cont = [
            x["circuit"] for x in entries
            if x["circuit"]["circuitId"] != cid
            and x["wiki"]["continent"] == w["continent"]
            and x["circuit"] not in same_country
        ]
        same_cont.sort(key=lambda x: (0 if wiki_map[x["circuitId"]]["status"] == "active" else 1, -len(raw["races_by_circuit"].get(x["circuitId"], []))))
        related = (same_country + same_cont)[:12]

        out_dir = os.path.join("docs", "circuits", slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as out:
            out.write(render_circuit_page(c, w, e["races"], e["sessions"], related))
        sitemap_entries.append(f"{BASE_URL}/circuits/{slug}/")

    # Save list of generated circuit URLs for build_seo.py sitemap integration
    with open("data/circuits_sitemap_urls.json", "w", encoding="utf-8") as out:
        json.dump(sitemap_entries, out, indent=2)

    print(f"Generated docs/circuits/index.html and {len(entries)} individual circuit wiki pages ({len(sitemap_entries)} total URLs).")


if __name__ == "__main__":
    main()
