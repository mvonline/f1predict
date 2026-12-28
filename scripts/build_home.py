#!/usr/bin/env python3
"""Generate the new F1 Battle Radar Super-Platform Homepage at docs/index.html.
Showcases all 9 core modules (Live Telemetry Radar, 20 Paddock Games, Driver Comparator,
All-Time Records & Chart Race, 2027 Calendar, 1950-2026 Races Archive, 921 Drivers Wiki,
187 Constructors Wiki with real car photos, and 78 3D Circuits Wiki) and seamlessly
redirects legacy ?session=... deep links to /telemetry/?session=...
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar


def build_on_this_day():
    """Build docs/on_this_day.json mapping MM-DD -> {b: birthdays, r: historic races}."""
    f1db = "data/f1db"
    if not os.path.exists(f"{f1db}/f1db-drivers.json"):
        return
    drivers = json.load(open(f"{f1db}/f1db-drivers.json", encoding="utf-8"))
    drv_name = {d["id"]: d["name"] for d in drivers}
    races = json.load(open(f"{f1db}/f1db-races.json", encoding="utf-8"))
    results = json.load(open(f"{f1db}/f1db-races-race-results.json", encoding="utf-8"))
    winners = {r["raceId"]: r["driverId"] for r in results if r.get("positionNumber") == 1}

    by_day = defaultdict(lambda: {"b": [], "r": []})
    for d in sorted(drivers, key=lambda x: (-(x.get("totalChampionshipWins") or 0), -(x.get("totalRaceWins") or 0), -(x.get("totalRaceStarts") or 0))):
        dob = d.get("dateOfBirth") or ""
        if len(dob) >= 10:
            mmdd = dob[5:10]
            if len(by_day[mmdd]["b"]) < 5:
                by_day[mmdd]["b"].append([d["id"], d["name"], int(dob[:4]), d.get("totalRaceWins") or 0, d.get("totalChampionshipWins") or 0])
    for rc in sorted(races, key=lambda x: -x["year"]):
        dt = rc.get("date") or ""
        if len(dt) >= 10:
            mmdd = dt[5:10]
            if len(by_day[mmdd]["r"]) < 5:
                wid = winners.get(rc["id"], "")
                gp = rc.get("grandPrixId", "").replace("-", " ").title() + " GP"
                by_day[mmdd]["r"].append([rc["year"], rc["round"], gp, wid, drv_name.get(wid, "")])

    with open("docs/on_this_day.json", "w", encoding="utf-8") as out:
        json.dump(by_day, out, separators=(",", ":"), ensure_ascii=False)


def main():
    build_on_this_day()
    sessions_cnt = 137
    if os.path.exists("docs/demos/sessions.json"):
        sessions_cnt = len(json.load(open("docs/demos/sessions.json", encoding="utf-8")).get("sessions", []))

    # Extract ALL 24 active 2027 F1 Calendar real GPS circuit paths + Race Weekend Hub schedule
    hero_tracks = []
    weekend_schedule = []
    if os.path.exists("docs/games/games_data.json"):
        import build_calendar as _bc
        gd = json.load(open("docs/games/games_data.json", encoding="utf-8"))
        by_slug = {c.get("slug"): c for c in gd.get("circuits", [])}
        cals = getattr(_bc, "CALENDAR_2027", getattr(_bc, "RACES_2027", []))
        for ev in cals:
            slug = ev["cid"].replace("_", "-")
            weekend_schedule.append({
                "r": ev["r"],
                "gp": ev["gp"],
                "circuit": ev["circuit"],
                "flag": ev["flag"],
                "slug": slug,
                "date": ev.get("date", "2027-03-14"),
                "sprint": bool(ev.get("sprint")),
            })
            c = by_slug.get(slug)
            if not c or not c.get("pts"):
                continue
            pts = c["pts"]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            dx = max(max(xs) - min(xs), 1e-6)
            dy = max(max(ys) - min(ys), 1e-6)
            sc = min(310.0 / dx, 180.0 / dy)
            ox = (360.0 - dx * sc) / 2.0
            oy = (220.0 - dy * sc) / 2.0
            d_str = "M " + " L ".join(f"{ox + (p[0]-min(xs))*sc:.1f} {oy + (p[1]-min(ys))*sc:.1f}" for p in pts) + " Z"
            short_lbl = f"{ev['flag']} {ev['gp'].replace(' Grand Prix', '')}"
            opt_lbl = f"R{ev['r']:02d} · {ev['flag']} {ev['gp']} ({ev['circuit']})"
            hero_tracks.append({"slug": slug, "lbl": short_lbl, "opt": opt_lbl, "d": d_str})
    hero_tracks_json = json.dumps(hero_tracks, ensure_ascii=False)
    weekend_schedule_json = json.dumps(weekend_schedule, ensure_ascii=False)

    title = f"F1 Battle Radar · Complete Formula 1 Telemetry, Paddock Games, 3D Circuits & Encyclopedia (1950–2027)"
    desc = (
        f"The complete Formula 1 data & interactive hub: {sessions_cnt} Live Telemetry Replays (2021–2026), "
        f"F1 Paddock Games, Head-to-Head Driver Comparator, All-Time Records & Chart Race, "
        "Official 2027 Calendar, 1,172 Grands Prix with Q1/Q2/Q3, 921 Drivers, 187 Constructors & 78 3D Circuits."
    )

    ld_site = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "F1 Battle Radar",
            "url": f"{BASE_URL}/",
            "sameAs": ["https://www.instagram.com/f1zerotoengineer/"],
            "description": desc,
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": "Which Formula 1 seasons have live telemetry replays on F1 Battle Radar?", "acceptedAnswer": {"@type": "Answer", "text": f"All {sessions_cnt} Formula 1 Grands Prix from 2021 to 2026 (100% coverage) with GPS track radar, overtake ML predictions, undercut pit windows, and synced team radio."}},
                {"@type": "Question", "name": "Does F1 Battle Radar include complete historical F1 data since 1950?", "acceptedAnswer": {"@type": "Answer", "text": "Yes — all 1,172 World Championship Grands Prix (1950–2026) with Q1/Q2/Q3 qualifying, 921 drivers, 187 constructors with 947 real car photos, 78 3D circuits, and WDC/WCC standings."}},
                {"@type": "Question", "name": "What Formula 1 games can I play on F1 Battle Radar?", "acceptedAnswer": {"@type": "Answer", "text": "Free interactive F1 Paddock games including 3x3 F1 Immaculate Grid, F1 Wordle (Stewordle), Grill the Grid 60s Blitz, Pit Stop 1.80s Challenge, 10-Second Blind Stop, and Lights-Out Start."}},
            ],
        },
    ]

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <script>if (location.search.indexOf('session=') !== -1) location.replace('/telemetry/' + location.search + location.hash);</script>
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{json.dumps(ld_site, separators=(",", ":"))}</script>
  <style>
    .hero-hub{{position:relative;overflow:hidden;background:radial-gradient(circle at 85% 15%,rgba(225,6,0,.22),transparent 48%),radial-gradient(circle at 12% 85%,rgba(0,210,190,.16),transparent 45%),var(--surface);border:1px solid var(--border-hi);border-radius:14px;padding:34px 28px;margin-bottom:22px}}
    .hero-kicker{{display:inline-flex;align-items:center;gap:8px;background:rgba(225,6,0,.16);border:1px solid rgba(225,6,0,.45);color:var(--red-soft);padding:5px 12px;border-radius:99px;font-family:ui-monospace,monospace;font-size:11.5px;font-weight:800;letter-spacing:.8px;text-transform:uppercase;margin-bottom:14px}}
    .hero-hub h1{{margin:0 0 10px;font-size:38px;line-height:1.15;letter-spacing:-.4px;max-width:920px}}
    @media(max-width:720px){{.hero-hub{{padding:22px 18px}}.hero-hub h1{{font-size:27px}}}}
    .hero-sub{{color:var(--text-soft);font-size:15.5px;max-width:820px;margin:0 0 20px}}
    .hero-ctas{{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:22px}}
    .btn-primary{{display:inline-flex;align-items:center;gap:8px;background:var(--f1-red);color:#fff;font-weight:800;font-size:14px;padding:12px 20px;border-radius:8px;text-decoration:none;transition:filter .15s,transform .12s}}
    .btn-primary:hover{{filter:brightness(1.1);transform:translateY(-1px);text-decoration:none}}
    .btn-sec{{display:inline-flex;align-items:center;gap:8px;background:var(--surface-hi);border:1px solid var(--border-hi);color:var(--text);font-weight:800;font-size:14px;padding:12px 18px;border-radius:8px;text-decoration:none;transition:border-color .15s}}
    .btn-sec:hover{{border-color:var(--cyan);color:var(--cyan);text-decoration:none}}
    .hero-search-btn{{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;max-width:560px;background:var(--input-bg);border:1px solid var(--border-hi);border-radius:9px;padding:11px 15px;color:var(--muted);font-size:14px;cursor:pointer;margin-bottom:22px;text-align:left}}
    .hero-search-btn:hover{{border-color:var(--cyan);color:#fff}}
    .stat-strip{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:10px}}
    .st-box{{background:rgba(14,14,22,.72);border:1px solid var(--border);border-radius:9px;padding:12px 14px}}
    .st-box .v{{font-family:ui-monospace,monospace;font-size:24px;font-weight:900;color:#fff}}
    .st-box .v.st-red{{color:var(--f1-red)}}
    .st-box .v.st-gold{{color:var(--yellow)}}
    .st-box .v.st-teal{{color:var(--cyan)}}
    .st-box .k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;margin-top:2px}}

    /* Tokyo / Suzuka Japanese Neon Blade Side Countdown */
    .neon-sign{{position:fixed;right:14px;top:50%;transform:translateY(-50%);z-index:90;display:flex;flex-direction:column;align-items:center;gap:8px;width:66px;padding:12px 7px 11px;background:rgba(8,9,16,.92);backdrop-filter:blur(10px);border:1.5px solid var(--f1-red);border-radius:14px;box-shadow:0 0 18px rgba(225,6,0,.5),0 0 36px rgba(225,6,0,.2),inset 0 0 14px rgba(0,210,190,.18);text-decoration:none!important;transition:transform .2s ease,box-shadow .2s ease}}
    .neon-sign:hover{{transform:translateY(-50%) scale(1.04);box-shadow:0 0 24px rgba(225,6,0,.72),0 0 42px rgba(0,210,190,.28),inset 0 0 16px rgba(0,210,190,.28)}}
    .neon-sign.min{{width:34px;padding:10px 4px}}
    .neon-sign.min .ns-stack,.neon-sign.min .ns-flag{{display:none}}
    .ns-close{{position:absolute;top:-8px;left:-8px;width:20px;height:20px;border-radius:50%;background:var(--surface);border:1px solid var(--red-soft);color:#fff;font-size:11px;font-weight:900;line-height:18px;text-align:center;cursor:pointer;padding:0}}
    .ns-dot{{width:8px;height:8px;border-radius:50%;background:var(--f1-red);box-shadow:0 0 10px var(--f1-red),0 0 18px var(--f1-red);animation:nsBlink 1.8s ease-in-out infinite}}
    @keyframes nsBlink{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
    .ns-vert{{writing-mode:vertical-rl;text-orientation:mixed;font-family:ui-monospace,monospace;font-size:10px;font-weight:900;letter-spacing:2px;color:#ff8480;text-shadow:0 0 8px rgba(255,42,36,.75);text-transform:uppercase;padding:2px 0}}
    .ns-flag{{font-size:18px;line-height:1}}
    .ns-stack{{display:flex;flex-direction:column;gap:5px;width:100%}}
    .ns-cell{{background:rgba(16,18,30,.9);border:1px solid rgba(0,210,190,.42);border-radius:7px;padding:4px 2px;text-align:center;box-shadow:inset 0 0 8px rgba(0,210,190,.12)}}
    .ns-num{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:15px;font-weight:900;line-height:1.05;color:#fff;text-shadow:0 0 10px rgba(0,240,216,.75)}}
    .ns-cell.sec .ns-num{{color:#00f5dc}}
    .ns-lbl{{font-family:ui-monospace,monospace;font-size:8px;font-weight:800;letter-spacing:.9px;color:#7eece0;text-transform:uppercase;margin-top:1px}}
    @media(max-width:1180px){{
      .neon-sign{{position:static;transform:none;width:100%;flex-direction:row;justify-content:center;flex-wrap:wrap;padding:10px 14px;margin-bottom:16px;gap:10px}}
      .neon-sign:hover{{transform:none}}
      .ns-vert{{writing-mode:horizontal-tb;letter-spacing:1.2px}}
      .ns-stack{{flex-direction:row;width:auto;gap:6px}}
      .ns-cell{{min-width:48px;padding:4px 6px}}
      .ns-close{{display:none}}
    }}
    .sec-head{{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:28px 0 14px}}
    .sec-head h2{{margin:0;font-size:19px;border-left:3px solid var(--f1-red);padding-left:10px}}
    .bento{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}}
    .bento.two{{grid-template-columns:repeat(2,minmax(0,1fr))}}
    .bento.four{{grid-template-columns:repeat(4,minmax(0,1fr))}}
    @media(max-width:1180px){{.bento.four{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
    @media(max-width:1080px){{.bento{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
    @media(max-width:680px){{.bento,.bento.two,.bento.four{{grid-template-columns:1fr}}}}
    .hub-card{{background:var(--surface);border:1px solid var(--border);border-radius:11px;padding:18px;display:flex;flex-direction:column;gap:10px;transition:border-color .16s,transform .14s}}
    .hub-card:hover{{border-color:var(--f1-red);transform:translateY(-2px)}}
    .hub-card.feat{{border-top:3px solid var(--f1-red)}}
    .hub-card.cyan{{border-top:3px solid var(--cyan)}}
    .hub-card.gold{{border-top:3px solid var(--yellow)}}
    .hc-top{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
    .hc-title{{font-size:17px;font-weight:900;color:#fff;text-decoration:none}}
    .hc-title:hover{{color:var(--cyan);text-decoration:none}}
    .hc-badge{{font-family:ui-monospace,monospace;font-size:10.5px;font-weight:800;padding:3px 8px;border-radius:99px;background:var(--surface-hi);border:1px solid var(--border-hi);color:var(--cyan);white-space:nowrap}}
    .hc-desc{{font-size:13px;color:var(--text-soft);margin:0;flex:1}}
    .hc-links{{display:flex;flex-wrap:wrap;gap:6px;padding-top:6px;border-top:1px solid var(--border)}}
    .ql{{background:var(--surface-hi);border:1px solid var(--border);color:var(--text-soft);padding:4px 9px;border-radius:5px;font-size:11.5px;font-weight:700;text-decoration:none}}
    .ql:hover{{border-color:var(--cyan);color:#fff;text-decoration:none}}
    .ql.go{{background:rgba(225,6,0,.16);border-color:rgba(225,6,0,.5);color:#fff}}

    .ig-banner{{margin-top:26px;background:linear-gradient(120deg,var(--surface),var(--surface) 55%,var(--surface));border:1px solid var(--border-hi);border-radius:12px;padding:20px 22px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px}}
    .ig-banner h3{{margin:0 0 4px;font-size:18px}}
    .ig-banner p{{margin:0;color:var(--text-soft);font-size:13.5px}}
    .hero-split{{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(290px,0.85fr);gap:22px;align-items:center}}
    @media(max-width:940px){{.hero-split{{grid-template-columns:1fr}}.cine-box{{display:none}}}}
    .cine-box{{background:radial-gradient(circle at 50% 45%,rgba(0,210,190,.1),rgba(10,11,18,.92) 72%);border:1px solid var(--border);border-radius:12px;padding:12px 14px;position:relative;overflow:hidden}}
    .cine-top{{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;font-family:ui-monospace,monospace;font-size:10.5px;color:var(--muted)}}
    .cine-lights{{display:flex;gap:4px;align-items:center}}
    .cine-lights span{{width:7px;height:7px;border-radius:50%;background:var(--f1-red);box-shadow:0 0 8px var(--f1-red);animation:cinePulse 2.8s infinite}}
    .cine-lights span:nth-child(2){{animation-delay:.18s}}
    .cine-lights span:nth-child(3){{animation-delay:.36s}}
    .cine-lights span:nth-child(4){{animation-delay:.54s}}
    .cine-lights span:nth-child(5){{animation-delay:.72s}}
    @keyframes cinePulse{{0%,100%{{opacity:.22;box-shadow:none}}40%,65%{{opacity:1;box-shadow:0 0 9px var(--f1-red)}}}}
    .cine-svg{{width:100%;height:auto;display:block}}
    .cine-sel{{width:100%;margin-top:8px;background:var(--input-bg);border:1px solid var(--border-hi);color:var(--text);padding:7px 10px;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;outline:none}}
    .cine-sel:focus,.cine-sel:hover{{border-color:var(--cyan)}}
    /* Race Weekend Hub */
    .rwh-box{{background:linear-gradient(135deg,rgba(225,6,0,.11),rgba(0,210,190,.08)),var(--surface);border:1px solid var(--border-hi);border-left:4px solid var(--f1-red);border-radius:12px;padding:18px 20px;margin:0 0 22px}}
    .rwh-top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px}}
    .rwh-kicker{{font-family:ui-monospace,monospace;font-size:11px;font-weight:900;letter-spacing:.9px;color:var(--cyan);text-transform:uppercase}}
    .rwh-title{{margin:3px 0 0;font-size:22px;font-weight:900}}
    .rwh-timer{{display:flex;gap:8px;align-items:center;font-family:ui-monospace,monospace}}
    .rwh-tcell{{background:var(--input-bg);border:1px solid var(--border-hi);border-radius:8px;padding:6px 10px;text-align:center;min-width:54px}}
    .rwh-tcell b{{display:block;font-size:17px;color:#fff}}
    .rwh-tcell span{{font-size:9px;color:var(--cyan);letter-spacing:.8px}}
    .rwh-stages{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}
    @media(max-width:860px){{.rwh-stages{{grid-template-columns:1fr}}}}
    .rwh-stage{{background:rgba(14,14,22,.65);border:1px solid var(--border);border-radius:9px;padding:12px 14px}}
    .rwh-stage h3{{margin:0 0 6px;font-size:13px;text-transform:uppercase;letter-spacing:.6px;color:var(--yellow)}}
    .rwh-stage p{{margin:0 0 10px;font-size:12.5px;color:var(--text-soft)}}
    .rwh-links{{display:flex;flex-wrap:wrap;gap:6px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("home")}

  <section class="hero-hub">
    <div class="hero-split">
      <div>
        <div class="hero-kicker">🏁 FORMULA 1 TELEMETRY, GAMES &amp; ENCYCLOPEDIA (1950–2027)</div>
        <h1>Everything Formula 1 in One Fast, Data-Driven Platform</h1>
        <p class="hero-sub">Explore <strong>{sessions_cnt} full interactive telemetry replays</strong> (2021–2026), play <strong>F1 Paddock games</strong>, compare any two drivers head-to-head, replay <strong>77 championship battles</strong>, and dive into every race, driver, constructor, car photo, and 3D circuit since 1950.</p>

        <button type="button" class="hero-search-btn" onclick="document.getElementById('gs-open-btn')?.click()">
          <span>🔍 Search 921 drivers, 187 teams, 78 3D circuits, games...</span>
          <span class="gs-kbd">Ctrl+K</span>
        </button>

        <div class="hero-ctas">
          <a class="btn-primary" href="/games/daily/">📅 Play Today's Challenge</a>
          <a class="btn-sec" href="#race-weekend-hub">🏁 Explore Next Grand Prix</a>
          <a class="btn-sec" href="/academy/">🎓 Become a Race Engineer</a>
          <a class="btn-sec" href="/telemetry/">⚡ Analyze a Real Race</a>
        </div>
      </div>

      <div class="cine-box" aria-label="Cinematic Live GPS Circuit Telemetry">
        <div class="cine-top">
          <div class="cine-lights"><span></span><span></span><span></span><span></span><span></span></div>
          <span id="cine-hud" style="color:var(--cyan);font-weight:800">GPS RACING LINE · 332 KM/H</span>
        </div>
        <svg class="cine-svg" viewBox="0 0 360 220" role="img" aria-label="Real GPS F1 Circuit Racing Line Animation">
          <defs>
            <filter id="glow-c" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
          </defs>
          <path id="cine-base" d="" fill="none" stroke="#22253a" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>
          <path id="cine-line" d="" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>
          <path id="cine-t1" d="" fill="none" stroke="#00d2be" stroke-width="4" stroke-linecap="round" filter="url(#glow-c)"/>
          <path id="cine-t2" d="" fill="none" stroke="#e10600" stroke-width="4" stroke-linecap="round" filter="url(#glow-c)"/>
          <path id="cine-t3" d="" fill="none" stroke="#ff8000" stroke-width="3.5" stroke-linecap="round" filter="url(#glow-c)"/>
          <circle id="cine-d1" r="4.8" fill="#00f5dc" filter="url(#glow-c)"/>
          <circle id="cine-d2" r="4.5" fill="#ff3b30" filter="url(#glow-c)"/>
          <circle id="cine-d3" r="4.2" fill="#ff9500" filter="url(#glow-c)"/>
        </svg>
        <select id="cine-sel" class="cine-sel" aria-label="Select 2027 Active F1 Circuit"></select>
      </div>
    </div>

    <div class="stat-strip">
      <div class="st-box"><div class="v st-red">{sessions_cnt}</div><div class="k">Live Telemetry Replays</div></div>
      <div class="st-box"><div class="v st-gold">{GAME_COUNT}</div><div class="k">F1 Paddock Games</div></div>
      <div class="st-box"><div class="v st-teal">1,172</div><div class="k">GPs + Q1/Q2/Q3</div></div>
      <div class="st-box"><div class="v">921</div><div class="k">F1 Drivers Wiki</div></div>
      <div class="st-box"><div class="v">187</div><div class="k">Teams &amp; 947 Car Photos</div></div>
      <div class="st-box"><div class="v">78</div><div class="k">3D Elevation Circuits</div></div>
    </div>
  </section>

  <section class="rwh-box" id="race-weekend-hub" aria-label="Grand Prix Race Weekend Hub">
    <div class="rwh-top">
      <div>
        <div class="rwh-kicker" id="rwh-kicker">🏁 RACE WEEKEND HUB · NEXT GRAND PRIX</div>
        <h2 class="rwh-title" id="rwh-title">🇧🇭 2027 Bahrain Grand Prix · Sakhir</h2>
      </div>
      <div class="rwh-timer" aria-label="Next Grand Prix Countdown">
        <div class="rwh-tcell"><b id="rwh-d">--</b><span>DAYS</span></div>
        <div class="rwh-tcell"><b id="rwh-h">--</b><span>HRS</span></div>
        <div class="rwh-tcell"><b id="rwh-m">--</b><span>MIN</span></div>
        <div class="rwh-tcell"><b id="rwh-s">--</b><span>SEC</span></div>
      </div>
    </div>
    <div class="rwh-stages">
      <div class="rwh-stage">
        <h3>1 · Before the Race</h3>
        <p>Lock weekend picks, optimize a 2026/27 setup for this circuit, and sharpen your reflexes.</p>
        <div class="rwh-links">
          <a class="ql go" href="/predict/">🔮 Lock Predictions</a>
          <a class="ql" id="rwh-lab" href="/lab/?track=bahrain">🧪 Setup Challenge</a>
          <a class="ql" id="rwh-cir" href="/circuits/bahrain/">🗺️ 3D Circuit Guide</a>
          <a class="ql" href="/games/daily/">📅 Daily Challenge</a>
        </div>
      </div>
      <div class="rwh-stage">
        <h3>2 · During the Weekend</h3>
        <p>Follow overtake probabilities, pit-window deltas, tyre cliffs, and stewarding rules.</p>
        <div class="rwh-links">
          <a class="ql go" href="/telemetry/">⚡ Battle Radar</a>
          <a class="ql" href="/strategy/">🧠 Strategy Calc</a>
          <a class="ql" href="/games/steward/">⚖️ Steward Verdict</a>
          <a class="ql" href="/calendar/">📅 Local Schedule</a>
        </div>
      </div>
      <div class="rwh-stage">
        <h3>3 · After the Flag</h3>
        <p>Review standings, replay decisive pit-wall moments, and diagnose telemetry traces.</p>
        <div class="rwh-links">
          <a class="ql go" href="/races/">🏁 Race Archive</a>
          <a class="ql" href="/games/rewrite/">⏳ Rewrite History</a>
          <a class="ql" href="/games/telemetry/">📈 Telemetry Detective</a>
          <a class="ql" href="/standings/">🏆 Standings</a>
        </div>
      </div>
    </div>
  </section>

  <a class="neon-sign" id="neon-cd" href="/calendar/" aria-label="Next 2027 Grand Prix Countdown: Bahrain GP">
    <button type="button" class="ns-close" id="ns-toggle" title="Collapse / Expand Neon Sign" onclick="event.preventDefault();event.stopPropagation();const s=document.getElementById('neon-cd');s.classList.toggle('min');this.textContent=s.classList.contains('min')?'‹':'×';">×</button>
    <span class="ns-dot"></span>
    <span class="ns-flag">🇧🇭</span>
    <span class="ns-vert">2027 R01 · BAHRAIN GP</span>
    <div class="ns-stack" id="home-cd">
      <div class="ns-cell"><div class="ns-num" id="cd-d">--</div><div class="ns-lbl">Day</div></div>
      <div class="ns-cell"><div class="ns-num" id="cd-h">--</div><div class="ns-lbl">Hrs</div></div>
      <div class="ns-cell"><div class="ns-num" id="cd-m">--</div><div class="ns-lbl">Min</div></div>
      <div class="ns-cell sec"><div class="ns-num" id="cd-s">--</div><div class="ns-lbl">Sec</div></div>
    </div>
  </a>

  <div class="sec-head">
    <h2>⚡ Live &amp; Interactive</h2>
  </div>
  <section class="bento">
    <article class="hub-card feat">
      <div class="hc-top">
        <a class="hc-title" href="/telemetry/">⚡ Live Battle &amp; Telemetry Radar</a>
        <span class="hc-badge">{sessions_cnt} RACES · 2021–2026</span>
      </div>
      <p class="hc-desc">Full lap-by-lap GPS track radar, ML overtake predictions, undercut/overcut pit windows, live driver swaps, energy clipping &amp; synced team radio across 100% of 2021–2026 Grands Prix.</p>
      <div class="hc-links">
        <a class="ql go" href="/telemetry/">Open Radar →</a>
        <a class="ql" href="/telemetry/?session=202122&lap=58">🔥 Abu Dhabi 2021 L58</a>
        <a class="ql" href="/telemetry/?session=202520">🇲🇽 Mexico 2025</a>
        <a class="ql" href="/telemetry/?session=202508">🇲🇨 Monaco 2025</a>
      </div>
    </article>

    <article class="hub-card gold">
      <div class="hc-top">
        <a class="hc-title" href="/games/">🎮 F1 Paddock Games</a>
        <span class="hc-badge">ARCADE</span>
      </div>
      <p class="hc-desc">Play viral paddock classics powered by real 1950–2026 F1 data — 3×3 Immaculate Grid, F1 Wordle, Grill the Grid 60s Blitz, Pit Stop Wheel-Gun, 10s Blind Stop, Lights-Out &amp; Strategy Boss.</p>
      <div class="hc-links">
        <a class="ql go" href="/games/daily/">📅 Daily Challenge →</a>
        <a class="ql go" href="/career/">🎧 Engineer Career</a>
        <a class="ql" href="/games/rewrite/">⏳ Rewrite History</a>
        <a class="ql" href="/games/telemetry/">📈 Telemetry Detective</a>
        <a class="ql" href="/games/grid/">🟦 3×3 Grid</a>
      </div>
    </article>

    <article class="hub-card feat">
      <div class="hc-top">
        <a class="hc-title" href="/lab/">🧪 F1 Predict Lab (2026 Physics)</a>
        <span class="hc-badge">DESKTOP WORKBENCH</span>
      </div>
      <p class="hc-desc">Physics-based 2026 Setup Lab, Virtual Wind Tunnel (Corner/Straight Active Aero), MGU-K Energy &amp; Clipping Lab, and Race Strategy &amp; Undercut Simulator validated on real GPS tracks.</p>
      <div class="hc-links">
        <a class="ql go" href="/lab/">Launch Lab →</a>
        <a class="ql" href="/lab/?track=monza">🇮🇹 Monza</a>
        <a class="ql" href="/lab/?track=hungaroring">🇭🇺 Hungaroring</a>
        <a class="ql" href="/lab/?track=baku">🇦🇿 Baku</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/predict/">🔮 2027 Race Weekend Predictor</a>
        <span class="hc-badge">24 ROUNDS</span>
      </div>
      <p class="hc-desc">Lock in your P1–P3 podium, Pole Position, Fastest Lap, and Safety Car calls for every 2027 Grand Prix weekend and share your prediction card with friends.</p>
      <div class="hc-links">
        <a class="ql go" href="/predict/">Make Picks →</a>
        <a class="ql" href="/tierlist/">🏅 Tier List Maker</a>
        <a class="ql" href="/chain/">🔗 Six Degrees</a>
      </div>
    </article>
  </section>

  <div class="sec-head">
    <h2>📊 Stats &amp; Analytics</h2>
  </div>
  <section class="bento four">
    <article class="hub-card feat">
      <div class="hc-top">
        <a class="hc-title" href="/standings/">📊 WDC &amp; WCC Standings</a>
        <span class="hc-badge">1950–2026</span>
      </div>
      <p class="hc-desc">Full World Drivers' &amp; Constructors' Championship tables for all 77 seasons with points, gap to leader, wins &amp; podiums.</p>
      <div class="hc-links">
        <a class="ql go" href="/standings/">Standings →</a>
        <a class="ql" href="/standings/?year=2026">2026</a>
        <a class="ql" href="/standings/?year=2025">2025</a>
        <a class="ql" href="/standings/?year=2021">2021</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/compare/">⚔️ Head-to-Head Compare</a>
        <span class="hc-badge">DRIVERS &amp; TEAMS</span>
      </div>
      <p class="hc-desc">Compare any two F1 drivers or constructors across trophies, Qualifying &amp; Race H2H, Teammate H2H, and cumulative win charts.</p>
      <div class="hc-links">
        <a class="ql go" href="/compare/">Compare →</a>
        <a class="ql" href="/compare/?a=max-verstappen&b=lewis-hamilton">VER vs HAM</a>
        <a class="ql" href="/compare/?mode=teams">Ferrari vs McLaren</a>
      </div>
    </article>

    <article class="hub-card gold">
      <div class="hc-top">
        <a class="hc-title" href="/records/">🏆 Records &amp; Chart Race</a>
        <span class="hc-badge">77 SEASONS</span>
      </div>
      <p class="hc-desc">Race-by-race animated championship points bar race from 0 pts Pre-Season plus Hall of Fame all-time F1 records.</p>
      <div class="hc-links">
        <a class="ql go" href="/records/">Open Records →</a>
        <a class="ql" href="/records/">📈 2021 Battle</a>
      </div>
    </article>

    <article class="hub-card">
      <div class="hc-top">
        <a class="hc-title" href="/races/">🏁 Races &amp; Q1/Q2/Q3 Archive</a>
        <span class="hc-badge">1,172 GPs</span>
      </div>
      <p class="hc-desc">Every Grand Prix since 1950 with full classification, Q1/Q2/Q3 &amp; Sprint Qualifying timing, Fastest Laps, and DNFs.</p>
      <div class="hc-links">
        <a class="ql go" href="/races/">All Races →</a>
        <a class="ql" href="/races/season/2026/">2026</a>
        <a class="ql" href="/races/gp/2021-r22/">Abu Dhabi 21</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/query/">🗄️ F1 SQLite Data Lab</a>
        <span class="hc-badge">1950–2026 SQL</span>
      </div>
      <p class="hc-desc">Run read-only SQL queries across 1,172 races, 55,000+ results &amp; qualifying sessions directly in your browser via WebAssembly SQLite — zero server!</p>
      <div class="hc-links">
        <a class="ql go" href="/query/">Open SQL Lab →</a>
        <a class="ql" href="/query/">✨ AI Text→SQL</a>
      </div>
    </article>

    <article class="hub-card gold">
      <div class="hc-top">
        <a class="hc-title" href="/simulator/">🔄 What-If Points Simulator</a>
        <span class="hc-badge">1950–2026</span>
      </div>
      <p class="hc-desc">Apply modern 25–18–15, vintage 1950s, or Bernie's Medals scoring to any season since 1950 and see which World Titles flip!</p>
      <div class="hc-links">
        <a class="ql go" href="/simulator/">Simulate →</a>
        <a class="ql" href="/simulator/">🔥 Historic Title Flips</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/strategy/">🛞 Pit Wall Strategy Calculator</a>
        <span class="hc-badge">1-STOP vs 2-STOP</span>
      </div>
      <p class="hc-desc">Model Soft/Medium/Hard tyre degradation, fuel burn, pit-lane time loss &amp; Safety Car deltas to find the fastest strategy.</p>
      <div class="hc-links">
        <a class="ql go" href="/strategy/">Calculate →</a>
      </div>
    </article>

    <article class="hub-card feat">
      <div class="hc-top">
        <a class="hc-title" href="/evolution/">📈 F1 Speed Evolution</a>
        <span class="hc-badge">1950–2026</span>
      </div>
      <p class="hc-desc">Watch how Formula 1 race fastest laps evolved across 77 years of V10, V8, Hybrid, Ground Effect &amp; 2026 Active Aero rules.</p>
      <div class="hc-links">
        <a class="ql go" href="/evolution/">Explore Speed →</a>
      </div>
    </article>

    <article class="hub-card gold">
      <div class="hc-top">
        <a class="hc-title" href="/chain/">🔗 Six Degrees of F1</a>
        <span class="hc-badge">TEAMMATE GRAPH</span>
      </div>
      <p class="hc-desc">Find the shortest Formula 1 teammate chain connecting any two drivers in history — e.g. Ayrton Senna to Max Verstappen!</p>
      <div class="hc-links">
        <a class="ql go" href="/chain/">Find Chain →</a>
      </div>
    </article>
  </section>

  <div class="sec-head">
    <h2>📚 F1 Wiki</h2>
  </div>
  <section class="bento four">
    <article class="hub-card">
      <div class="hc-top">
        <a class="hc-title" href="/drivers/">🏎️ Formula 1 Drivers Wiki</a>
        <span class="hc-badge">921 DRIVERS</span>
      </div>
      <p class="hc-desc">Complete encyclopedia for all 921 Formula 1 drivers: DOB, birthplace, championship trophies, sortable career breakdowns &amp; race-by-race results.</p>
      <div class="hc-links">
        <a class="ql go" href="/drivers/">All Drivers →</a>
        <a class="ql" href="/drivers/max-verstappen/">Verstappen</a>
        <a class="ql" href="/drivers/lewis-hamilton/">Hamilton</a>
        <a class="ql" href="/drivers/charles-leclerc/">Leclerc</a>
        <a class="ql" href="/drivers/ayrton-senna/">Senna</a>
      </div>
    </article>

    <article class="hub-card">
      <div class="hc-top">
        <a class="hc-title" href="/constructors/">🏭 F1 Constructors &amp; Cars Wiki</a>
        <span class="hc-badge">187 TEAMS · 947 CARS</span>
      </div>
      <p class="hc-desc">Official team logos, historical Logo Evolution timelines, real season-by-season F1 car photos, power unit specs, leadership &amp; all-time driver rosters.</p>
      <div class="hc-links">
        <a class="ql go" href="/constructors/">All Teams →</a>
        <a class="ql" href="/constructors/ferrari/">Ferrari</a>
        <a class="ql" href="/constructors/mclaren/">McLaren</a>
        <a class="ql" href="/constructors/red-bull/">Red Bull</a>
        <a class="ql" href="/constructors/mercedes/">Mercedes</a>
      </div>
    </article>

    <article class="hub-card">
      <div class="hc-top">
        <a class="hc-title" href="/circuits/">🗺️ 3D F1 Circuits Wiki</a>
        <span class="hc-badge">78 CIRCUITS</span>
      </div>
      <p class="hc-desc">Interactive rotatable 3D elevation track models, elevation profiles, FIA sectors &amp; mini-sectors, speed traps, layout timelines &amp; historical winners.</p>
      <div class="hc-links">
        <a class="ql go" href="/circuits/">All 78 Circuits →</a>
        <a class="ql" href="/circuits/monaco/">Monaco</a>
        <a class="ql" href="/circuits/spa/">Spa</a>
        <a class="ql" href="/circuits/monza/">Monza</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/atlas/">🌍 F1 Nations Atlas</a>
        <span class="hc-badge">45+ NATIONS</span>
      </div>
      <p class="hc-desc">Explore Formula 1 country-by-country: every nation's World Champions, GP winners, constructors, and Grand Prix circuits.</p>
      <div class="hc-links">
        <a class="ql go" href="/atlas/">Open Atlas →</a>
      </div>
    </article>
  </section>

  <div class="sec-head">
    <h2>🧠 F1 Knowledge &amp; Calendar</h2>
  </div>
  <section class="bento two">
    <article class="hub-card gold">
      <div class="hc-top">
        <a class="hc-title" href="/on-this-day/">📅 On This Day in F1 History</a>
        <span class="hc-badge">366 DAYS · 1950–2026</span>
      </div>
      <p class="hc-desc">Browse every official Formula 1 Grand Prix raced and every F1 driver born on any calendar day across 77 seasons — with random historic day jump &amp; shareable date links.</p>
      <div class="hc-links">
        <a class="ql go" href="/on-this-day/">Explore Today →</a>
        <a class="ql" href="/on-this-day/?date=05-13">🏁 May 13 (1950)</a>
        <a class="ql" href="/on-this-day/?date=12-12">🔥 Abu Dhabi 2021</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/wheel/">🎛️ Interactive F1 Steering Wheel Lab</a>
        <span class="hc-badge">5 REAL TEAMS</span>
      </div>
      <p class="hc-desc">Inspect real Ferrari, Red Bull, Mercedes, McLaren &amp; Aston Martin steering wheel layouts — click every button, rotary dial, thumb wheel &amp; rear shift paddle with live OLED telemetry feedback!</p>
      <div class="hc-links">
        <a class="ql go" href="/wheel/">Open Wheel Lab →</a>
        <a class="ql" href="/wheel/">🔴 Ferrari</a>
        <a class="ql" href="/wheel/">🔷 Red Bull</a>
      </div>
    </article>

    <article class="hub-card gold">
      <div class="hc-top">
        <a class="hc-title" href="/sounds/">🔊 F1 Sound &amp; Engine Encyclopedia</a>
        <span class="hc-badge">V12 · V10 · V8 · V6</span>
      </div>
      <p class="hc-desc">Hear every Formula 1 engine era (19,000 RPM V10, screaming V12, blown-diffuser V8, 2026 Hybrid), rev legendary championship cars, and experience iconic circuit acoustic flybys (Monaco Tunnel, Monza, Eau Rouge) with live RPM &amp; FFT spectrum!</p>
      <div class="hc-links">
        <a class="ql go" href="/sounds/">Open Sound Lab →</a>
        <a class="ql" href="/sounds/#circuits">🏟️ Circuit Flybys</a>
        <a class="ql" href="/sounds/#cars">🏎️ Legendary Cars</a>
      </div>
    </article>

    <article class="hub-card cyan">
      <div class="hc-top">
        <a class="hc-title" href="/glossary/">🧠 F1 Engineering &amp; Strategy Knowledge Hub</a>
        <span class="hc-badge">ZERO TO ENGINEER</span>
      </div>
      <p class="hc-desc">Master Formula 1 aerodynamics, power units, pit strategy, telemetry &amp; 2026/27 regulations: Undercut vs Overcut, MGU-K Superclipping, Active Aero, Tyre Cliff, Ground Effect &amp; FIA rules.</p>
      <div class="hc-links">
        <a class="ql go" href="/academy/">🎓 Interactive Academy (+XP) →</a>
        <a class="ql" href="/glossary/">📚 Searchable Glossary</a>
        <a class="ql" href="/glossary/">⚡ 2026/27 Active Aero</a>
      </div>
    </article>

    <article class="hub-card feat">
      <div class="hc-top">
        <a class="hc-title" href="/calendar/">📅 Official 2027 F1 Calendar</a>
        <span class="hc-badge">24 ROUNDS · 10 SPRINTS</span>
      </div>
      <p class="hc-desc">Complete 2027 FIA schedule with live countdown, all 120 Practice, Sprint, Qualifying &amp; Race sessions auto-converted to your local timezone, plus 1-click `.ics` calendar export.</p>
      <div class="hc-links">
        <a class="ql go" href="/calendar/">View Calendar →</a>
        <a class="ql" href="/calendar/f1-2027.ics">⬇ Download .ics</a>
      </div>
    </article>
  </section>

  <section class="ig-banner">
    <div>
      <h3>📸 Follow @f1zerotoengineer &amp; Support F1 Battle Radar</h3>
      <p>Daily F1 telemetry breakdowns, engineering explainers, and historic Formula 1 stats — 100% free &amp; open for every F1 fan.</p>
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
      <a class="btn-primary" href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 Follow @f1zerotoengineer ↗</a>
      <a class="coffee-btn" style="padding:12px 18px;font-size:14px;border-radius:8px" href="https://buymeacoffee.com/vafaone" target="_blank" rel="noopener">☕ Buy Me a Coffee</a>
    </div>
  </section>

  <footer>
    <span>F1 Battle Radar · Complete Formula 1 Data &amp; Telemetry Platform (1950–2027) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a> · <!--email_off--><a href="mailto:f1predict@vafa.one">f1predict@vafa.one</a><!--/email_off--></span>
    <span style="display:flex;flex-wrap:wrap;gap:10px;align-items:center"><a href="/telemetry/">Live Telemetry</a> · <a href="/games/">F1 Games</a> · <a href="/compare/">Compare</a> · <a href="/records/">Records</a> · <a class="coffee-btn" href="https://buymeacoffee.com/vafaone" target="_blank" rel="noopener">☕ Buy Me a Coffee</a></span>
  </footer>
</div>
<script>
(function(){{
  const WEEKEND_SCHEDULE = {weekend_schedule_json};
  const nowMs = Date.now();
  let nextGp = WEEKEND_SCHEDULE.find(ev => Date.parse(ev.date + 'T15:00:00Z') > nowMs - 86400000) || WEEKEND_SCHEDULE[0] || {{ r: 1, gp: 'Bahrain Grand Prix', circuit: 'Sakhir', flag: '🇧🇭', slug: 'bahrain', date: '2027-03-14', sprint: false }};
  const target = Date.parse(nextGp.date + 'T15:00:00Z');
  const rwhTitle = document.getElementById('rwh-title');
  const rwhKicker = document.getElementById('rwh-kicker');
  const rwhLab = document.getElementById('rwh-lab');
  const rwhCir = document.getElementById('rwh-cir');
  if (rwhTitle) rwhTitle.textContent = `${{nextGp.flag}} 2027 R${{String(nextGp.r).padStart(2,'0')}} · ${{nextGp.gp}} (${{nextGp.circuit}})`;
  if (rwhKicker) rwhKicker.textContent = `🏁 RACE WEEKEND HUB · ${{nextGp.sprint ? 'SPRINT WEEKEND · ' : ''}}${{nextGp.date}}`;
  if (rwhLab) rwhLab.href = `/lab/?track=${{nextGp.slug}}`;
  if (rwhCir) rwhCir.href = `/circuits/${{nextGp.slug}}/`;

  const cdD = document.getElementById('cd-d'), cdH = document.getElementById('cd-h'), cdM = document.getElementById('cd-m'), cdS = document.getElementById('cd-s');
  const rD = document.getElementById('rwh-d'), rH = document.getElementById('rwh-h'), rM = document.getElementById('rwh-m'), rS = document.getElementById('rwh-s');
  function tick(){{
    const d = Math.max(0, Math.floor((target - Date.now()) / 1000));
    const days = String(Math.floor(d / 86400)).padStart(2,'0'), hrs = String(Math.floor((d % 86400) / 3600)).padStart(2,'0'), mins = String(Math.floor((d % 3600) / 60)).padStart(2,'0'), secs = String(d % 60).padStart(2,'0');
    if (cdD) cdD.textContent = days;
    if (cdH) cdH.textContent = hrs;
    if (cdM) cdM.textContent = mins;
    if (cdS) cdS.textContent = secs;
    if (rD) rD.textContent = days;
    if (rH) rH.textContent = hrs;
    if (rM) rM.textContent = mins;
    if (rS) rS.textContent = secs;
  }}
  tick(); setInterval(tick, 1000);

  // Cinematic Real GPS Circuit Racing-Line Telemetry Animation (60fps SVG)
  const CINE_TRACKS = {hero_tracks_json};
  if (CINE_TRACKS.length) {{
    const pBase = document.getElementById('cine-base');
    const pLine = document.getElementById('cine-line');
    const trails = [document.getElementById('cine-t1'), document.getElementById('cine-t2'), document.getElementById('cine-t3')];
    const dots = [document.getElementById('cine-d1'), document.getElementById('cine-d2'), document.getElementById('cine-d3')];
    const hud = document.getElementById('cine-hud');
    const selEl = document.getElementById('cine-sel');
    let totalLen = 600, curTrack = 0;

    function loadCine(idx) {{
      curTrack = idx % CINE_TRACKS.length;
      const tr = CINE_TRACKS[curTrack];
      pBase.setAttribute('d', tr.d);
      pLine.setAttribute('d', tr.d);
      trails.forEach(t => t.setAttribute('d', tr.d));
      totalLen = pLine.getTotalLength() || 600;
      const tailLen = Math.max(38, totalLen * 0.13);
      trails.forEach(t => t.setAttribute('stroke-dasharray', `${{tailLen}} ${{totalLen}}`));
      if (selEl) selEl.value = String(curTrack);
    }}

    if (selEl) {{
      selEl.innerHTML = CINE_TRACKS.map((tr, i) => `<option value="${{i}}">${{tr.opt}}</option>`).join('');
      selEl.addEventListener('change', e => loadCine(Number(e.target.value)));
    }}
    loadCine(0);

    const cars = [
      {{ code: 'ANT', col: '#00f5dc', pos: 0.05, base: 0.145, amp: 0.022, freq: 0.9, ph: 0.0 }},
      {{ code: 'LEC', col: '#ff3b30', pos: 0.025, base: 0.146, amp: 0.026, freq: 1.15, ph: 2.1 }},
      {{ code: 'NOR', col: '#ff9500', pos: 0.00, base: 0.145, amp: 0.024, freq: 1.02, ph: 4.2 }},
    ];
    let lastT = performance.now(), tSec = 0;
    function cineTick(now) {{
      const dt = Math.min(0.05, Math.max(0.001, (now - lastT) / 1000));
      lastT = now;
      tSec += dt;
      const tailLen = Math.max(38, totalLen * 0.13);
      for (let i = 0; i < 3; i++) {{
        const c = cars[i];
        // Dynamic slipstream/DRS surges so the 3 cars genuinely battle & overtake each other!
        const spd = c.base + Math.sin(tSec * c.freq + c.ph) * c.amp;
        c.pos += spd * dt;
        const f = ((c.pos % 1) + 1) % 1;
        const dist = f * totalLen;
        const pt = pLine.getPointAtLength(dist);
        dots[i].setAttribute('cx', pt.x.toFixed(1));
        dots[i].setAttribute('cy', pt.y.toFixed(1));
        trails[i].setAttribute('stroke-dashoffset', (-(dist - tailLen)).toFixed(1));
      }}
      // Update live P1/P2/P3 battle order in HUD
      const order = [...cars].sort((a, b) => b.pos - a.pos);
      const trLbl = CINE_TRACKS[curTrack].lbl;
      hud.innerHTML = `${{trLbl}} · <span style="color:${{order[0].col}}">P1 ${{order[0].code}}</span> <span style="color:${{order[1].col}}">P2 ${{order[1].code}}</span> <span style="color:${{order[2].col}}">P3 ${{order[2].code}}</span>`;
      requestAnimationFrame(cineTick);
    }}
    requestAnimationFrame(cineTick);
  }}
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print("Generated new Hub Homepage at docs/index.html!")


if __name__ == "__main__":
    main()
