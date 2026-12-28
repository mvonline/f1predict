#!/usr/bin/env python3
"""Generate Race Engineer Career Mode under docs/career/index.html.
Flagship multi-race career experience:
- Progress across 6 Ranks: Junior Engineer -> Performance Engineer -> Race Engineer ->
  Chief Strategist -> Technical Director -> Team Principal
- Consequential lap-by-lap pit-wall decisions (tyres, fuel, battery, weather, safety cars,
  two-car double stacks, and car development budget upgrades)
- Persistent browser-local career save + shared F1Gamification XP & 1080x1920/1080x1350 Share Card
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

CAREER_RACES = [
    {
        "id": "silverstone",
        "round": 1,
        "rank": "Junior Engineer",
        "responsibility": "Tyre decisions & undercut timing",
        "gp": "British Grand Prix · Silverstone",
        "flag": "🇬🇧",
        "totalLaps": 52,
        "startPos": 5,
        "targetPos": 3,
        "budgetReward": 2.5,
        "stages": [
            {
                "lap": 16,
                "gapAhead": 1.6,
                "gapBehind": 4.2,
                "rain": 15,
                "radio": "“Front-left is starting to grain through Maggotts and Becketts. Car ahead is 1.6s up the road.”",
                "choices": [
                    {"label": "Box for Hards now (Undercut)", "dPos": -2, "dWear": -55, "dBat": 5, "dFuel": 0, "comp": "HARD", "note": "Clean undercut! Fresh Hards fire up fast and jump two rivals during the pit cycle."},
                    {"label": "Extend 4 laps on Mediums", "dPos": 0, "dWear": 18, "dBat": -5, "dFuel": 0.2, "comp": None, "note": "You hold track position, but tyre wear climbs steeply through Copse."},
                    {"label": "Push hard + deploy battery to overtake on track", "dPos": -1, "dWear": 22, "dBat": -28, "dFuel": -0.4, "comp": None, "note": "Bold pass into Stowe, though it costs heavy battery and front-left rubber."},
                ],
            },
            {
                "lap": 34,
                "gapAhead": 1.8,
                "gapBehind": 16.4,
                "rain": 65,
                "radio": "“I'm losing the rear tyres and seeing drops on the visor at Club. What are we doing?”",
                "choices": [
                    {"label": "Wait for rain (2 laps) → Intermediates", "dPos": -1, "dWear": 10, "dBat": 10, "dFuel": 0.2, "comp": "INTER", "note": "Spot-on timing! Heavy shower hits on Lap 36 and you nail the crossover."},
                    {"label": "Box immediately for fresh Hards", "dPos": 2, "dWear": -45, "dBat": 5, "dFuel": 0, "comp": "HARD", "note": "Rain arrives two laps later—you have to pit again, losing two places."},
                    {"label": "Push for an aggressive undercut on Softs", "dPos": 1, "dWear": -35, "dBat": -15, "dFuel": -0.2, "comp": "SOFT", "note": "Fast for one lap, then damp kerbs force a cautious pace."},
                ],
            },
            {
                "lap": 47,
                "gapAhead": 0.9,
                "gapBehind": 3.5,
                "rain": 20,
                "radio": "“Track is drying fast on the racing line. 5 laps left—do we gamble on Softs or defend on Inters?”",
                "choices": [
                    {"label": "Stay on Inters & harvest battery for Hangar Straight", "dPos": -1, "dWear": 8, "dBat": 15, "dFuel": 0.1, "comp": None, "note": "No time to recover a 21s pit stop in 5 laps—smart defence secures a strong finish!"},
                    {"label": "Box for Softs for fastest lap", "dPos": 3, "dWear": -40, "dBat": 0, "dFuel": 0, "comp": "SOFT", "note": "Purple final lap, but you drop three positions in the pit lane."},
                    {"label": "Full overtake deploy to attack P1/P2 now", "dPos": -1, "dWear": 14, "dBat": -30, "dFuel": -0.3, "comp": None, "note": "Relentless pace on damp asphalt nets a late-braking overtake into Brooklands!"},
                ],
            },
        ],
    },
    {
        "id": "monza",
        "round": 2,
        "rank": "Performance Engineer",
        "responsibility": "Setup balance, slipstream & ERS clipping",
        "gp": "Italian Grand Prix · Monza",
        "flag": "🇮🇹",
        "totalLaps": 53,
        "startPos": 6,
        "targetPos": 3,
        "budgetReward": 3.0,
        "stages": [
            {
                "lap": 14,
                "gapAhead": 0.7,
                "gapBehind": 1.1,
                "rain": 0,
                "radio": "“We're stuck in a 4-car DRS train and hitting electrical clipping before Parabolica.”",
                "choices": [
                    {"label": "Switch to Harvest Mode for 2 laps, then full Overtake", "dPos": -2, "dWear": 6, "dBat": 20, "dFuel": 0.2, "comp": None, "note": "Smart energy management! Full battery breaks the DRS train into Turn 1."},
                    {"label": "Pit early to undercut into clean air", "dPos": -1, "dWear": -50, "dBat": 5, "dFuel": 0, "comp": "HARD", "note": "Clean air unlocks 0.6s/lap and clears two midfield cars."},
                    {"label": "Keep pushing flat-out in the tow", "dPos": 1, "dWear": 20, "dBat": -25, "dFuel": -0.4, "comp": None, "note": "Rear tyres overheat in dirty air and you lose momentum out of Ascari."},
                ],
            },
            {
                "lap": 31,
                "gapAhead": 2.4,
                "gapBehind": 3.8,
                "rain": 0,
                "radio": "“Virtual Safety Car deployed! Pit loss drops from 24s to 13s. Call it!”",
                "choices": [
                    {"label": "Box immediately under VSC for fresh Mediums", "dPos": -1, "dWear": -60, "dBat": 12, "dFuel": 0.3, "comp": "MEDIUM", "note": "Textbook VSC free stop—you rejoin ahead of a rival on fresh rubber!"},
                    {"label": "Stay out to hold track position", "dPos": 1, "dWear": 16, "dBat": 5, "dFuel": 0.1, "comp": None, "note": "Rivals behind take the cheap stop and hunt you down on fresher tyres."},
                    {"label": "Box for Softs and sprint to the flag", "dPos": 0, "dWear": -55, "dBat": 0, "dFuel": -0.1, "comp": "SOFT", "note": "Blistering pace for 12 laps, though degradation rises at the end."},
                ],
            },
            {
                "lap": 48,
                "gapAhead": 1.2,
                "gapBehind": 0.9,
                "rain": 0,
                "radio": "“Fuel is marginal (-0.3 laps) and car behind has DRS into Rettifilo!”",
                "choices": [
                    {"label": "Lift-and-coast 80m into Lesmo 2, save battery for main straight", "dPos": -1, "dWear": 5, "dBat": 10, "dFuel": 0.5, "comp": None, "note": "Surgical engineering—fuel returns to green and you defend cleanly down the main straight!"},
                    {"label": "Ignore fuel warning and run max deployment", "dPos": 2, "dWear": 12, "dBat": -30, "dFuel": -0.6, "comp": None, "note": "Forced into severe fuel-save limp mode on the final lap, costing two spots."},
                    {"label": "Conserve everything and settle for current position", "dPos": 0, "dWear": 4, "dBat": 12, "dFuel": 0.4, "comp": None, "note": "Safe, clean run to the chequered flag with zero reliability drama."},
                ],
            },
        ],
    },
    {
        "id": "monaco",
        "round": 3,
        "rank": "Race Engineer",
        "responsibility": "Full race management: tyres, fuel, weather & SC",
        "gp": "Monaco Grand Prix · Monte Carlo",
        "flag": "🇲🇨",
        "totalLaps": 78,
        "startPos": 4,
        "targetPos": 2,
        "budgetReward": 3.5,
        "stages": [
            {
                "lap": 22,
                "gapAhead": 1.5,
                "gapBehind": 2.9,
                "rain": 10,
                "radio": "“Car ahead just boxed to try an undercut, but he rejoined behind traffic at Swimming Pool.”",
                "choices": [
                    {"label": "Execute the Overcut — 2 qualifying laps in clean air!", "dPos": -2, "dWear": 12, "dBat": -12, "dFuel": -0.2, "comp": "HARD", "note": "Masterclass Monaco overcut! You clear traffic and jump two positions."},
                    {"label": "Box immediately next lap to cover", "dPos": 0, "dWear": -50, "dBat": 0, "dFuel": 0, "comp": "HARD", "note": "Safe cover—you hold position without gaining on the leaders."},
                    {"label": "Stay out 15 more laps waiting for a Safety Car", "dPos": 1, "dWear": 24, "dBat": 8, "dFuel": 0.2, "comp": None, "note": "No Safety Car arrives and worn tyres drop you behind the pit window."},
                ],
            },
            {
                "lap": 54,
                "gapAhead": 2.1,
                "gapBehind": 1.4,
                "rain": 80,
                "radio": "“Rain at Mirabeau and Portier! Slicks are like ice through the Hairpin!”",
                "choices": [
                    {"label": "Box immediately for Intermediates", "dPos": -1, "dWear": -45, "dBat": 5, "dFuel": 0.1, "comp": "INTER", "note": "Crucial call—two rivals hit the barrier on slicks while you cruise past!"},
                    {"label": "Stay out 2 more laps on Hards", "dPos": 2, "dWear": 15, "dBat": 0, "dFuel": 0, "comp": None, "note": "Aquaplaning at Rascasse costs 16 seconds in a single lap."},
                    {"label": "Box for Full Wets", "dPos": 1, "dWear": -40, "dBat": 5, "dFuel": 0, "comp": "WET", "note": "Too heavy for the rainfall level—Intermediates are 2s/lap quicker."},
                ],
            },
            {
                "lap": 72,
                "gapAhead": 1.1,
                "gapBehind": 0.8,
                "rain": 35,
                "radio": "“6 laps left, brakes are hot and rival behind is right on our gearbox through the Tunnel.”",
                "choices": [
                    {"label": "Shift Brake Balance +1.5% forward & manage rear exit traction", "dPos": 0, "dWear": 5, "dBat": 5, "dFuel": 0.1, "comp": None, "note": "Rock-solid defence through Nouvelle Chicane—not a millimetre given away!"},
                    {"label": "Attack the car ahead into Sainte Dévote", "dPos": -1, "dWear": 14, "dBat": -20, "dFuel": -0.2, "comp": None, "note": "Brave late-braking lunge on the damp inside line pays off!"},
                    {"label": "Box for fresh Inters", "dPos": 3, "dWear": -35, "dBat": 0, "dFuel": 0, "comp": "INTER", "note": "Way too late in the race—you surrender track position at Monaco."},
                ],
            },
        ],
    },
    {
        "id": "spa",
        "round": 4,
        "rank": "Chief Strategist",
        "responsibility": "Two-car strategy, double stacks & weather",
        "gp": "Belgian Grand Prix · Spa-Francorchamps",
        "flag": "🇧🇪",
        "totalLaps": 44,
        "startPos": 4,
        "targetPos": 2,
        "budgetReward": 4.0,
        "stages": [
            {
                "lap": 12,
                "gapAhead": 1.4,
                "gapBehind": 2.2,
                "rain": 45,
                "radio": "“Safety Car! Both our cars are 3.8s apart—do we double-stack or split strategies?”",
                "choices": [
                    {"label": "Double-stack both cars (3.8s gap is enough!)", "dPos": -1, "dWear": -55, "dBat": 10, "dFuel": 0.2, "comp": "MEDIUM", "note": "Flawless 2.1s + 2.3s pit crew execution vaults both cars forward!"},
                    {"label": "Split strategy: Box Car 1, keep Car 2 out as buffer", "dPos": -1, "dWear": -50, "dBat": 8, "dFuel": 0.2, "comp": "MEDIUM", "note": "Smart risk-managed call—Car 2 holds up rivals while Car 1 flies on fresh Mediums."},
                    {"label": "Keep both cars out on worn tyres", "dPos": 2, "dWear": 18, "dBat": 5, "dFuel": 0.1, "comp": None, "note": "Rivals sweep past up Kemmel Straight on fresh rubber."},
                ],
            },
            {
                "lap": 28,
                "gapAhead": 0.8,
                "gapBehind": 3.0,
                "rain": 15,
                "radio": "“We're faster through Sector 2 (Pouhon), closing right up before Eau Rouge.”",
                "choices": [
                    {"label": "Deploy full ERS + slipstream up Kemmel Straight", "dPos": -1, "dWear": 8, "dBat": -24, "dFuel": -0.2, "comp": None, "note": "346 km/h tow past Les Combes—textbook Spa overtake!"},
                    {"label": "Save tyres for a late 1-stop finish", "dPos": 0, "dWear": 4, "dBat": 12, "dFuel": 0.2, "comp": None, "note": "Strong tyre life preserved for the closing stint."},
                    {"label": "Box early for Softs (2-stop)", "dPos": 1, "dWear": -55, "dBat": 0, "dFuel": 0, "comp": "SOFT", "note": "Fast laps, but you have to fight back through midfield traffic."},
                ],
            },
            {
                "lap": 40,
                "gapAhead": 1.3,
                "gapBehind": 2.5,
                "rain": 5,
                "radio": "“4 laps left! Tyres are on the edge of the cliff—push for victory or bring home the podium?”",
                "choices": [
                    {"label": "Controlled push through S2, harvest in S1/S3", "dPos": -1, "dWear": 9, "dBat": -10, "dFuel": 0, "comp": None, "note": "Precision tyre management delivers a sensational late overtake!"},
                    {"label": "Full maximum attack every corner", "dPos": 1, "dWear": 25, "dBat": -25, "dFuel": -0.3, "comp": None, "note": "Rear tyres hit the thermal cliff on Lap 43."},
                    {"label": "Manage gap and protect tyres to the flag", "dPos": 0, "dWear": 4, "dBat": 10, "dFuel": 0.2, "comp": None, "note": "Clean, composed finish securing big constructor points."},
                ],
            },
        ],
    },
    {
        "id": "suzuka",
        "round": 5,
        "rank": "Technical Director",
        "responsibility": "Car upgrades, aero efficiency & race execution",
        "gp": "Japanese Grand Prix · Suzuka",
        "flag": "🇯🇵",
        "totalLaps": 53,
        "startPos": 3,
        "targetPos": 1,
        "budgetReward": 4.5,
        "stages": [
            {
                "lap": 18,
                "gapAhead": 1.2,
                "gapBehind": 2.6,
                "rain": 10,
                "radio": "“High-speed Esses are chewing the front-lefts. Undercut power at Suzuka is huge (+2.2s/lap).”",
                "choices": [
                    {"label": "Pull the trigger on an early Lap 18 undercut", "dPos": -1, "dWear": -55, "dBat": 5, "dFuel": 0, "comp": "HARD", "note": "Purple Sector 1 on fresh Hards jumps the car ahead when they pit on Lap 20!"},
                    {"label": "Extend 5 laps for tyre offset at the end", "dPos": 0, "dWear": 16, "dBat": 8, "dFuel": 0.2, "comp": None, "note": "You concede track position early to build a 5-lap fresher tyre offset."},
                    {"label": "Switch to Softs for aggressive 2-stop", "dPos": 0, "dWear": -50, "dBat": -10, "dFuel": -0.1, "comp": "SOFT", "note": "Rapid stint, though it locks you into an extra pit visit."},
                ],
            },
            {
                "lap": 37,
                "gapAhead": 0.6,
                "gapBehind": 4.1,
                "rain": 25,
                "radio": "“We're 0.6s behind P1 approaching 130R! Battery is at 60%.”",
                "choices": [
                    {"label": "Set up exit out of Spoon, deploy ERS into Casio Triangle", "dPos": -1, "dWear": 8, "dBat": -22, "dFuel": -0.1, "comp": None, "note": "Clinical move under braking into the final chicane—P1!"},
                    {"label": "Wait for a Safety Car", "dPos": 0, "dWear": 6, "dBat": 10, "dFuel": 0.2, "comp": None, "note": "You hold station safely behind the leader."},
                    {"label": "Pit for fresh Softs to chase down 20s gap", "dPos": 2, "dWear": -50, "dBat": 5, "dFuel": 0, "comp": "SOFT", "note": "Not enough laps left to erase a full Suzuka pit loss."},
                ],
            },
        ],
    },
    {
        "id": "abudhabi",
        "round": 6,
        "rank": "Team Principal",
        "responsibility": "Championship finale under pressure",
        "gp": "Abu Dhabi Grand Prix · Yas Marina",
        "flag": "🇦🇪",
        "totalLaps": 58,
        "startPos": 2,
        "targetPos": 1,
        "budgetReward": 5.0,
        "stages": [
            {
                "lap": 21,
                "gapAhead": 1.1,
                "gapBehind": 2.8,
                "rain": 0,
                "radio": "“Title rival just pitted for Hards to undercut us! If we stay out we risk losing track position.”",
                "choices": [
                    {"label": "Cover immediately next lap with a 2.0s pit stop", "dPos": -1, "dWear": -55, "dBat": 5, "dFuel": 0, "comp": "HARD", "note": "Lightning pit stop keeps you right in the championship fight!"},
                    {"label": "Go long for a 10-lap tyre offset", "dPos": 0, "dWear": 18, "dBat": 8, "dFuel": 0.2, "comp": None, "note": "You give up track position now for fresher tyres in the final 15 laps."},
                    {"label": "Gamble on Softs", "dPos": 1, "dWear": -45, "dBat": -5, "dFuel": 0, "comp": "SOFT", "note": "Softs degrade too quickly in Yas Marina's traction zones."},
                ],
            },
            {
                "lap": 53,
                "gapAhead": 0.9,
                "gapBehind": 5.4,
                "rain": 0,
                "radio": "“LATE SAFETY CAR! 5 laps remaining. Do we box for fresh Softs or hold track position?”",
                "choices": [
                    {"label": "Box for fresh Softs — attack on the restart!", "dPos": -1, "dWear": -65, "dBat": 25, "dFuel": 0.2, "comp": "SOFT", "note": "WORLD CHAMPIONSHIP CALL!! Fresh Softs overwhelm worn Hards into Turn 5 on the final restart!"},
                    {"label": "Stay out on 32-lap Hards to defend track position", "dPos": 1, "dWear": 12, "dBat": 10, "dFuel": 0.1, "comp": None, "note": "On the green restart, fresh Softs behind have too much traction out of Turn 5."},
                    {"label": "Box for Mediums", "dPos": 0, "dWear": -55, "dBat": 15, "dFuel": 0.1, "comp": "MEDIUM", "note": "Solid grip on restart, keeping you in a fierce wheel-to-wheel fight to the line."},
                ],
            },
        ],
    },
]


def main():
    os.makedirs("docs/career", exist_ok=True)
    title = "F1 Race Engineer Career Mode · Pit-Wall Strategy & Season Sim · F1 Battle Radar"
    desc = (
        "Rise from Junior Engineer to Team Principal across a 6-race Formula 1 season: manage tyres, "
        "fuel, ERS battery, rain crossovers, Safety Cars, double-stack pit stops, and car development budgets."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/career/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/career/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"VideoGame","name":"F1 Race Engineer Career Mode","url":f"{BASE_URL}/career/","applicationCategory":"GameApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px;max-width:860px}}
    .paddock-profile-hud{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--cyan);border-radius:10px;padding:10px 14px;margin-bottom:14px}}
    .pp-left{{display:flex;align-items:center;gap:10px}}
    .pp-badge{{background:linear-gradient(135deg,var(--f1-red),#ff5b2e);color:#fff;font-weight:900;font-size:12px;padding:5px 9px;border-radius:6px}}
    .pp-meta{{display:flex;flex-direction:column;gap:4px;min-width:160px}}
    .pp-title{{font-weight:800;font-size:13.5px;display:flex;align-items:center;gap:8px}}
    .pp-xp{{font-size:12px;color:var(--yellow);font-weight:800}}
    .pp-bar{{height:6px;width:180px;background:var(--border);border-radius:4px;overflow:hidden}}
    .pp-bar>span{{display:block;height:100%;background:linear-gradient(90deg,var(--cyan),var(--green))}}
    .pp-right{{display:flex;flex-wrap:wrap;align-items:center;gap:8px}}
    .pp-chip{{background:var(--input-bg);border:1px solid var(--border);border-radius:6px;padding:5px 9px;font-size:12px;color:var(--text-soft)}}
    .sb-btn{{background:var(--surface-hi);color:var(--text);border:1px solid var(--border-hi);border-radius:6px;padding:6px 11px;font-size:12px;font-weight:700;cursor:pointer;text-decoration:none}}
    .sb-btn:hover{{border-color:var(--cyan);color:var(--cyan)}}
    .car-layout{{display:grid;grid-template-columns:300px minmax(0,1fr);gap:16px;align-items:start}}
    @media(max-width:920px){{.car-layout{{grid-template-columns:1fr}}}}
    .car-card{{background:var(--surface);border:1px solid var(--border);border-radius:11px;padding:16px;margin-bottom:14px}}
    .car-card h2{{margin:0 0 12px;font-size:15px;border-left:3px solid var(--f1-red);padding-left:9px}}
    .rank-row{{display:flex;justify-content:space-between;align-items:center;padding:8px 10px;border-radius:7px;border:1px solid var(--border);margin-bottom:6px;font-size:12.5px;background:var(--input-bg)}}
    .rank-row.cur{{border-color:var(--cyan);background:rgba(0,210,190,.1)}}
    .rank-row.done{{border-color:var(--green);background:rgba(0,210,106,.08)}}
    .pit-wall{{background:var(--surface);border:1px solid var(--border-hi);border-top:4px solid var(--f1-red);border-radius:12px;padding:20px}}
    .pw-hdr{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px;padding-bottom:10px;border-bottom:1px solid var(--border)}}
    .pw-gp{{font-size:20px;font-weight:900}}
    .pw-lap{{font-family:ui-monospace,monospace;font-size:15px;font-weight:900;color:var(--yellow);background:var(--input-bg);padding:6px 11px;border-radius:7px;border:1px solid var(--border)}}
    .tele-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:9px;margin-bottom:14px}}
    .tele-box{{background:var(--input-bg);border:1px solid var(--border);border-radius:8px;padding:10px 12px}}
    .tele-box .k{{font-size:10.5px;text-transform:uppercase;color:var(--muted);font-family:ui-monospace,monospace}}
    .tele-box .v{{font-size:17px;font-weight:900;margin-top:2px;font-family:ui-monospace,monospace}}
    .radio-box{{background:linear-gradient(120deg,rgba(225,6,0,.14),rgba(0,210,190,.08));border:1px solid var(--border-hi);border-left:4px solid var(--yellow);border-radius:9px;padding:14px 16px;margin-bottom:16px}}
    .radio-lbl{{font-family:ui-monospace,monospace;font-size:11px;font-weight:900;color:var(--yellow);letter-spacing:1px;margin-bottom:5px}}
    .radio-msg{{font-size:16px;font-weight:800;margin:0;line-height:1.45}}
    .choices{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}}
    .ch-btn{{background:var(--surface-hi);color:var(--text);border:1.5px solid var(--border-hi);border-radius:9px;padding:13px 14px;font-size:13.5px;font-weight:800;cursor:pointer;text-align:left;transition:border-color .14s,transform .1s}}
    .ch-btn:hover{{border-color:var(--cyan);transform:translateY(-1px)}}
    .ch-btn:disabled{{opacity:.55;cursor:default;transform:none}}
    .log-box{{margin-top:14px;padding:12px 14px;border-radius:8px;background:var(--input-bg);border:1px solid var(--border);font-size:13.5px;line-height:1.5}}
    .next-btn{{background:var(--f1-red);color:#fff;border:none;border-radius:7px;padding:10px 18px;font-weight:800;font-size:13.5px;cursor:pointer}}
    .upg-row{{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 10px;background:var(--input-bg);border:1px solid var(--border);border-radius:7px;margin-bottom:7px;font-size:12.5px}}
    footer{{margin-top:32px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("games")}

  <h1>🎧 F1 Race Engineer Career Mode</h1>
  <p class="lead">Start as a Junior Engineer and earn promotion to Team Principal across 6 Grands Prix. Every tyre, fuel, battery, weather, and Safety Car call carries forward into the rest of the race and season.</p>

  <section class="paddock-profile-hud" id="paddock-profile-hud"></section>

  <div class="car-layout">
    <aside>
      <section class="car-card">
        <h2>🎖️ Career Ladder</h2>
        <div id="rank-list"></div>
      </section>

      <section class="car-card">
        <h2>🔧 R&amp;D Factory Upgrades</h2>
        <div style="font-size:13px;margin-bottom:10px">Budget: <b id="car-budget" style="color:var(--green)">$2.0M</b> · Season Pts: <b id="car-pts" style="color:var(--yellow)">0</b></div>
        <div id="upg-list"></div>
        <button class="sb-btn" id="btn-reset-career" style="margin-top:8px;width:100%">↺ Start New Career</button>
      </section>
    </aside>

    <main class="pit-wall" id="pit-wall"></main>
  </div>

  <footer>
    <span>F1 Battle Radar · Race Engineer Career Mode · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/games/daily/">📅 Daily Challenge</a> · <a href="{BASE_URL}/academy/">🎓 F1 Academy</a> · <a href="{BASE_URL}/lab/">🧪 Predict Lab</a> · <a href="{BASE_URL}/predict/">🔮 Predictor</a></span>
  </footer>
</div>
<script src="../games/paddock-gamification.js"></script>
<script>
(function(){{
  const RACES = {json.dumps(CAREER_RACES, ensure_ascii=False)};
  const SAVE_KEY = 'f1career_save_v1';
  const F1_PTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1];

  function defaultCareer() {{
    return {{ raceIdx: 0, points: 0, budget: 2.0, upgrades: {{ aero: 0, ers: 0, tyres: 0 }}, results: {{}} }};
  }}
  function loadCareer() {{
    try {{ return Object.assign(defaultCareer(), JSON.parse(localStorage.getItem(SAVE_KEY) || 'null') || {{}}); }}
    catch {{ return defaultCareer(); }}
  }}
  function saveCareer(c) {{ localStorage.setItem(SAVE_KEY, JSON.stringify(c)); }}

  let career = loadCareer();
  let runState = null;

  function startRace(idx) {{
    const r = RACES[idx];
    runState = {{
      idx,
      stageIdx: 0,
      pos: Math.max(1, r.startPos - (career.upgrades.aero >= 2 ? 1 : 0)),
      wear: 28,
      comp: 'MEDIUM',
      bat: 62 + career.upgrades.ers * 6,
      fuel: 0.4,
      lastNote: null,
      finished: false,
    }};
    renderAll();
  }}

  function renderSidebar() {{
    document.getElementById('car-budget').textContent = `$${{career.budget.toFixed(1)}}M`;
    document.getElementById('car-pts').textContent = String(career.points);

    document.getElementById('rank-list').innerHTML = RACES.map((r, i) => {{
      const res = career.results[r.id];
      const isCur = runState && runState.idx === i;
      const cls = isCur ? 'cur' : (res ? 'done' : '');
      const right = res ? `<b style="color:var(--green)">P${{res.pos}} (+${{res.pts}})</b>` : (i <= career.raceIdx ? `<button class="sb-btn" data-play="${{i}}">Race</button>` : '<span style="color:var(--muted)">Locked</span>');
      return `<div class="rank-row ${{cls}}"><div><b>${{r.flag}} ${{r.rank}}</b><div style="font-size:11px;color:var(--muted)">R${{r.round}} · ${{r.gp.split('·')[0].trim()}}</div></div>${{right}}</div>`;
    }}).join('');
    document.querySelectorAll('[data-play]').forEach(b => b.onclick = () => startRace(Number(b.dataset.play)));

    const upgs = [
      ['aero', '🌀 Aero Downforce', 'Better cornering & starting grid'],
      ['ers', '⚡ ERS Power Unit', 'Extra battery capacity every lap'],
      ['tyres', '🛞 Tyre Cooling', 'Lower tyre wear on every stint'],
    ];
    document.getElementById('upg-list').innerHTML = upgs.map(([k, lbl, sub]) => {{
      const lv = career.upgrades[k] || 0;
      const cost = (lv + 1) * 1.5;
      const dis = lv >= 3 || career.budget < cost ? 'disabled' : '';
      return `<div class="upg-row"><div><b>${{lbl}} (Lv.${{lv}}/3)</b><div style="font-size:11px;color:var(--muted)">${{sub}}</div></div><button class="sb-btn" data-upg="${{k}}" ${{dis}}>${{lv >= 3 ? 'MAX' : `$${{cost.toFixed(1)}}M`}}</button></div>`;
    }}).join('');
    document.querySelectorAll('[data-upg]').forEach(b => b.onclick = () => {{
      const k = b.dataset.upg;
      const lv = career.upgrades[k] || 0;
      const cost = (lv + 1) * 1.5;
      if (lv >= 3 || career.budget < cost) return;
      career.budget = Math.round((career.budget - cost) * 10) / 10;
      career.upgrades[k] = lv + 1;
      saveCareer(career);
      renderSidebar();
    }});
  }}

  function renderPitWall() {{
    const pw = document.getElementById('pit-wall');
    if (!runState) {{ startRace(Math.min(career.raceIdx, RACES.length - 1)); return; }}
    const r = RACES[runState.idx];

    if (runState.finished) {{
      const pts = F1_PTS[runState.pos - 1] || 0;
      const metTarget = runState.pos <= r.targetPos;
      const nextIdx = runState.idx + 1;
      const nextBtn = nextIdx < RACES.length
        ? `<button class="next-btn" id="btn-next-race">🏆 Promote &amp; Next Race: ${{RACES[nextIdx].rank}} →</button>`
        : `<button class="next-btn" id="btn-next-race">👑 Season Complete · Replay Finale</button>`;
      pw.innerHTML = `<div class="pw-hdr">
          <div><div style="font-size:11px;color:var(--cyan);font-weight:800">CHEQUERED FLAG · ${{r.rank.toUpperCase()}}</div><div class="pw-gp">${{r.flag}} ${{r.gp}}</div></div>
          <div class="pw-lap">FINISHED P${{runState.pos}}</div>
        </div>
        <div style="text-align:center;padding:14px 0">
          <div style="font-size:46px;font-weight:900;color:${{metTarget ? 'var(--green)' : 'var(--yellow)'}}">P${{runState.pos}} · +${{pts}} WDC PTS</div>
          <p style="color:var(--text-soft);font-size:14.5px;margin:6px 0 14px">${{metTarget ? `Target P${{r.targetPos}} achieved! Earned $${{r.budgetReward.toFixed(1)}}M R&D budget & +100 XP.` : `Target was P${{r.targetPos}}. You earned +${{pts}} pts and $${{(r.budgetReward * 0.6).toFixed(1)}}M R&D budget.`}}</p>
          <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:10px">
            ${{nextBtn}}
            <button class="sb-btn" id="btn-career-card">📸 Download Career Card</button>
            <button class="sb-btn" id="btn-retry-race">↺ Retry This GP</button>
          </div>
        </div>`;
      document.getElementById('btn-next-race').onclick = () => startRace(nextIdx < RACES.length ? nextIdx : 0);
      document.getElementById('btn-retry-race').onclick = () => startRace(runState.idx);
      document.getElementById('btn-career-card').onclick = () => {{
        if (!window.F1Gamification) return;
        window.F1Gamification.openShareCardModal({{
          gameTitle: 'RACE ENGINEER CAREER',
          subtitle: r.gp,
          scoreBig: `P${{runState.pos}}`,
          rankLabel: `${{r.rank.toUpperCase()}} · ${{career.points}} PTS`,
          gridLines: [`${{r.flag}} +${{pts}} CHAMPIONSHIP PTS`, `🔧 AERO Lv.${{career.upgrades.aero}} · ERS Lv.${{career.upgrades.ers}}`],
          url: 'https://f1predict.vafa.one/career/',
        }});
      }};
      return;
    }}

    const st = r.stages[runState.stageIdx];
    const tyreHealth = Math.max(5, 100 - runState.wear);
    pw.innerHTML = `<div class="pw-hdr">
        <div><div style="font-size:11px;color:var(--cyan);font-weight:800">RANK: ${{r.rank.toUpperCase()}} · TARGET: P${{r.targetPos}} OR BETTER</div><div class="pw-gp">${{r.flag}} ${{r.gp}}</div></div>
        <div class="pw-lap">LAP ${{st.lap}} / ${{r.totalLaps}}</div>
      </div>
      <div class="tele-grid">
        <div class="tele-box"><div class="k">Position</div><div class="v" style="color:var(--yellow)">P${{runState.pos}}</div></div>
        <div class="tele-box"><div class="k">Gap Ahead / Behind</div><div class="v">${{st.gapAhead.toFixed(1)}}s / ${{st.gapBehind.toFixed(1)}}s</div></div>
        <div class="tele-box"><div class="k">Tyres (${{runState.comp}})</div><div class="v" style="color:${{tyreHealth < 35 ? 'var(--red-soft)' : 'var(--green)'}}">${{tyreHealth}}%</div></div>
        <div class="tele-box"><div class="k">Battery (ERS)</div><div class="v" style="color:var(--cyan)">${{Math.max(0, Math.min(100, runState.bat))}}%</div></div>
        <div class="tele-box"><div class="k">Chance of Rain</div><div class="v">${{st.rain}}%</div></div>
        <div class="tele-box"><div class="k">Fuel Delta</div><div class="v">${{runState.fuel >= 0 ? '+' : ''}}${{runState.fuel.toFixed(1)}} L</div></div>
      </div>
      <div class="radio-box">
        <div class="radio-lbl">🎧 DRIVER RADIO</div>
        <p class="radio-msg">${{st.radio}}</p>
      </div>
      <div class="choices">
        ${{st.choices.map((c, idx) => `<button class="ch-btn" data-ch="${{idx}}">${{c.label}}</button>`).join('')}}
      </div>
      ${{runState.lastNote ? `<div class="log-box"><b>Pit-Wall Telemetry Log:</b> ${{runState.lastNote}}</div>` : ''}}`;

    pw.querySelectorAll('[data-ch]').forEach(btn => btn.onclick = () => {{
      const ch = st.choices[Number(btn.dataset.ch)];
      const wearScale = Math.max(0.65, 1 - career.upgrades.tyres * 0.12);
      const wearDelta = ch.dWear > 0 ? Math.round(ch.dWear * wearScale) : ch.dWear;
      runState.pos = Math.max(1, Math.min(20, runState.pos + ch.dPos));
      runState.wear = Math.max(5, Math.min(95, runState.wear + wearDelta));
      runState.bat = Math.max(5, Math.min(100, runState.bat + ch.dBat));
      runState.fuel = Math.round((runState.fuel + ch.dFuel) * 10) / 10;
      if (ch.comp) runState.comp = ch.comp;
      runState.lastNote = ch.note;

      runState.stageIdx++;
      if (runState.stageIdx >= r.stages.length) {{
        runState.finished = true;
        const pts = F1_PTS[runState.pos - 1] || 0;
        const prev = career.results[r.id];
        if (!prev || runState.pos < prev.pos) {{
          career.points += prev ? Math.max(0, pts - prev.pts) : pts;
          career.results[r.id] = {{ pos: runState.pos, pts }};
        }}
        if (!prev) {{
          const met = runState.pos <= r.targetPos;
          career.budget = Math.round((career.budget + (met ? r.budgetReward : r.budgetReward * 0.6)) * 10) / 10;
          if (career.raceIdx <= runState.idx && runState.idx + 1 < RACES.length) career.raceIdx = runState.idx + 1;
        }}
        saveCareer(career);
        if (window.F1Gamification) {{
          window.F1Gamification.awardXP(100, {{ played: true, correct: runState.pos <= r.targetPos, cat: 'paddock', strategy: true, rain: st.rain >= 40 }});
          window.F1Gamification.showToast(`🏁 Finished P${{runState.pos}} at ${{r.gp.split('·')[0].trim()}} (+100 XP)`, '#00d26a');
        }}
      }}
      renderAll();
    }});
  }}

  function renderAll() {{
    if (window.F1Gamification) window.F1Gamification.renderProfileHud();
    renderSidebar();
    renderPitWall();
  }}

  document.getElementById('btn-reset-career').onclick = () => {{
    career = defaultCareer();
    saveCareer(career);
    startRace(0);
  }};

  renderAll();
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/career/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/career/index.html (6-race Race Engineer Career Mode).")


if __name__ == "__main__":
    main()
