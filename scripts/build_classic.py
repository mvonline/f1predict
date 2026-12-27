#!/usr/bin/env python3
"""Build the standalone /classic/ (2021-2022) static bundle under docs/classic/
WITHOUT touching the main homepage (docs/index.html or docs/demos/sessions.json).
"""
import glob
import json
import os
import shutil
import subprocess

F1_PTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]


def main():
    with open("data/sessions_index.json") as f:
        all_idx = json.load(f)

    classic_sessions = [
        s for s in all_idx
        if s.get("year") in (2021, 2022)
        and os.path.exists(f"data/session_{s['session_key']}/intervals.json")
    ]
    classic_sessions.sort(key=lambda x: (x["year"], x["session_key"]))
    keys = [str(s["session_key"]) for s in classic_sessions]
    if not keys:
        raise SystemExit("No cached 2021-2022 sessions found in data/")

    print(f"Exporting {len(keys)} classic (2021-2022) races via Rust engine...")

    # Backup main homepage & main sessions.json so homepage remains 100% untouched
    with open("docs/index.html", "rb") as f:
        orig_index = f.read()
    with open("docs/demos/sessions.json", "rb") as f:
        orig_sessions = f.read()

    try:
        subprocess.run(["./target/release/f1predict", "export-static", *keys], check=True)
        os.makedirs("docs/classic/demos", exist_ok=True)
        shutil.move("docs/demos/sessions.json", "docs/classic/demos/sessions.json")
        for sk in keys:
            for prefix in ("race", "track"):
                src = f"docs/demos/{prefix}_{sk}.json"
                dst = f"docs/classic/demos/{prefix}_{sk}.json"
                if os.path.exists(src):
                    shutil.move(src, dst)
    finally:
        # Always restore main homepage & main 2023-2026 sessions.json
        with open("docs/index.html", "wb") as f:
            f.write(orig_index)
        with open("docs/demos/sessions.json", "wb") as f:
            f.write(orig_sessions)

    # Fix classic sessions.json default session to 2021 Abu Dhabi (202122) if present
    with open("docs/classic/demos/sessions.json") as f:
        cs = json.load(f)
    if any(s["session_key"] == 202122 for s in cs.get("sessions", [])):
        cs["current_session"] = 202122
    with open("docs/classic/demos/sessions.json", "w") as f:
        json.dump(cs, f)

    # Build docs/classic/demos/championship.json (2021-2022 WDC & WCC)
    by_year = {}
    for s in classic_sessions:
        sk = s["session_key"]
        p = f"docs/classic/demos/race_{sk}.json"
        if not os.path.exists(p):
            continue
        with open(p) as rf:
            bundle = json.load(rf)
        final_rows = None
        for fr in reversed(bundle.get("frames", [])):
            if fr.get("k") == "status" and fr.get("d", {}).get("standings"):
                final_rows = fr["d"]["standings"]
                break
        if not final_rows:
            continue
        res = []
        for r in final_rows:
            pos = r["pos"]
            pts = F1_PTS[pos - 1] if 1 <= pos <= 10 else 0
            res.append({
                "d": r["driver"],
                "c": r["code"],
                "k": (r.get("colour") or "888888").replace("#", "").upper(),
                "p": pos,
                "pts": pts,
            })
        by_year.setdefault(str(s["year"]), []).append({
            "sk": sk,
            "circuit": s["circuit_short_name"],
            "res": res,
        })
    with open("docs/classic/demos/championship.json", "w") as out:
        json.dump(by_year, out, separators=(",", ":"))

    # Build docs/classic/index.html from web/index.html (hide OpenF1-only widgets)
    with open("web/index.html") as f:
        html = f.read()

    html = html.replace(
        "<title>F1 Battle Radar · Real-Time F1 Overtake Predictions, Undercut &amp; Telemetry (2023–2026)</title>",
        "<title>F1 Battle Radar · Classic Archive (2021–2022 Seasons)</title>",
    )
    html = html.replace(
        '<link rel="canonical" href="https://f1predict.vafa.one/">',
        '<link rel="canonical" href="https://f1predict.vafa.one/classic/">',
    )
    html = html.replace(
        "<h1>F1 BATTLE RADAR</h1>",
        "<h1>F1 BATTLE RADAR · CLASSIC (2021–2022)</h1>",
    )
    # Hide OpenF1-only widgets (no Team Radio, 3.7Hz Energy, Tyre Compound Deg, or Undercut)
    classic_css = """
  /* Classic 2021-2022 mode: hide OpenF1-only panels */
  .widget[data-widget="energy"],
  .widget[data-widget="radio"],
  .widget[data-widget="tyredeg"],
  .widget[data-widget="undercut"] { display: none !important; }
  .dashboard.layout-default .widget[data-widget="timeline"] { grid-row: 3 !important; }
  .dashboard.layout-default .widget[data-widget="worm"]     { grid-row: 4 !important; }
  .dashboard.layout-default .widget[data-widget="poschart"] { grid-row: 5 !important; }
  .dashboard.layout-default .widget[data-widget="drivers"]  { grid-row: 1 / 6 !important; }
</style>"""
    html = html.replace("</style>", classic_css, 1)

    # Avoid unnecessary OpenF1 radio/energy calls on classic synthetic session keys
    html = html.replace("loadTeamRadio(initSession);", "// classic mode: no OpenF1 radio")
    html = html.replace("initEnergyStaticIndex();", "// classic mode: no OpenF1 energy")
    html = html.replace("loadTeamRadio(sKey);", "// classic mode: no OpenF1 radio")
    html = html.replace('href="./races/"', 'href="../races/"')
    html = html.replace('href="./calendar/"', 'href="../calendar/"')
    html = html.replace('href="./drivers/"', 'href="../drivers/"')
    html = html.replace('href="./circuits/', 'href="../circuits/')
    html = html.replace('href="./classic/"', 'href="../"')
    html = html.replace('>📼 Classic 21–22<', '>⚡ Live 2023–2026<')
    html = html.replace('>📼 Classic 2021–2022<', '>⚡ Live 2023–2026<')
    html = html.replace('>📼 Classic 2021–2022 Telemetry Archive →<', '>⚡ Live 2023–2026 Telemetry App →<')

    with open("docs/classic/index.html", "w") as out:
        out.write(html)

    # Also remove 2021/2022 from data/sessions_index.json? No, keep data/sessions_index.json intact
    # because docs/demos/sessions.json is restored to 2023-2026 only!
    print(f"Built docs/classic/ cleanly ({len(keys)} races). Main homepage untouched.")


if __name__ == "__main__":
    main()
