#!/usr/bin/env python3
"""Generate the complete Formula 1 Drivers Wiki under docs/drivers/:
- docs/drivers/index.html (Interactive directory of all 921 F1 drivers 1950-2026)
- docs/drivers/drivers_index.json (Compact searchable dataset for instant client-side filtering)
- docs/drivers/<driver-id>/index.html (921 individual driver wiki pages with DOB, POB,
  nationality, trophies/WDCs, wins, podiums, poles, fastest laps, DNFs, season-by-season
  career stats, and complete career GP results)
"""
import html
import json
import os
from collections import defaultdict
from datetime import date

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
  .brand:hover{text-decoration:none}
  .brand-dot{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}
  .nav-links{display:flex;flex-wrap:wrap;gap:6px}
  .nav-link{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none}
  .nav-link:hover,.nav-link.active{border-color:#e10600;color:#fff;text-decoration:none}
  .nav-link.active{background:rgba(225,6,0,.16)}
"""


def nav_bar(active: str = "drivers") -> str:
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


def calc_age(dob: str, dod: str | None) -> str:
    if not dob:
        return ""
    try:
        b = date.fromisoformat(dob)
        end = date.fromisoformat(dod) if dod else date(2026, 12, 27)
        yrs = end.year - b.year - ((end.month, end.day) < (b.month, b.day))
        return f"aged {yrs}" if dod else f"age {yrs}"
    except Exception:
        return ""


def pos_badge(pos_txt: str) -> str:
    pt = (pos_txt or "—").upper()
    if pt == "1":
        return '<span class="pb p1">P1 🥇</span>'
    if pt == "2":
        return '<span class="pb p2">P2 🥈</span>'
    if pt == "3":
        return '<span class="pb p3">P3 🥉</span>'
    if pt in ("DNF", "RET"):
        return '<span class="pb dnf">DNF</span>'
    if pt in ("DNS", "WD"):
        return f'<span class="pb dns">{html.escape(pt)}</span>'
    if pt in ("DSQ", "EX"):
        return f'<span class="pb dsq">{html.escape(pt)}</span>'
    if pt in ("DNQ", "DNPQ", "NC"):
        return f'<span class="pb nc">{html.escape(pt)}</span>'
    if pt.isdigit() and int(pt) <= 10:
        return f'<span class="pb pts">P{pt}</span>'
    return f'<span class="pb fin">P{html.escape(pt)}</span>' if pt.isdigit() else f'<span class="pb nc">{html.escape(pt)}</span>'


def main():
    drivers = json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))
    countries = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-countries.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    races_map = {r["id"]: r for r in json.load(open(f"{F1DB}/f1db-races.json", encoding="utf-8"))}
    circuits_map = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-circuits.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    standings = json.load(open(f"{F1DB}/f1db-seasons-driver-standings.json", encoding="utf-8"))

    # Group results & championship standings by driverId
    res_by_drv = defaultdict(list)
    for r in results:
        res_by_drv[r["driverId"]].append(r)

    wdc_by_drv = defaultdict(dict)  # drv -> {year: (posText, pts, won)}
    wdc_years_by_drv = defaultdict(list)
    for s in standings:
        did = s["driverId"]
        wdc_by_drv[did][s["year"]] = (s.get("positionText") or "—", s.get("points") or 0, bool(s.get("championshipWon")))
        if s.get("championshipWon"):
            wdc_years_by_drv[did].append(s["year"])

    os.makedirs("docs/drivers", exist_ok=True)
    sitemap_urls = [f"{BASE_URL}/drivers/"]
    index_records = []

    for d in drivers:
        did = d["id"]
        name = d["name"]
        full_name = d.get("fullName") or name
        abbr = d.get("abbreviation") or ""
        num = d.get("permanentNumber") or ""
        dob = d.get("dateOfBirth") or ""
        dod = d.get("dateOfDeath") or ""
        pob = d.get("placeOfBirth") or ""
        cob_obj = countries.get(d.get("countryOfBirthCountryId") or "", {})
        nat_obj = countries.get(d.get("nationalityCountryId") or "", {})
        nat_name = nat_obj.get("name") or ""
        cob_name = cob_obj.get("name") or ""
        flag = alpha2_to_flag(nat_obj.get("alpha2Code") or "")
        age_str = calc_age(dob, dod)

        pob_full = ", ".join(x for x in (pob, cob_name) if x) or nat_name or "—"
        dob_full = f"{dob} ({age_str})" if dob and age_str else (dob or "—")

        wdc_yrs = sorted(wdc_years_by_drv.get(did, []))
        wdc_cnt = d.get("totalChampionshipWins") or len(wdc_yrs)
        wins = d.get("totalRaceWins") or 0
        podiums = d.get("totalPodiums") or 0
        poles = d.get("totalPolePositions") or 0
        fls = d.get("totalFastestLaps") or 0
        starts = d.get("totalRaceStarts") or 0
        entries = d.get("totalRaceEntries") or 0
        pts = d.get("totalPoints") or 0
        laps_total = d.get("totalRaceLaps") or 0
        sprint_wins = d.get("totalSprintRaceWins") or 0
        grand_slams = d.get("totalGrandSlams") or 0
        dotd = d.get("totalDriverOfTheDay") or 0
        best_res = d.get("bestRaceResult")
        best_grid = d.get("bestStartingGridPosition")
        best_wdc = d.get("bestChampionshipPosition")

        d_res = res_by_drv.get(did, [])
        d_res.sort(key=lambda x: (x["year"], x["round"]), reverse=True)

        years_raced = sorted({r["year"] for r in d_res})
        first_yr = years_raced[0] if years_raced else None
        last_yr = years_raced[-1] if years_raced else None
        is_active = (last_yr == 2026)
        era_str = f"{first_yr}–{last_yr}" if first_yr and last_yr and first_yr != last_yr else str(first_yr or "—")

        dnf_cnt = sum(1 for r in d_res if (r.get("positionText") or "").upper() in ("DNF", "RET"))
        dns_cnt = sum(1 for r in d_res if (r.get("positionText") or "").upper() in ("DNS", "WD"))
        dsq_cnt = sum(1 for r in d_res if (r.get("positionText") or "").upper() in ("DSQ", "EX"))
        fin_cnt = sum(1 for r in d_res if r.get("positionNumber") is not None)

        # Teams driven for (chronological unique) -> (cid, name)
        teams_ordered = []
        seen_t = set()
        for r in reversed(d_res):
            cid_t = r["constructorId"]
            tname = constructors.get(cid_t, cid_t)
            if cid_t not in seen_t:
                seen_t.add(cid_t)
                teams_ordered.append((cid_t, tname))

        # Season-by-season aggregation
        by_yr = defaultdict(lambda: {"teams": [], "starts": 0, "wins": 0, "podiums": 0, "poles": 0, "fls": 0, "dnfs": 0, "pts": 0.0})
        for r in d_res:
            s = by_yr[r["year"]]
            cid_t = r["constructorId"]
            tname = constructors.get(cid_t, cid_t)
            if (cid_t, tname) not in s["teams"]:
                s["teams"].append((cid_t, tname))
            pt = (r.get("positionText") or "").upper()
            if pt not in ("DNS", "DNQ", "DNPQ", "WD"):
                s["starts"] += 1
            if r.get("positionNumber") == 1:
                s["wins"] += 1
            if r.get("positionNumber") in (1, 2, 3):
                s["podiums"] += 1
            if r.get("polePosition"):
                s["poles"] += 1
            if r.get("fastestLap"):
                s["fls"] += 1
            if pt in ("DNF", "RET"):
                s["dnfs"] += 1
            s["pts"] += float(r.get("points") or 0)

        season_rows = []
        for yr in sorted(by_yr.keys(), reverse=True):
            s = by_yr[yr]
            w_pos, w_pts, w_won = wdc_by_drv.get(did, {}).get(yr, ("—", s["pts"], False))
            w_badge = f'<span class="pb p1">🏆 P1</span>' if w_won else (f"P{w_pos}" if str(w_pos).isdigit() else str(w_pos))
            team_links = ", ".join(f'<a href="{BASE_URL}/constructors/{tcid}/">{html.escape(tn)}</a>' for tcid, tn in s["teams"])
            season_rows.append(
                f"<tr>"
                f"<td><a href='{BASE_URL}/races/season/{yr}/'><b>{yr}</b></a></td>"
                f"<td>{team_links}</td>"
                f"<td class='num'>{s['starts']}</td>"
                f"<td class='num'>{s['wins']}</td>"
                f"<td class='num'>{s['podiums']}</td>"
                f"<td class='num'>{s['poles']}</td>"
                f"<td class='num'>{s['fls']}</td>"
                f"<td class='num'>{s['dnfs']}</td>"
                f"<td class='num'>{w_pts:g}</td>"
                f"<td>{w_badge}</td>"
                f"</tr>"
            )

        # Career race results rows
        race_rows = []
        for r in d_res:
            race_obj = races_map.get(r["raceId"], {})
            gp_name = race_obj.get("officialName") or f"{r['year']} Round {r['round']}"
            # Shorten official name for table readability
            gp_short = race_obj.get("grandPrixId", "").replace("-", " ").title() + " GP" if race_obj.get("grandPrixId") else gp_name
            cname = circuits_map.get(race_obj.get("circuitId") or "", "")
            tname = constructors.get(r["constructorId"], r["constructorId"])
            gp_url = f"{BASE_URL}/races/gp/{r['year']}-r{r['round']:02d}/"
            grid = r.get("gridPositionText") or "—"
            pg = r.get("positionsGained")
            pg_txt = f"+{pg}" if isinstance(pg, int) and pg > 0 else (str(pg) if isinstance(pg, int) else "—")
            status_txt = r.get("reasonRetired") or r.get("gap") or r.get("time") or (r.get("positionText") or "—")
            r_pts = r.get("points")
            pts_txt = f"{r_pts:g}" if r_pts else "0"
            tags = []
            if r.get("polePosition"):
                tags.append('<span class="t-tag pole">⚡P</span>')
            if r.get("fastestLap"):
                tags.append('<span class="t-tag fl">🟣FL</span>')
            if r.get("driverOfTheDay"):
                tags.append('<span class="t-tag dotd">⭐DOTD</span>')
            race_rows.append(
                f"<tr>"
                f"<td><a href='{BASE_URL}/races/season/{r['year']}/'><b>{r['year']}</b></a></td>"
                f"<td class='mono'>R{r['round']:02d}</td>"
                f"<td><a href='{gp_url}'><b>{html.escape(gp_short)}</b></a> <span class='sub-c'>{html.escape(cname)}</span></td>"
                f"<td><a href='{BASE_URL}/constructors/{r['constructorId']}/'>{html.escape(tname)}</a></td>"
                f"<td class='mono'>{html.escape(str(grid))}</td>"
                f"<td>{pos_badge(r.get('positionText'))}</td>"
                f"<td class='mono'>{pg_txt}</td>"
                f"<td class='mono'>{html.escape(str(status_txt))}</td>"
                f"<td class='num'>{pts_txt}</td>"
                f"<td>{''.join(tags)}</td>"
                f"</tr>"
            )

        # Badges
        badges = []
        if wdc_cnt > 0:
            yrs_s = ", ".join(str(y) for y in wdc_yrs)
            badges.append(f'<span class="badge wdc">🏆 {wdc_cnt}× F1 WORLD CHAMPION ({yrs_s})</span>')
        if is_active:
            badges.append('<span class="badge active">🟢 ACTIVE F1 DRIVER</span>')
        elif dod:
            badges.append(f'<span class="badge historic">✝ {dob[:4]}–{dod[:4]}</span>')
        else:
            badges.append('<span class="badge historic">🏛 FORMER F1 DRIVER</span>')
        if num:
            badges.append(f'<span class="badge num-b">#{html.escape(str(num))}</span>')
        if abbr:
            badges.append(f'<span class="badge num-b">{html.escape(abbr)}</span>')

        url = f"{BASE_URL}/drivers/{did}/"
        title = f"{name} · F1 Driver Wiki, DOB, POB, Trophies, Wins ({wins}) & Career Stats"
        desc = (
            f"Formula 1 driver profile for {full_name} ({nat_name}). Born {dob or 'N/A'} in {pob_full}. "
            f"{wdc_cnt} World Championships, {wins} GP wins, {podiums} podiums, {poles} poles, {fls} fastest laps across {starts} starts ({era_str})."
        )

        ld_person = {
            "@context": "https://schema.org",
            "@type": "Person",
            "name": full_name,
            "alternateName": name,
            "url": url,
            "jobTitle": "Formula 1 Racing Driver",
            "nationality": nat_name,
        }
        if dob:
            ld_person["birthDate"] = dob
        if dod:
            ld_person["deathDate"] = dod
        if pob_full != "—":
            ld_person["birthPlace"] = {"@type": "Place", "name": pob_full}

        ld_crumb = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "F1 Drivers Wiki", "item": f"{BASE_URL}/drivers/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": url},
            ],
        }

        page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="profile">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_person, separators=(",", ":"))}</script>
  <script type="application/ld+json">{json.dumps(ld_crumb, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    .crumb{{font-size:12px;color:#8e8ea8;margin-bottom:12px}}
    .hero{{background:#161622;border:1px solid #28283c;border-radius:10px;padding:22px}}
    .badges{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}}
    .badge{{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.6px;padding:4px 10px;border-radius:99px;font-family:ui-monospace,monospace}}
    .badge.wdc{{background:rgba(255,214,0,.18);color:#ffd600;border:1px solid rgba(255,214,0,.5)}}
    .badge.active{{background:rgba(0,210,106,.14);color:#00e075;border:1px solid rgba(0,210,106,.38)}}
    .badge.historic{{background:rgba(154,154,176,.14);color:#b8b8cc;border:1px solid rgba(154,154,176,.32)}}
    .badge.num-b{{background:#101018;color:#00d2be;border:1px solid #2e2e44}}
    h1{{margin:0 0 6px;font-size:30px}}
    .full-n{{color:#9a9ab4;font-size:14px;margin:0 0 14px}}
    .bio-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;padding-top:12px;border-top:1px solid #242436}}
    .bio-item .bk{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.5px}}
    .bio-item .bv{{font-size:14px;font-weight:700;color:#f1f1f5;margin-top:2px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px;margin:18px 0}}
    .kpi{{background:#181824;border:1px solid #28283a;border-radius:8px;padding:12px 14px}}
    .kpi .k{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.5px}}
    .kpi .v{{font-size:22px;font-weight:900;margin-top:3px}}
    .kpi .s{{font-size:11px;color:#9a9ab4;margin-top:2px}}
    h2{{font-size:17px;margin:26px 0 12px;color:#fff;border-left:3px solid #e10600;padding-left:10px}}
    .table-wrap{{overflow-x:auto;border:1px solid #28283c;border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:#161622;font-size:12.5px}}
    th,td{{padding:8px 10px;border-bottom:1px solid #232336;text-align:left;vertical-align:middle}}
    th{{background:#1c1c2c;color:#9a9ab4;font-size:11px;text-transform:uppercase;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}} tr:hover td{{background:#1c1c2b}}
    .num,.mono{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .num{{font-weight:700;color:#00d2be}}
    .sub-c{{display:block;font-size:11px;color:#8e8ea8}}
    .pb{{display:inline-block;padding:2px 7px;border-radius:4px;font-family:ui-monospace,monospace;font-size:11px;font-weight:800;white-space:nowrap}}
    .pb.p1{{background:rgba(255,214,0,.2);color:#ffd600;border:1px solid rgba(255,214,0,.45)}}
    .pb.p2{{background:rgba(210,210,225,.16);color:#e6e6f4;border:1px solid rgba(210,210,225,.35)}}
    .pb.p3{{background:rgba(205,127,50,.2);color:#f0a860;border:1px solid rgba(205,127,50,.45)}}
    .pb.pts{{background:rgba(0,210,190,.12);color:#00d2be}}
    .pb.fin{{background:#1e1e30;color:#c2c2d6}}
    .pb.dnf{{background:rgba(225,6,0,.2);color:#ff6b66;border:1px solid rgba(225,6,0,.4)}}
    .pb.dns{{background:rgba(255,135,0,.18);color:#ffaa44;border:1px solid rgba(255,135,0,.4)}}
    .pb.dsq{{background:rgba(190,40,220,.2);color:#e288ff;border:1px solid rgba(190,40,220,.45)}}
    .pb.nc{{background:#202032;color:#8e8ea8}}
    .t-tag{{display:inline-block;padding:1px 5px;border-radius:3px;font-size:10px;font-weight:800;font-family:ui-monospace,monospace;margin-right:3px}}
    .t-tag.pole{{background:rgba(255,214,0,.15);color:#ffd600}}
    .t-tag.fl{{background:rgba(175,80,255,.2);color:#d29aff}}
    .t-tag.dotd{{background:rgba(0,210,190,.15);color:#00d2be}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  {nav_bar("drivers")}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/drivers/">F1 Drivers Wiki</a> / {html.escape(name)}</nav>

  <section class="hero">
    <div class="badges">{"".join(badges)}</div>
    <h1>{flag} {html.escape(name)}</h1>
    <p class="full-n">{html.escape(full_name)} · F1 Career: {html.escape(era_str)}</p>
    <div class="bio-grid">
      <div class="bio-item"><div class="bk">Date of Birth (DOB)</div><div class="bv">{html.escape(dob_full)}</div></div>
      <div class="bio-item"><div class="bk">Place of Birth (POB)</div><div class="bv">{html.escape(pob_full)}</div></div>
      <div class="bio-item"><div class="bk">Nationality</div><div class="bv">{flag} {html.escape(nat_name or '—')}</div></div>
      {f'<div class="bio-item"><div class="bk">Date of Death</div><div class="bv">{html.escape(dod)}</div></div>' if dod else ''}
      <div class="bio-item"><div class="bk">Constructors ({len(teams_ordered)})</div><div class="bv" style="font-size:13px">{', '.join(f'<a href="{BASE_URL}/constructors/{tcid}/">{html.escape(tn)}</a>' for tcid, tn in teams_ordered) or '—'}</div></div>
    </div>
  </section>

  <section class="kpis" aria-label="Career Trophies and Honours">
    <div class="kpi"><div class="k">🏆 World Titles</div><div class="v" style="color:#ffd600">{wdc_cnt}</div><div class="s">{html.escape(', '.join(str(y) for y in wdc_yrs) if wdc_yrs else (f'Best WDC: P{best_wdc}' if best_wdc else '—'))}</div></div>
    <div class="kpi"><div class="k">🥇 GP Wins</div><div class="v" style="color:#e10600">{wins}</div><div class="s">{f'Sprint Wins: {sprint_wins}' if sprint_wins else (f'Best Finish: P{best_res}' if best_res else '—')}</div></div>
    <div class="kpi"><div class="k">🏅 Podiums</div><div class="v" style="color:#00d2be">{podiums}</div><div class="s">{f'Grand Slams: {grand_slams}' if grand_slams else f'Points: {pts:g}'}</div></div>
    <div class="kpi"><div class="k">⚡ Pole Positions</div><div class="v">{poles}</div><div class="s">{f'Best Grid: P{best_grid}' if best_grid else '—'}</div></div>
    <div class="kpi"><div class="k">🟣 Fastest Laps</div><div class="v" style="color:#d29aff">{fls}</div><div class="s">{f'Driver of Day: {dotd}' if dotd else f'Laps raced: {laps_total:,}'}</div></div>
    <div class="kpi"><div class="k">🏁 Starts / Entries</div><div class="v">{starts} <span style="font-size:13px;color:#8e8ea8">/ {entries}</span></div><div class="s">Finished: {fin_cnt} · DNF: {dnf_cnt} · DNS: {dns_cnt}{f' · DSQ: {dsq_cnt}' if dsq_cnt else ''}</div></div>
  </section>

  <h2>📅 Season-by-Season Career Breakdown ({len(season_rows)} Seasons)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Season</th><th>Constructor(s)</th><th>Starts</th><th>Wins</th><th>Podiums</th><th>Poles</th><th>FL</th><th>DNFs</th><th>Points</th><th>WDC</th></tr></thead>
      <tbody>{"".join(season_rows) if season_rows else '<tr><td colspan="10">No World Championship race entries recorded.</td></tr>'}</tbody>
    </table>
  </div>

  <h2>🏁 Complete Formula 1 Grand Prix Results ({len(race_rows)} Entries)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Year</th><th>Rd</th><th>Grand Prix</th><th>Constructor</th><th>Grid</th><th>Finish</th><th>±</th><th>Time / Status</th><th>Pts</th><th>Honours</th></tr></thead>
      <tbody>{"".join(race_rows) if race_rows else '<tr><td colspan="10">No race results recorded.</td></tr>'}</tbody>
    </table>
  </div>

  <footer>
    <span>F1 Battle Radar · Formula 1 Drivers Wiki (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/drivers/">All {len(drivers)} Drivers</a> · <a href="{BASE_URL}/races/">Races (1950–2026)</a> · <a href="{BASE_URL}/circuits/">3D Circuits Wiki</a></span>
  </footer>
</div>
{CF_BEACON}
</body>
</html>
"""
        out_dir = os.path.join("docs", "drivers", did)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as out:
            out.write(page_html)
        sitemap_urls.append(url)

        index_records.append([
            did, name, flag, nat_name, dob, pob_full, era_str,
            wdc_cnt, wins, podiums, poles, fls, starts, round(float(pts), 1),
            1 if is_active else 0,
        ])

    # Sort directory default: WDC desc, Wins desc, Podiums desc, Starts desc
    index_records.sort(key=lambda r: (-r[7], -r[8], -r[9], -r[12], r[1]))
    with open("docs/drivers/drivers_index.json", "w", encoding="utf-8") as out:
        json.dump(index_records, out, separators=(",", ":"), ensure_ascii=False)

    wdc_total = sum(1 for r in index_records if r[7] > 0)
    win_total = sum(1 for r in index_records if r[8] > 0)
    pod_total = sum(1 for r in index_records if r[9] > 0)
    act_total = sum(1 for r in index_records if r[14] == 1)
    nats = sorted({r[3] for r in index_records if r[3]})
    nat_opts = "".join(f'<option value="{html.escape(n)}">{html.escape(n)}</option>' for n in nats)

    # Pre-render top 36 legends/stars in static HTML for SEO crawlers
    top_cards = []
    for r in index_records[:36]:
        did, name, flag, nat, dob, pob, era, wdc, wins, pods, poles, fls, starts, pts, act = r
        b = f'<span class="pill wdc">🏆 {wdc}× WDC</span>' if wdc > 0 else ('<span class="pill active">ACTIVE</span>' if act else '<span class="pill win">🥇 WINNER</span>')
        top_cards.append(
            f'<a class="d-card" href="{BASE_URL}/drivers/{did}/">'
            f'<div class="d-top"><strong>{flag} {html.escape(name)}</strong>{b}</div>'
            f'<div class="d-sub">{html.escape(nat)} · {html.escape(era)} · Born {html.escape(dob or "—")}</div>'
            f'<div class="d-stats"><span>🥇 {wins}W</span><span>🏅 {pods}P</span><span>⚡ {poles}PP</span><span>🟣 {fls}FL</span><span>🏁 {starts}</span></div>'
            f"</a>"
        )

    dir_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Formula 1 Drivers Wiki · All {len(drivers)} F1 Drivers (1950–2026) · DOB, POB, Trophies &amp; Stats</title>
  <meta name="description" content="Complete encyclopedia of all {len(drivers)} Formula 1 drivers in history (1950–2026): World Champions, Grand Prix winners, DOB, place of birth, trophies, career stats, and full race results.">
  <link rel="canonical" href="{BASE_URL}/drivers/">
  <meta property="og:title" content="Formula 1 Drivers Wiki · All {len(drivers)} F1 Drivers (1950–2026)">
  <meta property="og:description" content="Browse all {len(drivers)} F1 drivers with DOB, place of birth, World Championships, wins, podiums, poles, fastest laps, and complete GP results.">
  <meta property="og:url" content="{BASE_URL}/drivers/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    h1{{margin:0 0 8px;font-size:30px}}
    h2{{font-size:18px;margin:26px 0 12px;border-left:3px solid #e10600;padding-left:10px}}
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
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(275px,1fr));gap:11px}}
    .d-card{{display:block;background:#161622;border:1px solid #28283c;border-radius:8px;padding:13px 14px;color:#fff}}
    .d-card:hover{{border-color:#e10600;text-decoration:none}}
    .d-top{{display:flex;justify-content:space-between;align-items:center;gap:6px}}
    .d-sub{{font-size:12px;color:#9a9ab4;margin-top:4px}}
    .d-stats{{display:flex;flex-wrap:wrap;gap:10px;margin-top:9px;padding-top:8px;border-top:1px solid #242436;font-family:ui-monospace,monospace;font-size:11.5px;color:#d0d0e4}}
    .pill{{font-size:10px;font-weight:800;padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;white-space:nowrap}}
    .pill.wdc{{background:rgba(255,214,0,.18);color:#ffd600;border:1px solid rgba(255,214,0,.45)}}
    .pill.active{{background:rgba(0,210,106,.14);color:#00e075;border:1px solid rgba(0,210,106,.38)}}
    .pill.win{{background:rgba(225,6,0,.18);color:#ff6b66;border:1px solid rgba(225,6,0,.4)}}
    .pill.std{{background:#1e1e30;color:#9a9ab4}}
    .pager{{display:flex;gap:8px;align-items:center;margin-top:14px}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  {nav_bar("drivers")}
  <h1>🏎️ Formula 1 Drivers Wiki (1950–2026)</h1>
  <p class="lead">Complete encyclopedia of all <strong>{len(drivers)} Formula 1 drivers</strong> from 1950 to 2026 — featuring Date of Birth (DOB), Place of Birth (POB), World Championship trophies, wins, podiums, poles, fastest laps, DNFs, season-by-season stats, and full career Grand Prix results.</p>

  <section class="kpis">
    <div class="kpi"><div class="k">Total F1 Drivers</div><div class="v">{len(drivers)}</div></div>
    <div class="kpi"><div class="k">🏆 World Champions</div><div class="v" style="color:#ffd600">{wdc_total}</div></div>
    <div class="kpi"><div class="k">🥇 GP Winners</div><div class="v" style="color:#e10600">{win_total}</div></div>
    <div class="kpi"><div class="k">🏅 Podium Finishers</div><div class="v" style="color:#00d2be">{pod_total}</div></div>
    <div class="kpi"><div class="k">🟢 2026 Grid</div><div class="v" style="color:#00e075">{act_total}</div></div>
  </section>

  <section class="filters">
    <input type="search" id="dq" placeholder="Search driver name, birthplace, country (e.g. Senna, Schumacher, Hamilton, Modena, Brazil)..." autocomplete="off">
    <button class="f-btn on" data-df="all">All ({len(drivers)})</button>
    <button class="f-btn" data-df="wdc">🏆 Champions ({wdc_total})</button>
    <button class="f-btn" data-df="win">🥇 Winners ({win_total})</button>
    <button class="f-btn" data-df="pod">🏅 Podiums ({pod_total})</button>
    <button class="f-btn" data-df="act">🟢 Active ({act_total})</button>
    <select id="dnat"><option value="all">All Nationalities</option>{nat_opts}</select>
    <select id="dsort">
      <option value="wdc">Sort: World Titles &amp; Wins</option>
      <option value="wins">Sort: Most GP Wins</option>
      <option value="pods">Sort: Most Podiums</option>
      <option value="poles">Sort: Most Pole Positions</option>
      <option value="fls">Sort: Most Fastest Laps</option>
      <option value="starts">Sort: Most Race Starts</option>
      <option value="pts">Sort: Most Career Points</option>
      <option value="az">Sort: A → Z</option>
    </select>
  </section>

  <div class="count-bar" id="dcnt">Showing top 36 of {len(drivers)} Formula 1 drivers</div>
  <div class="grid" id="dgrid">{"".join(top_cards)}</div>
  <div class="pager">
    <button class="f-btn" id="dprev">← Prev</button>
    <span class="count-bar" id="dpage" style="margin:0">Page 1</span>
    <button class="f-btn" id="dnext">Next →</button>
  </div>

  <footer>
    <span>F1 Battle Radar · Complete Formula 1 Drivers Encyclopedia (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/calendar/">2027 Calendar</a> · <a href="{BASE_URL}/races/">Races (1950–2026)</a> · <a href="{BASE_URL}/circuits/">3D Circuits Wiki</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  let ALL = [], FILT = [], page = 0, mode = 'all';
  const PER = 48;
  const qEl = document.getElementById('dq');
  const natEl = document.getElementById('dnat');
  const sortEl = document.getElementById('dsort');
  const grid = document.getElementById('dgrid');
  const cntEl = document.getElementById('dcnt');
  const pgEl = document.getElementById('dpage');

  function esc(s) {{ return String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}

  function render() {{
    const total = FILT.length;
    const pages = Math.max(1, Math.ceil(total / PER));
    if (page >= pages) page = pages - 1;
    const sl = FILT.slice(page * PER, (page + 1) * PER);
    cntEl.textContent = `Showing ${{sl.length}} of ${{total}} matching Formula 1 drivers`;
    pgEl.textContent = `Page ${{page + 1}} / ${{pages}}`;
    document.getElementById('dprev').disabled = page <= 0;
    document.getElementById('dnext').disabled = page >= pages - 1;

    grid.innerHTML = sl.map(r => {{
      const [did, name, flag, nat, dob, pob, era, wdc, wins, pods, poles, fls, starts, pts, act] = r;
      const b = wdc > 0 ? `<span class="pill wdc">🏆 ${{wdc}}× WDC</span>`
        : (act ? `<span class="pill active">ACTIVE</span>`
        : (wins > 0 ? `<span class="pill win">🥇 ${{wins}}W</span>` : `<span class="pill std">${{esc(era)}}</span>`));
      return `<a class="d-card" href="${{BASE}}/drivers/${{did}}/">` +
        `<div class="d-top"><strong>${{flag}} ${{esc(name)}}</strong>${{b}}</div>` +
        `<div class="d-sub">${{esc(nat)}} · ${{esc(era)}} · Born ${{esc(dob || '—')}} (${{esc(pob)}})</div>` +
        `<div class="d-stats"><span>🥇 ${{wins}}W</span><span>🏅 ${{pods}}P</span><span>⚡ ${{poles}}PP</span><span>🟣 ${{fls}}FL</span><span>🏁 ${{starts}}</span></div>` +
      `</a>`;
    }}).join('');
  }}

  function apply() {{
    const q = qEl.value.trim().toLowerCase();
    const nat = natEl.value;
    const srt = sortEl.value;
    FILT = ALL.filter(r => {{
      if (mode === 'wdc' && r[7] <= 0) return false;
      if (mode === 'win' && r[8] <= 0) return false;
      if (mode === 'pod' && r[9] <= 0) return false;
      if (mode === 'act' && !r[14]) return false;
      if (nat !== 'all' && r[3] !== nat) return false;
      if (q) {{
        const hay = `${{r[1]}} ${{r[3]}} ${{r[4]}} ${{r[5]}} ${{r[6]}}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }}
      return true;
    }});
    const cmp = {{
      wdc: (a,b) => (b[7]-a[7]) || (b[8]-a[8]) || (b[9]-a[9]) || (b[12]-a[12]),
      wins: (a,b) => (b[8]-a[8]) || (b[9]-a[9]) || (b[7]-a[7]),
      pods: (a,b) => (b[9]-a[9]) || (b[8]-a[8]),
      poles: (a,b) => (b[10]-a[10]) || (b[8]-a[8]),
      fls: (a,b) => (b[11]-a[11]) || (b[8]-a[8]),
      starts: (a,b) => (b[12]-a[12]) || (b[8]-a[8]),
      pts: (a,b) => (b[13]-a[13]) || (b[8]-a[8]),
      az: (a,b) => a[1].localeCompare(b[1]),
    }}[srt];
    FILT.sort(cmp);
    page = 0;
    render();
  }}

  fetch('./drivers_index.json').then(r => r.json()).then(data => {{ ALL = data; apply(); }});
  document.querySelectorAll('[data-df]').forEach(b => b.addEventListener('click', () => {{
    document.querySelectorAll('[data-df]').forEach(x => x.classList.remove('on'));
    b.classList.add('on'); mode = b.dataset.df; apply();
  }}));
  qEl.addEventListener('input', apply);
  natEl.addEventListener('change', apply);
  sortEl.addEventListener('change', apply);
  document.getElementById('dprev').addEventListener('click', () => {{ if (page > 0) {{ page--; render(); }} }});
  document.getElementById('dnext').addEventListener('click', () => {{ page++; render(); }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/drivers/index.html", "w", encoding="utf-8") as out:
        out.write(dir_html)

    with open("data/drivers_sitemap_urls.json", "w", encoding="utf-8") as out:
        json.dump(sitemap_urls, out, indent=2)

    print(f"Generated docs/drivers/index.html and {len(drivers)} individual F1 driver wiki pages.")


if __name__ == "__main__":
    main()
