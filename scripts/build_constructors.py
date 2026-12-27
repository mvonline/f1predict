#!/usr/bin/env python3
"""Generate the complete Formula 1 Constructors Wiki under docs/constructors/:
- docs/constructors/index.html (Interactive directory of all 187 F1 constructors 1950-2026)
- docs/constructors/constructors_index.json (Compact searchable dataset)
- docs/constructors/<constructor-id>/index.html (187 individual constructor wiki pages with:
  * Custom SVG Team Logo Crest
  * Leadership (Team Principal, Technical Director, Key Team Members), HQ/Base
  * Trophies (WCC titles, wins, 1-2 finishes, podiums, poles, fastest laps)
  * Season-by-Season F1 Car Livery SVG + Chassis name + Engine technical spec + Drivers + Stats
  * All-Time Drivers Roster linked to /drivers/<id>/)
"""
import hashlib
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from constructors_meta import CONSTRUCTORS_META

BASE_URL = "https://f1predict.vafa.one"
F1DB = "data/f1db"

CF_BEACON = (
    "<script defer src='/table-tools.js'></script>"
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"8062e42f3ebc4730af98e3300bcddc65\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)

TOP_NAV_CSS = """
  .top-nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid #e10600;margin-bottom:20px}
  .brand{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}
  .brand-dot{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}
  .nav-links{display:flex;flex-wrap:wrap;gap:6px}
  .nav-link{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none}
  .nav-link:hover,.nav-link.active{border-color:#e10600;color:#fff;text-decoration:none}
  .nav-link.active{background:rgba(225,6,0,.16)}
"""


def nav_bar(active: str = "constructors") -> str:
    links = [
        (f"{BASE_URL}/", "⚡ Live Telemetry (2021–2026)", "live"),
        (f"{BASE_URL}/games/", "🎮 F1 Games", "games"),
        (f"{BASE_URL}/calendar/", "📅 2027 Calendar", "calendar"),
        (f"{BASE_URL}/races/", "🏁 Races (1950–2026)", "races"),
        (f"{BASE_URL}/drivers/", "🏎️ Drivers Wiki", "drivers"),
        (f"{BASE_URL}/constructors/", "🏭 Constructors", "constructors"),
        (f"{BASE_URL}/circuits/", "🗺️ Circuits Wiki", "circuits"),
    ]
    items = "".join(
        f'<a class="nav-link{" active" if k == active else ""}" href="{u}">{lbl}</a>'
        for u, lbl, k in links
    )
    return (
        f'<header class="top-nav"><a class="brand" href="{BASE_URL}/">'
        f'<span class="brand-dot"></span><span>F1 BATTLE RADAR</span></a>'
        f'<nav class="nav-links">{items}</nav></header>'
    )


def alpha2_to_flag(code: str) -> str:
    if not code or len(code) != 2 or not code.isalpha():
        return "🏁"
    return "".join(chr(0x1F1E6 + ord(ch.upper()) - ord("A")) for ch in code)


def team_colors_and_mono(cid: str, name: str):
    if cid in CONSTRUCTORS_META:
        m = CONSTRUCTORS_META[cid]
        return m["colors"], m["mono"]
    # Deterministic vibrant heritage colors for historic constructors
    palette = [
        ("#E10600", "#FFFFFF", "#181822"),
        ("#005AFF", "#FFD600", "#141824"),
        ("#006A4E", "#D4AF37", "#141C18"),
        ("#FF8000", "#181822", "#FFFFFF"),
        ("#00A8E8", "#FFFFFF", "#141824"),
        ("#900020", "#FFFFFF", "#181418"),
        ("#D4AF37", "#141418", "#FFFFFF"),
        ("#6692FF", "#E10600", "#141824"),
    ]
    h = int(hashlib.md5(cid.encode("utf-8")).hexdigest()[:6], 16)
    cols = palette[h % len(palette)]
    words = [w for w in name.replace("-", " ").split() if w]
    mono = ("".join(w[0] for w in words[:3]) if len(words) > 1 else name[:3]).upper()
    return cols, mono


def logo_svg(cid: str, name: str, size: int = 56) -> str:
    (c1, c2, c3), mono = team_colors_and_mono(cid, name)
    fs = 18 if len(mono) <= 3 else 13
    return (
        f'<svg class="t-logo" width="{size}" height="{size}" viewBox="0 0 64 64" role="img" aria-label="{html.escape(name)} emblem">'
        f'<defs><linearGradient id="g_{cid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c3}"/>'
        f"</linearGradient></defs>"
        f'<path d="M8 8 H56 V36 C56 49 32 58 32 58 C32 58 8 49 8 36 Z" fill="url(#g_{cid})" stroke="{c2}" stroke-width="2.5"/>'
        f'<path d="M12 14 H52 V19 H12 Z" fill="{c2}" opacity="0.85"/>'
        f'<text x="32" y="40" text-anchor="middle" fill="#ffffff" font-family="system-ui,sans-serif" font-weight="900" font-size="{fs}" letter-spacing="0.5">{html.escape(mono)}</text>'
        f"</svg>"
    )


def car_livery_svg(cid: str, name: str, year: int, chassis_label: str) -> str:
    """Crisp side-profile Formula 1 car SVG painted in the constructor's livery colors."""
    (c1, c2, c3), _ = team_colors_and_mono(cid, name)
    return (
        f'<svg class="car-svg" viewBox="0 0 260 66" role="img" aria-label="{year} {html.escape(chassis_label)}">'
        # Floor & diffuser shadow
        f'<rect x="26" y="48" width="206" height="4" rx="2" fill="#0a0a10"/>'
        # Rear wing
        f'<path d="M16 14 L34 14 L32 34 L20 34 Z" fill="{c3}" stroke="{c2}" stroke-width="1.2"/>'
        f'<rect x="14" y="12" width="22" height="5" rx="1.5" fill="{c1}"/>'
        # Engine cover + airbox + sidepod + nosecone
        f'<path d="M32 34 L64 20 L108 18 L124 28 L168 31 L228 40 L236 45 L186 48 L46 48 Z" fill="{c1}"/>'
        # Secondary livery racing stripe
        f'<path d="M52 38 L112 27 L172 35 L220 42 L220 45 L168 41 L110 34 L50 43 Z" fill="{c2}" opacity="0.9"/>'
        # Cockpit & Halo
        f'<path d="M108 26 Q128 16 146 28" fill="none" stroke="{c3}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<ellipse cx="122" cy="27" rx="8" ry="5" fill="#101018"/>'
        # Front wing
        f'<path d="M222 44 L248 42 L248 48 L220 49 Z" fill="{c2}"/>'
        # Rear wheel
        f'<circle cx="54" cy="46" r="14" fill="#14141c" stroke="#2c2c3e" stroke-width="2"/>'
        f'<circle cx="54" cy="46" r="7.5" fill="{c3}" stroke="{c2}" stroke-width="1.5"/>'
        # Front wheel
        f'<circle cx="198" cy="46" r="13.5" fill="#14141c" stroke="#2c2c3e" stroke-width="2"/>'
        f'<circle cx="198" cy="46" r="7" fill="{c3}" stroke="{c2}" stroke-width="1.5"/>'
        # Year badge on engine cover
        f'<text x="86" y="34" fill="#ffffff" font-family="ui-monospace,monospace" font-weight="800" font-size="9" opacity="0.92">{year}</text>'
        f"</svg>"
    )


def render_team_logo(cid: str, name: str, logos_db: dict, size: int = 64, year: int | None = None) -> str:
    """Render the real official Wikipedia/Commons team logo (year-specific era logo when available),
    falling back seamlessly to the custom SVG shield if offline or unavailable.
    """
    info = logos_db.get(cid) or {}
    img_url = ""
    if year is not None:
        for era in info.get("eras") or []:
            if era["from"] <= year <= era["to"]:
                img_url = era["url"]
                break
    if not img_url:
        img_url = info.get("main") or ""

    fallback = logo_svg(cid, name, size)
    if not img_url:
        return fallback

    cls = "real-logo-sm" if size <= 44 else "real-logo-lg"
    return (
        f'<span class="logo-wrap {cls}">'
        f'<img src="{html.escape(img_url)}" alt="{html.escape(name)} logo{f" ({year})" if year else ""}" loading="lazy" '
        f'onerror="this.parentNode.classList.add(\'fb\')">'
        f'<span class="logo-fb">{fallback}</span>'
        f"</span>"
    )


def render_season_car(cid: str, name: str, year: int, ch_items: list, car_photos_db: dict) -> str:
    """Render the real Wikipedia/Commons photo of this season's F1 car when available,
    falling back seamlessly to the painted livery SVG if unavailable or offline.
    """
    ch_label = ", ".join(nm for _, nm in ch_items) if ch_items else f"{name} {year}"
    fallback = car_livery_svg(cid, name, year, ch_label)
    img_url = ""
    for ch_id, _ in ch_items:
        if car_photos_db.get(ch_id):
            img_url = car_photos_db[ch_id]
            break
    if not img_url:
        return fallback
    return (
        f'<span class="car-wrap">'
        f'<img class="car-photo" src="{html.escape(img_url)}" alt="{year} {html.escape(ch_label)} Formula 1 car" loading="lazy" '
        f'onerror="this.parentNode.classList.add(\'fb\')">'
        f'<span class="car-fb">{fallback}</span>'
        f"</span>"
    )


def main():
    logos_db = json.load(open("data/constructor_logos.json", encoding="utf-8")) if os.path.exists("data/constructor_logos.json") else {}
    car_photos_db = json.load(open("data/chassis_photos.json", encoding="utf-8")) if os.path.exists("data/chassis_photos.json") else {}
    constructors = json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))
    countries = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-countries.json", encoding="utf-8"))}
    drivers_map = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    chassis_map = {c["id"]: c["fullName"] for c in json.load(open(f"{F1DB}/f1db-chassis.json", encoding="utf-8"))}
    engines_map = {e["id"]: e for e in json.load(open(f"{F1DB}/f1db-engines.json", encoding="utf-8"))}
    eng_mfr_map = {e["id"]: e["name"] for e in json.load(open(f"{F1DB}/f1db-engine-manufacturers.json", encoding="utf-8"))}

    ent_chassis = json.load(open(f"{F1DB}/f1db-seasons-entrants-chassis.json", encoding="utf-8"))
    ent_engines = json.load(open(f"{F1DB}/f1db-seasons-entrants-engines.json", encoding="utf-8"))
    wcc_standings = json.load(open(f"{F1DB}/f1db-seasons-constructor-standings.json", encoding="utf-8"))
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))

    # Index chassis & engine specs by (constructorId, year)
    chassis_by_cy = defaultdict(list)
    seen_cy_ch = set()
    for ec in ent_chassis:
        key = (ec["constructorId"], ec["year"], ec["chassisId"])
        if key in seen_cy_ch:
            continue
        seen_cy_ch.add(key)
        cname = chassis_map.get(ec["chassisId"], ec["chassisId"])
        chassis_by_cy[(ec["constructorId"], ec["year"])].append((ec["chassisId"], cname))

    engines_by_cy = defaultdict(list)
    for ee in ent_engines:
        eobj = engines_map.get(ee["engineId"])
        if eobj:
            cap = f"{eobj['capacity']}L " if eobj.get("capacity") else ""
            cfg = eobj.get("configuration") or ""
            asp = (eobj.get("aspiration") or "").replace("_", " ").title()
            label = f"{eobj['fullName']}"
            spec = f"{cap}{cfg} {asp}".strip()
            lst = engines_by_cy[(ee["constructorId"], ee["year"])]
            if (label, spec) not in lst:
                lst.append((label, spec))

    wcc_by_cy = {}
    wcc_years_by_c = defaultdict(list)
    for w in wcc_standings:
        cid = w["constructorId"]
        yr = w["year"]
        wcc_by_cy[(cid, yr)] = (w.get("positionText") or "—", w.get("points") or 0, bool(w.get("championshipWon")))
        if w.get("championshipWon"):
            wcc_years_by_c[cid].append(yr)

    # Aggregate results by constructorId -> year & all-time drivers
    res_by_c = defaultdict(list)
    for r in results:
        res_by_c[r["constructorId"]].append(r)

    os.makedirs("docs/constructors", exist_ok=True)
    sitemap_urls = [f"{BASE_URL}/constructors/"]
    index_records = []

    for c in constructors:
        cid = c["id"]
        name = c["name"]
        full_name = c.get("fullName") or name
        c_obj = countries.get(c.get("countryId") or "", {})
        nat_name = c_obj.get("name") or ""
        flag = alpha2_to_flag(c_obj.get("alpha2Code") or "")
        meta = CONSTRUCTORS_META.get(cid, {})

        wcc_yrs = sorted(wcc_years_by_c.get(cid, []))
        wcc_cnt = c.get("totalChampionshipWins") or len(wcc_yrs)
        wins = c.get("totalRaceWins") or 0
        one_twos = c.get("total1And2Finishes") or 0
        podiums = c.get("totalPodiums") or 0
        poles = c.get("totalPolePositions") or 0
        fls = c.get("totalFastestLaps") or 0
        starts = c.get("totalRaceStarts") or 0
        pts = c.get("totalPoints") or 0
        best_wcc = c.get("bestChampionshipPosition")

        c_res = res_by_c.get(cid, [])
        years_active = sorted({r["year"] for r in c_res})
        first_yr = years_active[0] if years_active else None
        last_yr = years_active[-1] if years_active else None
        is_active = (last_yr == 2026)
        era_str = f"{first_yr}–{last_yr}" if first_yr and last_yr and first_yr != last_yr else str(first_yr or "—")

        # Season-by-season stats & drivers
        by_yr = defaultdict(lambda: {"drivers": [], "wins": 0, "podiums": 0, "poles": 0, "fls": 0, "pts": 0.0, "starts": set(), "engines": []})
        drv_stats = defaultdict(lambda: {"starts": 0, "wins": 0, "podiums": 0, "poles": 0, "yrs": set()})
        for r in c_res:
            yr = r["year"]
            did = r["driverId"]
            sy = by_yr[yr]
            if did not in sy["drivers"]:
                sy["drivers"].append(did)
            sy["starts"].add(r["raceId"])
            em = eng_mfr_map.get(r.get("engineManufacturerId") or "", "")
            if em and em not in sy["engines"]:
                sy["engines"].append(em)

            pt = (r.get("positionText") or "").upper()
            if pt not in ("DNS", "DNQ", "DNPQ", "WD"):
                drv_stats[did]["starts"] += 1
            drv_stats[did]["yrs"].add(yr)
            if r.get("positionNumber") == 1:
                sy["wins"] += 1
                drv_stats[did]["wins"] += 1
            if r.get("positionNumber") in (1, 2, 3):
                sy["podiums"] += 1
                drv_stats[did]["podiums"] += 1
            if r.get("polePosition"):
                sy["poles"] += 1
                drv_stats[did]["poles"] += 1
            if r.get("fastestLap"):
                sy["fls"] += 1
            sy["pts"] += float(r.get("points") or 0)

        # Build Season-by-Season Car & Driver Showcase cards (newest first)
        season_cards = []
        for yr in sorted(by_yr.keys(), reverse=True):
            sy = by_yr[yr]
            ch_items = chassis_by_cy.get((cid, yr), [])
            ch_label = ", ".join(nm for _, nm in ch_items) if ch_items else f"{name} {yr}"
            eng_list = engines_by_cy.get((cid, yr), [])
            eng_txt = eng_list[0][0] if eng_list else (", ".join(sy["engines"]) or "—")
            eng_spec = eng_list[0][1] if eng_list else ""
            w_pos, w_pts, w_won = wcc_by_cy.get((cid, yr), ("—", sy["pts"], False))
            wcc_badge = '<span class="pb p1">🏆 WCC P1</span>' if w_won else (f'<span class="pb pts">WCC P{w_pos}</span>' if str(w_pos).isdigit() else f'<span class="pb fin">{html.escape(str(w_pos))}</span>')
            drv_links = " · ".join(
                f'<a href="{BASE_URL}/drivers/{did}/">{html.escape(drivers_map.get(did, did))}</a>'
                for did in sy["drivers"]
            )
            season_logo = render_team_logo(cid, name, logos_db, size=34, year=yr)
            season_cards.append(
                f'<article class="sc-card">'
                f'<div class="sc-left">'
                f'{render_season_car(cid, name, yr, ch_items, car_photos_db)}'
                f'<div class="sc-chassis">{html.escape(ch_label)}</div>'
                f"</div>"
                f'<div class="sc-right">'
                f'<div class="sc-head">{season_logo}<a class="sc-yr" href="{BASE_URL}/races/season/{yr}/">{yr} Season</a>{wcc_badge}</div>'
                f'<div class="sc-eng">⚙️ Power Unit: <b>{html.escape(eng_txt)}</b>{f" <span class=\"muted\">({html.escape(eng_spec)})</span>" if eng_spec else ""}</div>'
                f'<div class="sc-drvs">🏎️ Drivers: {drv_links}</div>'
                f'<div class="sc-stats"><span>GPs: <b>{len(sy["starts"])}</b></span><span>Wins: <b>{sy["wins"]}</b></span><span>Podiums: <b>{sy["podiums"]}</b></span><span>Poles: <b>{sy["poles"]}</b></span><span>FL: <b>{sy["fls"]}</b></span><span>Pts: <b>{w_pts:g}</b></span></div>'
                f"</div>"
                f"</article>"
            )

        # All-Time Drivers Roster Table
        drv_rows = []
        for did, ds in sorted(drv_stats.items(), key=lambda x: (-x[1]["wins"], -x[1]["podiums"], -x[1]["starts"])):
            ys = sorted(ds["yrs"])
            ys_s = f"{ys[0]}–{ys[-1]}" if ys[0] != ys[-1] else str(ys[0])
            drv_rows.append(
                f"<tr>"
                f"<td><a href='{BASE_URL}/drivers/{did}/'><b>{html.escape(drivers_map.get(did, did))}</b></a></td>"
                f"<td class='mono'>{ys_s}</td>"
                f"<td class='num'>{ds['starts']}</td>"
                f"<td class='num'>{ds['wins']}</td>"
                f"<td class='num'>{ds['podiums']}</td>"
                f"<td class='num'>{ds['poles']}</td>"
                f"</tr>"
            )

        badges = []
        if wcc_cnt > 0:
            badges.append(f'<span class="badge wcc">🏆 {wcc_cnt}× CONSTRUCTORS\' CHAMPION ({", ".join(str(y) for y in wcc_yrs)})</span>')
        if is_active:
            badges.append('<span class="badge active">🟢 ACTIVE F1 CONSTRUCTOR (2026/2027)</span>')
        else:
            badges.append('<span class="badge historic">🏛 HISTORIC F1 CONSTRUCTOR</span>')

        key_people_html = "".join(f'<span class="kp-chip">{html.escape(kp)}</span>' for kp in meta.get("key_people", []))
        summary_txt = meta.get("summary") or f"{full_name} competed in Formula 1 from {era_str} ({starts} race starts, {wins} victories, {podiums} podiums)."

        url = f"{BASE_URL}/constructors/{cid}/"
        title = f"{name} · F1 Constructor Wiki, Cars ({era_str}), Drivers, Leadership & Trophies"
        desc = (
            f"Complete Formula 1 constructor encyclopedia for {full_name} ({nat_name}). "
            f"{wcc_cnt} Constructors' Championships, {wins} GP wins, {podiums} podiums, {poles} poles across {starts} starts ({era_str}). "
            f"Season-by-season F1 cars, engines, drivers, and team leadership."
        )

        ld_team = {
            "@context": "https://schema.org",
            "@type": "SportsTeam",
            "name": full_name,
            "alternateName": name,
            "sport": "Formula 1",
            "url": url,
            "description": summary_txt,
        }

        page_html = f"""<!doctype html>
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
  <script type="application/ld+json">{json.dumps(ld_team, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    .crumb{{font-size:12px;color:#8e8ea8;margin-bottom:12px}}
    .hero{{background:#161622;border:1px solid #28283c;border-radius:10px;padding:22px}}
    .hero-top{{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin-bottom:12px}}
    .t-logo{{flex-shrink:0}}
    .logo-wrap{{display:inline-flex;align-items:center;justify-content:center;background:#f4f4f8;border-radius:8px;padding:6px 10px;flex-shrink:0;border:1px solid #32324a}}
    .logo-wrap.real-logo-lg{{min-width:96px;height:72px}}
    .logo-wrap.real-logo-sm{{min-width:48px;height:34px;padding:3px 6px;border-radius:5px}}
    .logo-wrap img{{max-width:120px;max-height:58px;object-fit:contain;display:block}}
    .logo-wrap.real-logo-sm img{{max-width:64px;max-height:26px}}
    .logo-wrap .logo-fb{{display:none}}
    .logo-wrap.fb{{background:transparent;border:none;padding:0}}
    .logo-wrap.fb img{{display:none}}
    .logo-wrap.fb .logo-fb{{display:inline-flex}}
    .era-strip{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}}
    .era-card{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:10px 12px;text-align:center;min-width:145px}}
    .era-card .era-img{{background:#f4f4f8;border-radius:6px;padding:8px 10px;height:62px;display:flex;align-items:center;justify-content:center;margin-bottom:6px}}
    .era-card img{{max-width:120px;max-height:46px;object-fit:contain}}
    .era-card .era-lbl{{font-size:11px;color:#d2d2e4;font-weight:700}}
    .era-card .era-yrs{{font-size:10.5px;color:#00d2be;font-family:ui-monospace,monospace}}
    .badges{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}}
    .badge{{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.6px;padding:4px 10px;border-radius:99px;font-family:ui-monospace,monospace}}
    .badge.wcc{{background:rgba(255,214,0,.18);color:#ffd600;border:1px solid rgba(255,214,0,.5)}}
    .badge.active{{background:rgba(0,210,106,.14);color:#00e075;border:1px solid rgba(0,210,106,.38)}}
    .badge.historic{{background:rgba(154,154,176,.14);color:#b8b8cc;border:1px solid rgba(154,154,176,.32)}}
    h1{{margin:0 0 4px;font-size:30px}}
    .sub-n{{color:#9a9ab4;font-size:14px;margin:0}}
    .summary{{color:#d8d8e8;margin:10px 0 14px;font-size:14.5px}}
    .bio-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;padding-top:12px;border-top:1px solid #242436}}
    .bio-item .bk{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.5px}}
    .bio-item .bv{{font-size:13.5px;font-weight:700;color:#f1f1f5;margin-top:2px}}
    .kp-row{{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}}
    .kp-chip{{background:#11111a;border:1px solid #2a2a40;padding:4px 10px;border-radius:5px;font-size:12px;color:#d6d6ec}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:18px 0}}
    .kpi{{background:#181824;border:1px solid #28283a;border-radius:8px;padding:12px 14px}}
    .kpi .k{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.5px}}
    .kpi .v{{font-size:22px;font-weight:900;margin-top:3px}}
    .kpi .s{{font-size:11px;color:#9a9ab4;margin-top:2px}}
    h2{{font-size:17px;margin:26px 0 12px;color:#fff;border-left:3px solid #e10600;padding-left:10px}}
    .sc-list{{display:flex;flex-direction:column;gap:10px}}
    .sc-card{{display:grid;grid-template-columns:270px 1fr;gap:16px;align-items:center;background:#161622;border:1px solid #28283c;border-radius:8px;padding:13px 16px}}
    @media(max-width:720px){{.sc-card{{grid-template-columns:1fr}}}}
    .sc-left{{background:#101018;border:1px solid #242438;border-radius:7px;padding:8px;text-align:center;overflow:hidden}}
    .car-wrap{{display:block;width:100%}}
    .car-photo{{width:100%;height:132px;object-fit:cover;border-radius:5px;display:block;background:#0a0a10}}
    .car-wrap .car-fb{{display:none}}
    .car-wrap.fb .car-photo{{display:none}}
    .car-wrap.fb .car-fb{{display:block}}
    .car-svg{{width:100%;max-width:240px;height:auto;display:block;margin:0 auto}}
    .sc-chassis{{font-family:ui-monospace,monospace;font-size:11.5px;font-weight:800;color:#fff;margin-top:5px}}
    .sc-head{{display:flex;align-items:center;gap:10px;margin-bottom:6px}}
    .sc-yr{{font-size:17px;font-weight:900;color:#fff}}
    .sc-eng{{font-size:12.5px;color:#d2d2e4;margin-bottom:5px}}
    .sc-drvs{{font-size:13px;color:#d2d2e4;margin-bottom:8px}}
    .sc-stats{{display:flex;flex-wrap:wrap;gap:12px;font-family:ui-monospace,monospace;font-size:12px;color:#9a9ab4;padding-top:7px;border-top:1px solid #242436}}
    .sc-stats b{{color:#00d2be}}
    .muted{{color:#8e8ea8}}
    .pb{{display:inline-block;padding:2px 7px;border-radius:4px;font-family:ui-monospace,monospace;font-size:11px;font-weight:800}}
    .pb.p1{{background:rgba(255,214,0,.2);color:#ffd600;border:1px solid rgba(255,214,0,.45)}}
    .pb.pts{{background:rgba(0,210,190,.12);color:#00d2be}}
    .pb.fin{{background:#1e1e30;color:#9a9ab4}}
    .table-wrap{{overflow-x:auto;border:1px solid #28283c;border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:#161622;font-size:12.5px}}
    th,td{{padding:8px 10px;border-bottom:1px solid #232336;text-align:left}}
    th{{background:#1c1c2c;color:#9a9ab4;font-size:11px;text-transform:uppercase;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}} tr:hover td{{background:#1c1c2b}}
    .num,.mono{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .num{{font-weight:700;color:#00d2be}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  {nav_bar("constructors")}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/constructors/">F1 Constructors Wiki</a> / {html.escape(name)}</nav>

  <section class="hero">
    <div class="hero-top">
      {render_team_logo(cid, name, logos_db, 68)}
      <div>
        <div class="badges">{"".join(badges)}</div>
        <h1>{flag} {html.escape(name)}</h1>
        <p class="sub-n">{html.escape(full_name)} · F1 Era: {html.escape(era_str)}</p>
      </div>
    </div>
    <p class="summary">{html.escape(summary_txt)}</p>
    <div class="bio-grid">
      <div class="bio-item"><div class="bk">Nationality</div><div class="bv">{flag} {html.escape(nat_name or '—')}</div></div>
      <div class="bio-item"><div class="bk">Headquarters / Base</div><div class="bv">{html.escape(meta.get('base') or nat_name or '—')}</div></div>
      <div class="bio-item"><div class="bk">Team Principal / Leadership</div><div class="bv">{html.escape(meta.get('principal') or '—')}</div></div>
      <div class="bio-item"><div class="bk">Technical Direction</div><div class="bv">{html.escape(meta.get('tech_dir') or '—')}</div></div>
    </div>
    {f'<div class="kp-row">{key_people_html}</div>' if key_people_html else ''}
  </section>

  <section class="kpis" aria-label="Constructor Trophies and Stats">
    <div class="kpi"><div class="k">🏆 WCC Titles</div><div class="v" style="color:#ffd600">{wcc_cnt}</div><div class="s">{html.escape(', '.join(str(y) for y in wcc_yrs) if wcc_yrs else (f'Best WCC: P{best_wcc}' if best_wcc else '—'))}</div></div>
    <div class="kpi"><div class="k">🥇 GP Wins</div><div class="v" style="color:#e10600">{wins}</div><div class="s">1–2 Finishes: {one_twos}</div></div>
    <div class="kpi"><div class="k">🏅 Podiums</div><div class="v" style="color:#00d2be">{podiums}</div><div class="s">Points: {pts:g}</div></div>
    <div class="kpi"><div class="k">⚡ Pole Positions</div><div class="v">{poles}</div><div class="s">Fastest Laps: {fls}</div></div>
    <div class="kpi"><div class="k">🏁 Race Starts</div><div class="v">{starts}</div><div class="s">{len(years_active)} Seasons ({html.escape(era_str)})</div></div>
  </section>

  {"".join([
      '<h2>🕰️ Official Logo Evolution</h2><div class="era-strip">' +
      "".join(
          f'<div class="era-card"><div class="era-img"><img src="{html.escape(er["url"])}" alt="{html.escape(er["label"])}" loading="lazy"></div>'
          f'<div class="era-yrs">{er["from"]}–{er["to"]}</div><div class="era-lbl">{html.escape(er["label"])}</div></div>'
          for er in (logos_db.get(cid) or {}).get("eras") or []
      ) + '</div>'
  ]) if len((logos_db.get(cid) or {}).get("eras") or []) >= 2 else ""}

  <h2>🏎️ Season-by-Season Cars, Power Units &amp; Drivers ({len(season_cards)} Seasons)</h2>
  <div class="sc-list">{"".join(season_cards) if season_cards else '<p class="muted">No championship race seasons recorded.</p>'}</div>

  <h2>👥 All-Time Drivers Who Raced for {html.escape(name)} ({len(drv_rows)})</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Driver</th><th>Years</th><th>Starts</th><th>Wins</th><th>Podiums</th><th>Poles</th></tr></thead>
      <tbody>{"".join(drv_rows) if drv_rows else '<tr><td colspan="6">No race starts recorded.</td></tr>'}</tbody>
    </table>
  </div>

  <footer>
    <span>F1 Battle Radar · F1 Constructors Wiki (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/constructors/">All {len(constructors)} Constructors</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/circuits/">3D Circuits</a></span>
  </footer>
</div>
{CF_BEACON}
</body>
</html>
"""
        out_dir = os.path.join("docs", "constructors", cid)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as out:
            out.write(page_html)
        sitemap_urls.append(url)

        (col1, col2, col3), mono = team_colors_and_mono(cid, name)
        real_logo_url = (logos_db.get(cid) or {}).get("main") or ""
        index_records.append([
            cid, name, flag, nat_name, era_str,
            wcc_cnt, wins, podiums, poles, fls, starts, round(float(pts), 1),
            1 if is_active else 0, col1, col2, mono, meta.get("principal") or "", real_logo_url,
        ])

    index_records.sort(key=lambda r: (-r[12], -r[5], -r[6], -r[7], -r[10], r[1]))
    with open("docs/constructors/constructors_index.json", "w", encoding="utf-8") as out:
        json.dump(index_records, out, separators=(",", ":"), ensure_ascii=False)

    wcc_tot = sum(1 for r in index_records if r[5] > 0)
    win_tot = sum(1 for r in index_records if r[6] > 0)
    act_tot = sum(1 for r in index_records if r[12] == 1)

    top_cards = []
    for r in index_records[:30]:
        cid, name, flag, nat, era, wcc, wins, pods, poles, fls, starts, pts, act, c1, c2, mono, prin, lurl = r
        b = f'<span class="pill wcc">🏆 {wcc}× WCC</span>' if wcc > 0 else ('<span class="pill active">ACTIVE</span>' if act else '<span class="pill std">HISTORIC</span>')
        top_cards.append(
            f'<a class="c-card" href="{BASE_URL}/constructors/{cid}/">'
            f'<div class="c-head">{render_team_logo(cid, name, logos_db, 42)}<div style="flex:1;min-width:0"><div class="c-top"><strong>{flag} {html.escape(name)}</strong>{b}</div>'
            f'<div class="c-sub">{html.escape(nat)} · {html.escape(era)}</div></div></div>'
            f'<div class="c-stats"><span>🥇 {wins}W</span><span>🏅 {pods}P</span><span>⚡ {poles}PP</span><span>🏁 {starts}</span></div>'
            f"</a>"
        )

    dir_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Formula 1 Constructors Wiki · All {len(constructors)} F1 Teams (1950–2026) · Logos, Cars &amp; Trophies</title>
  <meta name="description" content="Complete encyclopedia of all {len(constructors)} Formula 1 constructors in history (1950–2026): team logos, season-by-season F1 cars & engines, Team Principals, drivers, and World Championships.">
  <link rel="canonical" href="{BASE_URL}/constructors/">
  <meta property="og:title" content="Formula 1 Constructors Wiki · All {len(constructors)} F1 Teams (1950–2026)">
  <meta property="og:description" content="Explore all {len(constructors)} F1 teams with custom logos, season cars & engines, leadership, drivers, and trophies.">
  <meta property="og:url" content="{BASE_URL}/constructors/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    h1{{margin:0 0 8px;font-size:30px}}
    .lead{{color:#b8b8cc;max-width:900px;margin:0 0 18px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin:14px 0 20px}}
    .kpi{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:13px 15px}}
    .kpi .k{{font-size:11px;color:#8e8ea8;text-transform:uppercase}} .kpi .v{{font-size:24px;font-weight:900;margin-top:3px}}
    .filters{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:14px;margin-bottom:14px;display:flex;flex-wrap:wrap;gap:9px;align-items:center}}
    .filters input,.filters select{{background:#0e0e14;color:#fff;border:1px solid #303048;border-radius:6px;padding:8px 11px;font-size:13px}}
    .filters input{{flex:1 1 220px;min-width:190px}}
    .f-btn{{background:#1e1e30;color:#c8c8de;border:1px solid #303048;border-radius:6px;padding:7px 11px;font-size:12px;font-weight:700;cursor:pointer}}
    .f-btn.on{{background:#e10600;border-color:#e10600;color:#fff}}
    .count-bar{{font-size:12.5px;color:#9a9ab4;margin:0 0 10px;font-family:ui-monospace,monospace}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(285px,1fr));gap:11px}}
    .c-card{{display:block;background:#161622;border:1px solid #28283c;border-radius:8px;padding:13px 14px;color:#fff}}
    .c-card:hover{{border-color:#e10600;text-decoration:none}}
    .c-head{{display:flex;align-items:center;gap:11px}}
    .logo-wrap{{display:inline-flex;align-items:center;justify-content:center;background:#f4f4f8;border-radius:6px;padding:4px 7px;min-width:56px;height:40px;flex-shrink:0}}
    .logo-wrap img{{max-width:64px;max-height:30px;object-fit:contain;display:block}}
    .logo-wrap .logo-fb{{display:none}}
    .logo-wrap.fb{{background:transparent;padding:0}}
    .logo-wrap.fb img{{display:none}}
    .logo-wrap.fb .logo-fb{{display:inline-flex}}
    .c-top{{display:flex;justify-content:space-between;align-items:center;gap:6px}}
    .c-sub{{font-size:12px;color:#9a9ab4;margin-top:2px}}
    .c-stats{{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;padding-top:8px;border-top:1px solid #242436;font-family:ui-monospace,monospace;font-size:11.5px;color:#d0d0e4}}
    .pill{{font-size:10px;font-weight:800;padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;white-space:nowrap}}
    .pill.wcc{{background:rgba(255,214,0,.18);color:#ffd600;border:1px solid rgba(255,214,0,.45)}}
    .pill.active{{background:rgba(0,210,106,.14);color:#00e075;border:1px solid rgba(0,210,106,.38)}}
    .pill.std{{background:#1e1e30;color:#9a9ab4}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  {nav_bar("constructors")}
  <h1>🏭 Formula 1 Constructors Wiki (1950–2026)</h1>
  <p class="lead">Complete encyclopedia of all <strong>{len(constructors)} Formula 1 constructors</strong> — official team logos &amp; historical logo evolution, leadership &amp; Team Principals, real season-by-season F1 car photos &amp; chassis/engine specs, drivers, and World Championship trophies.</p>

  <section class="kpis">
    <div class="kpi"><div class="k">Total Constructors</div><div class="v">{len(constructors)}</div></div>
    <div class="kpi"><div class="k">🟢 Active Grid (2026/27)</div><div class="v" style="color:#00e075">{act_tot}</div></div>
    <div class="kpi"><div class="k">🏆 WCC Champions</div><div class="v" style="color:#ffd600">{wcc_tot}</div></div>
    <div class="kpi"><div class="k">🥇 Race Winners</div><div class="v" style="color:#e10600">{win_tot}</div></div>
  </section>

  <section class="filters">
    <input type="search" id="cq" placeholder="Search constructor, country, principal (e.g. Ferrari, Red Bull, Lotus, Brawn, Italy)..." autocomplete="off">
    <button class="f-btn on" data-cf="all">All ({len(constructors)})</button>
    <button class="f-btn" data-cf="act">🟢 Active ({act_tot})</button>
    <button class="f-btn" data-cf="wcc">🏆 Champions ({wcc_tot})</button>
    <button class="f-btn" data-cf="win">🥇 Winners ({win_tot})</button>
    <select id="csort">
      <option value="act_wcc">Sort: Active First, WCC &amp; Wins</option>
      <option value="wcc">Sort: Most WCC Titles</option>
      <option value="wins">Sort: Most GP Wins</option>
      <option value="pods">Sort: Most Podiums</option>
      <option value="starts">Sort: Most Race Starts</option>
      <option value="az">Sort: A → Z</option>
    </select>
  </section>

  <div class="count-bar" id="ccnt">Showing {len(constructors)} Formula 1 constructors</div>
  <div class="grid" id="cgrid">{"".join(top_cards)}</div>

  <footer>
    <span>F1 Battle Radar · F1 Constructors Wiki (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/drivers/">Drivers Wiki (921)</a> · <a href="{BASE_URL}/circuits/">3D Circuits Wiki (78)</a> · <a href="{BASE_URL}/races/">Races (1950–2026)</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  let ALL = [], mode = 'all';
  const qEl = document.getElementById('cq');
  const sortEl = document.getElementById('csort');
  const grid = document.getElementById('cgrid');
  const cntEl = document.getElementById('ccnt');
  function esc(s) {{ return String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}
  function mkLogo(c1, c2, mono, lurl, name) {{
    const fs = mono.length <= 3 ? 18 : 13;
    const svg = `<svg class="t-logo" width="42" height="42" viewBox="0 0 64 64"><path d="M8 8 H56 V36 C56 49 32 58 32 58 C32 58 8 49 8 36 Z" fill="${{c1}}" stroke="${{c2}}" stroke-width="2.5"/><path d="M12 14 H52 V19 H12 Z" fill="${{c2}}" opacity="0.85"/><text x="32" y="40" text-anchor="middle" fill="#fff" font-family="system-ui,sans-serif" font-weight="900" font-size="${{fs}}">${{esc(mono)}}</text></svg>`;
    if (!lurl) return svg;
    return `<span class="logo-wrap"><img src="${{esc(lurl)}}" alt="${{esc(name)}}" loading="lazy" onerror="this.parentNode.classList.add('fb')"><span class="logo-fb">${{svg}}</span></span>`;
  }}
  function apply() {{
    const q = qEl.value.trim().toLowerCase();
    const srt = sortEl.value;
    let filt = ALL.filter(r => {{
      if (mode === 'act' && !r[12]) return false;
      if (mode === 'wcc' && r[5] <= 0) return false;
      if (mode === 'win' && r[6] <= 0) return false;
      if (q && !`${{r[1]}} ${{r[3]}} ${{r[4]}} ${{r[16]}}`.toLowerCase().includes(q)) return false;
      return true;
    }});
    const cmp = {{
      act_wcc: (a,b) => (b[12]-a[12]) || (b[5]-a[5]) || (b[6]-a[6]) || (b[7]-a[7]),
      wcc: (a,b) => (b[5]-a[5]) || (b[6]-a[6]),
      wins: (a,b) => (b[6]-a[6]) || (b[7]-a[7]),
      pods: (a,b) => (b[7]-a[7]) || (b[6]-a[6]),
      starts: (a,b) => (b[10]-a[10]) || (b[6]-a[6]),
      az: (a,b) => a[1].localeCompare(b[1]),
    }}[srt];
    filt.sort(cmp);
    cntEl.textContent = `Showing ${{filt.length}} of ${{ALL.length}} Formula 1 constructors`;
    grid.innerHTML = filt.map(r => {{
      const [cid, name, flag, nat, era, wcc, wins, pods, poles, fls, starts, pts, act, c1, c2, mono, prin, lurl] = r;
      const b = wcc > 0 ? `<span class="pill wcc">🏆 ${{wcc}}× WCC</span>` : (act ? `<span class="pill active">ACTIVE</span>` : `<span class="pill std">HISTORIC</span>`);
      return `<a class="c-card" href="${{BASE}}/constructors/${{cid}}/">` +
        `<div class="c-head">${{mkLogo(c1, c2, mono, lurl, name)}}<div style="flex:1;min-width:0"><div class="c-top"><strong>${{flag}} ${{esc(name)}}</strong>${{b}}</div>` +
        `<div class="c-sub">${{esc(nat)}} · ${{esc(era)}}</div></div></div>` +
        `<div class="c-stats"><span>🥇 ${{wins}}W</span><span>🏅 ${{pods}}P</span><span>⚡ ${{poles}}PP</span><span>🏁 ${{starts}}</span></div>` +
      `</a>`;
    }}).join('');
  }}
  fetch('./constructors_index.json').then(r => r.json()).then(d => {{ ALL = d; apply(); }});
  document.querySelectorAll('[data-cf]').forEach(b => b.onclick = () => {{
    document.querySelectorAll('[data-cf]').forEach(x => x.classList.remove('on'));
    b.classList.add('on'); mode = b.dataset.cf; apply();
  }});
  qEl.addEventListener('input', apply);
  sortEl.addEventListener('change', apply);
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/constructors/index.html", "w", encoding="utf-8") as out:
        out.write(dir_html)

    with open("data/constructors_sitemap_urls.json", "w", encoding="utf-8") as out:
        json.dump(sitemap_urls, out, indent=2)

    print(f"Generated docs/constructors/index.html and {len(constructors)} individual constructor wiki pages.")


if __name__ == "__main__":
    main()
