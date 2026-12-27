"""Detailed Formula 1 Circuit Technical Engineering, Elevation, Speed Trap,
Sector & Mini-Sector Data for all 78 F1 World Championship Circuits.
"""

# Detailed technical specs for all 24 active (2026) + major modern & iconic historic circuits.
# Remaining historic circuits inherit tailored type/region defaults via get_circuit_tech().
CIRCUIT_TECH_DETAILED = {
    "albert_park": {
        "altitude_m": 10, "elev_change_m": 2.4, "max_grade_pct": 1.8,
        "speed_trap_kph": 332, "speed_trap_loc": "Approach to Turn 9 (Lakeside)",
        "avg_speed_kph": 238, "full_throttle_pct": 74, "downforce": "Medium-High",
        "braking": "Medium", "hardest_brake": "Turn 11 (325 → 135 km/h · 4.8G)",
        "tyre_stress": 3, "abrasion": 2, "lateral": 3, "pit_loss_s": 19.2,
        "drs_zones": 4, "gear_shifts": 42, "mini_sectors": 21,
        "sectors": [
            {"s": 1, "name": "Turns 1–6", "desc": "Fast right-left chicane off the grid, heavy braking at Turn 3, and sweeping right-hander at Turn 6."},
            {"s": 2, "name": "Turns 7–10 (Lakeside)", "desc": "Flat-out 330+ km/h lakeside blast into the ultra-fast Turn 9–10 chicane (5G lateral load)."},
            {"s": 3, "name": "Turns 11–14", "desc": "Heavy braking into Turn 11, technical stadium bends, and traction-critical exit onto the pit straight."},
        ],
        "tech_notes": [
            "Very flat parkland street surface (2.4 m total elevation change) with rapid track evolution across the weekend.",
            "Four DRS zones create strong slipstream trains down the Lakeside straight.",
            "Low asphalt abrasion allows Pirelli's softest compounds, but high-speed Turn 9–10 punishes front-left graining.",
        ],
        "elev_profile": [0.2, 0.3, 0.5, 0.8, 1.0, 0.7, 0.4, 0.2, 0.1, 0.3, 0.6, 0.9, 0.5, 0.2],
    },
    "shanghai": {
        "altitude_m": 12, "elev_change_m": 7.4, "max_grade_pct": 3.0,
        "speed_trap_kph": 339, "speed_trap_loc": "Back Straight before Turn 14 (1.17 km)",
        "avg_speed_kph": 210, "full_throttle_pct": 63, "downforce": "Medium",
        "braking": "High", "hardest_brake": "Turn 14 Hairpin (339 → 68 km/h · 5.4G)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 23.0,
        "drs_zones": 2, "gear_shifts": 54, "mini_sectors": 22,
        "sectors": [
            {"s": 1, "name": "Turns 1–6 (Snail)", "desc": "Unique 270° decreasing-radius Turn 1–2 snail complex that punishes the front-left tyre."},
            {"s": 2, "name": "Turns 7–13", "desc": "High-speed flowing Esses (Turns 7–8) followed by the long, banked Turn 13 launching onto the back straight."},
            {"s": 3, "name": "Turns 14–16", "desc": "1.17 km back straight into the heaviest braking zone on the track (Turn 14 hairpin) and fast final left."},
        ],
        "tech_notes": [
            "Front-limited circuit: Turn 1–2 and Turn 13 generate huge front-left thermal degradation.",
            "The 1.17 km back straight is one of the longest in F1, rewarding low drag and strong MGU-K battery deployment.",
            "Crosswinds frequently unsettle cars through the exposed Turn 7–8 high-speed Esses.",
        ],
        "elev_profile": [0.3, 0.5, 0.8, 1.0, 0.6, 0.3, 0.1, 0.4, 0.7, 0.9, 0.5, 0.2, 0.1, 0.3],
    },
    "suzuka": {
        "altitude_m": 45, "elev_change_m": 40.4, "max_grade_pct": 7.2,
        "speed_trap_kph": 328, "speed_trap_loc": "Approach to 130R (Back Straight)",
        "avg_speed_kph": 231, "full_throttle_pct": 71, "downforce": "High",
        "braking": "Low", "hardest_brake": "Turn 16 Casio Triangle (320 → 72 km/h · 5.1G)",
        "tyre_stress": 5, "abrasion": 5, "lateral": 5, "pit_loss_s": 22.8,
        "drs_zones": 1, "gear_shifts": 48, "mini_sectors": 24,
        "sectors": [
            {"s": 1, "name": "Turns 1–7 (S Curves & Dunlop)", "desc": "Relentless rhythmic left-right-left-right climb through the S Curves and uphill Dunlop sweep."},
            {"s": 2, "name": "Turns 8–14 (Degner, Hairpin, Spoon)", "desc": "Kerb-jumping Degner 1–2, underpass crossover bridge, slow Turn 11 hairpin, and double-apex Spoon Curve."},
            {"s": 3, "name": "Turns 15–18 (130R & Casio)", "desc": "Full-throttle blast through flat-out 130R (310+ km/h) into heavy braking for the Casio Triangle chicane."},
        ],
        "tech_notes": [
            "Only figure-eight circuit in F1 with a 40.4 m elevation range including the iconic crossover overpass.",
            "Maximum tyre lateral energy (5/5) and high-abrasion asphalt require Pirelli's hardest C1–C3 compounds.",
            "Aero balance in the Sector 1 S-Curves dictates lap time — any understeer compounds across five linked corners.",
        ],
        "elev_profile": [0.55, 0.20, 0.30, 0.50, 0.75, 0.95, 0.85, 0.45, 0.10, 0.25, 0.40, 0.65, 1.00, 0.80, 0.60],
    },
    "bahrain": {
        "altitude_m": 15, "elev_change_m": 17.5, "max_grade_pct": 5.6,
        "speed_trap_kph": 334, "speed_trap_loc": "Main Straight (Start/Finish)",
        "avg_speed_kph": 212, "full_throttle_pct": 66, "downforce": "Medium",
        "braking": "Extreme", "hardest_brake": "Turn 1 (330 → 65 km/h · 5.6G)",
        "tyre_stress": 4, "abrasion": 5, "lateral": 3, "pit_loss_s": 22.9,
        "drs_zones": 3, "gear_shifts": 56, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–4", "desc": "Heavy braking into Turn 1 hairpin, traction sprint uphill to Turn 4 right-hander."},
            {"s": 2, "name": "Turns 5–12", "desc": "Fast Esses into the off-camber downhill Turn 9–10 lock-up trap, then uphill Turn 11–12 sweep."},
            {"s": 3, "name": "Turns 13–15", "desc": "Technical Turn 13 onto the back straight, heavy braking at Turn 14–15 onto the main DRS straight."},
        ],
        "tech_notes": [
            "Most abrasive granite-aggregate asphalt on the calendar — rear-limited traction & thermal degradation dominate strategy.",
            "Turn 9–10 is the trickiest braking zone in F1: turning left downhill while braking causes frequent front-left lock-ups.",
            "Dramatic 15°C track-temperature drop between daytime FP1/FP3 and floodlit Qualifying/Race.",
        ],
        "elev_profile": [0.35, 0.25, 0.50, 0.80, 0.95, 0.70, 0.30, 0.10, 0.20, 0.55, 0.85, 1.00, 0.60, 0.35],
    },
    "jeddah": {
        "altitude_m": 4, "elev_change_m": 4.2, "max_grade_pct": 2.0,
        "speed_trap_kph": 342, "speed_trap_loc": "Approach to Turn 27 (Back Straight)",
        "avg_speed_kph": 253, "full_throttle_pct": 79, "downforce": "Low-Medium",
        "braking": "Low-Medium", "hardest_brake": "Turn 27 Hairpin (340 → 92 km/h · 5.2G)",
        "tyre_stress": 3, "abrasion": 2, "lateral": 4, "pit_loss_s": 20.4,
        "drs_zones": 3, "gear_shifts": 46, "mini_sectors": 27,
        "sectors": [
            {"s": 1, "name": "Turns 1–12", "desc": "Tight Turn 1–2 chicane followed by blindingly fast wall-lined Esses (Turns 4–10) at 260+ km/h."},
            {"s": 2, "name": "Turns 13–21", "desc": "12-degree banked Turn 13 hairpin launching into another high-speed sweeping corridor along the Red Sea."},
            {"s": 3, "name": "Turns 22–27", "desc": "Blind Turn 22–23 chicane, flat-out 340 km/h sprint to Turn 27 hairpin, and DRS dash to the line."},
        ],
        "tech_notes": [
            "Fastest street circuit in F1 history (~253 km/h avg) with 27 corners and 79% full throttle.",
            "Turn 13 features 12° banking, allowing multiple overtaking lines around the outside or inside.",
            "Smooth low-abrasion asphalt means 1-stop strategies dominate, while Safety Car probability exceeds 80%.",
        ],
        "elev_profile": [0.3, 0.3, 0.4, 0.5, 0.4, 0.3, 0.8, 0.6, 0.4, 0.3, 0.5, 0.4, 0.3, 0.3],
    },
    "miami": {
        "altitude_m": 3, "elev_change_m": 6.8, "max_grade_pct": 3.5,
        "speed_trap_kph": 340, "speed_trap_loc": "Back Straight before Turn 17 (1.28 km)",
        "avg_speed_kph": 223, "full_throttle_pct": 68, "downforce": "Medium-Low",
        "braking": "High", "hardest_brake": "Turn 17 Hairpin (340 → 64 km/h · 5.5G)",
        "tyre_stress": 3, "abrasion": 2, "lateral": 3, "pit_loss_s": 19.8,
        "drs_zones": 3, "gear_shifts": 52, "mini_sectors": 21,
        "sectors": [
            {"s": 1, "name": "Turns 1–8", "desc": "Heavy braking at Turn 1 into flowing, high-speed stadium sweeps around Turns 4–8."},
            {"s": 2, "name": "Turns 9–16 (Overpass)", "desc": "Long curved straight to Turn 11, then the tight, uphill/downhill blind overpass chicane (Turns 14–15)."},
            {"s": 3, "name": "Turns 17–19", "desc": "1.28 km back straight into the Turn 17 hairpin — prime overtaking zone — and fast final kinks."},
        ],
        "tech_notes": [
            "The Turn 14–15 overpass chicane climbs 6.8 meters over a road crest — cars must ride tall kerbs without bottoming.",
            "Resurfaced in 2023; very low grip off the racing line punishes mistakes during overtaking attempts.",
            "High ambient heat (30°C+) makes rear-tyre thermal management critical out of Turn 16 and Turn 17.",
        ],
        "elev_profile": [0.2, 0.2, 0.3, 0.3, 0.2, 0.2, 0.3, 0.5, 0.95, 1.0, 0.4, 0.2, 0.2, 0.2],
    },
    "villeneuve": {
        "altitude_m": 16, "elev_change_m": 5.1, "max_grade_pct": 2.4,
        "speed_trap_kph": 338, "speed_trap_loc": "Casino Straight before Wall of Champions",
        "avg_speed_kph": 214, "full_throttle_pct": 67, "downforce": "Low-Medium",
        "braking": "Extreme", "hardest_brake": "Turn 10 Hairpin (315 → 62 km/h · 5.7G)",
        "tyre_stress": 2, "abrasion": 2, "lateral": 2, "pit_loss_s": 18.4,
        "drs_zones": 3, "gear_shifts": 48, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "Turns 1–4 (Senna S)", "desc": "Tight left-right Turn 1–2 hairpin complex and kerb-hopping Turn 3–4 chicane."},
            {"s": 2, "name": "Turns 5–9", "desc": "Fast right kink into Turn 6–7 chicane and Turn 8–9 kerb-attack sequence."},
            {"s": 3, "name": "Turns 10–14 (Hairpin & Wall)", "desc": "Brutal braking into Turn 10 L'Épingle, 1.06 km Casino Straight, and the Wall of Champions chicane."},
        ],
        "tech_notes": [
            "Toughest brake-energy circuit on the entire calendar — six heavy stops per lap push carbon discs past 1,000°C.",
            "Requires soft suspension compliance to attack the tall red-and-white kerbs at Turns 3–4, 8–9, and 13–14.",
            "Short pit lane loss (~18.4 s) makes aggressive undercut strategies and 2-stops highly viable.",
        ],
        "elev_profile": [0.3, 0.4, 0.6, 0.7, 0.5, 0.4, 0.8, 0.9, 0.6, 0.3, 0.2, 0.3, 0.4, 0.3],
    },
    "monaco": {
        "altitude_m": 7, "elev_change_m": 42.0, "max_grade_pct": 11.6,
        "speed_trap_kph": 291, "speed_trap_loc": "Tunnel Exit before Nouvelle Chicane",
        "avg_speed_kph": 161, "full_throttle_pct": 45, "downforce": "Maximum",
        "braking": "High", "hardest_brake": "Turn 10 Nouvelle Chicane (291 → 55 km/h · 5.1G)",
        "tyre_stress": 1, "abrasion": 1, "lateral": 1, "pit_loss_s": 19.6,
        "drs_zones": 1, "gear_shifts": 50, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Sainte Dévote → Casino Square", "desc": "Steep 42-meter climb up Beau Rivage (11.6% grade) into bumpy Massenet and iconic Casino Square."},
            {"s": 2, "name": "Mirabeau → Tunnel → Tabac", "desc": "Plunge through Mirabeau, the 45 km/h Fairmont Hairpin, Portier, full-throttle Tunnel, and Nouvelle Chicane."},
            {"s": 3, "name": "Swimming Pool → Rascasse", "desc": "215 km/h kerb-skimming Swimming Pool chicane, tight La Rascasse hairpin, and Anthony Noghès."},
        ],
        "tech_notes": [
            "Teams fit bespoke maximum-downforce wings and modified high-lock front steering racks solely for Fairmont Hairpin.",
            "Beau Rivage climbs 42 meters from sea level to Casino Square at gradients up to 11.6%.",
            "Zero runoff and narrow streets mean qualifying position is worth more here than anywhere else in motorsport.",
        ],
        "elev_profile": [0.15, 0.12, 0.45, 0.82, 1.00, 0.92, 0.60, 0.32, 0.18, 0.12, 0.10, 0.08, 0.10, 0.12, 0.15],
    },
    "catalunya": {
        "altitude_m": 120, "elev_change_m": 29.6, "max_grade_pct": 5.5,
        "speed_trap_kph": 333, "speed_trap_loc": "Main Straight (1.05 km)",
        "avg_speed_kph": 226, "full_throttle_pct": 67, "downforce": "High",
        "braking": "Medium", "hardest_brake": "Turn 1 Elf (330 → 120 km/h · 5.0G)",
        "tyre_stress": 5, "abrasion": 4, "lateral": 5, "pit_loss_s": 21.8,
        "drs_zones": 2, "gear_shifts": 44, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–4", "desc": "Heavy braking into Turn 1–2 followed by the relentless, 240 km/h long right-hander Turn 3 (4.5G)."},
            {"s": 2, "name": "Turns 5–9 (Campsa)", "desc": "Downhill Turn 5 hairpin, quick Turns 7–8 climb, and blind uphill flat-out Turn 9 (Campsa)."},
            {"s": 3, "name": "Turns 10–14", "desc": "Sweeping La Caixa (Turn 10) and the restored high-speed double-right final complex launching onto the main straight."},
        ],
        "tech_notes": [
            "Ultimate F1 aerodynamic wind-tunnel testbed: long high-speed corners (T3, T9, T13–14) expose any aero inefficiency.",
            "2023 removal of the final chicane elevated Sector 3 tyre stress to 5/5 (front-left dominated).",
            "Afternoon Mediterranean wind shifts frequently alter balance between Turns 3 and 9.",
        ],
        "elev_profile": [0.65, 0.55, 0.70, 0.55, 0.15, 0.25, 0.55, 0.85, 1.00, 0.45, 0.20, 0.35, 0.50, 0.65],
    },
    "red_bull_ring": {
        "altitude_m": 677, "elev_change_m": 63.5, "max_grade_pct": 12.0,
        "speed_trap_kph": 329, "speed_trap_loc": "Straight to Turn 3 (Uphill)",
        "avg_speed_kph": 238, "full_throttle_pct": 75, "downforce": "Medium",
        "braking": "High", "hardest_brake": "Turn 3 Remus (325 → 74 km/h · 5.4G)",
        "tyre_stress": 3, "abrasion": 3, "lateral": 3, "pit_loss_s": 20.6,
        "drs_zones": 3, "gear_shifts": 38, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "Turns 1–3 (Uphill Climb)", "desc": "Steep 12% uphill climb from the grid through Turn 1 (Niki Lauda) to the peak at Turn 3 hairpin."},
            {"s": 2, "name": "Turns 4–7 (Downhill Plunge)", "desc": "Plunging downhill braking into Turn 4 (Rauch) and ultra-fast flowing left-handers Turns 6–7."},
            {"s": 3, "name": "Turns 8–10", "desc": "Two rapid right-handers (Rindt & Turn 10) with strict track-limit sensors back onto the main straight."},
        ],
        "tech_notes": [
            "Massive 63.5 m elevation swing with a 12% climb to Turn 3 and 9.3% plunge toward Turn 4.",
            "677 m Styrian alpine altitude reduces air density by ~7%, slightly increasing engine & brake cooling demand.",
            "Only 10 corners and three consecutive DRS zones create non-stop slipstream counter-attacks.",
        ],
        "elev_profile": [0.22, 0.58, 0.85, 1.00, 0.68, 0.35, 0.10, 0.05, 0.18, 0.30, 0.22],
    },
    "silverstone": {
        "altitude_m": 153, "elev_change_m": 11.3, "max_grade_pct": 3.2,
        "speed_trap_kph": 334, "speed_trap_loc": "Hangar Straight before Stowe",
        "avg_speed_kph": 244, "full_throttle_pct": 76, "downforce": "Medium-High",
        "braking": "Low", "hardest_brake": "Turn 15 Stowe (332 → 165 km/h · 4.6G)",
        "tyre_stress": 5, "abrasion": 4, "lateral": 5, "pit_loss_s": 20.5,
        "drs_zones": 2, "gear_shifts": 42, "mini_sectors": 24,
        "sectors": [
            {"s": 1, "name": "Abbey → Brooklands → Luffield", "desc": "Flat-out Abbey right-hander into the technical Arena infield (Village, The Loop) and Wellington DRS straight."},
            {"s": 2, "name": "Copse → Maggotts–Becketts → Hangar", "desc": "295 km/h Copse followed by F1's greatest high-G sequence: Maggotts–Becketts–Chapel (5.2G lateral)."},
            {"s": 3, "name": "Stowe → Vale → Club", "desc": "Fast Stowe right-hander, heavy braking into Vale chicane, and sweeping Club onto the Hamilton Straight."},
        ],
        "tech_notes": [
            "Highest sustained lateral tyre loads on the calendar (5/5) through Copse, Maggotts–Becketts, and Stowe.",
            "Exposed WWII airfield plateau makes gusty British crosswinds a major setup factor.",
            "Minimum braking energy — cars spend less than 9% of the lap on the brakes.",
        ],
        "elev_profile": [0.4, 0.3, 0.2, 0.35, 0.55, 0.70, 0.85, 1.00, 0.75, 0.50, 0.30, 0.15, 0.25, 0.40],
    },
    "spa": {
        "altitude_m": 401, "elev_change_m": 102.2, "max_grade_pct": 18.0,
        "speed_trap_kph": 344, "speed_trap_loc": "Kemmel Straight (End of Raidillon Climb)",
        "avg_speed_kph": 241, "full_throttle_pct": 74, "downforce": "Medium-Low",
        "braking": "Low-Medium", "hardest_brake": "Turn 18 Bus Stop Chicane (330 → 70 km/h · 5.4G)",
        "tyre_stress": 5, "abrasion": 4, "lateral": 5, "pit_loss_s": 21.6,
        "drs_zones": 2, "gear_shifts": 44, "mini_sectors": 25,
        "sectors": [
            {"s": 1, "name": "La Source → Eau Rouge/Raidillon → Kemmel", "desc": "18% vertical compression climb up Raidillon (+40 m) onto the flat-out Kemmel Straight."},
            {"s": 2, "name": "Les Combes → Pouhon → Campus", "desc": "Plunging 60-meter downhill roller-coaster through Malmedy, Rivage, 280 km/h double-left Pouhon, and Fagnes."},
            {"s": 3, "name": "Stavelot → Blanchimont → Bus Stop", "desc": "2 km flat-out return blast through 315 km/h Blanchimont into the slow Bus Stop chicane."},
        ],
        "tech_notes": [
            "Largest elevation change on the active calendar: 102.2 meters between Stavelot (370 m) and Les Combes (472 m).",
            "Classic setup compromise: low drag for Sectors 1 & 3 vs. high downforce for Sector 2's sweeping corners.",
            "Eau Rouge/Raidillon subjects car floors and suspension to violent vertical compression at 305+ km/h.",
        ],
        "elev_profile": [0.45, 0.30, 0.15, 0.65, 0.92, 1.00, 0.75, 0.45, 0.28, 0.18, 0.10, 0.02, 0.12, 0.25, 0.40, 0.45],
    },
    "hungaroring": {
        "altitude_m": 240, "elev_change_m": 34.7, "max_grade_pct": 6.2,
        "speed_trap_kph": 318, "speed_trap_loc": "Main Straight before Turn 1",
        "avg_speed_kph": 205, "full_throttle_pct": 58, "downforce": "Maximum",
        "braking": "Medium", "hardest_brake": "Turn 1 Hairpin (318 → 82 km/h · 5.1G)",
        "tyre_stress": 3, "abrasion": 3, "lateral": 4, "pit_loss_s": 20.4,
        "drs_zones": 2, "gear_shifts": 54, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–3", "desc": "Heavy braking into Turn 1 followed by downhill Turn 2 hairpin and fast uphill Turn 3."},
            {"s": 2, "name": "Turns 4–11 (Infield)", "desc": "Blind 240 km/h Turn 4 (Mansell), narrow Turn 6–7 chicane, and relentless medium-speed switchbacks."},
            {"s": 3, "name": "Turns 12–14", "desc": "Tight 90° right Turn 12 and long sweeping hairpins Turns 13–14 demanding maximum rear traction."},
        ],
        "tech_notes": [
            "Natural valley bowl creates 34.7 m of rolling elevation change with almost zero straight-line recovery for tyres or drivers.",
            "Summer track temperatures routinely exceed 50°C, causing severe rear thermal overheating.",
            "High-downforce wings (second only to Monaco) and track position make undercuts decisive.",
        ],
        "elev_profile": [0.70, 0.55, 0.20, 0.50, 0.95, 1.00, 0.80, 0.65, 0.45, 0.30, 0.15, 0.25, 0.45, 0.70],
    },
    "zandvoort": {
        "altitude_m": 6, "elev_change_m": 15.1, "max_grade_pct": 7.5,
        "speed_trap_kph": 324, "speed_trap_loc": "Main Straight before Tarzan",
        "avg_speed_kph": 218, "full_throttle_pct": 65, "downforce": "High",
        "braking": "Medium", "hardest_brake": "Turn 1 Tarzanbocht (324 → 95 km/h · 5.0G)",
        "tyre_stress": 5, "abrasion": 4, "lateral": 5, "pit_loss_s": 19.4,
        "drs_zones": 2, "gear_shifts": 42, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "Tarzan → Hugenholtz (19° Banked)", "desc": "Wide multi-line Tarzan hairpin into the steep 19° banked bowl of Turn 3 Hugenholtzbocht."},
            {"s": 2, "name": "Scheivlak → Mastersbocht", "desc": "Rollercoaster dunes cresting blindly into 250 km/h Scheivlak (Turn 7) and fast right-hand sweeps."},
            {"s": 3, "name": "Hans Ernst → Arie Luyendyk (18° Banked)", "desc": "Tight Turn 11–12 chicane launching into the flat-out 18° banked Turn 14 with early DRS activation."},
        ],
        "tech_notes": [
            "Progressive banking at Turn 3 (19°) and Turn 14 (18°) generates extreme vertical + lateral tyre compression.",
            "Coastal North Sea winds blow fine sand onto the racing line, causing sudden grip drops.",
            "Narrow old-school dunes ribbon with gravel traps directly beside the kerbs.",
        ],
        "elev_profile": [0.20, 0.25, 0.65, 0.95, 1.00, 0.70, 0.40, 0.15, 0.30, 0.55, 0.35, 0.15, 0.20],
    },
    "monza": {
        "altitude_m": 181, "elev_change_m": 12.8, "max_grade_pct": 3.0,
        "speed_trap_kph": 356, "speed_trap_loc": "Main Straight before Turn 1 (1.12 km)",
        "avg_speed_kph": 257, "full_throttle_pct": 83, "downforce": "Minimum (Bespoke Low-Drag)",
        "braking": "Extreme", "hardest_brake": "Turn 1 Rettifilo (356 → 68 km/h · 5.8G)",
        "tyre_stress": 3, "abrasion": 3, "lateral": 2, "pit_loss_s": 24.2,
        "drs_zones": 2, "gear_shifts": 36, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "Rettifilo → Curva Grande → Roggia", "desc": "356 km/h braking into Turn 1 chicane, flat-out Curva Grande, and kerb-attacking Variante della Roggia."},
            {"s": 2, "name": "Lesmo 1 & 2 → Serraglio → Ascari", "desc": "Two tricky medium-speed Lesmo right-handers, flat-out tunnel underpass, and 260 km/h Ascari chicane."},
            {"s": 3, "name": "Back Straight → Parabolica (Alboreto)", "desc": "345 km/h sprint into the iconic long sweeping Parabolica launching onto the pit straight."},
        ],
        "tech_notes": [
            "Fastest circuit in Formula 1 (~257 km/h race average, 83% full throttle) — teams bring bespoke Monza-only skinny rear wings.",
            "Lightly loaded wings reduce downforce under braking, making Turn 1 and Roggia notorious for rear instability.",
            "Longest pit-lane time loss (~24.2 s) heavily favors 1-stop strategies.",
        ],
        "elev_profile": [0.40, 0.42, 0.60, 0.85, 1.00, 0.80, 0.50, 0.20, 0.15, 0.30, 0.45, 0.40],
    },
    "madring": {
        "altitude_m": 655, "elev_change_m": 22.0, "max_grade_pct": 8.0,
        "speed_trap_kph": 335, "speed_trap_loc": "IFEMA Main Straight",
        "avg_speed_kph": 218, "full_throttle_pct": 66, "downforce": "Medium-High",
        "braking": "High", "hardest_brake": "Turn 13 Bunker Hairpin (320 → 70 km/h · 5.3G)",
        "tyre_stress": 4, "abrasion": 3, "lateral": 4, "pit_loss_s": 21.0,
        "drs_zones": 3, "gear_shifts": 50, "mini_sectors": 22,
        "sectors": [
            {"s": 1, "name": "IFEMA Urban Pavilion Section", "desc": "Technical street-style 90° corners weaving around the IFEMA exhibition halls and underpass tunnel."},
            {"s": 2, "name": "La Monumental (24% Banked Sweeper)", "desc": "Signature 550-meter sweeping right-hander banked at 24% — steepest sustained banking in modern F1."},
            {"s": 3, "name": "Valdebebas Esses & Pit Entry", "desc": "Fast flowing permanent-circuit Esses returning through the tunnel toward the start/finish straight."},
        ],
        "tech_notes": [
            "Hybrid urban/permanent layout designed by Dromo at 655 m Madrid plateau elevation.",
            "'La Monumental' 24% banking generates extreme sustained lateral + vertical loads on the left-side tyres.",
            "2026 active-aero regulations will make energy deployment out of the IFEMA tunnel critical.",
        ],
        "elev_profile": [0.35, 0.40, 0.25, 0.10, 0.45, 0.85, 1.00, 0.90, 0.65, 0.40, 0.20, 0.35],
    },
    "baku": {
        "altitude_m": -28, "elev_change_m": 26.8, "max_grade_pct": 7.6,
        "speed_trap_kph": 351, "speed_trap_loc": "2.2 km Caspian Boulevard Straight",
        "avg_speed_kph": 216, "full_throttle_pct": 69, "downforce": "Low-Medium",
        "braking": "High", "hardest_brake": "Turn 1 (351 → 90 km/h · 5.4G)",
        "tyre_stress": 2, "abrasion": 2, "lateral": 2, "pit_loss_s": 19.9,
        "drs_zones": 2, "gear_shifts": 56, "mini_sectors": 22,
        "sectors": [
            {"s": 1, "name": "Turns 1–7 (90° City Grid)", "desc": "Heavy braking at Turns 1, 2, and 3 on wide downtown avenues with long straights between them."},
            {"s": 2, "name": "Turns 8–15 (Old City Castle Climb)", "desc": "Uphill 26.8 m climb through the 7.6-meter-wide medieval Castle squeeze (Turn 8), then plunging downhill to Turn 15."},
            {"s": 3, "name": "Turns 16–20 (2.2 km Flat-Out)", "desc": "Longest full-throttle blast in F1 along the Caspian Sea promenade reaching 350+ km/h with slipstream."},
        ],
        "tech_notes": [
            "Lowest altitude circuit in Formula 1 (-28 m below sea level along the Caspian Sea shore).",
            "Extreme setup dilemma: low drag for the 2.2 km straight vs. mechanical grip for the tight uphill Castle section.",
            "Canyon-like city buildings funnel unpredictable crosswinds down Turn 15 and the main straight.",
        ],
        "elev_profile": [0.10, 0.12, 0.15, 0.20, 0.45, 0.85, 1.00, 0.92, 0.70, 0.35, 0.12, 0.08, 0.08, 0.10],
    },
    "marina_bay": {
        "altitude_m": 5, "elev_change_m": 5.3, "max_grade_pct": 2.5,
        "speed_trap_kph": 324, "speed_trap_loc": "Raffles Boulevard (Approach to Turn 7)",
        "avg_speed_kph": 194, "full_throttle_pct": 59, "downforce": "Maximum",
        "braking": "Extreme", "hardest_brake": "Turn 7 Memorial (322 → 95 km/h · 5.2G)",
        "tyre_stress": 2, "abrasion": 2, "lateral": 2, "pit_loss_s": 28.5,
        "drs_zones": 4, "gear_shifts": 62, "mini_sectors": 22,
        "sectors": [
            {"s": 1, "name": "Sheares → Raffles Boulevard", "desc": "Turn 1–3 chicane launching onto Raffles Boulevard (Turn 5–7) for the primary overtaking zone."},
            {"s": 2, "name": "Padang → Anderson Bridge", "desc": "Bumpy 90° bends past City Hall and across historic Anderson Bridge (Turn 13 hairline)."},
            {"s": 3, "name": "Esplanade → New 398m Straight → Pit", "desc": "2023-introduced 398 m flat-out straight bypassing the old stadium into the fast final sweep."},
        ],
        "tech_notes": [
            "Longest pit-lane loss on the calendar (~28.5 s at 60 km/h speed limit), making Safety Car timing decisive.",
            "Equatorial 30°C / 75% humidity night conditions create extreme cockpit heat stress (up to 60°C).",
            "Bumpy public roads and 62 gear shifts per lap test both gearbox reliability and rear traction.",
        ],
        "elev_profile": [0.3, 0.35, 0.5, 0.4, 0.3, 0.6, 0.8, 0.5, 0.3, 0.2, 0.4, 0.3],
    },
    "americas": {
        "altitude_m": 152, "elev_change_m": 40.9, "max_grade_pct": 11.0,
        "speed_trap_kph": 334, "speed_trap_loc": "1.0 km Back Straight before Turn 12",
        "avg_speed_kph": 211, "full_throttle_pct": 63, "downforce": "Medium-High",
        "braking": "High", "hardest_brake": "Turn 12 Hairpin (334 → 76 km/h · 5.3G)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 20.3,
        "drs_zones": 2, "gear_shifts": 54, "mini_sectors": 22,
        "sectors": [
            {"s": 1, "name": "Turn 1 Climb → Turns 3–6 Esses", "desc": "Steep 41-meter uphill climb (11% grade) to blind Turn 1, plunging straight into Silverstone-style Esses."},
            {"s": 2, "name": "Turns 7–12 (Back Straight)", "desc": "Technical left-right climb over Turn 10 crest, Turn 11 hairpin, and 1.0 km DRS straight to Turn 12."},
            {"s": 3, "name": "Turns 13–20 (Stadium)", "desc": "Slow technical stadium bends, triple-apex Turns 16–18 right-hander, and fast Turn 19–20."},
        ],
        "tech_notes": [
            "40.9 m elevation swing anchored by the iconic 11% climb to Turn 1's super-wide multi-line apex.",
            "Expansive Texas clay subsoil creates persistent surface bumps requiring careful ride-height & plank management.",
            "Front-and-rear balanced tyre demand (4/5) with frequent 2-stop undercut battles.",
        ],
        "elev_profile": [0.15, 1.00, 0.72, 0.55, 0.40, 0.25, 0.35, 0.65, 0.50, 0.20, 0.10, 0.25, 0.45, 0.30, 0.15],
    },
    "rodriguez": {
        "altitude_m": 2285, "elev_change_m": 2.8, "max_grade_pct": 1.5,
        "speed_trap_kph": 353, "speed_trap_loc": "1.2 km Main Straight (Thin Air)",
        "avg_speed_kph": 202, "full_throttle_pct": 57, "downforce": "Maximum (Produces Low Grip)",
        "braking": "High", "hardest_brake": "Turn 1 (353 → 92 km/h · 5.2G)",
        "tyre_stress": 2, "abrasion": 2, "lateral": 2, "pit_loss_s": 22.1,
        "drs_zones": 3, "gear_shifts": 46, "mini_sectors": 19,
        "sectors": [
            {"s": 1, "name": "1.2 km Main Straight → Turns 1–3", "desc": "Massive 811 m run from pole to Turn 1 slipstream zone and kerb-hopping Turns 1–3 chicane."},
            {"s": 2, "name": "Turns 4–11 (Moisés Solana Esses)", "desc": "Slow Turn 4–6 complex followed by rapid, low-grip high-speed Esses (Turns 7–11)."},
            {"s": 3, "name": "Foro Sol Stadium → Turn 17", "desc": "Slow, deafening Foro Sol baseball stadium sequence leading into the banked exit onto the straight."},
        ],
        "tech_notes": [
            "At 2,285 m above sea level, air is ~25% thinner: Monaco-spec wings produce Monza-like downforce & 350+ km/h speeds.",
            "Extreme thermal cooling challenge: radiators, brakes, and turbochargers spin near maximum RPM in thin air.",
            "Flat valley floor (2.8 m elevation change) with dusty, slippery tarmac off-line.",
        ],
        "elev_profile": [0.4, 0.45, 0.5, 0.55, 0.6, 0.5, 0.4, 0.35, 0.3, 0.35, 0.4],
    },
    "interlagos": {
        "altitude_m": 786, "elev_change_m": 42.8, "max_grade_pct": 8.5,
        "speed_trap_kph": 335, "speed_trap_loc": "Subida dos Boxes / Main Straight",
        "avg_speed_kph": 223, "full_throttle_pct": 70, "downforce": "Medium-High",
        "braking": "Medium", "hardest_brake": "Turn 1 Senna S (332 → 102 km/h · 5.1G)",
        "tyre_stress": 3, "abrasion": 3, "lateral": 3, "pit_loss_s": 21.0,
        "drs_zones": 2, "gear_shifts": 42, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "Senna S → Curva do Sol → Reta Oposta", "desc": "Plunging downhill braking into Senna S, sweeping Curva do Sol, and flat-out Reta Oposta DRS straight."},
            {"s": 2, "name": "Descida do Lago → Ferradura → Bico de Pato", "desc": "Undulating anti-clockwise technical bowl with off-camber hairpins and long-duration lateral loads."},
            {"s": 3, "name": "Junção → Subida dos Boxes", "desc": "Traction-critical Turn 12 Junção launching into a 1.4 km uphill full-throttle curved climb to the line."},
        ],
        "tech_notes": [
            "42.8 m elevation drop inside a natural reservoir bowl at 786 m altitude (~8% thinner air).",
            "Anti-clockwise rotation puts uncommon strain on drivers' right-side neck muscles.",
            "Rapid tropical weather shifts and short 71-lap rhythm produce constant overtaking into Turns 1 and 4.",
        ],
        "elev_profile": [0.95, 0.60, 0.35, 0.50, 0.65, 0.45, 0.25, 0.15, 0.05, 0.10, 0.35, 0.70, 0.95],
    },
    "vegas": {
        "altitude_m": 620, "elev_change_m": 7.5, "max_grade_pct": 2.5,
        "speed_trap_kph": 354, "speed_trap_loc": "1.9 km Las Vegas Boulevard (The Strip)",
        "avg_speed_kph": 241, "full_throttle_pct": 79, "downforce": "Low",
        "braking": "High", "hardest_brake": "Turn 14 Chicane (354 → 82 km/h · 5.5G)",
        "tyre_stress": 2, "abrasion": 2, "lateral": 2, "pit_loss_s": 20.5,
        "drs_zones": 2, "gear_shifts": 44, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–4 (Koval Lane)", "desc": "Heavy braking at Turn 1 hairpin, sweeping left-right Turn 3–4 onto Koval straight."},
            {"s": 2, "name": "Turns 5–12 (Sphere Zone)", "desc": "Technical 90° turns wrapping around the Sphere (Turns 6–9) leading into the critical Turn 12 exit."},
            {"s": 3, "name": "The Strip (1.9 km) → Turn 14–17", "desc": "Blistering 354 km/h slipstream blast down Las Vegas Boulevard into Turn 14 chicane and flat-out Turn 17."},
        ],
        "tech_notes": [
            "Cold desert night temperatures (10–14°C track temp) create severe tyre warm-up & front-graining challenges.",
            "Second-lowest downforce setup of the season (just above Monza) to maximize top speed on the 1.9 km Strip.",
            "Massive slipstream effect makes defending into Turn 14 nearly impossible without huge battery deployment.",
        ],
        "elev_profile": [0.3, 0.35, 0.45, 0.55, 0.70, 0.85, 0.75, 0.50, 0.35, 0.25, 0.20, 0.30],
    },
    "losail": {
        "altitude_m": 12, "elev_change_m": 6.2, "max_grade_pct": 2.2,
        "speed_trap_kph": 332, "speed_trap_loc": "1.06 km Main Straight",
        "avg_speed_kph": 237, "full_throttle_pct": 72, "downforce": "High",
        "braking": "Low", "hardest_brake": "Turn 1 (332 → 130 km/h · 4.8G)",
        "tyre_stress": 5, "abrasion": 4, "lateral": 5, "pit_loss_s": 25.4,
        "drs_zones": 1, "gear_shifts": 40, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–6", "desc": "Fast Turn 1 braking zone into sweeping Turns 2–5 and the tightest hairpin on the circuit (Turn 6)."},
            {"s": 2, "name": "Turns 7–11", "desc": "Flowing medium-to-high-speed MotoGP-style sweeps demanding front-end bite."},
            {"s": 3, "name": "Turns 12–16 (Triple-Apex Right)", "desc": "Brutal 275 km/h triple-apex right-hander (5.2G sustained) launching onto the 1.06 km main straight."},
        ],
        "tech_notes": [
            "Relentless high-speed right-handers (Turns 12–14) subject the front-left tyre to extreme 5/5 lateral energy.",
            "Originally built for MotoGP: wide flowing corners, minimal heavy braking, and aggressive outer kerbs.",
            "Desert wind gusts and cool evening track temperatures shift balance rapidly during the race.",
        ],
        "elev_profile": [0.3, 0.4, 0.6, 0.7, 0.5, 0.3, 0.2, 0.4, 0.6, 0.8, 0.5, 0.3],
    },
    "yas_marina": {
        "altitude_m": 4, "elev_change_m": 10.7, "max_grade_pct": 4.0,
        "speed_trap_kph": 336, "speed_trap_loc": "1.2 km Back Straight before Turn 6",
        "avg_speed_kph": 225, "full_throttle_pct": 71, "downforce": "Medium",
        "braking": "High", "hardest_brake": "Turn 6 Chicane (336 → 82 km/h · 5.4G)",
        "tyre_stress": 3, "abrasion": 3, "lateral": 3, "pit_loss_s": 21.7,
        "drs_zones": 2, "gear_shifts": 48, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–5", "desc": "Fast Turn 1, sweeping uphill Esses (Turns 2–3), and heavy braking into the widened Turn 5 hairpin."},
            {"s": 2, "name": "Back Straights & Turn 9 (Marsas)", "desc": "Twin DRS straights broken by Turn 6–7 chicane, ending in the wide, cambered Turn 9 banked hairpin."},
            {"s": 3, "name": "Hotel Section (Turns 10–16)", "desc": "Technical 90° bends under the illuminated W Hotel requiring strong rear traction and kerb compliance."},
        ],
        "tech_notes": [
            "2021 reprofiling removed slow chicanes, boosting average speed by ~20 km/h and transforming overtaking.",
            "Twilight race start: track temperature drops 10–12°C from Lap 1 to the chequered flag, shifting aero/tyre balance.",
            "Features Formula 1's only underground pit-lane exit tunnel passing beneath Turn 1.",
        ],
        "elev_profile": [0.25, 0.45, 0.90, 1.00, 0.65, 0.40, 0.30, 0.25, 0.35, 0.20, 0.15, 0.20, 0.25],
    },
    "imola": {
        "altitude_m": 47, "elev_change_m": 32.5, "max_grade_pct": 7.0,
        "speed_trap_kph": 328, "speed_trap_loc": "Main Straight before Tamburello",
        "avg_speed_kph": 233, "full_throttle_pct": 72, "downforce": "Medium-High",
        "braking": "Medium-High", "hardest_brake": "Turn 7 Tosa Hairpin (295 → 84 km/h · 5.0G)",
        "tyre_stress": 4, "abrasion": 3, "lateral": 4, "pit_loss_s": 27.8,
        "drs_zones": 1, "gear_shifts": 46, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Tamburello → Villeneuve → Tosa", "desc": "High-speed chicane pair leading into the iconic Tosa hairpin."},
            {"s": 2, "name": "Piratella → Acque Minerali → Variante Alta", "desc": "Uphill climb to 240 km/h Piratella, plunging downhill into Acque Minerali, then steep climb to kerb-heavy Variante Alta."},
            {"s": 3, "name": "Rivazza 1 & 2 → Main Straight", "desc": "Steep downhill braking into double-left Rivazza and long flat-out blast back to Tamburello."},
        ],
        "tech_notes": [
            "Old-school narrow circuit with 32.5 m of dramatic hill-climb elevation and punishing gravel traps.",
            "Second-longest pit-lane time loss in modern F1 (~27.8 s) due to the long pit straight & 80 km/h limit.",
            "Cars must ride aggressive sausage kerbs at Variante Alta without destabilizing floor downforce.",
        ],
        "elev_profile": [0.20, 0.18, 0.25, 0.40, 0.85, 0.92, 0.40, 0.35, 1.00, 0.70, 0.20, 0.15, 0.20],
    },
    "nurburgring": {
        "altitude_m": 616, "elev_change_m": 56.0, "max_grade_pct": 11.0,
        "speed_trap_kph": 322, "speed_trap_loc": "Back Straight before NGK Chicane",
        "avg_speed_kph": 212, "full_throttle_pct": 65, "downforce": "High",
        "braking": "High", "hardest_brake": "Turn 13 NGK Chicane (322 → 80 km/h · 5.3G)",
        "tyre_stress": 4, "abrasion": 3, "lateral": 4, "pit_loss_s": 21.5,
        "drs_zones": 2, "gear_shifts": 50, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Mercedes Arena → Valvoline", "desc": "Tight Turn 1 hairpin into the undulating Mercedes Arena stadium complex."},
            {"s": 2, "name": "Dunlop Hairpin → Schumacher S", "desc": "Steep 56-meter plunge to the Dunlop hairpin followed by the blazing-fast uphill Schumacher S."},
            {"s": 3, "name": "Bit-Kurve → NGK Chicane → Coca-Cola", "desc": "Fast back straight into the kerb-hopping NGK chicane and final sweeping right-hander."},
        ],
        "tech_notes": [
            "Modern GP-Strecke has 56 m elevation swing (historic 22.8 km Nordschleife had over 300 m of elevation change!).",
            "616 m Eifel mountain climate produces cold autumn track temps and sudden rain squalls.",
        ],
        "elev_profile": [0.95, 0.75, 0.55, 0.25, 0.05, 0.20, 0.55, 0.80, 0.90, 1.00, 0.95],
    },
    "hockenheimring": {
        "altitude_m": 103, "elev_change_m": 5.0, "max_grade_pct": 2.0,
        "speed_trap_kph": 334, "speed_trap_loc": "Parabolika before Turn 6 Hairpin",
        "avg_speed_kph": 221, "full_throttle_pct": 67, "downforce": "Medium",
        "braking": "High", "hardest_brake": "Turn 6 Hairpin (334 → 64 km/h · 5.5G)",
        "tyre_stress": 3, "abrasion": 3, "lateral": 3, "pit_loss_s": 19.5,
        "drs_zones": 3, "gear_shifts": 46, "mini_sectors": 19,
        "sectors": [
            {"s": 1, "name": "Nordkurve → Turn 2 Hairpin", "desc": "Fast flat-out Turn 1 entry into heavy braking for Turn 2."},
            {"s": 2, "name": "Parabolika → Turn 6 Hairpin", "desc": "Curved full-throttle Parabolika straight into F1's classic wide overtaking hairpin."},
            {"s": 3, "name": "Motodrom Stadium (Sachskurve)", "desc": "Tight, high-grip stadium amphitheater famous for its ultra-slippery drag-strip runoff in the wet."},
        ],
        "tech_notes": [
            "Flat Rhine Valley terrain (5 m change) but dramatic contrast between low-drag Parabolika and high-downforce Motodrom.",
            "Old pre-2002 forest layout ran 6.8 km at 355+ km/h through dense pine trees.",
        ],
        "elev_profile": [0.3, 0.4, 0.5, 0.4, 0.3, 0.5, 0.6, 0.4, 0.3],
    },
    "sepang": {
        "altitude_m": 25, "elev_change_m": 14.5, "max_grade_pct": 4.2,
        "speed_trap_kph": 334, "speed_trap_loc": "Back Straight before Turn 15",
        "avg_speed_kph": 212, "full_throttle_pct": 67, "downforce": "Medium-High",
        "braking": "High", "hardest_brake": "Turn 15 Hairpin (334 → 72 km/h · 5.3G)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 21.8,
        "drs_zones": 2, "gear_shifts": 50, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–4", "desc": "Wide multi-line Turn 1–2 snail complex launching into a fast downhill straight to Turn 4."},
            {"s": 2, "name": "Turns 5–11 (High-Speed Sweeps)", "desc": "Glorious 250 km/h left-right Turns 5–6 sweepers and tight uphill Turn 9 hairpin."},
            {"s": 3, "name": "Twin Straights & Turn 15", "desc": "Parallel back and pit straights separated by the wide, reverse-cambered Turn 15 hairpin."},
        ],
        "tech_notes": [
            "Extreme tropical heat & monsoon rainstorms made cooling and tyre-change timing legendary.",
            "Wide 16-meter tarmac encourages side-by-side racing through entire corner sequences.",
        ],
        "elev_profile": [0.35, 0.55, 0.25, 0.15, 0.45, 0.80, 1.00, 0.70, 0.40, 0.20, 0.35],
    },
    "istanbul": {
        "altitude_m": 140, "elev_change_m": 46.0, "max_grade_pct": 8.1,
        "speed_trap_kph": 330, "speed_trap_loc": "Back Straight before Turn 12",
        "avg_speed_kph": 227, "full_throttle_pct": 70, "downforce": "High",
        "braking": "Medium", "hardest_brake": "Turn 12 Hairpin (330 → 78 km/h · 5.2G)",
        "tyre_stress": 5, "abrasion": 4, "lateral": 5, "pit_loss_s": 20.8,
        "drs_zones": 2, "gear_shifts": 46, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turkish Corkscrew (T1) → T6", "desc": "Blind plunging downhill Turn 1 left-hander followed by sweeping uphill curves."},
            {"s": 2, "name": "Turn 8 (Quadruple-Apex Diabolica)", "desc": "Iconic 270 km/h four-apex left-hander pulling 5G for over 7 seconds straight."},
            {"s": 3, "name": "Back Straight → Turn 12–14", "desc": "Fast downhill kink into heavy braking at Turn 12 and slow final stadium chicane."},
        ],
        "tech_notes": [
            "46 m of rolling Anatolian hills with anti-clockwise flow and Turn 8's unmatched sustained lateral energy.",
            "Freshly laid oily asphalt in 2020 created famously ice-like wet grip conditions.",
        ],
        "elev_profile": [0.85, 0.30, 0.15, 0.45, 0.75, 1.00, 0.85, 0.55, 0.25, 0.40, 0.70, 0.85],
    },
    "portimao": {
        "altitude_m": 120, "elev_change_m": 49.0, "max_grade_pct": 12.0,
        "speed_trap_kph": 330, "speed_trap_loc": "Main Straight before Turn 1",
        "avg_speed_kph": 216, "full_throttle_pct": 66, "downforce": "Medium-High",
        "braking": "Medium", "hardest_brake": "Turn 5 Hairpin (300 → 75 km/h · 5.0G)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 22.0,
        "drs_zones": 2, "gear_shifts": 48, "mini_sectors": 19,
        "sectors": [
            {"s": 1, "name": "Turns 1–5 (Plunge & Climb)", "desc": "Sweeping downhill Turns 1–3, blind uphill Turn 4, and heavy-braking Turn 5 hairpin."},
            {"s": 2, "name": "Turns 6–11 (Algarve Rollercoaster)", "desc": "Blind crest at Turn 8 plunging down into Turn 10–11 double-right."},
            {"s": 3, "name": "Turns 12–15 (Galp Sweeper)", "desc": "Steep downhill drop into the ultra-fast flat-out Turn 15 onto the pit straight."},
        ],
        "tech_notes": [
            "49 m rollercoaster with 12% downhill drops and 6.2% climbs — drivers frequently lose sight of apexes over crests.",
            "Strong Algarve coastal winds and smooth low-grip asphalt make traction out of Turn 4 & 14 tricky.",
        ],
        "elev_profile": [0.80, 0.45, 0.15, 0.55, 0.90, 1.00, 0.65, 0.35, 0.75, 0.95, 0.30, 0.50, 0.80],
    },
    "mugello": {
        "altitude_m": 292, "elev_change_m": 41.2, "max_grade_pct": 9.5,
        "speed_trap_kph": 333, "speed_trap_loc": "1.14 km Main Straight",
        "avg_speed_kph": 248, "full_throttle_pct": 77, "downforce": "High",
        "braking": "Low", "hardest_brake": "Turn 1 San Donato (333 → 115 km/h · 5.0G)",
        "tyre_stress": 5, "abrasion": 5, "lateral": 5, "pit_loss_s": 22.4,
        "drs_zones": 1, "gear_shifts": 40, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "San Donato → Luco → Materassi", "desc": "Long main straight into sweeping downhill/uphill Tuscan esses."},
            {"s": 2, "name": "Casanova–Savelli → Arrabbiata 1 & 2", "desc": "Breathtaking downhill plunge into Casanova–Savelli followed by flat-out uphill 270 km/h Arrabbiata 1 & 2 (5.4G)."},
            {"s": 3, "name": "Biondetti → Bucine", "desc": "Fast chicane into long sweeping Bucine launching onto the 1.14 km straight."},
        ],
        "tech_notes": [
            "41.2 m of Tuscan valley elevation with almost zero slow corners — pure neck-snapping aero heaven.",
            "Gravel traps hug the track edges, leaving zero room for track-limits abuse.",
        ],
        "elev_profile": [0.30, 0.20, 0.45, 0.70, 0.95, 0.40, 0.15, 0.60, 1.00, 0.85, 0.55, 0.35, 0.30],
    },
    "ricard": {
        "altitude_m": 430, "elev_change_m": 15.0, "max_grade_pct": 3.5,
        "speed_trap_kph": 336, "speed_trap_loc": "Mistral Straight (Before Chicane)",
        "avg_speed_kph": 228, "full_throttle_pct": 72, "downforce": "Medium",
        "braking": "Medium", "hardest_brake": "Turn 8 Mistral Chicane (336 → 92 km/h · 5.2G)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 22.8,
        "drs_zones": 2, "gear_shifts": 44, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "Turns 1–7 (S de la Verrerie)", "desc": "Flowing chicane into sweeping Turn 3–6 complex launching onto Mistral."},
            {"s": 2, "name": "Mistral Straight & Chicane", "desc": "High-speed straight split by the heavy-braking Turn 8–9 chicane."},
            {"s": 3, "name": "Signes → Beausset → Pont", "desc": "Flat-out 310 km/h Signes right-hander into double-apex Beausset and tight final corners."},
        ],
        "tech_notes": [
            "Abrasive blue/red tungsten-asphalt runoff stripes slow stray cars without gravel traps.",
            "Signes (Turn 10) is one of the fastest corners in F1, followed immediately by front-left-punishing Beausset.",
        ],
        "elev_profile": [0.4, 0.5, 0.7, 0.9, 1.0, 0.8, 0.5, 0.3, 0.2, 0.3, 0.4],
    },
    "sochi": {
        "altitude_m": 6, "elev_change_m": 2.0, "max_grade_pct": 1.0,
        "speed_trap_kph": 334, "speed_trap_loc": "Curved Start Straight to Turn 2",
        "avg_speed_kph": 220, "full_throttle_pct": 68, "downforce": "Medium",
        "braking": "High", "hardest_brake": "Turn 2 (334 → 96 km/h · 5.2G)",
        "tyre_stress": 3, "abrasion": 2, "lateral": 3, "pit_loss_s": 23.0,
        "drs_zones": 2, "gear_shifts": 52, "mini_sectors": 20,
        "sectors": [
            {"s": 1, "name": "900m Run → Turn 2 → Turn 3", "desc": "Huge tow off the start into Turn 2, then the 750 m flat-out multi-apex Turn 3 around Medals Plaza."},
            {"s": 2, "name": "Turns 4–12", "desc": "Series of flat 90-degree Olympic Park bends leading onto the curved back straight."},
            {"s": 3, "name": "Turns 13–18", "desc": "Heavy braking at Turn 13 into tight technical walls around the Bolshoy Ice Dome."},
        ],
        "tech_notes": [
            "Virtually dead-flat coastal Olympic Park surface (2 m elevation change) with very low asphalt abrasion.",
            "Starting P2 or P3 often beat pole position due to the massive 900 m slipstream to Turn 2.",
        ],
        "elev_profile": [0.3, 0.35, 0.4, 0.45, 0.4, 0.35, 0.3, 0.35, 0.3],
    },
    "pescara": {
        "altitude_m": 15, "elev_change_m": 185.0, "max_grade_pct": 10.5,
        "speed_trap_kph": 295, "speed_trap_loc": "5.5 km Montesilvano Coast Straight",
        "avg_speed_kph": 154, "full_throttle_pct": 60, "downforce": "1950s Zero-Aero",
        "braking": "Extreme", "hardest_brake": "Cappelle sul Tavo Hairpins (280 → 50 km/h)",
        "tyre_stress": 5, "abrasion": 5, "lateral": 4, "pit_loss_s": 35.0,
        "drs_zones": 0, "gear_shifts": 90, "mini_sectors": 24,
        "sectors": [
            {"s": 1, "name": "Pescara → Spoltore Mountain Climb", "desc": "Steep 185-meter climb up narrow, cobblestone-edged hillside village roads."},
            {"s": 2, "name": "Cappelle sul Tavo → Montesilvano", "desc": "Relentless mountain switchbacks plunging back down toward the Adriatic coast."},
            {"s": 3, "name": "5.5 km Adriatic Coast Straight", "desc": "Unbroken 5.5 km flat-out blast back into Pescara broken only by a temporary straw-bale chicane."},
        ],
        "tech_notes": [
            "Longest circuit in F1 World Championship history (25.579 km) with 185 m of mountain-to-sea elevation change.",
            "Required nearly 10 minutes per lap in 1957 machinery.",
        ],
        "elev_profile": [0.05, 0.35, 0.78, 1.00, 0.88, 0.62, 0.30, 0.08, 0.04, 0.03, 0.05],
    },
    "watkins_glen": {
        "altitude_m": 450, "elev_change_m": 43.0, "max_grade_pct": 8.0,
        "speed_trap_kph": 305, "speed_trap_loc": "Back Straight into Inner Loop",
        "avg_speed_kph": 208, "full_throttle_pct": 72, "downforce": "Medium",
        "braking": "Medium", "hardest_brake": "Turn 1 The Ninety (290 → 105 km/h)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 22.0,
        "drs_zones": 0, "gear_shifts": 38, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "The Ninety → Uphill Esses", "desc": "Fast right-hander launching into a breathtaking 43 m flat-out climb through the Armco-lined Esses."},
            {"s": 2, "name": "Back Straight → The Boot", "desc": "Plunging downhill descent into the sweeping Toe, Heel, and Lace corners of the 1971 Boot extension."},
            {"s": 3, "name": "Turns 9–11", "desc": "Fast sweeping uphill return through the final two right-handers onto the pit straight."},
        ],
        "tech_notes": [
            "Classic high-speed Finger Lakes rollercoaster with 43 m of elevation change and iconic blue Armco barriers.",
        ],
        "elev_profile": [0.40, 0.35, 0.70, 1.00, 0.90, 0.45, 0.10, 0.15, 0.35, 0.60, 0.40],
    },
    "kyalami": {
        "altitude_m": 1540, "elev_change_m": 42.0, "max_grade_pct": 9.0,
        "speed_trap_kph": 325, "speed_trap_loc": "Main Straight (High Altitude)",
        "avg_speed_kph": 198, "full_throttle_pct": 65, "downforce": "High",
        "braking": "Medium-High", "hardest_brake": "Turn 1 Crowthorne (320 → 95 km/h)",
        "tyre_stress": 4, "abrasion": 4, "lateral": 4, "pit_loss_s": 21.0,
        "drs_zones": 0, "gear_shifts": 44, "mini_sectors": 18,
        "sectors": [
            {"s": 1, "name": "Crowthorne → The Esses", "desc": "Steep downhill braking into Turn 1 followed by fast sweeping Esses."},
            {"s": 2, "name": "Sunset → The Mineshaft", "desc": "Dramatic blind drop through The Mineshaft — one of motorsport's most thrilling elevation plunges."},
            {"s": 3, "name": "Crocodiles → Pit Climb", "desc": "Uphill traction section climbing 42 meters back to the start/finish plateau."},
        ],
        "tech_notes": [
            "At 1,540 m Johannesburg plateau elevation, thin air (~16% lower density) gave early 1980s turbo cars a huge advantage.",
        ],
        "elev_profile": [0.95, 0.65, 0.45, 0.35, 0.10, 0.05, 0.30, 0.60, 0.85, 0.95],
    },
}

# Elevation presets by track archetype for historic tracks without custom entries
ARCHETYPE_ELEV = {
    "mountain": (420, 68.0, 9.5, [0.3, 0.65, 0.95, 1.0, 0.7, 0.35, 0.15, 0.45, 0.8, 0.5, 0.3]),
    "hilly":    (180, 32.0, 6.5, [0.4, 0.25, 0.55, 0.9, 1.0, 0.65, 0.3, 0.15, 0.45, 0.6, 0.4]),
    "street":   (25,  11.0, 3.8, [0.3, 0.4, 0.65, 0.8, 0.55, 0.3, 0.2, 0.35, 0.5, 0.3]),
    "flat":     (40,  5.5,  2.0, [0.3, 0.35, 0.5, 0.6, 0.45, 0.3, 0.25, 0.4, 0.3]),
}

HISTORIC_ARCHETYPE = {
    "charade": "mountain", "montjuic": "mountain", "tremblant": "mountain", "essarts": "mountain",
    "brands_hatch": "hilly", "dijon": "hilly", "donington": "hilly", "mosport": "hilly",
    "jarama": "hilly", "estoril": "hilly", "fuji": "hilly", "bremgarten": "hilly",
    "monsanto": "hilly", "riverside": "hilly", "jerez": "hilly", "okayama": "hilly",
    "buddh": "hilly", "magny_cours": "hilly", "zolder": "hilly", "reims": "hilly",
    "adelaide": "street", "boavista": "street", "dallas": "street", "detroit": "street",
    "las_vegas": "street", "long_beach": "street", "pedralbes": "street", "phoenix": "street",
    "valencia": "street", "ain-diab": "street",
}


def get_circuit_tech(cid: str, wiki: dict) -> dict:
    """Return full technical engineering, elevation, sector, and speed trap dict for any circuit."""
    if cid in CIRCUIT_TECH_DETAILED:
        return CIRCUIT_TECH_DETAILED[cid]

    arch = HISTORIC_ARCHETYPE.get(cid, "flat")
    alt, elev_d, grade, profile = ARCHETYPE_ELEV[arch]
    length = wiki["length_km"]
    turns = wiki["turns"]
    ctype = wiki["type"]
    is_street = "street" in ctype.lower()
    is_road = "road" in ctype.lower() or "autobahn" in ctype.lower()

    # Estimate historically grounded speed trap & avg speed from length/turns/type
    if is_road or length > 7.0:
        trap = 315 if wiki["opened"] >= 1960 else 285
        avg = 210 if length > 7.5 else 192
        ft = 74
        df = "Low (Classic Slipstream)"
        braking = "Medium-High"
    elif is_street:
        trap = 295
        avg = 168
        ft = 54
        df = "High (Street Spec)"
        braking = "High"
    else:
        trap = 318
        avg = 202
        ft = 65
        df = "Medium"
        braking = "Medium-High"

    corners = wiki.get("signature_corners") or ["Main Straight", "Technical Infield", "Final Complex"]
    c1 = corners[0]
    c2 = corners[min(1, len(corners) - 1)]
    c3 = corners[-1]

    return {
        "altitude_m": alt,
        "elev_change_m": elev_d,
        "max_grade_pct": grade,
        "speed_trap_kph": trap,
        "speed_trap_loc": "Main Straight Braking Approach",
        "avg_speed_kph": avg,
        "full_throttle_pct": ft,
        "downforce": df,
        "braking": braking,
        "hardest_brake": f"Turn 1 Braking Zone ({trap} → 85 km/h)",
        "tyre_stress": 4 if arch in ("mountain", "hilly") else 3,
        "abrasion": 3,
        "lateral": 4 if not is_street else 2,
        "pit_loss_s": 22.0,
        "drs_zones": 0 if wiki["status"] == "historic" else 2,
        "gear_shifts": max(24, min(68, turns * 3)),
        "mini_sectors": max(15, min(24, turns + 6)),
        "sectors": [
            {"s": 1, "name": f"Opening Sector ({c1})", "desc": f"Launch off the grid into {c1} and the opening speed sequence."},
            {"s": 2, "name": f"Mid-Lap ({c2})", "desc": f"Technical mid-lap flow through {c2} testing aerodynamic and mechanical balance."},
            {"s": 3, "name": f"Final Sector ({c3})", "desc": f"Decisive final sequence through {c3} setting up the run to the chequered flag."},
        ],
        "tech_notes": [
            f"{ctype} configuration ({length:.3f} km, {turns} turns, {wiki['direction']}) with ~{elev_d:.1f} m of vertical elevation range.",
            f"Historically demanded {df.lower()} setup with {ft}% full-throttle duty cycle.",
        ],
        "elev_profile": profile,
    }
