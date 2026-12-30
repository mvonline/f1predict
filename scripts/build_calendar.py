#!/usr/bin/env python3
"""Generate the 2027 Formula 1 World Championship Calendar page:
- docs/calendar/index.html (All 24 rounds, 10 Sprint weekends, FP1/FP2/FP3/Sprint Quali/Sprint/Quali/Race
  with live countdown, automatic local timezone conversion, filters, and 3D Circuit Wiki links)
- docs/calendar/f1-2027.ics (Downloadable iCalendar file with all 120 sessions)
"""
import html
import json
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import THEME_HEAD, CF_BEACON, nav_bar as shared_nav_bar

BASE_URL = "https://f1predict.vafa.one"

# CF_BEACON imported from site_layout

# Official 2027 FIA Formula One World Championship Calendar (24 Rounds, 10 Sprints)
# race_utc: standard FIA race start time in UTC (subject to minor FIA broadcast confirmation)
CALENDAR_2027 = [
    {"r": 1,  "gp": "Bahrain Grand Prix",        "cid": "bahrain",       "circuit": "Bahrain International Circuit",      "loc": "Sakhir, Bahrain",          "flag": "🇧🇭", "dates": "12–14 Mar 2027",  "fri": "2027-03-12", "race_utc": "15:00", "sprint": True,  "night": True},
    {"r": 2,  "gp": "Saudi Arabian Grand Prix",  "cid": "jeddah",        "circuit": "Jeddah Corniche Circuit",            "loc": "Jeddah, Saudi Arabia",     "flag": "🇸🇦", "dates": "19–21 Mar 2027",  "fri": "2027-03-19", "race_utc": "17:00", "sprint": False, "night": True},
    {"r": 3,  "gp": "Australian Grand Prix",     "cid": "albert_park",   "circuit": "Albert Park Grand Prix Circuit",     "loc": "Melbourne, Australia",     "flag": "🇦🇺", "dates": "2–4 Apr 2027",    "fri": "2027-04-02", "race_utc": "05:00", "sprint": True,  "night": False},
    {"r": 4,  "gp": "Japanese Grand Prix",       "cid": "suzuka",        "circuit": "Suzuka Circuit",                     "loc": "Suzuka, Japan",            "flag": "🇯🇵", "dates": "9–11 Apr 2027",   "fri": "2027-04-09", "race_utc": "05:00", "sprint": True,  "night": False},
    {"r": 5,  "gp": "Chinese Grand Prix",        "cid": "shanghai",      "circuit": "Shanghai International Circuit",     "loc": "Shanghai, China",          "flag": "🇨🇳", "dates": "16–18 Apr 2027",  "fri": "2027-04-16", "race_utc": "07:00", "sprint": False, "night": False},
    {"r": 6,  "gp": "Miami Grand Prix",          "cid": "miami",         "circuit": "Miami International Autodrome",      "loc": "Miami, USA",               "flag": "🇺🇸", "dates": "30 Apr–2 May 2027","fri": "2027-04-30", "race_utc": "20:00", "sprint": False, "night": False},
    {"r": 7,  "gp": "Canadian Grand Prix",       "cid": "villeneuve",    "circuit": "Circuit Gilles Villeneuve",          "loc": "Montreal, Canada",         "flag": "🇨🇦", "dates": "21–23 May 2027",  "fri": "2027-05-21", "race_utc": "18:00", "sprint": True,  "night": False},
    {"r": 8,  "gp": "Monaco Grand Prix",         "cid": "monaco",        "circuit": "Circuit de Monaco",                  "loc": "Monte Carlo, Monaco",      "flag": "🇲🇨", "dates": "4–6 Jun 2027",    "fri": "2027-06-04", "race_utc": "13:00", "sprint": True,  "night": False},
    {"r": 9,  "gp": "Portuguese Grand Prix",     "cid": "portimao",      "circuit": "Autódromo Internacional do Algarve", "loc": "Portimão, Portugal",       "flag": "🇵🇹", "dates": "18–20 Jun 2027",  "fri": "2027-06-18", "race_utc": "14:00", "sprint": False, "night": False, "tag": "RETURNS 2027"},
    {"r": 10, "gp": "British Grand Prix",        "cid": "silverstone",   "circuit": "Silverstone Circuit",                "loc": "Silverstone, UK",          "flag": "🇬🇧", "dates": "2–4 Jul 2027",    "fri": "2027-07-02", "race_utc": "14:00", "sprint": True,  "night": False},
    {"r": 11, "gp": "Austrian Grand Prix",       "cid": "red_bull_ring", "circuit": "Red Bull Ring",                      "loc": "Spielberg, Austria",       "flag": "🇦🇹", "dates": "9–11 Jul 2027",   "fri": "2027-07-09", "race_utc": "13:00", "sprint": False, "night": False},
    {"r": 12, "gp": "Belgian Grand Prix",        "cid": "spa",           "circuit": "Circuit de Spa-Francorchamps",       "loc": "Spa, Belgium",             "flag": "🇧🇪", "dates": "23–25 Jul 2027",  "fri": "2027-07-23", "race_utc": "13:00", "sprint": False, "night": False},
    {"r": 13, "gp": "Hungarian Grand Prix",      "cid": "hungaroring",   "circuit": "Hungaroring",                        "loc": "Budapest, Hungary",        "flag": "🇭🇺", "dates": "30 Jul–1 Aug 2027","fri": "2027-07-30", "race_utc": "13:00", "sprint": False, "night": False},
    {"r": 14, "gp": "Italian Grand Prix",        "cid": "monza",         "circuit": "Autodromo Nazionale di Monza",       "loc": "Monza, Italy",             "flag": "🇮🇹", "dates": "3–5 Sep 2027",    "fri": "2027-09-03", "race_utc": "13:00", "sprint": True,  "night": False},
    {"r": 15, "gp": "Spanish Grand Prix",        "cid": "madring",       "circuit": "Madring",                            "loc": "Madrid, Spain",            "flag": "🇪🇸", "dates": "10–12 Sep 2027",  "fri": "2027-09-10", "race_utc": "13:00", "sprint": False, "night": False},
    {"r": 16, "gp": "Azerbaijan Grand Prix",     "cid": "baku",          "circuit": "Baku City Circuit",                  "loc": "Baku, Azerbaijan",         "flag": "🇦🇿", "dates": "24–26 Sep 2027",  "fri": "2027-09-24", "race_utc": "11:00", "sprint": False, "night": False},
    {"r": 17, "gp": "Turkish Grand Prix",        "cid": "istanbul",      "circuit": "Istanbul Park",                      "loc": "Istanbul, Turkey",         "flag": "🇹🇷", "dates": "1–3 Oct 2027",    "fri": "2027-10-01", "race_utc": "12:00", "sprint": False, "night": False, "tag": "RETURNS 2027"},
    {"r": 18, "gp": "Singapore Grand Prix",      "cid": "marina_bay",    "circuit": "Marina Bay Street Circuit",          "loc": "Marina Bay, Singapore",    "flag": "🇸🇬", "dates": "8–10 Oct 2027",   "fri": "2027-10-08", "race_utc": "12:00", "sprint": False, "night": True},
    {"r": 19, "gp": "United States Grand Prix",  "cid": "americas",      "circuit": "Circuit of the Americas",            "loc": "Austin, USA",              "flag": "🇺🇸", "dates": "22–24 Oct 2027",  "fri": "2027-10-22", "race_utc": "19:00", "sprint": False, "night": False},
    {"r": 20, "gp": "Mexico City Grand Prix",    "cid": "rodriguez",     "circuit": "Autódromo Hermanos Rodríguez",       "loc": "Mexico City, Mexico",      "flag": "🇲🇽", "dates": "29–31 Oct 2027",  "fri": "2027-10-29", "race_utc": "20:00", "sprint": False, "night": False},
    {"r": 21, "gp": "São Paulo Grand Prix",      "cid": "interlagos",    "circuit": "Autódromo José Carlos Pace",         "loc": "São Paulo, Brazil",        "flag": "🇧🇷", "dates": "5–7 Nov 2027",    "fri": "2027-11-05", "race_utc": "17:00", "sprint": True,  "night": False},
    {"r": 22, "gp": "Las Vegas Grand Prix",      "cid": "vegas",         "circuit": "Las Vegas Strip Street Circuit",     "loc": "Las Vegas, USA",           "flag": "🇺🇸", "dates": "18–20 Nov 2027",  "fri": "2027-11-18", "race_utc": "06:00", "sprint": False, "night": True,  "sat_race": True},
    {"r": 23, "gp": "Qatar Grand Prix",          "cid": "losail",        "circuit": "Lusail International Circuit",       "loc": "Lusail, Qatar",            "flag": "🇶🇦", "dates": "3–5 Dec 2027",    "fri": "2027-12-03", "race_utc": "16:00", "sprint": True,  "night": True},
    {"r": 24, "gp": "Abu Dhabi Grand Prix",      "cid": "yas_marina",    "circuit": "Yas Marina Circuit",                 "loc": "Abu Dhabi, UAE",           "flag": "🇦🇪", "dates": "10–12 Dec 2027",  "fri": "2027-12-10", "race_utc": "13:00", "sprint": True,  "night": True},
]


def build_sessions(ev: dict) -> list:
    """Compute all 5 weekend sessions (UTC ISO timestamps) following FIA standard format."""
    fri_d = datetime.strptime(ev["fri"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    rh, rm = [int(x) for x in ev["race_utc"].split(":")]

    if ev.get("sat_race"):
        # Las Vegas: Thu night FP1/FP2, Fri night FP3/Quali, Sat night Race (UTC is +1 day early morning)
        # fri_d = Thu 2027-11-18 local -> FP1 Fri 02:30 UTC, FP2 Fri 06:00 UTC, FP3 Sat 02:30 UTC, Quali Sat 06:00 UTC, Race Sun 06:00 UTC
        d1 = fri_d + timedelta(days=1)
        d2 = fri_d + timedelta(days=2)
        d3 = fri_d + timedelta(days=3)
        return [
            {"code": "FP1",   "name": "Practice 1",       "kind": "practice", "utc": d1.replace(hour=2, minute=30), "dur_m": 60},
            {"code": "FP2",   "name": "Practice 2",       "kind": "practice", "utc": d1.replace(hour=6, minute=0),  "dur_m": 60},
            {"code": "FP3",   "name": "Practice 3",       "kind": "practice", "utc": d2.replace(hour=2, minute=30), "dur_m": 60},
            {"code": "QUALI", "name": "Qualifying",       "kind": "quali",    "utc": d2.replace(hour=6, minute=0),  "dur_m": 60},
            {"code": "RACE",  "name": "Grand Prix Race",  "kind": "race",     "utc": d3.replace(hour=6, minute=0),  "dur_m": 120},
        ]

    sat_d = fri_d + timedelta(days=1)
    sun_d = fri_d + timedelta(days=2)
    race_dt = sun_d.replace(hour=rh, minute=rm)

    if ev["sprint"]:
        # FIA Sprint Weekend: Fri FP1 (race - 2.5h), Fri Sprint Quali (race + 1.5h),
        # Sat Sprint Race (race - 3h), Sat GP Quali (race + 1h), Sun GP Race
        return [
            {"code": "FP1", "name": "Practice 1",         "kind": "practice", "utc": fri_d.replace(hour=max(0, rh - 2), minute=30 if rm == 0 else rm), "dur_m": 60},
            {"code": "SQ",  "name": "Sprint Qualifying",  "kind": "sprint",   "utc": fri_d.replace(hour=min(23, rh + 1), minute=30 if rm == 0 else rm), "dur_m": 45},
            {"code": "SPR", "name": "Sprint Race",        "kind": "sprint",   "utc": sat_d.replace(hour=max(0, rh - 3), minute=rm), "dur_m": 45},
            {"code": "Q",   "name": "Qualifying",         "kind": "quali",    "utc": sat_d.replace(hour=min(23, rh + 1), minute=rm), "dur_m": 60},
            {"code": "GP",  "name": "Grand Prix Race",    "kind": "race",     "utc": race_dt, "dur_m": 120},
        ]

    # Standard FIA Weekend: Fri FP1 (race - 1.5h), Fri FP2 (race + 2h),
    # Sat FP3 (race - 2.5h), Sat Quali (race + 1h), Sun GP Race
    return [
        {"code": "FP1", "name": "Practice 1",      "kind": "practice", "utc": fri_d.replace(hour=max(0, rh - 2), minute=30), "dur_m": 60},
        {"code": "FP2", "name": "Practice 2",      "kind": "practice", "utc": fri_d.replace(hour=min(23, rh + 1), minute=0),  "dur_m": 60},
        {"code": "FP3", "name": "Practice 3",      "kind": "practice", "utc": sat_d.replace(hour=max(0, rh - 3), minute=30), "dur_m": 60},
        {"code": "Q",   "name": "Qualifying",      "kind": "quali",    "utc": sat_d.replace(hour=min(23, rh + 1), minute=0),  "dur_m": 60},
        {"code": "GP",  "name": "Grand Prix Race", "kind": "race",     "utc": race_dt, "dur_m": 120},
    ]


def write_ics(events_with_sessions: list, path: str):
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//F1 Battle Radar//2027 F1 Calendar//EN",
        "CALSCALE:GREGORIAN",
        "X-WR-CALNAME:Formula 1 2027 Calendar (F1 Battle Radar)",
    ]
    for ev, sess_list in events_with_sessions:
        for s in sess_list:
            dt_start = s["utc"]
            dt_end = dt_start + timedelta(minutes=s["dur_m"])
            uid = f"f1-2027-r{ev['r']:02d}-{s['code'].lower()}@f1predict.vafa.one"
            lines.extend([
                "BEGIN:VEVENT",
                f"UID:{uid}",
                f"DTSTART:{dt_start.strftime('%Y%m%dT%H%M%SZ')}",
                f"DTEND:{dt_end.strftime('%Y%m%dT%H%M%SZ')}",
                f"SUMMARY:F1 R{ev['r']:02d} {ev['gp']} — {s['name']}",
                f"LOCATION:{ev['circuit']}, {ev['loc']}",
                f"DESCRIPTION:2027 Formula 1 Round {ev['r']} at {ev['circuit']}. 3D Circuit Wiki: {BASE_URL}/circuits/{ev['cid'].replace('_','-')}/",
                "END:VEVENT",
            ])
    lines.append("END:VCALENDAR")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\r\n".join(lines) + "\r\n")


def main():
    os.makedirs("docs/calendar", exist_ok=True)
    enriched = [(ev, build_sessions(ev)) for ev in CALENDAR_2027]
    write_ics(enriched, "docs/calendar/f1-2027.ics")

    sprint_count = sum(1 for ev, _ in enriched if ev["sprint"])
    std_count = len(enriched) - sprint_count
    total_sessions = sum(len(ss) for _, ss in enriched)

    # JSON-LD SportsEvents
    ld_events = []
    for ev, ss in enriched:
        ld_events.append({
            "@context": "https://schema.org",
            "@type": "SportsEvent",
            "name": f"2027 {ev['gp']}",
            "sport": "Formula 1",
            "startDate": ss[0]["utc"].strftime("%Y-%m-%dT%H:%M:%SZ"),
            "endDate": ss[-1]["utc"].strftime("%Y-%m-%dT%H:%M:%SZ"),
            "location": {"@type": "Place", "name": ev["circuit"], "address": {"@type": "PostalAddress", "addressLocality": ev["loc"].rsplit(", ", 1)[0], "addressCountry": ev["loc"].rsplit(", ", 1)[-1]}},
            "url": f"{BASE_URL}/circuits/{ev['cid'].replace('_', '-')}/",
            "description": f"2027 {ev['gp']} at {ev['circuit']}: full session schedule, live battle radar, energy and tyre strategy on F1 Battle Radar.",
            "image": f"{BASE_URL}/og-card.png",
            "eventStatus": "https://schema.org/EventScheduled",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "organizer": {"@type": "Organization", "name": "F1 Battle Radar", "url": BASE_URL},
        })

    # Flat session list for live countdown JS
    js_sessions = []
    cards_html = []
    for ev, ss in enriched:
        c_slug = ev["cid"].replace("_", "-")
        c_href = f"{BASE_URL}/circuits/{c_slug}/"
        badges = []
        if ev["sprint"]:
            badges.append('<span class="b sprint">⚡ SPRINT WEEKEND</span>')
        else:
            badges.append('<span class="b std">STANDARD</span>')
        if ev.get("night"):
            badges.append('<span class="b night">🌙 NIGHT</span>')
        if ev.get("tag"):
            badges.append(f'<span class="b new">🆕 {html.escape(ev["tag"])}</span>')

        sess_rows = []
        for s in ss:
            iso = s["utc"].strftime("%Y-%m-%dT%H:%M:%SZ")
            js_sessions.append({
                "r": ev["r"], "gp": ev["gp"], "flag": ev["flag"], "loc": ev["loc"],
                "circuit": ev["circuit"], "slug": c_slug,
                "name": s["name"], "code": s["code"], "kind": s["kind"], "iso": iso,
            })
            sess_rows.append(
                f'<div class="s-row kind-{s["kind"]}" data-iso="{iso}">'
                f'<span class="s-code">{html.escape(s["code"])}</span>'
                f'<span class="s-name">{html.escape(s["name"])}</span>'
                f'<span class="s-time" data-iso="{iso}">{s["utc"].strftime("%a %d %b · %H:%M UTC")}</span>'
                f"</div>"
            )

        search_blob = f"r{ev['r']} round {ev['r']} {ev['gp']} {ev['circuit']} {ev['loc']} {ev['dates']} {'sprint' if ev['sprint'] else 'standard'}".lower()
        cards_html.append(
            f'<article class="gp-card" data-sprint="{1 if ev["sprint"] else 0}" data-end="{ss[-1]["utc"].strftime("%Y-%m-%dT%H:%M:%SZ")}" data-search="{html.escape(search_blob)}">'
            f'<div class="gp-top">'
            f'<span class="rnd">ROUND {ev["r"]:02d}</span>'
            f'<div class="badges">{"".join(badges)}</div>'
            f"</div>"
            f'<h3>{ev["flag"]} {html.escape(ev["gp"])}</h3>'
            f'<div class="gp-sub"><a href="{c_href}">{html.escape(ev["circuit"])}</a> · {html.escape(ev["loc"])}</div>'
            f'<div class="gp-dates">📅 {html.escape(ev["dates"])}</div>'
            f'<div class="sess-list">{"".join(sess_rows)}</div>'
            f'<div class="gp-foot">'
            f'<a class="wiki-btn" href="{c_href}">🌐 3D Track, Elevation &amp; Winners →</a>'
            f"</div>"
            f"</article>"
        )

    title = "2027 Formula 1 Calendar · All 24 Races, 10 Sprints & Practice Schedule · F1 Battle Radar"
    desc = (
        f"Official 2027 Formula 1 World Championship calendar: all 24 Grands Prix, {sprint_count} Sprint weekends, "
        f"FP1/FP2/FP3 Practice, Sprint Qualifying, Qualifying, and Race times in your local timezone + .ics download."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/calendar/">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/calendar/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_events, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
    .top-nav{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid var(--f1-red);margin-bottom:20px}}
    .brand{{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}}
    .brand-dot{{width:9px;height:22px;background:var(--f1-red);transform:skewX(-16deg);display:inline-block}}
    .nav-links{{display:flex;flex-wrap:wrap;gap:6px}}
    .nav-link{{background:var(--surface);border:1px solid var(--border);color:var(--text-soft);padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none}}
    .nav-link:hover,.nav-link.active{{border-color:var(--f1-red);color:#fff;text-decoration:none}}
    .nav-link.active{{background:rgba(225,6,0,.16)}}
    h1{{margin:0 0 8px;font-size:30px}}
    .lead{{color:var(--text-soft);max-width:920px;margin:0 0 16px}}
    .next-box{{background:linear-gradient(135deg,var(--surface) 0%,var(--surface) 60%,var(--surface) 100%);border:1px solid var(--f1-red);border-radius:10px;padding:18px 20px;margin:16px 0 20px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px}}
    .next-k{{font-size:11px;font-weight:800;letter-spacing:1px;color:var(--red-soft);text-transform:uppercase;font-family:ui-monospace,monospace}}
    .next-title{{font-size:21px;font-weight:900;margin:4px 0 2px}}
    .next-sub{{font-size:13px;color:var(--text-soft)}}
    .cd-clock{{display:flex;gap:8px;font-family:ui-monospace,monospace}}
    .cd-unit{{background:var(--bg);border:1px solid var(--border);border-radius:6px;padding:8px 12px;text-align:center;min-width:60px}}
    .cd-unit b{{display:block;font-size:22px;color:var(--cyan);line-height:1.1}}
    .cd-unit span{{font-size:10px;color:var(--muted);text-transform:uppercase}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin:14px 0 20px}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 15px}}
    .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase}} .kpi .v{{font-size:23px;font-weight:900;margin-top:3px}}
    .filters{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 14px;margin-bottom:16px;display:flex;flex-wrap:wrap;gap:9px;align-items:center}}
    .filters input{{flex:1 1 210px;min-width:180px;background:var(--bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:8px 11px;font-size:13px}}
    .f-btn{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi);border-radius:6px;padding:7px 11px;font-size:12px;font-weight:700;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:5px}}
    .f-btn:hover{{border-color:var(--f1-red);color:#fff;text-decoration:none}}
    .f-btn.on{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .f-btn.ics{{background:rgba(0,210,190,.14);border-color:rgba(0,210,190,.45);color:var(--cyan)}}
    .tz-bar{{font-size:12px;color:var(--muted);margin:0 0 12px;font-family:ui-monospace,monospace}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(350px,1fr));gap:14px}}
    @media(max-width:480px){{.grid{{grid-template-columns:1fr}}}}
    .gp-card{{background:var(--surface);border:1px solid var(--border);border-radius:9px;padding:15px 16px;display:flex;flex-direction:column}}
    .gp-card:hover{{border-color:var(--border-hi)}}
    .gp-top{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px}}
    .rnd{{font-family:ui-monospace,monospace;font-size:11px;font-weight:800;color:var(--muted);letter-spacing:.7px}}
    .badges{{display:flex;flex-wrap:wrap;gap:4px}}
    .b{{font-size:10px;font-weight:800;padding:2px 7px;border-radius:4px;font-family:ui-monospace,monospace}}
    .b.sprint{{background:rgba(255,135,0,.18);color:#ff9b26;border:1px solid rgba(255,135,0,.4)}}
    .b.std{{background:rgba(154,154,176,.12);color:var(--muted);border:1px solid rgba(154,154,176,.28)}}
    .b.night{{background:rgba(120,100,255,.16);color:#b2a4ff;border:1px solid rgba(120,100,255,.35)}}
    .b.new{{background:rgba(0,210,106,.16);color:var(--green);border:1px solid rgba(0,210,106,.38)}}
    .gp-card h3{{margin:0 0 3px;font-size:18px}}
    .gp-sub{{font-size:12.5px;color:var(--muted)}}
    .gp-dates{{font-size:12px;color:var(--cyan);font-weight:700;margin:6px 0 10px;font-family:ui-monospace,monospace}}
    .sess-list{{display:flex;flex-direction:column;gap:5px;margin-bottom:12px}}
    .s-row{{display:grid;grid-template-columns:48px 1fr auto;gap:8px;align-items:center;background:var(--surface-hi);border:1px solid var(--border);border-left:3px solid var(--border-hi);border-radius:5px;padding:6px 9px;font-size:12px}}
    .s-row.kind-practice{{border-left-color:var(--muted)}}
    .s-row.kind-sprint{{border-left-color:var(--orange)}}
    .s-row.kind-quali{{border-left-color:var(--cyan)}}
    .s-row.kind-race{{border-left-color:var(--f1-red);background:var(--surface);font-weight:700}}
    .s-code{{font-family:ui-monospace,monospace;font-size:10.5px;font-weight:800;color:var(--text-soft)}}
    .s-name{{color:var(--text)}}
    .s-time{{font-family:ui-monospace,monospace;font-size:11.5px;color:var(--text-soft);white-space:nowrap}}
    .gp-foot{{margin-top:auto;padding-top:6px;border-top:1px solid var(--border)}}
    .wiki-btn{{font-size:12px;font-weight:700;color:var(--cyan)}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("calendar")}

  <h1>📅 2027 Formula 1 Calendar &amp; Full Session Schedule</h1>
  <p class="lead">Complete <strong>2027 FIA Formula One World Championship</strong> schedule: all <strong>24 Grands Prix</strong>, expanded <strong>10 Sprint Weekends</strong>, and every <strong>Practice (FP1/FP2/FP3)</strong>, <strong>Sprint Qualifying</strong>, <strong>Sprint Race</strong>, <strong>Qualifying</strong>, and <strong>Grand Prix Race</strong> session automatically converted to your local time. Welcoming back <strong>Portimão (Portugal)</strong> and <strong>Istanbul Park (Turkey)</strong>.</p>

  <section class="next-box" id="next-box">
    <div>
      <div class="next-k" id="next-k">NEXT 2027 FORMULA 1 SESSION</div>
      <div class="next-title" id="next-title">Loading countdown...</div>
      <div class="next-sub" id="next-sub"></div>
    </div>
    <div class="cd-clock" id="cd-clock">
      <div class="cd-unit"><b id="cd-d">--</b><span>Days</span></div>
      <div class="cd-unit"><b id="cd-h">--</b><span>Hrs</span></div>
      <div class="cd-unit"><b id="cd-m">--</b><span>Min</span></div>
      <div class="cd-unit"><b id="cd-s">--</b><span>Sec</span></div>
    </div>
  </section>

  <section class="kpis">
    <div class="kpi"><div class="k">2027 Grands Prix</div><div class="v" style="color:var(--f1-red)">{len(enriched)}</div></div>
    <div class="kpi"><div class="k">Sprint Weekends</div><div class="v" style="color:var(--orange)">{sprint_count} <span style="font-size:12px;color:var(--muted)">(expanded!)</span></div></div>
    <div class="kpi"><div class="k">Standard Weekends</div><div class="v">{std_count}</div></div>
    <div class="kpi"><div class="k">Total Sessions</div><div class="v" style="color:var(--cyan)">{total_sessions} <span style="font-size:12px;color:var(--muted)">(FP/SQ/SPR/Q/GP)</span></div></div>
  </section>

  <section class="filters">
    <input type="search" id="cq" placeholder="Search round, GP, circuit, country, or month (e.g. Monaco, Portimao, Sprint, Jul)..." autocomplete="off">
    <button class="f-btn on" data-f="all">All (24)</button>
    <button class="f-btn" data-f="sprint">⚡ Sprints (10)</button>
    <button class="f-btn" data-f="std">Standard (14)</button>
    <button class="f-btn" id="btn-tz">🕒 Switch to UTC</button>
    <a class="f-btn ics" href="./f1-2027.ics" download="f1-2027-calendar.ics">⬇ Download .ics (All 120 Sessions)</a>
  </section>
  <div class="tz-bar" id="tz-bar">Times shown in your local timezone</div>

  <section class="grid" id="cal-grid">{"".join(cards_html)}</section>

  <footer>
    <span>F1 Battle Radar · 2027 FIA Formula One World Championship Schedule · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/circuits/">3D Circuits Wiki (78)</a> · <a href="{BASE_URL}/races/">Races Archive (1950–2026)</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a></span>
  </footer>
</div>
<script>
(function(){{
  const SESSIONS = {json.dumps(js_sessions, separators=(",", ":"))};
  let useUtc = false;
  const userTz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'Local Time';
  const tzBar = document.getElementById('tz-bar');
  const btnTz = document.getElementById('btn-tz');

  function fmt(iso) {{
    const d = new Date(iso);
    if (useUtc) {{
      return d.toLocaleString('en-GB', {{ timeZone: 'UTC', weekday: 'short', day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false }}) + ' UTC';
    }}
    return d.toLocaleString(undefined, {{ weekday: 'short', day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false }});
  }}

  function refreshTimes() {{
    tzBar.textContent = useUtc
      ? 'Showing all 120 session times in UTC'
      : `Showing all 120 session times in your local timezone (${{userTz}})`;
    btnTz.textContent = useUtc ? '🌍 Switch to Local Time' : '🕒 Switch to UTC';
    document.querySelectorAll('.s-time').forEach(el => {{ el.textContent = fmt(el.dataset.iso); }});
    updateCountdown();
  }}

  function updateCountdown() {{
    const now = Date.now();
    const next = SESSIONS.find(s => new Date(s.iso).getTime() > now) || SESSIONS[SESSIONS.length - 1];
    if (!next) return;
    const diff = Math.max(0, new Date(next.iso).getTime() - now);
    const d = Math.floor(diff / 86400000);
    const h = Math.floor((diff % 86400000) / 3600000);
    const m = Math.floor((diff % 3600000) / 60000);
    const sec = Math.floor((diff % 60000) / 1000);
    document.getElementById('next-k').textContent = `NEXT SESSION · ROUND ${{String(next.r).padStart(2,'0')}} · ${{next.code}}`;
    document.getElementById('next-title').textContent = `${{next.flag}} ${{next.gp}} — ${{next.name}}`;
    document.getElementById('next-sub').textContent = `${{next.circuit}} (${{next.loc}}) · ${{fmt(next.iso)}}`;
    document.getElementById('cd-d').textContent = String(d).padStart(2, '0');
    document.getElementById('cd-h').textContent = String(h).padStart(2, '0');
    document.getElementById('cd-m').textContent = String(m).padStart(2, '0');
    document.getElementById('cd-s').textContent = String(sec).padStart(2, '0');
  }}

  // Filters
  const qEl = document.getElementById('cq');
  const cards = Array.from(document.querySelectorAll('.gp-card'));
  const fBtns = Array.from(document.querySelectorAll('[data-f]'));
  let mode = 'all';

  function applyFilter() {{
    const q = qEl.value.trim().toLowerCase();
    for (const c of cards) {{
      const okM = mode === 'all' || (mode === 'sprint' ? c.dataset.sprint === '1' : c.dataset.sprint === '0');
      const okQ = !q || c.dataset.search.includes(q);
      c.style.display = (okM && okQ) ? '' : 'none';
    }}
  }}

  fBtns.forEach(b => b.addEventListener('click', () => {{
    fBtns.forEach(x => x.classList.remove('on'));
    b.classList.add('on');
    mode = b.dataset.f;
    applyFilter();
  }}));
  qEl.addEventListener('input', applyFilter);
  btnTz.addEventListener('click', () => {{ useUtc = !useUtc; refreshTimes(); }});

  refreshTimes();
  setInterval(updateCountdown, 1000);
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/calendar/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/calendar/index.html ({len(enriched)} rounds, {sprint_count} sprints, {total_sessions} sessions) and docs/calendar/f1-2027.ics")


if __name__ == "__main__":
    main()
