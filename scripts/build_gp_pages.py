#!/usr/bin/env python3
"""Generate full-classification race pages for ALL 1,172 Formula 1 World Championship
Grands Prix (1950-2026) under docs/races/gp/<year>-r<round>/index.html:
- Full grid ranking (P1..P20, DNF, DNS, DSQ, DNQ, NC) with retirement reasons
- Fastest Lap & Fastest Laps Top-10 ranking
- Overtakes (exact telemetry overtakes for 2023-2026 + grid-to-flag position gains & biggest mover for all years)
- Who DNF / DNS / DSQ callout summary
- Clickable links to every Driver Wiki (/drivers/<id>/), 3D Circuit Wiki (/circuits/<slug>/),
  and 1-click Live/Classic Telemetry Replay (2021-2026)
"""
import html
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import THEME_HEAD, CF_BEACON, nav_bar as shared_nav_bar

BASE_URL = "https://f1predict.vafa.one"
F1DB = "data/f1db"

# CF_BEACON imported from site_layout

TOP_NAV_CSS = """
  .top-nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid #e10600;margin-bottom:18px}
  .brand{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}
  .brand-dot{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}
  .nav-links{display:flex;flex-wrap:wrap;gap:6px}
  .nav-link{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none}
  .nav-link:hover,.nav-link.active{border-color:#e10600;color:#fff;text-decoration:none}
  .nav-link.active{background:rgba(225,6,0,.16)}
"""

# Map F1DB circuitId -> our /circuits/<slug>/ slug when names differ slightly
F1DB_TO_CIRCUIT_SLUG = {
    "melbourne": "albert-park", "austin": "americas", "bahrain": "bahrain",
    "baku": "baku", "catalunya": "catalunya", "hungaroring": "hungaroring",
    "imola": "imola", "interlagos": "interlagos", "istanbul": "istanbul",
    "jeddah": "jeddah", "lusail": "losail", "madring": "madring",
    "marina-bay": "marina-bay", "miami": "miami", "monaco": "monaco",
    "monza": "monza", "portimao": "portimao", "spielberg": "red-bull-ring",
    "paul-ricard": "ricard", "mexico-city": "rodriguez", "sepang": "sepang",
    "shanghai": "shanghai", "silverstone": "silverstone", "sochi": "sochi",
    "spa-francorchamps": "spa", "suzuka": "suzuka", "las-vegas": "vegas",
    "montreal": "villeneuve", "yas-marina": "yas-marina", "zandvoort": "zandvoort",
    "adelaide": "adelaide", "ain-diab": "ain-diab", "aintree": "aintree",
    "anderstorp": "anderstorp", "avus": "avus", "boavista": "boavista",
    "brands-hatch": "brands-hatch", "bremgarten": "bremgarten", "buddh": "buddh",
    "charade": "charade", "dallas": "dallas", "detroit": "detroit",
    "dijon": "dijon", "donington": "donington", "rouen": "essarts",
    "estoril": "estoril", "fuji": "fuji", "buenos-aires": "galvez",
    "east-london": "george", "hockenheimring": "hockenheimring",
    "indianapolis": "indianapolis", "jacarepagua": "jacarepagua",
    "jarama": "jarama", "jerez": "jerez", "kyalami": "kyalami",
    "caesars-palace": "las-vegas", "bugatti": "lemans", "long-beach": "long-beach",
    "magny-cours": "magny-cours", "monsanto": "monsanto", "montjuic": "montjuic",
    "mosport": "mosport", "mugello": "mugello", "nivelles": "nivelles",
    "nurburgring": "nurburgring", "aida": "okayama", "pedralbes": "pedralbes",
    "pescara": "pescara", "phoenix": "phoenix", "reims": "reims",
    "riverside": "riverside", "sebring": "sebring", "mont-tremblant": "tremblant",
    "valencia": "valencia", "watkins-glen": "watkins-glen", "yeongam": "yeongam",
    "zeltweg": "zeltweg", "zolder": "zolder",
}

CIRCUIT_SESSION_MATCH = {
    "albert-park": ["melbourne"], "americas": ["austin"], "bahrain": ["sakhir"],
    "baku": ["baku"], "catalunya": ["catalunya", "barcelona"], "hungaroring": ["hungaroring", "budapest"],
    "imola": ["imola"], "interlagos": ["interlagos", "são paulo", "sao paulo"], "istanbul": ["istanbul"],
    "jeddah": ["jeddah"], "losail": ["lusail", "losail"], "madring": ["madring"],
    "marina-bay": ["singapore", "marina bay"], "miami": ["miami"],
    "monaco": ["monte carlo", "monaco"], "monza": ["monza"],
    "portimao": ["portimao", "portimão", "algarve"],
    "red-bull-ring": ["spielberg", "red bull ring"],
    "ricard": ["paul ricard", "le castellet"], "rodriguez": ["mexico city"],
    "sepang": ["kuala lumpur", "sepang"], "shanghai": ["shanghai"],
    "silverstone": ["silverstone"], "sochi": ["sochi"],
    "spa": ["spa-francorchamps", "spa"], "suzuka": ["suzuka"],
    "vegas": ["las vegas"], "villeneuve": ["montreal"],
    "yas-marina": ["yas marina", "abu dhabi"], "zandvoort": ["zandvoort"],
}


def slugify(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "gp"


def nav_bar() -> str:
    return shared_nav_bar("races")


def pos_badge(pt: str) -> str:
    p = (pt or "—").upper()
    if p == "1": return '<span class="pb p1">P1 🥇</span>'
    if p == "2": return '<span class="pb p2">P2 🥈</span>'
    if p == "3": return '<span class="pb p3">P3 🥉</span>'
    if p in ("DNF", "RET"): return '<span class="pb dnf">DNF</span>'
    if p in ("DNS", "WD"): return f'<span class="pb dns">{html.escape(p)}</span>'
    if p in ("DSQ", "EX"): return f'<span class="pb dsq">{html.escape(p)}</span>'
    if p in ("DNQ", "DNPQ", "NC"): return f'<span class="pb nc">{html.escape(p)}</span>'
    if p.isdigit() and int(p) <= 10: return f'<span class="pb pts">P{p}</span>'
    return f'<span class="pb fin">P{html.escape(p)}</span>' if p.isdigit() else f'<span class="pb nc">{html.escape(p)}</span>'


def load_telemetry_stats():
    """Return {(year, circuit_slug): {sk, overtakes, alerts, sc_laps, is_classic, report_slug}}."""
    out = {}
    if os.path.exists("docs/demos/sessions.json"):
        sess = json.load(open("docs/demos/sessions.json")).get("sessions", [])
        used = set()
        for s in sorted(sess, key=lambda x: (x["year"], x["session_key"])):
            base = f"{s['year']}-{slugify(s['circuit'])}-gp"
            rslug = base if base not in used else f"{base}-{s['session_key']}"
            used.add(rslug)
            cn = (s.get("circuit") or "").lower()
            cslug = next((k for k, pats in CIRCUIT_SESSION_MATCH.items() if any(p in cn for p in pats)), "")
            if not cslug:
                continue
            ov, al, sc = 0, 0, set()
            rf = f"docs/demos/race_{s['session_key']}.json"
            if os.path.exists(rf):
                for fr in json.load(open(rf)).get("frames", []):
                    k = fr.get("k")
                    if k == "overtake": ov += 1
                    elif k == "alert": al += 1
                    elif k == "status" and fr.get("d", {}).get("flag") in ("SC", "RED"):
                        sc.add(fr.get("d", {}).get("lap") or 0)
            out[(s["year"], cslug)] = {
                "sk": s["session_key"], "overtakes": ov, "alerts": al,
                "sc_laps": len(sc), "is_classic": False, "report_slug": rslug,
            }
    if os.path.exists("docs/classic/demos/sessions.json"):
        for s in json.load(open("docs/classic/demos/sessions.json")).get("sessions", []):
            cn = (s.get("circuit") or "").lower()
            cslug = next((k for k, pats in CIRCUIT_SESSION_MATCH.items() if any(p in cn for p in pats)), "")
            if cslug and (s["year"], cslug) not in out:
                out[(s["year"], cslug)] = {
                    "sk": s["session_key"], "overtakes": None, "alerts": None,
                    "sc_laps": None, "is_classic": True, "report_slug": None,
                }
    return out


def main():
    races = json.load(open(f"{F1DB}/f1db-races.json", encoding="utf-8"))
    drivers = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    circuits = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-circuits.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    fls = json.load(open(f"{F1DB}/f1db-races-fastest-laps.json", encoding="utf-8"))
    qual_path = f"{F1DB}/f1db-races-qualifying-results.json"
    quals = json.load(open(qual_path, encoding="utf-8")) if os.path.exists(qual_path) else []
    sq_path = f"{F1DB}/f1db-races-sprint-qualifying-results.json"
    squals = json.load(open(sq_path, encoding="utf-8")) if os.path.exists(sq_path) else []

    res_by_race = defaultdict(list)
    for r in results:
        res_by_race[r["raceId"]].append(r)
    fl_by_race = defaultdict(list)
    for f in fls:
        fl_by_race[f["raceId"]].append(f)
    qual_by_race = defaultdict(list)
    for q in quals:
        qual_by_race[q["raceId"]].append(q)
    squal_by_race = defaultdict(list)
    for q in squals:
        squal_by_race[q["raceId"]].append(q)

    telem = load_telemetry_stats()
    races.sort(key=lambda x: (x["year"], x["round"]))
    os.makedirs("docs/races/gp", exist_ok=True)
    sitemap_urls = []

    for idx, race in enumerate(races):
        rid = race["id"]
        yr = race["year"]
        rd = race["round"]
        slug = f"{yr}-r{rd:02d}"
        url = f"{BASE_URL}/races/gp/{slug}/"
        gp_title = race.get("grandPrixId", "").replace("-", " ").title() + " Grand Prix"
        official = race.get("officialName") or f"{yr} {gp_title}"
        c_obj = circuits.get(race["circuitId"], {})
        c_name = c_obj.get("name") or race["circuitId"]
        c_slug = F1DB_TO_CIRCUIT_SLUG.get(race["circuitId"], "")
        c_href = f"{BASE_URL}/circuits/{c_slug}/" if c_slug else ""

        rlist = sorted(res_by_race.get(rid, []), key=lambda x: x["positionDisplayOrder"])
        flist = sorted(fl_by_race.get(rid, []), key=lambda x: x["positionDisplayOrder"])
        qlist = sorted(qual_by_race.get(rid, []), key=lambda x: x["positionDisplayOrder"])
        sqlist = sorted(squal_by_race.get(rid, []), key=lambda x: x["positionDisplayOrder"])

        # Stats
        podium = [r for r in rlist if r.get("positionNumber") in (1, 2, 3)][:3]
        pole_r = next((r for r in rlist if r.get("polePosition")), None)
        fl_r = flist[0] if flist else next((r for r in rlist if r.get("fastestLap")), None)

        finished = [r for r in rlist if r.get("positionNumber") is not None]
        dnfs = [r for r in rlist if (r.get("positionText") or "").upper() in ("DNF", "RET")]
        dnss = [r for r in rlist if (r.get("positionText") or "").upper() in ("DNS", "WD")]
        dsqs = [r for r in rlist if (r.get("positionText") or "").upper() in ("DSQ", "EX")]
        dnqs = [r for r in rlist if (r.get("positionText") or "").upper() in ("DNQ", "DNPQ", "NC")]

        # Net position gains & biggest mover
        gains = [(r.get("positionsGained") or 0, r) for r in finished if isinstance(r.get("positionsGained"), int) and r["positionsGained"] > 0]
        total_pos_gains = sum(g for g, _ in gains)
        best_mover = max(gains, key=lambda x: x[0]) if gains else None

        tm = telem.get((yr, c_slug))
        ov_val = str(tm["overtakes"]) if (tm and tm["overtakes"] is not None) else f"{total_pos_gains} net"
        ov_sub = (
            f"Confirmed telemetry overtakes · {tm['alerts']} ML alerts · {tm['sc_laps']} SC laps"
            if (tm and tm["overtakes"] is not None)
            else (f"Grid-to-flag gains · Biggest mover: {drivers.get(best_mover[1]['driverId'], '')} (+{best_mover[0]})" if best_mover else "Grid-to-flag position gains")
        )

        # Fastest lap display
        if fl_r and fl_r.get("time"):
            fl_drv = drivers.get(fl_r["driverId"], fl_r["driverId"])
            fl_val = fl_r["time"]
            fl_sub = f"{fl_drv} (Lap {fl_r.get('lap') or '—'})"
        elif fl_r:
            fl_drv = drivers.get(fl_r["driverId"], fl_r["driverId"])
            fl_val = fl_drv
            fl_sub = "Fastest Lap Award"
        else:
            fl_val = "—"
            fl_sub = "Not recorded"

        pole_val = drivers.get(pole_r["driverId"], pole_r["driverId"]) if pole_r else "—"
        pole_q_time = ""
        if qlist:
            q0 = qlist[0]
            pole_q_time = q0.get("q3") or q0.get("q2") or q0.get("q1") or q0.get("time") or ""
        pole_team = constructors.get(pole_r["constructorId"], "") if pole_r else ""
        pole_sub = f"{pole_team} · {pole_q_time}".strip(" ·") if (pole_team or pole_q_time) else "—"

        podium_html = " · ".join(
            f'<a href="{BASE_URL}/drivers/{r["driverId"]}/">{["🥇","🥈","🥉"][i]} {html.escape(drivers.get(r["driverId"], r["driverId"]))}</a>'
            for i, r in enumerate(podium)
        ) or "—"

        # Replay / Circuit CTA buttons
        ctas = []
        if tm:
            ctas.append(f'<a class="cta" href="{BASE_URL}/?session={tm["sk"]}">▶ Launch Interactive Telemetry Replay</a>')
        if c_href:
            ctas.append(f'<a class="cta-sec" href="{c_href}">🌐 3D Circuit Wiki: {html.escape(c_name)}</a>')

        # DNF / DNS / DSQ callout chips
        ret_chips = []
        for r in dnfs:
            dname = drivers.get(r["driverId"], r["driverId"])
            reason = r.get("reasonRetired") or "Retired"
            lap_s = f"Lap {r['laps']}" if r.get("laps") is not None else ""
            ret_chips.append(
                f'<a class="ret-chip dnf" href="{BASE_URL}/drivers/{r["driverId"]}/">'
                f'<b>DNF</b> {html.escape(dname)} <span>({html.escape(reason)}{f" · {lap_s}" if lap_s else ""})</span></a>'
            )
        for r in dnss:
            dname = drivers.get(r["driverId"], r["driverId"])
            reason = r.get("reasonRetired") or "Did Not Start"
            ret_chips.append(
                f'<a class="ret-chip dns" href="{BASE_URL}/drivers/{r["driverId"]}/">'
                f'<b>{html.escape((r.get("positionText") or "DNS").upper())}</b> {html.escape(dname)} <span>({html.escape(reason)})</span></a>'
            )
        for r in dsqs:
            dname = drivers.get(r["driverId"], r["driverId"])
            reason = r.get("reasonRetired") or "Disqualified"
            ret_chips.append(
                f'<a class="ret-chip dsq" href="{BASE_URL}/drivers/{r["driverId"]}/">'
                f'<b>DSQ</b> {html.escape(dname)} <span>({html.escape(reason)})</span></a>'
            )
        ret_box = (
            f'<section class="card-panel"><h2>⚠️ Retirements (DNF: {len(dnfs)}), Non-Starters (DNS: {len(dnss)}) &amp; Disqualifications (DSQ: {len(dsqs)})</h2>'
            f'<div class="ret-grid">{"".join(ret_chips)}</div></section>'
            if ret_chips
            else '<section class="card-panel"><h2>✅ 100% Reliability — Zero DNFs, Zero DNS!</h2><p class="muted" style="margin:0">Every starter completed this Grand Prix without retirement.</p></section>'
        )

        # Full Classification table
        cls_rows = []
        for r in rlist:
            did = r["driverId"]
            dname = drivers.get(did, did)
            cname_t = constructors.get(r["constructorId"], r["constructorId"])
            grid = r.get("gridPositionText") or "—"
            pg = r.get("positionsGained")
            pg_txt = f"+{pg}" if isinstance(pg, int) and pg > 0 else (str(pg) if isinstance(pg, int) else "—")
            laps_s = str(r["laps"]) if r.get("laps") is not None else "—"
            time_or_reason = r.get("reasonRetired") or (r.get("time") if r.get("positionNumber") == 1 else r.get("gap")) or r.get("time") or (r.get("positionText") or "—")
            stops = str(r["pitStops"]) if r.get("pitStops") is not None else "—"
            pts_s = f"{r['points']:g}" if r.get("points") else "0"
            tags = []
            if r.get("polePosition"): tags.append('<span class="t-tag pole">⚡P</span>')
            if r.get("fastestLap"): tags.append('<span class="t-tag fl">🟣FL</span>')
            if r.get("driverOfTheDay"): tags.append('<span class="t-tag dotd">⭐DOTD</span>')
            cls_rows.append(
                f"<tr>"
                f"<td>{pos_badge(r.get('positionText'))}</td>"
                f"<td><a href='{BASE_URL}/drivers/{did}/'><b>{html.escape(dname)}</b></a></td>"
                f"<td><a href='{BASE_URL}/constructors/{r['constructorId']}/'>{html.escape(cname_t)}</a></td>"
                f"<td class='mono'>{html.escape(str(grid))}</td>"
                f"<td class='mono'>{pg_txt}</td>"
                f"<td class='mono'>{laps_s}</td>"
                f"<td class='mono'>{html.escape(str(time_or_reason))}</td>"
                f"<td class='mono'>{stops}</td>"
                f"<td class='num'>{pts_s}</td>"
                f"<td>{''.join(tags)}</td>"
                f"</tr>"
            )

        # Qualifying (Q1 / Q2 / Q3 or Classic Single-Session) table
        def build_qual_section(rows_q: list, heading: str, is_sprint: bool = False) -> str:
            if not rows_q:
                return ""
            has_q123 = any(q.get("q1") or q.get("q2") or q.get("q3") for q in rows_q)
            best_q1 = min((q["q1Millis"] for q in rows_q if q.get("q1Millis")), default=None)
            best_q2 = min((q["q2Millis"] for q in rows_q if q.get("q2Millis")), default=None)
            best_q3 = min((q["q3Millis"] for q in rows_q if q.get("q3Millis")), default=None)
            q_trs = []
            for q in rows_q:
                did = q["driverId"]
                dname = drivers.get(did, did)
                tname = constructors.get(q["constructorId"], q["constructorId"])
                laps_q = str(q["laps"]) if q.get("laps") is not None else "—"
                gap_q = q.get("gap") or ("POLE" if q.get("positionNumber") == 1 else "—")
                if has_q123:
                    def fmt_qt(val, ms, best_ms):
                        if not val:
                            return "<td class='mono muted'>—</td>"
                        if best_ms is not None and ms == best_ms:
                            return f"<td class='mono' style='color:#d29aff'><b>{html.escape(val)}</b></td>"
                        return f"<td class='mono'>{html.escape(val)}</td>"
                    q_trs.append(
                        f"<tr>"
                        f"<td>{pos_badge(q.get('positionText'))}</td>"
                        f"<td><a href='{BASE_URL}/drivers/{did}/'><b>{html.escape(dname)}</b></a></td>"
                        f"<td><a href='{BASE_URL}/constructors/{q['constructorId']}/'>{html.escape(tname)}</a></td>"
                        f"{fmt_qt(q.get('q1'), q.get('q1Millis'), best_q1)}"
                        f"{fmt_qt(q.get('q2'), q.get('q2Millis'), best_q2)}"
                        f"{fmt_qt(q.get('q3'), q.get('q3Millis'), best_q3)}"
                        f"<td class='mono'>{html.escape(str(gap_q))}</td>"
                        f"<td class='mono'>{laps_q}</td>"
                        f"</tr>"
                    )
                else:
                    bt = q.get("time") or "—"
                    bt_cell = f"<td class='mono' style='color:#d29aff'><b>{html.escape(bt)}</b></td>" if q.get("positionNumber") == 1 and bt != "—" else f"<td class='mono'>{html.escape(bt)}</td>"
                    q_trs.append(
                        f"<tr>"
                        f"<td>{pos_badge(q.get('positionText'))}</td>"
                        f"<td><a href='{BASE_URL}/drivers/{did}/'><b>{html.escape(dname)}</b></a></td>"
                        f"<td><a href='{BASE_URL}/constructors/{q['constructorId']}/'>{html.escape(tname)}</a></td>"
                        f"{bt_cell}"
                        f"<td class='mono'>{html.escape(str(gap_q))}</td>"
                        f"<td class='mono'>{laps_q}</td>"
                        f"</tr>"
                    )
            if has_q123:
                c1, c2, c3 = ("SQ1", "SQ2", "SQ3") if is_sprint else ("Q1", "Q2", "Q3")
                thead = f"<thead><tr><th>Pos</th><th>Driver</th><th>Constructor</th><th>{c1}</th><th>{c2}</th><th>{c3}</th><th>Gap</th><th>Laps</th></tr></thead>"
            else:
                thead = "<thead><tr><th>Pos</th><th>Driver</th><th>Constructor</th><th>Best Time</th><th>Gap</th><th>Laps</th></tr></thead>"
            return (
                f'<section><h2>⏱️ {heading} ({len(rows_q)} Drivers)</h2>'
                f'<div class="table-wrap"><table>{thead}'
                f'<tbody>{"".join(q_trs)}</tbody></table></div></section>'
            )

        qual_section = build_qual_section(qlist, "Qualifying Timing (Q1 · Q2 · Q3)" if any(q.get("q1") for q in qlist) else "Qualifying Classification", is_sprint=False)
        squal_section = build_qual_section(sqlist, "Sprint Qualifying Timing (SQ1 · SQ2 · SQ3)", is_sprint=True)

        # Fastest Laps Top 10 table
        fl_section = ""
        if flist:
            fl_rows = []
            for f in flist[:10]:
                dname = drivers.get(f["driverId"], f["driverId"])
                tname = constructors.get(f["constructorId"], f["constructorId"])
                fl_rows.append(
                    f"<tr><td class='mono'><b>{f.get('positionText') or '—'}</b></td>"
                    f"<td><a href='{BASE_URL}/drivers/{f['driverId']}/'><b>{html.escape(dname)}</b></a></td>"
                    f"<td><a href='{BASE_URL}/constructors/{f['constructorId']}/'>{html.escape(tname)}</a></td>"
                    f"<td class='mono'>Lap {f.get('lap') or '—'}</td>"
                    f"<td class='mono' style='color:#d29aff'><b>{html.escape(f.get('time') or '—')}</b></td>"
                    f"<td class='mono'>{html.escape(f.get('gap') or 'FASTEST')}</td></tr>"
                )
            fl_section = (
                '<section><h2>🟣 Fastest Laps Ranking (Top 10)</h2>'
                '<div class="table-wrap"><table>'
                '<thead><tr><th>Rank</th><th>Driver</th><th>Constructor</th><th>Lap</th><th>Time</th><th>Gap</th></tr></thead>'
                f'<tbody>{"".join(fl_rows)}</tbody></table></div></section>'
            )

        prev_r = races[idx - 1] if idx > 0 else None
        next_r = races[idx + 1] if idx + 1 < len(races) else None
        nav_prev = f'<a class="s-nav" href="{BASE_URL}/races/gp/{prev_r["year"]}-r{prev_r["round"]:02d}/">← {prev_r["year"]} R{prev_r["round"]:02d}</a>' if prev_r else '<span></span>'
        nav_next = f'<a class="s-nav" href="{BASE_URL}/races/gp/{next_r["year"]}-r{next_r["round"]:02d}/">{next_r["year"]} R{next_r["round"]:02d} →</a>' if next_r else '<span></span>'

        title = f"{yr} {gp_title} Full Classification, Qualifying Q1/Q2/Q3, Fastest Lap & DNFs · F1 Battle Radar"
        desc = (
            f"Full race classification and Q1/Q2/Q3 qualifying for the {yr} {gp_title} at {c_name} ({race['date']}). "
            f"{len(finished)} finishers, {len(dnfs)} DNFs, {len(dnss)} DNS. Fastest lap: {fl_val} ({fl_sub})."
        )
        ld_gp = [
            {
                "@context": "https://schema.org",
                "@type": "SportsEvent",
                "name": official,
                "startDate": race.get("date") or f"{yr}-01-01",
                "sport": "Formula 1",
                "url": url,
                "location": {"@type": "Place", "name": c_name},
                "description": desc,
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Races (1950–2026)", "item": f"{BASE_URL}/races/"},
                    {"@type": "ListItem", "position": 3, "name": f"{yr} Season", "item": f"{BASE_URL}/races/season/{yr}/"},
                    {"@type": "ListItem", "position": 4, "name": f"{yr} {gp_title}", "item": url},
                ],
            },
        ]

        page = f"""<!doctype html>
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
  <script type="application/ld+json">{json.dumps(ld_gp, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    {TOP_NAV_CSS}
    .crumb{{font-size:12px;color:#8e8ea8;margin-bottom:10px}}
    .head-row{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px}}
    h1{{margin:0 0 4px;font-size:28px}}
    .sub-line{{color:#a8a8be;font-size:13.5px;margin:0 0 12px}}
    .s-nav-pair{{display:flex;gap:8px}}
    .s-nav{{background:#181824;border:1px solid #2e2e44;padding:6px 11px;border-radius:5px;font-size:12px;font-weight:700;color:#e0e0f0}}
    .s-nav:hover{{border-color:#e10600;color:#fff;text-decoration:none}}
    .cta-row{{display:flex;flex-wrap:wrap;gap:9px;margin:10px 0 16px}}
    .cta{{display:inline-block;background:#e10600;color:#fff;font-weight:800;padding:10px 16px;border-radius:6px;font-size:13px}}
    .cta:hover{{filter:brightness(1.1);text-decoration:none}}
    .cta-sec{{display:inline-block;background:#181824;border:1px solid #2e2e44;color:#00d2be;font-weight:700;padding:10px 15px;border-radius:6px;font-size:13px}}
    .cta-sec:hover{{border-color:#00d2be;text-decoration:none}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin:14px 0 18px}}
    .kpi{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:12px 14px}}
    .kpi .k{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase;letter-spacing:.5px}}
    .kpi .v{{font-size:18px;font-weight:800;margin-top:4px;color:#fff}}
    .kpi .s{{font-size:11.5px;color:#9a9ab4;margin-top:2px}}
    .podium-bar{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:12px 15px;margin-bottom:16px;font-size:14px;font-weight:700}}
    h2{{font-size:17px;margin:24px 0 10px;color:#fff;border-left:3px solid #e10600;padding-left:10px}}
    .card-panel{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:15px 17px;margin:16px 0}}
    .card-panel h2{{margin-top:0}}
    .muted{{color:#9a9ab4}}
    .ret-grid{{display:flex;flex-wrap:wrap;gap:7px}}
    .ret-chip{{display:inline-flex;align-items:center;gap:5px;padding:5px 10px;border-radius:5px;font-size:12px;text-decoration:none}}
    .ret-chip span{{color:#b8b8cc;font-size:11.5px}}
    .ret-chip.dnf{{background:rgba(225,6,0,.14);border:1px solid rgba(225,6,0,.4);color:#ff807c}}
    .ret-chip.dns{{background:rgba(255,135,0,.14);border:1px solid rgba(255,135,0,.4);color:#ffaa44}}
    .ret-chip.dsq{{background:rgba(190,40,220,.16);border:1px solid rgba(190,40,220,.45);color:#e288ff}}
    .table-wrap{{overflow-x:auto;border:1px solid #28283c;border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:#161622;font-size:12.5px}}
    th,td{{padding:8px 10px;border-bottom:1px solid #232336;text-align:left;vertical-align:middle}}
    th{{background:#1c1c2c;color:#9a9ab4;font-size:11px;text-transform:uppercase;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}} tr:hover td{{background:#1c1c2b}}
    .mono,.num{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .num{{font-weight:700;color:#00d2be}}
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
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {nav_bar()}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/races/">Races (1950–2026)</a> / <a href="{BASE_URL}/races/season/{yr}/">{yr} Season</a> / Round {rd}</nav>
  <div class="head-row">
    <div>
      <h1>🏁 {yr} {html.escape(gp_title)}</h1>
      <p class="sub-line">{html.escape(official)} · {html.escape(race.get("date") or "")} · {html.escape(c_name)}</p>
    </div>
    <div class="s-nav-pair">{nav_prev}{nav_next}</div>
  </div>
  {f'<div class="cta-row">{"".join(ctas)}</div>' if ctas else ''}

  <div class="podium-bar">🏆 Podium: {podium_html}</div>

  <section class="kpis">
    <div class="kpi"><div class="k">🟣 Fastest Lap</div><div class="v" style="color:#d29aff">{html.escape(fl_val)}</div><div class="s">{html.escape(fl_sub)}</div></div>
    <div class="kpi"><div class="k">⚡ Pole Position</div><div class="v" style="font-size:16px">{html.escape(pole_val)}</div><div class="s">{html.escape(pole_sub)}</div></div>
    <div class="kpi"><div class="k">🔀 Overtakes / Gains</div><div class="v" style="color:#e10600">{html.escape(ov_val)}</div><div class="s">{html.escape(ov_sub)}</div></div>
    <div class="kpi"><div class="k">🚦 Classification</div><div class="v" style="color:#00d2be">{len(finished)} Fin · {len(dnfs)} DNF</div><div class="s">DNS: {len(dnss)} · DSQ: {len(dsqs)}{f' · DNQ/NC: {len(dnqs)}' if dnqs else ''}</div></div>
    <div class="kpi"><div class="k">📏 Race Distance</div><div class="v">{race.get("laps") or "—"} Laps</div><div class="s">{f"{race['distance']:.1f} km" if race.get("distance") else ""} {f"· {race['courseLength']:.3f} km/lap" if race.get("courseLength") else ""}</div></div>
  </section>

  {ret_box}

  <h2>📊 Full Race Classification ({len(rlist)} Entries — Click any driver for Wiki)</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>Pos</th><th>Driver</th><th>Constructor</th><th>Grid</th><th>±</th><th>Laps</th><th>Time / Gap / Status</th><th>Stops</th><th>Pts</th><th>Honours</th></tr></thead>
      <tbody>{"".join(cls_rows)}</tbody>
    </table>
  </div>

  {qual_section}

  {squal_section}

  {fl_section}

  <footer>
    <span>F1 Battle Radar · Complete 1950–2026 Grand Prix Archive · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/races/season/{yr}/">{yr} Season</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/circuits/">3D Circuits Wiki</a></span>
  </footer>
</div>
{CF_BEACON}
</body>
</html>
"""
        out_dir = os.path.join("docs", "races", "gp", slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as out:
            out.write(page)
        sitemap_urls.append(url)

    with open("data/gp_sitemap_urls.json", "w", encoding="utf-8") as out:
        json.dump(sitemap_urls, out, indent=2)
    print(f"Generated {len(races)} full-classification GP pages under docs/races/gp/ (1950-2026).")


if __name__ == "__main__":
    main()
