#!/usr/bin/env python3
"""Build the Interactive F1 Steering Wheel Lab at docs/wheel/index.html.
Real steering wheel layouts for 5 F1 teams (Ferrari, Red Bull, Mercedes, McLaren, Aston Martin)
with clickable buttons, rotary dials, thumb encoders, live PCU-8D OLED screen feedback,
and rear shift/clutch paddle view.
"""
import html as H
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, THEME_HEAD, CF_BEACON, nav_bar

OUT_HTML = "docs/wheel/index.html"

TEAMS = [
    {
        "id": "ferrari",
        "name": "Scuderia Ferrari (SF-24 / SF-26)",
        "accent": "#DC0000",
        "accent2": "#FFD600",
        "shell": "#1c1518",
        "philosophy": "Ferrari's wheel is famous for its iconic yellow/red color-coded upper buttons (K1 Overtake, 10-, +1), high-grip sculpted handles, and three central multi-position rotary dials (SOC, GRIP, MULT) below the PCU-8D screen.",
        "buttons": [
            {"id": "k1", "lbl": "K1", "x": 118, "y": 112, "col": "#ffd600", "txt": "#111", "title": "K1 — Overtake / MGU-K Boost", "desc": "Deploys maximum electrical energy (350kW MGU-K override) for attacking or defending on straights.", "screen": "K1 BOOST ACTIVE · +350kW"},
            {"id": "rad", "lbl": "RAD", "x": 162, "y": 124, "col": "#3b82f6", "txt": "#fff", "title": "RAD — Pit-Wall Team Radio", "desc": "Push-to-talk communication with the race engineer on the Ferrari pit wall.", "screen": "RADIO TX · 'WE ARE CHECKING'"},
            {"id": "pit", "lbl": "PIT", "x": 438, "y": 124, "col": "#22c55e", "txt": "#111", "title": "PIT — Pit Lane Speed Limiter", "desc": "Locks car speed precisely to 80 km/h (or 60 km/h at Monaco/Zandvoort) upon crossing the pit entry line.", "screen": "PIT LIMITER ON · 80 KM/H"},
            {"id": "ack", "lbl": "ACK", "x": 482, "y": 112, "col": "#e10600", "txt": "#fff", "title": "ACK — Pit Confirm / Acknowledge", "desc": "Silently confirms a pit-wall call ('Box this lap') or accepts a fail-safe sensor reset without speaking on radio.", "screen": "PIT CONFIRM · BOX THIS LAP"},
            {"id": "n", "lbl": "N", "x": 112, "y": 168, "col": "#e5e7eb", "txt": "#111", "title": "N — Neutral / Reverse Gear", "desc": "Engages Neutral when stopping in the pit box or holds to engage Reverse gear.", "screen": "GEAR: N (NEUTRAL)"},
            {"id": "drk", "lbl": "DRK", "x": 158, "y": 176, "col": "#06b6d4", "txt": "#111", "title": "DRK — Drink Pump", "desc": "Pumps electrolyte drink through the helmet straw during high-G races.", "screen": "DRINK PUMP ACTIVE"},
            {"id": "m10", "lbl": "10-", "x": 442, "y": 176, "col": "#f97316", "txt": "#111", "title": "10- / +1 — Multi-Function Step", "desc": "Used with the MULT rotary dial to enter specific 2-digit engineer fail-safe codes (e.g. 'Fail 24').", "screen": "MULT CODE: -10 STEP"},
            {"id": "chg", "lbl": "CHG", "x": 488, "y": 168, "col": "#a855f7", "txt": "#fff", "title": "CHG — Charge / Harvest Mode", "desc": "Maximizes MGU-K battery harvesting under braking and on straights for the next attack lap.", "screen": "SOC HARVEST · RECHARGING"},
            {"id": "oil", "lbl": "OIL", "x": 128, "y": 226, "col": "#f59e0b", "txt": "#111", "title": "OIL — Auxiliary Oil Transfer", "desc": "Transfers reserve oil from the auxiliary tank into the main engine lubrication circuit.", "screen": "AUX OIL TRANSFER · 200mL"},
            {"id": "drs", "lbl": "DRS", "x": 472, "y": 226, "col": "#ef4444", "txt": "#fff", "title": "DRS / Active Aero X-Mode", "desc": "Flattens wing elements on designated straights to slash drag by ~20% and gain +12–16 km/h.", "screen": "ACTIVE AERO · X-MODE OPEN"},
        ],
        "rotaries": [
            {"id": "bbal", "lbl": "BBAL", "x": 182, "y": 258, "col": "#ef4444", "title": "BBAL — Brake Balance Rotary", "desc": "Adjusts front/rear hydraulic brake bias in 0.5% steps (e.g. 56.5% front) to prevent front or rear locking.", "screen": "BRAKE BAL · 56.5% FRONT"},
            {"id": "soc", "lbl": "SOC", "x": 252, "y": 282, "col": "#ffd600", "title": "SOC — State of Charge (Hybrid Map)", "desc": "Selects electrical energy deployment profile across the lap (Quali, Race, Push, Save, Wet).", "screen": "SOC MAP 3 · RACE ATTACK"},
            {"id": "mult", "lbl": "MULT", "x": 348, "y": 282, "col": "#3b82f6", "title": "MULT — Multi-Function Settings", "desc": "Controls clutch bite point, tyre compound calibration, brake migration (BMIG), and sensor failsafes.", "screen": "MULT B · BMIG +1.5%"},
            {"id": "diff", "lbl": "DIFF", "x": 418, "y": 258, "col": "#22c55e", "title": "DIFF — Differential Locking", "desc": "Tunes Entry, Mid-Corner, and High-Speed differential locking to balance rotation vs rear traction.", "screen": "DIFF ENTRY 6 · MID 5"},
        ],
        "thumbs": [
            {"id": "th_l", "lbl": "BMIG", "x": 134, "y": 82, "title": "Left Thumb Wheel — Brake Migration", "desc": "Quick thumb-roll adjustment of dynamic brake migration entering heavy braking zones.", "screen": "BMIG: 4 (DYNAMIC FWD)"},
            {"id": "th_r", "lbl": "DIFF", "x": 466, "y": 82, "title": "Right Thumb Wheel — Corner Diff", "desc": "Instant corner-by-corner differential adjustment without taking hands off the grips.", "screen": "MID-CORNER DIFF: 7"},
        ],
    },
    {
        "id": "red-bull",
        "name": "Red Bull Racing (RB20 / RB21)",
        "accent": "#1E3264",
        "accent2": "#FFD600",
        "shell": "#121626",
        "philosophy": "Red Bull Racing runs a compact, minimalist wheel with heavily recessed upper buttons (preventing accidental hits over kerbs) and Max Verstappen's signature quick-access torque, diff, and brake-migration thumb dials.",
        "buttons": [
            {"id": "ov", "lbl": "OV", "x": 118, "y": 112, "col": "#ef4444", "txt": "#fff", "title": "OV — Overtake Mode", "desc": "Full battery deployment override on straights for overtaking or defending P1.", "screen": "OVERTAKE ACTIVE · MAX DEPLOY"},
            {"id": "rad", "lbl": "RAD", "x": 162, "y": 124, "col": "#22c55e", "txt": "#111", "title": "RAD — Radio (GP Lambiase)", "desc": "Direct voice channel to race engineer Gianpiero Lambiase.", "screen": "RADIO TX · 'SIMPLY LOVELY'"},
            {"id": "pit", "lbl": "PL", "x": 438, "y": 124, "col": "#ffd600", "txt": "#111", "title": "PL — Pit Lane Speed Limiter", "desc": "Engages pit-lane speed limit (80 km/h) cleanly at the white entry line.", "screen": "PIT LIMITER · 80.0 KM/H"},
            {"id": "pc", "lbl": "PC", "x": 482, "y": 112, "col": "#3b82f6", "txt": "#fff", "title": "PC — Pit Confirm", "desc": "Confirms pit stop call to the Red Bull pit crew (world-record 1.82s stops).", "screen": "PIT CONFIRMED · CREW READY"},
            {"id": "n", "lbl": "N", "x": 112, "y": 168, "col": "#e5e7eb", "txt": "#111", "title": "N — Neutral", "desc": "Selects Neutral or holds for Reverse gear.", "screen": "GEAR: N"},
            {"id": "drk", "lbl": "DRK", "x": 158, "y": 176, "col": "#06b6d4", "txt": "#111", "title": "DRK — Drink", "desc": "Activates helmet hydration system.", "screen": "DRINK ON"},
            {"id": "fail", "lbl": "FAIL", "x": 442, "y": 176, "col": "#f97316", "txt": "#111", "title": "FAIL — Sensor Fail-Safe", "desc": "Bypasses a faulty temperature or pressure sensor so the ECU doesn't shut down the power unit.", "screen": "SENSOR FAILSAFE READY"},
            {"id": "drs", "lbl": "DRS", "x": 488, "y": 168, "col": "#ffd600", "txt": "#111", "title": "DRS / Active Aero", "desc": "Opens low-drag wing configuration on detection zones.", "screen": "AERO X-MODE OPEN"},
            {"id": "bbm", "lbl": "BB-", "x": 128, "y": 226, "col": "#3b82f6", "txt": "#fff", "title": "BB- — Brake Balance Rearward", "desc": "Shifts brake bias rearward by 0.5% to help rotate the car into slow hairpins.", "screen": "BBAL: 55.0% (REAR SHIFT)"},
            {"id": "bbp", "lbl": "BB+", "x": 472, "y": 226, "col": "#ef4444", "txt": "#fff", "title": "BB+ — Brake Balance Forward", "desc": "Shifts brake bias forward by 0.5% for heavy-braking stability.", "screen": "BBAL: 57.5% (FWD SHIFT)"},
        ],
        "rotaries": [
            {"id": "torq", "lbl": "TORQ", "x": 182, "y": 258, "col": "#ffd600", "title": "TORQ — Throttle Pedal Map", "desc": "Changes throttle progression curve (smooth for wet/worn tyres, sharp for dry qualifying).", "screen": "TORQ MAP 4 · LINEAR"},
            {"id": "strat", "lbl": "STRAT", "x": 252, "y": 282, "col": "#ef4444", "title": "STRAT — Engine & ERS Mode", "desc": "Master power-unit deployment mode across the stint.", "screen": "STRAT MODE 7 · PUSH"},
            {"id": "tyre", "lbl": "TYRE", "x": 348, "y": 282, "col": "#3b82f6", "title": "TYRE — Compound Selector", "desc": "Calibrates wheel-circumference & pit-limiter math for Soft, Medium, Hard, Inter, or Wet tyres.", "screen": "TYRE SET: MEDIUM (C3)"},
            {"id": "eb", "lbl": "EB", "x": 418, "y": 258, "col": "#22c55e", "title": "EB — Engine Braking", "desc": "Adjusts rear axle engine braking & MGU-K harvest torque on corner entry.", "screen": "ENG BRAKING: 5"},
        ],
        "thumbs": [
            {"id": "th_l", "lbl": "BMIG", "x": 134, "y": 82, "title": "Left Thumb — Brake Migration", "desc": "Fine-tunes brake migration corner-by-corner (Max Verstappen's favorite setup tool).", "screen": "BMIG: +2.0%"},
            {"id": "th_r", "lbl": "DIFF", "x": 466, "y": 82, "title": "Right Thumb — Entry/Mid Diff", "desc": "Adjusts cornering differential locking on the fly.", "screen": "DIFF: ENTRY 5"},
        ],
    },
    {
        "id": "mercedes",
        "name": "Mercedes-AMG PETRONAS (W15 / W17)",
        "accent": "#00D2BE",
        "accent2": "#C8CFD8",
        "shell": "#12181c",
        "philosophy": "Mercedes uses a wide, sculpted butterfly wheel with signature Petronas-teal encoders, dedicated HPP (High Performance Powertrains) rotary dial, and color-coded BBAL / DIFF / EB thumb wheels.",
        "buttons": [
            {"id": "ot", "lbl": "OT", "x": 118, "y": 112, "col": "#00d2be", "txt": "#081214", "title": "OT — Overtake Boost", "desc": "Maximum MGU-K electrical deployment for overtaking.", "screen": "OT BOOST · FULL DEPLOY"},
            {"id": "rad", "lbl": "TALK", "x": 162, "y": 124, "col": "#3b82f6", "txt": "#fff", "title": "TALK — Team Radio", "desc": "Push-to-talk with Mercedes pit wall.", "screen": "RADIO TX · 'GET IN THERE'"},
            {"id": "pl", "lbl": "PL", "x": 438, "y": 124, "col": "#ffd600", "txt": "#111", "title": "PL — Pit Limiter", "desc": "Locks speed to pit-lane limit.", "screen": "PIT LIMITER · 80 KM/H"},
            {"id": "pc", "lbl": "PC", "x": 482, "y": 112, "col": "#22c55e", "txt": "#111", "title": "PC — Pit Confirm", "desc": "Acknowledges pit call without using voice radio.", "screen": "PIT CONFIRM OK"},
            {"id": "n", "lbl": "N", "x": 112, "y": 168, "col": "#e5e7eb", "txt": "#111", "title": "N — Neutral", "desc": "Selects Neutral or Reverse gear.", "screen": "GEAR: N"},
            {"id": "mrk", "lbl": "MRK", "x": 158, "y": 176, "col": "#a855f7", "txt": "#fff", "title": "MRK — Telemetry Marker", "desc": "Drops a timestamp marker in live telemetry so engineers immediately inspect a car balance issue after the lap.", "screen": "TELEMETRY MARKER SAVED"},
            {"id": "rs", "lbl": "RS", "x": 442, "y": 176, "col": "#ef4444", "txt": "#fff", "title": "RS — Race Start Mode", "desc": "Configures engine rev limiter, anti-stall, and clutch torque map for Lights Out.", "screen": "RACE START ARMED"},
            {"id": "drs", "lbl": "DRS", "x": 488, "y": 168, "col": "#00d2be", "txt": "#081214", "title": "DRS / Active Aero", "desc": "Activates low-drag straight-line aero mode.", "screen": "ACTIVE AERO OPEN"},
            {"id": "bbm", "lbl": "BB-", "x": 128, "y": 226, "col": "#06b6d4", "txt": "#111", "title": "BB- — Brake Balance Rear", "desc": "Shifts brake bias rearward.", "screen": "BBAL: 55.5%"},
            {"id": "bbp", "lbl": "BB+", "x": 472, "y": 226, "col": "#f97316", "txt": "#111", "title": "BB+ — Brake Balance Front", "desc": "Shifts brake bias forward.", "screen": "BBAL: 57.0%"},
        ],
        "rotaries": [
            {"id": "strat", "lbl": "STRAT", "x": 182, "y": 258, "col": "#00d2be", "title": "STRAT — Hybrid Strategy Dial", "desc": "Controls ERS deployment strategy (Strat Mode 3 = Race, Mode 5 = Push, Mode 8 = Recharge).", "screen": "STRAT MODE 5 · ATTACK"},
            {"id": "hpp", "lbl": "HPP", "x": 252, "y": 282, "col": "#ef4444", "title": "HPP — Powertrain Calibration", "desc": "Mercedes-AMG High Performance Powertrains dial for engine sensor overrides & thermal protection.", "screen": "HPP POS 1 · NOMINAL"},
            {"id": "bmig", "lbl": "BMIG", "x": 348, "y": 282, "col": "#ffd600", "title": "BMIG — Brake Migration", "desc": "Sets dynamic brake balance shift as pedal pressure decays toward the apex.", "screen": "BMIG 6 · TRAIL BRAKE"},
            {"id": "diff", "lbl": "DIFF", "x": 418, "y": 258, "col": "#3b82f6", "title": "DIFF — Differential Map", "desc": "Balances corner-entry stability vs exit traction.", "screen": "DIFF MID 6 · EXIT 4"},
        ],
        "thumbs": [
            {"id": "th_l", "lbl": "BBAL", "x": 134, "y": 82, "title": "Left Thumb — Quick BBAL", "desc": "Instant thumb-roll brake balance tweak before every heavy braking zone.", "screen": "BBAL: 56.0%"},
            {"id": "th_r", "lbl": "EB", "x": 466, "y": 82, "title": "Right Thumb — Engine Braking", "desc": "Instant engine braking / rear harvest adjustment.", "screen": "EB: 4 (STABLE ENTRY)"},
        ],
    },
    {
        "id": "mclaren",
        "name": "McLaren F1 Team (MCL38 / MCL39)",
        "accent": "#FF8000",
        "accent2": "#00D2BE",
        "shell": "#1b1510",
        "philosophy": "McLaren's Papaya-accented wheel emphasizes ultra-fast thumb ergonomics with a clean top-row layout for Overtake, DRS, Pit Limiter, and their famous multi-color central rotary trio (TYRE, MULT, HPP).",
        "buttons": [
            {"id": "ot", "lbl": "OT", "x": 118, "y": 112, "col": "#ff8000", "txt": "#111", "title": "OT — Overtake Button", "desc": "Unleashes full MGU-K electrical deployment.", "screen": "OT BOOST · FULL POWER"},
            {"id": "rad", "lbl": "RAD", "x": 162, "y": 124, "col": "#3b82f6", "txt": "#fff", "title": "RAD — Pit-Wall Radio", "desc": "Direct radio link to Will Joseph / Tom Stallard.", "screen": "RADIO TX · 'PAPAYA RULES'"},
            {"id": "pl", "lbl": "PL", "x": 438, "y": 124, "col": "#ffd600", "txt": "#111", "title": "PL — Pit Lane Limiter", "desc": "Engages 80 km/h pit speed limiter.", "screen": "PIT LIMITER · 80 KM/H"},
            {"id": "ack", "lbl": "ACK", "x": 482, "y": 112, "col": "#22c55e", "txt": "#111", "title": "ACK — Confirm / Pit Call", "desc": "Confirms pit wall instructions silently.", "screen": "CONFIRMED · BOX BOX"},
            {"id": "n", "lbl": "N", "x": 112, "y": 168, "col": "#e5e7eb", "txt": "#111", "title": "N — Neutral", "desc": "Engages Neutral / Reverse.", "screen": "GEAR: N"},
            {"id": "drk", "lbl": "DRK", "x": 158, "y": 176, "col": "#06b6d4", "txt": "#111", "title": "DRK — Drink", "desc": "Helmet hydration pump.", "screen": "DRINK ACTIVE"},
            {"id": "fail", "lbl": "FAIL", "x": 442, "y": 176, "col": "#ef4444", "txt": "#fff", "title": "FAIL — Sensor Default", "desc": "Applies ECU sensor default overrides.", "screen": "DEFAULT 04 APPLIED"},
            {"id": "drs", "lbl": "DRS", "x": 488, "y": 168, "col": "#ff8000", "txt": "#111", "title": "DRS / Active Aero", "desc": "Activates low-drag straight-line wing mode.", "screen": "X-MODE ACTIVE"},
            {"id": "b1", "lbl": "B-", "x": 128, "y": 226, "col": "#00d2be", "txt": "#111", "title": "B- — Brake Bias Rear", "desc": "Moves brake balance rearward.", "screen": "BBAL: 55.5%"},
            {"id": "b2", "lbl": "B+", "x": 472, "y": 226, "col": "#ff8000", "txt": "#111", "title": "B+ — Brake Bias Front", "desc": "Moves brake balance forward.", "screen": "BBAL: 57.0%"},
        ],
        "rotaries": [
            {"id": "mix", "lbl": "MIX", "x": 182, "y": 258, "col": "#ff8000", "title": "MIX — Fuel & ERS Mode", "desc": "Balances fuel-saving Lift & Coast targets with ERS deployment.", "screen": "MIX 2 · RACE PACE"},
            {"id": "tyre", "lbl": "TYRE", "x": 252, "y": 282, "col": "#ffd600", "title": "TYRE — Compound Dial", "desc": "Sets fitted Pirelli tyre diameter for accurate pit-limiter speed.", "screen": "TYRE: HARD (C2)"},
            {"id": "mult", "lbl": "MULT", "x": 348, "y": 282, "col": "#3b82f6", "title": "MULT — Multi-Function", "desc": "Configures clutch bite point, wet-weather lights, and display pages.", "screen": "MULT: CLUTCH BITE"},
            {"id": "diff", "lbl": "DIFF", "x": 418, "y": 258, "col": "#22c55e", "title": "DIFF — Differential", "desc": "Tunes corner entry, mid, and exit differential locking.", "screen": "DIFF ENTRY 5"},
        ],
        "thumbs": [
            {"id": "th_l", "lbl": "BMIG", "x": 134, "y": 82, "title": "Left Thumb — Brake Migration", "desc": "Adjusts dynamic brake migration.", "screen": "BMIG: 5"},
            {"id": "th_r", "lbl": "TORQ", "x": 466, "y": 82, "title": "Right Thumb — Throttle Torque", "desc": "Adjusts rear-wheel throttle delivery smoothness.", "screen": "TORQ: 3 (SMOOTH)"},
        ],
    },
    {
        "id": "aston-martin",
        "name": "Aston Martin Aramco (AMR24 / AMR25)",
        "accent": "#006F62",
        "accent2": "#CEDC00",
        "shell": "#0f1b19",
        "philosophy": "Aston Martin's British Racing Green & Lime wheel shares Mercedes-style ergonomic symmetry with dedicated thumb encoders for Fernando Alonso's famous corner-by-corner brake balance & diff tweaking.",
        "buttons": [
            {"id": "ot", "lbl": "OT", "x": 118, "y": 112, "col": "#cedc00", "txt": "#111", "title": "OT — Overtake", "desc": "Full MGU-K electrical boost override.", "screen": "OT BOOST ACTIVE"},
            {"id": "rad", "lbl": "RAD", "x": 162, "y": 124, "col": "#3b82f6", "txt": "#fff", "title": "RAD — Team Radio", "desc": "Push-to-talk with Aston Martin pit wall.", "screen": "RADIO TX · 'EL PLAN'"},
            {"id": "pl", "lbl": "PIT", "x": 438, "y": 124, "col": "#22c55e", "txt": "#111", "title": "PIT — Pit Speed Limiter", "desc": "Engages pit-lane speed limit.", "screen": "PIT LIMITER · 80 KM/H"},
            {"id": "ack", "lbl": "OK", "x": 482, "y": 112, "col": "#cedc00", "txt": "#111", "title": "OK — Confirm", "desc": "Confirms strategy or pit-box call.", "screen": "CALL CONFIRMED"},
            {"id": "n", "lbl": "N", "x": 112, "y": 168, "col": "#e5e7eb", "txt": "#111", "title": "N — Neutral", "desc": "Neutral / Reverse gear selector.", "screen": "GEAR: N"},
            {"id": "drk", "lbl": "DRK", "x": 158, "y": 176, "col": "#06b6d4", "txt": "#111", "title": "DRK — Drink", "desc": "Activates drink pump.", "screen": "DRINK ON"},
            {"id": "fail", "lbl": "DEF", "x": 442, "y": 176, "col": "#ef4444", "txt": "#fff", "title": "DEF — Sensor Default", "desc": "Applies ECU sensor default fail-safe.", "screen": "SENSOR DEFAULT OK"},
            {"id": "drs", "lbl": "DRS", "x": 488, "y": 168, "col": "#cedc00", "txt": "#111", "title": "DRS / Active Aero", "desc": "Opens low-drag wing mode.", "screen": "AERO X-MODE OPEN"},
            {"id": "bbm", "lbl": "BB-", "x": 128, "y": 226, "col": "#00d2be", "txt": "#111", "title": "BB- — Brake Balance Rear", "desc": "Shifts brake balance rearward.", "screen": "BBAL: 55.0%"},
            {"id": "bbp", "lbl": "BB+", "x": 472, "y": 226, "col": "#f97316", "txt": "#111", "title": "BB+ — Brake Balance Front", "desc": "Shifts brake balance forward.", "screen": "BBAL: 57.5%"},
        ],
        "rotaries": [
            {"id": "strat", "lbl": "STRAT", "x": 182, "y": 258, "col": "#cedc00", "title": "STRAT — ERS Mode", "desc": "Selects hybrid energy deployment strategy.", "screen": "STRAT 4 · BALANCED"},
            {"id": "tyre", "lbl": "TYRE", "x": 252, "y": 282, "col": "#ef4444", "title": "TYRE — Compound", "desc": "Calibrates speed limiter to fitted tyre spec.", "screen": "TYRE: SOFT (C4)"},
            {"id": "bmig", "lbl": "BMIG", "x": 348, "y": 282, "col": "#3b82f6", "title": "BMIG — Brake Migration", "desc": "Dynamic brake-bias migration curve.", "screen": "BMIG: +1.5%"},
            {"id": "diff", "lbl": "DIFF", "x": 418, "y": 258, "col": "#22c55e", "title": "DIFF — Differential", "desc": "Corner entry & mid-corner differential locking.", "screen": "DIFF ENTRY 6"},
        ],
        "thumbs": [
            {"id": "th_l", "lbl": "BBAL", "x": 134, "y": 82, "title": "Left Thumb — Instant BBAL", "desc": "Alonso's signature thumb-roll brake balance tweak.", "screen": "BBAL: 56.5%"},
            {"id": "th_r", "lbl": "EB", "x": 466, "y": 82, "title": "Right Thumb — Engine Braking", "desc": "Adjusts rear engine braking into hairpins.", "screen": "EB: 5"},
        ],
    },
]


def main():
    os.makedirs("docs/wheel", exist_ok=True)
    title = "Interactive F1 Steering Wheel Lab (Ferrari, Red Bull, Mercedes, McLaren, Aston Martin) · F1 Battle Radar"
    desc = (
        "Explore real Formula 1 steering wheel layouts for Ferrari, Red Bull, Mercedes, McLaren & Aston Martin. "
        "Click every button, rotary dial, thumb encoder & rear shift/clutch paddle to see its live PCU-8D screen response!"
    )
    canonical = f"{BASE_URL}/wheel/"
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "Interactive F1 Steering Wheel Lab",
        "url": canonical,
        "applicationCategory": "EducationalApplication",
        "operatingSystem": "Any",
        "description": desc,
    })

    teams_json = json.dumps(TEAMS, ensure_ascii=False)
    tabs_html = "".join(
        f'<button type="button" class="wh-tab{" on" if i == 0 else ""}" data-ti="{i}" style="--ac:{t["accent"]}">{H.escape(t["name"].split("(")[0].strip())}</button>'
        for i, t in enumerate(TEAMS)
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{H.escape(title)}</title>
  <meta name="description" content="{H.escape(desc)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{H.escape(title)}">
  <meta property="og:description" content="{H.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <script type="application/ld+json">{jsonld}</script>
  {THEME_HEAD}
  <style>
    .wh-hero{{background:radial-gradient(circle at 85% 15%,rgba(225,6,0,.2),transparent 46%),radial-gradient(circle at 12% 85%,rgba(0,210,190,.16),transparent 46%),var(--surface);border:1px solid var(--border);border-radius:14px;padding:24px;margin-bottom:18px}}
    .wh-hero h1{{margin:0 0 8px;font-size:30px;letter-spacing:-.4px}}
    .wh-hero p{{margin:0;color:var(--text-soft);font-size:14.5px;max-width:860px}}
    .wh-tabs{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px;align-items:center}}
    .wh-tab{{background:var(--surface);border:1.5px solid var(--border);color:var(--text-soft);padding:9px 15px;border-radius:9px;font-weight:800;font-size:13.5px;cursor:pointer;transition:all .15s}}
    .wh-tab:hover,.wh-tab.on{{border-color:var(--ac,var(--f1-red));background:color-mix(in srgb,var(--ac,var(--f1-red)) 22%,var(--surface));color:#fff}}
    .wh-grid{{display:grid;grid-template-columns:1.35fr 1fr;gap:18px;align-items:start}}
    @media(max-width:960px){{.wh-grid{{grid-template-columns:1fr}}}}
    .wh-stage{{background:radial-gradient(ellipse at 50% 45%,var(--surface-hi) 0%,var(--input-bg) 78%);border:1px solid var(--border);border-radius:14px;padding:16px;text-align:center}}
    .wh-stage svg{{width:100%;max-width:600px;height:auto;display:block;margin:0 auto;user-select:none}}
    .wh-btn-g{{cursor:pointer;transition:filter .12s}}
    .wh-btn-g:hover{{filter:brightness(1.25) drop-shadow(0 0 6px rgba(255,255,255,.55))}}
    .wh-panel{{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:18px;display:flex;flex-direction:column;gap:12px}}
    .wh-badge{{display:inline-block;font-family:ui-monospace,monospace;font-size:11px;font-weight:900;padding:3px 9px;border-radius:99px;background:rgba(0,210,190,.16);border:1px solid rgba(0,210,190,.45);color:var(--cyan);text-transform:uppercase}}
    .wh-panel h2{{margin:0;font-size:20px;color:#fff}}
    .wh-desc{{margin:0;font-size:14px;color:#cfd2ec;line-height:1.6}}
    .wh-phil{{background:var(--input-bg);border:1px solid var(--border);border-radius:9px;padding:12px 14px;font-size:13px;color:var(--muted);line-height:1.55}}
    .wh-list{{display:grid;grid-template-columns:repeat(2,1fr);gap:6px;margin-top:4px}}
    .wh-chip{{text-align:left;background:var(--input-bg);border:1px solid var(--border);color:var(--text-soft);padding:7px 9px;border-radius:7px;font-size:12px;cursor:pointer}}
    .wh-chip:hover,.wh-chip.on{{border-color:var(--cyan);color:#fff;background:rgba(0,210,190,.12)}}
    .wh-flip{{background:var(--surface-hi);border:1px solid var(--border-hi);color:var(--text);padding:7px 13px;border-radius:8px;font-size:12.5px;font-weight:800;cursor:pointer;margin-left:auto}}
    .wh-flip:hover,.wh-flip.on{{border-color:var(--cyan);color:#fff}}
  </style>
</head>
<body>
{nav_bar("wheel")}
<main class="wrap">
  <section class="wh-hero">
    <h1>🎛️ Interactive F1 Steering Wheel Lab (5 Real Team Layouts)</h1>
    <p>Switch between <strong>Scuderia Ferrari, Red Bull Racing, Mercedes-AMG, McLaren, and Aston Martin</strong> steering wheel layouts. Click any button, rotary dial, thumb encoder, or flip to the rear shift &amp; clutch paddles to see what it does and watch the central PCU-8D OLED display react live!</p>
  </section>

  <div class="wh-tabs" id="wh-tabs">
    {tabs_html}
    <button type="button" class="wh-flip" id="wh-flip">🔄 Show Rear Paddles</button>
  </div>

  <div class="wh-grid">
    <section class="wh-stage">
      <div id="wh-svg-wrap"></div>
      <div style="font-size:12px;color:var(--muted);margin-top:8px">👆 Click any button, thumb wheel, or rotary switch on the wheel to inspect its real F1 function!</div>
    </section>

    <aside class="wh-panel">
      <div><span class="wh-badge" id="ins-tag">STEERING WHEEL INSPECTOR</span></div>
      <h2 id="ins-title">Click any control on the wheel</h2>
      <p class="wh-desc" id="ins-desc">Every Formula 1 steering wheel costs ~$60,000–$100,000, weighs ~1.3 kg in carbon fiber, and packs over 20 custom buttons, thumb encoders, rotary switches, and rear shift/clutch paddles.</p>
      <div class="wh-phil" id="ins-phil"></div>
      <div style="font-size:11.5px;font-weight:800;color:var(--muted);text-transform:uppercase;letter-spacing:.6px">Quick-Inspect Controls</div>
      <div class="wh-list" id="ins-list"></div>
    </aside>
  </div>
</main>

<footer style="margin:32px auto 0;max-width:1280px;padding:16px 20px 28px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px">
  <span>F1 Battle Radar · Interactive F1 Steering Wheel Lab · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me" style="color:var(--cyan)">📸 @f1zerotoengineer</a></span>
  <span><a href="{BASE_URL}/" style="color:var(--cyan)">Home</a> · <a href="{BASE_URL}/glossary/" style="color:var(--cyan)">F1 Knowledge</a> · <a href="{BASE_URL}/sounds/" style="color:var(--cyan)">Real Sounds</a> · <a href="{BASE_URL}/games/" style="color:var(--cyan)">30 Games</a></span>
</footer>
{CF_BEACON}

<script>
(function(){{
  const TEAMS = {teams_json};
  let curTeam = 0;
  let rearView = false;
  let screenMsg = "RACE MODE · STRAT 3";

  const svgWrap = document.getElementById("wh-svg-wrap");
  const insTag = document.getElementById("ins-tag");
  const insTitle = document.getElementById("ins-title");
  const insDesc = document.getElementById("ins-desc");
  const insPhil = document.getElementById("ins-phil");
  const insList = document.getElementById("ins-list");

  function inspect(ctrl, kind) {{
    insTag.textContent = `${{TEAMS[curTeam].name.split("(")[0].trim()}} · ${{kind}}`;
    insTitle.textContent = ctrl.title;
    insDesc.textContent = ctrl.desc;
    screenMsg = ctrl.screen || ctrl.title;
    const scr = document.getElementById("oled-msg");
    if (scr) scr.textContent = screenMsg;
    document.querySelectorAll(".wh-chip").forEach(c => c.classList.toggle("on", c.dataset.cid === ctrl.id));
  }}

  function renderWheel() {{
    const t = TEAMS[curTeam];
    insPhil.innerHTML = `<b>🏎️ ${{t.name}} Philosophy:</b> ${{t.philosophy}}`;

    if (rearView) {{
      const rearCtrls = [
        {{ id: "up", title: "Right Carbon Rocker — Upshift Paddle", desc: "Pull with right fingers for seamless 0.05-second upshifts (1st → 8th gear). Connected as a single rocker so you can also push the left paddle to upshift one-handed.", screen: "UPSHIFT · GEAR 7 → 8" }},
        {{ id: "dn", title: "Left Carbon Rocker — Downshift Paddle", desc: "Pull with left fingers for rapid rev-matched braking downshifts (8th → 1st gear).", screen: "DOWNSHIFT · GEAR 8 → 2" }},
        {{ id: "cl", title: "Dual Finger-Socket Clutch Paddles", desc: "Single sculpted bite-point clutch paddle (FIA regulated linear map) used strictly for standing Lights-Out starts and pit-box launches.", screen: "CLUTCH BITE: 42% ARMED" }},
        {{ id: "qr", title: "FIA Quick-Release Steering Hub", desc: "Allows the driver to detach the wheel and exit the cockpit in under 7 seconds (mandatory FIA safety test).", screen: "QUICK-RELEASE HUB" }},
      ];
      svgWrap.innerHTML = `<svg viewBox="0 0 600 360" role="img" aria-label="${{t.name}} Rear Paddles">
        <defs><linearGradient id="cb" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#222536"/><stop offset="100%" stop-color="#11121b"/></linearGradient></defs>
        <path d="M95 55 Q300 22 505 55 Q545 145 520 265 Q485 320 420 315 L380 288 Q300 310 220 288 L180 315 Q115 320 80 265 Q55 145 95 55 Z" fill="url(#cb)" stroke="${{t.accent}}" stroke-width="3.5"/>
        <g class="wh-btn-g" data-rc="0">
          <path d="M355 110 L495 92 L505 146 L355 148 Z" fill="#191b28" stroke="${{t.accent2}}" stroke-width="2.5"/>
          <text x="430" y="126" text-anchor="middle" fill="#fff" font-family="ui-monospace,monospace" font-weight="900" font-size="13">UPSHIFT (+)</text>
        </g>
        <g class="wh-btn-g" data-rc="1">
          <path d="M245 110 L105 92 L95 146 L245 148 Z" fill="#191b28" stroke="${{t.accent2}}" stroke-width="2.5"/>
          <text x="170" y="126" text-anchor="middle" fill="#fff" font-family="ui-monospace,monospace" font-weight="900" font-size="13">DOWNSHIFT (−)</text>
        </g>
        <g class="wh-btn-g" data-rc="2">
          <path d="M235 195 L110 215 L120 258 L235 236 Z" fill="#202336" stroke="#00d2be" stroke-width="2.5"/>
          <path d="M365 195 L490 215 L480 258 L365 236 Z" fill="#202336" stroke="#00d2be" stroke-width="2.5"/>
          <text x="176" y="234" text-anchor="middle" fill="#4de8d8" font-family="ui-monospace,monospace" font-weight="900" font-size="12">CLUTCH L</text>
          <text x="424" y="234" text-anchor="middle" fill="#4de8d8" font-family="ui-monospace,monospace" font-weight="900" font-size="12">CLUTCH R</text>
        </g>
        <g class="wh-btn-g" data-rc="3">
          <circle cx="300" cy="180" r="52" fill="#0d0e16" stroke="${{t.accent}}" stroke-width="4"/>
          <circle cx="300" cy="180" r="24" fill="#1e2030" stroke="#888" stroke-width="2"/>
          <text x="300" y="254" text-anchor="middle" fill="#9a9cb8" font-family="ui-monospace,monospace" font-weight="800" font-size="11">FIA QUICK-RELEASE HUB</text>
        </g>
      </svg>`;
      svgWrap.querySelectorAll("[data-rc]").forEach(g => {{
        g.onclick = () => inspect(rearCtrls[Number(g.dataset.rc)], "REAR PADDLE");
      }});
      insList.innerHTML = rearCtrls.map((c, i) => `<button type="button" class="wh-chip" data-cid="${{c.id}}" data-ri="${{i}}">⚙️ ${{c.title.split("—")[0]}}</button>`).join("");
      insList.querySelectorAll(".wh-chip").forEach(b => b.onclick = () => inspect(rearCtrls[Number(b.dataset.ri)], "REAR PADDLE"));
      inspect(rearCtrls[0], "REAR PADDLE");
      return;
    }}

    // Front View SVG
    const leds = Array.from({{length: 15}}, (_, i) => {{
      const col = i < 5 ? "#00e676" : (i < 10 ? "#ff1744" : "#2979ff");
      return `<circle cx="${{195 + i * 15}}" cy="60" r="4.5" fill="${{col}}"/>`;
    }}).join("");

    const btnsSvg = t.buttons.map((b, i) => `
      <g class="wh-btn-g" data-bi="${{i}}">
        <circle cx="${{b.x}}" cy="${{b.y}}" r="18" fill="${{b.col}}" stroke="#0b0c12" stroke-width="2.5"/>
        <text x="${{b.x}}" y="${{b.y + 4}}" text-anchor="middle" fill="${{b.txt}}" font-family="ui-monospace,monospace" font-weight="900" font-size="10.5">${{b.lbl}}</text>
      </g>`).join("");

    const rotsSvg = t.rotaries.map((r, i) => `
      <g class="wh-btn-g" data-ri="${{i}}">
        <circle cx="${{r.x}}" cy="${{r.y}}" r="21" fill="#10111a" stroke="${{r.col}}" stroke-width="3.2"/>
        <line x1="${{r.x}}" y1="${{r.y - 14}}" x2="${{r.x}}" y2="${{r.y - 2}}" stroke="${{r.col}}" stroke-width="3" stroke-linecap="round"/>
        <text x="${{r.x}}" y="${{r.y + 10}}" text-anchor="middle" fill="#fff" font-family="ui-monospace,monospace" font-weight="900" font-size="9.5">${{r.lbl}}</text>
      </g>`).join("");

    const thumbsSvg = t.thumbs.map((th, i) => `
      <g class="wh-btn-g" data-ti="${{i}}">
        <rect x="${{th.x - 24}}" y="${{th.y - 10}}" width="48" height="20" rx="6" fill="#1c1f2e" stroke="${{t.accent2}}" stroke-width="2"/>
        <text x="${{th.x}}" y="${{th.y + 3.5}}" text-anchor="middle" fill="${{t.accent2}}" font-family="ui-monospace,monospace" font-weight="900" font-size="9.5">${{th.lbl}}</text>
      </g>`).join("");

    svgWrap.innerHTML = `<svg viewBox="0 0 600 360" role="img" aria-label="${{t.name}} Steering Wheel">
      <defs>
        <linearGradient id="wg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#26283a"/>
          <stop offset="100%" stop-color="${{t.shell}}"/>
        </linearGradient>
      </defs>
      <!-- Sculpted Carbon Wheel Body & Side Grips -->
      <path d="M92 58 Q300 22 508 58 Q552 145 524 270 Q490 324 422 318 L382 292 Q300 326 218 292 L178 318 Q110 324 76 270 Q48 145 92 58 Z" fill="url(#wg)" stroke="${{t.accent}}" stroke-width="4"/>
      <!-- Left & Right Alcantara Grips -->
      <path d="M72 115 Q54 190 80 268 Q94 295 112 292 Q92 220 96 128 Z" fill="#0d0e14" stroke="#2c2f44" stroke-width="2"/>
      <path d="M528 115 Q546 190 520 268 Q506 295 488 292 Q508 220 504 128 Z" fill="#0d0e14" stroke="#2c2f44" stroke-width="2"/>
      <!-- Shift LEDs -->
      <rect x="180" y="49" width="240" height="22" rx="11" fill="#0b0c12" stroke="#2c2e44"/>
      ${{leds}}
      <!-- Central PCU-8D OLED Telemetry Display -->
      <rect x="195" y="84" width="210" height="128" rx="10" fill="#07080d" stroke="${{t.accent2}}" stroke-width="2.2"/>
      <text x="300" y="106" text-anchor="middle" fill="#8e90ae" font-family="ui-monospace,monospace" font-size="10" font-weight="800">${{t.name.split("(")[0].toUpperCase()}}</text>
      <text x="234" y="156" text-anchor="middle" fill="#00e676" font-family="ui-monospace,monospace" font-size="22" font-weight="900">328</text>
      <text x="234" y="170" text-anchor="middle" fill="#777" font-family="ui-monospace,monospace" font-size="9">KM/H</text>
      <text x="300" y="160" text-anchor="middle" fill="#fff" font-family="ui-monospace,monospace" font-size="42" font-weight="900">7</text>
      <text x="366" y="156" text-anchor="middle" fill="#ffd600" font-family="ui-monospace,monospace" font-size="18" font-weight="900">-0.14</text>
      <text x="366" y="170" text-anchor="middle" fill="#777" font-family="ui-monospace,monospace" font-size="9">DELTA</text>
      <rect x="204" y="182" width="192" height="22" rx="5" fill="rgba(0,210,190,.14)"/>
      <text id="oled-msg" x="300" y="197" text-anchor="middle" fill="#4de8d8" font-family="ui-monospace,monospace" font-size="9.5" font-weight="900">${{screenMsg}}</text>
      ${{thumbsSvg}}
      ${{btnsSvg}}
      ${{rotsSvg}}
    </svg>`;

    svgWrap.querySelectorAll("[data-bi]").forEach(g => g.onclick = () => inspect(t.buttons[Number(g.dataset.bi)], "BUTTON"));
    svgWrap.querySelectorAll("[data-ri]").forEach(g => g.onclick = () => inspect(t.rotaries[Number(g.dataset.ri)], "ROTARY DIAL"));
    svgWrap.querySelectorAll("[data-ti]").forEach(g => g.onclick = () => inspect(t.thumbs[Number(g.dataset.ti)], "THUMB WHEEL"));

    const allCtrls = [...t.buttons.map(x => [x, "BUTTON"]), ...t.rotaries.map(x => [x, "ROTARY"]), ...t.thumbs.map(x => [x, "THUMB"])];
    insList.innerHTML = allCtrls.map(([c, k], idx) => `<button type="button" class="wh-chip" data-cid="${{c.id}}" data-ai="${{idx}}"><b>${{c.lbl}}</b> · ${{c.title.split("—")[1]?.trim() || c.title}}</button>`).join("");
    insList.querySelectorAll(".wh-chip").forEach(b => b.onclick = () => {{
      const [c, k] = allCtrls[Number(b.dataset.ai)];
      inspect(c, k);
    }});
    inspect(t.buttons[0], "BUTTON");
  }}

  document.querySelectorAll(".wh-tab").forEach(b => b.onclick = () => {{
    document.querySelectorAll(".wh-tab").forEach(x => x.classList.remove("on"));
    b.classList.add("on");
    curTeam = Number(b.dataset.ti);
    renderWheel();
  }});

  const flipBtn = document.getElementById("wh-flip");
  flipBtn.onclick = () => {{
    rearView = !rearView;
    flipBtn.classList.toggle("on", rearView);
    flipBtn.textContent = rearView ? "🔄 Show Front Controls" : "🔄 Show Rear Paddles";
    renderWheel();
  }};

  renderWheel();
}})();
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Generated {OUT_HTML} ({len(TEAMS)} interactive F1 team steering wheels)!")


if __name__ == "__main__":
    main()
