#!/usr/bin/env python3
"""Generate compact global search index docs/search_index.json for Ctrl+K instant search.
Format: [[title, type_badge, url, subtitle], ...]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import GAME_COUNT

F1DB = "data/f1db"


def main():
    items = [
        ["🏠 F1 Battle Radar Home Hub", "Page", "/", "All 9 Formula 1 modules & tools"],
        ["⚡ Live Telemetry Radar (2021–2026 · 137 Races)", "Page", "/telemetry/", "Real-time overtake & pit window radar"],
        ["🧪 F1 Predict Lab (2026 Setup, Aero, Energy & Strategy)", "Tool", "/lab/", "Desktop physics lap simulator validated on Monza, Hungaroring & Baku"],
        ["📊 Formula 1 Championship Standings (1950–2026)", "Stats", "/standings/", "WDC & WCC tables for all 77 seasons"],
        ["⚔️ Head-to-Head Driver & Team Comparator", "Stats", "/compare/", "Compare any 2 F1 drivers or constructors"],
        ["🏆 F1 All-Time Records & Championship Chart Race", "Stats", "/records/", "1950–2026 records & animated points race"],
        ["🧠 F1 Engineering & Strategy Knowledge Hub", "Knowledge", "/glossary/", "Undercut, MGU-K Clipping, Active Aero, Tyre Cliff"],
        ["🔮 2027 F1 Race Weekend Predictor", "Interactive", "/predict/", "Pick P1–P3, Pole & Fastest Lap for 2027"],
        ["🔄 F1 'What-If' Points System Simulator", "Stats", "/simulator/", "Test 2025/1991/Medals points on any season"],
        ["🌍 Formula 1 Nations Atlas (45+ Countries)", "Wiki", "/atlas/", "Champions, drivers, teams & circuits by country"],
        ["🛞 F1 Pit Wall Strategy Calculator", "Tool", "/strategy/", "1-Stop vs 2-Stop tyre degradation simulator"],
        ["🔗 Six Degrees of F1 (Teammate Chain Finder)", "Interactive", "/chain/", "Connect any 2 F1 drivers via teammates"],
        ["📈 F1 Speed Evolution (1950–2026)", "Stats", "/evolution/", "Fastest lap evolution across V10, V8, Hybrid & 2026"],
        ["🏅 F1 Tier List Maker (S/A/B/C/D)", "Interactive", "/tierlist/", "Rank F1 Drivers, Circuits & Constructors"],
        [f"🎮 {GAME_COUNT} F1 Paddock Games Arcade", "Games", "/games/", "3×3 Grid, Wordle, Connections, Radio, Pit Strategy & more"],
        ["🗄️ F1 SQLite Data Lab (1950–2026)", "Tool", "/query/", "Run live read-only SQL queries in your browser"],
        ["🔊 F1 Real Engine Sound Archive (37 Clips)", "Guide", "/sounds/", "Real V8, V10, V12, Turbo, Alonso Renault & 30-Engine Wiki"],
        ["🎛️ Interactive F1 Steering Wheel Lab (5 Teams)", "Guide", "/wheel/", "Ferrari, Red Bull, Mercedes, McLaren & Aston Martin buttons & paddles"],
        ["📅 On This Day in F1 History (1950–2026)", "Wiki", "/on-this-day/", "Daily Formula 1 races & driver birthdays"],
        ["📅 2027 Official F1 Calendar", "Page", "/calendar/", "24 Rounds, 10 Sprints, local session times"],
        ["🏁 Complete F1 Races Archive (1950–2026)", "Page", "/races/", "1,172 Grands Prix with Q1/Q2/Q3 & results"],
        ["🏎️ All 921 F1 Drivers Wiki", "Page", "/drivers/", "Career stats, DOB, POB & trophies"],
        ["🏭 All 187 F1 Constructors Wiki", "Page", "/constructors/", "Real car photos, logos & leadership"],
        ["🗺️ All 78 3D F1 Circuits Wiki", "Page", "/circuits/", "3D elevation, sectors & lap records"],
    ]

    # Games deep-links
    games = [
        ("F1 Paddock Grid (3×3)", "grid"),
        ("F1 Wordle (Stewordle)", "wordle"),
        ("Grill the Grid (60s Blitz)", "grill"),
        ("Pit Stop Wheel-Gun Challenge", "pitstop"),
        ("10-Second Blind Stop", "blind10"),
        ("Lights-Out Start Reaction Test", "lights"),
        ("Car Number Quiz", "number"),
        ("Pit Strategy Boss Simulator", "strategy"),
        ("F1 Timeline Chronology", "timeline"),
        ("Circuit Showdown", "cduel"),
        ("Qualifying Gap Guesser", "qgap"),
        ("Constructor Career Path", "path"),
        ("GPS Track Silhouette", "track"),
    ]
    for gname, gkey in games:
        items.append([f"🎮 {gname}", "Game", f"/games/?game={gkey}", "Play now"])

    # Drivers (sorted by prominence)
    drivers = json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))
    drivers.sort(key=lambda d: (-(d.get("totalChampionshipWins") or 0), -(d.get("totalRaceWins") or 0), -(d.get("totalRaceStarts") or 0)))
    for d in drivers:
        w = d.get("totalRaceWins") or 0
        c = d.get("totalChampionshipWins") or 0
        st = d.get("totalRaceStarts") or 0
        sub = f"{c}× WDC · {w}W · {st} starts" if c else (f"{w}W · {st} starts" if w else f"{st} starts")
        items.append([d["name"], "Driver", f"/drivers/{d['id']}/", sub])

    # Constructors
    constructors = json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))
    constructors.sort(key=lambda c: (-(c.get("totalChampionshipWins") or 0), -(c.get("totalRaceWins") or 0), -(c.get("totalRaceStarts") or 0)))
    for c in constructors:
        w = c.get("totalRaceWins") or 0
        t = c.get("totalChampionshipWins") or 0
        sub = f"{t}× WCC · {w} wins" if t else (f"{w} wins" if w else "Historic F1 team")
        items.append([c["name"], "Team", f"/constructors/{c['id']}/", sub])

    # Circuits
    if os.path.exists("data/circuits_raw.json"):
        circs = json.load(open("data/circuits_raw.json", encoding="utf-8")).get("circuits", [])
        for c in circs:
            slug = c["circuitId"].replace("_", "-")
            loc = c.get("Location") or {}
            items.append([c["circuitName"], "Circuit", f"/circuits/{slug}/", f"{loc.get('locality', '')}, {loc.get('country', '')}".strip(", ")])

    with open("docs/search_index.json", "w", encoding="utf-8") as out:
        json.dump(items, out, separators=(",", ":"), ensure_ascii=False)
    print(f"Generated docs/search_index.json ({len(items)} searchable items).")


if __name__ == "__main__":
    main()
