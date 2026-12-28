# F1 Battle Radar engineering glossary

[Knowledge Hub](https://f1predict.vafa.one/glossary/)

These educational summaries include approximate examples. Rules and penalties vary by season.

## Undercut (Pit Strategy)

Pitting 1–2 laps BEFORE the car ahead to exploit fresh-tyre grip on an out-lap and jump them when they pit later. Most effective on high-degradation tracks like Bahrain, Barcelona, and Hungaroring.

Typical gain: 1.5–2.5s on a single out-lap.

[Explore](https://f1predict.vafa.one/telemetry/?session=202501)

## Overcut (Pit Strategy)

Staying out in clean air AFTER a rival pits, pushing on warmed-up tyres while the rival struggles with tyre warm-up or traffic. Classic weapon at Monaco, Imola, and street circuits.

Works best when tyre warm-up is slow and track position is king.

[Explore](https://f1predict.vafa.one/telemetry/?session=202508)

## Tyre Cliff (Tyre Physics)

The sudden, non-linear drop in lap time (often +1.0 to +2.5s/lap within 2 laps) once tread rubber wears down to the carcass or thermal degradation spikes.

Detected live in F1 Battle Radar's Tyre Deg & Cliff widget.

[Explore](https://f1predict.vafa.one/telemetry/)

## Safety Car Free-Stop Delta (Race Strategy)

Under a Safety Car or VSC, cars on track drive ~40% slower while pit-lane speed stays fixed (80 km/h), cutting effective pit loss by ~40–50% (e.g. from 22s down to ~12s).

Pitting under SC/VSC is often worth 8–11 seconds of free race time.

[Explore](https://f1predict.vafa.one/telemetry/?session=202122&lap=53)

## Double Stack Pit Stop (Pit Strategy)

Bringing both teammates into the pit box on the exact same lap (usually under SC). Requires a 3–5s gap between teammates so the second car doesn't queue.

Mercedes & Red Bull execute double stacks in under 5.5s combined.

[Explore](https://f1predict.vafa.one/games/?game=pitstop)

## Graining vs Blistering (Tyre Physics)

Graining occurs when a cold tyre slides across the track, tearing surface rubber into little balls. Blistering occurs when the internal carcass overheats, causing pockets of rubber to burst outward.

Graining can clear up; blistering permanently damages the tyre.

[Explore](https://f1predict.vafa.one/circuits/silverstone/)

## MGU-K Superclipping (Power Unit)

Happens at the end of long straights when the MGU-K hits its per-lap electrical deployment limit (or switches to harvesting while the driver is still at 100% throttle), causing a sudden speed plateau or drop.

Major performance factor under 2026/27 50% electric power unit rules.

[Explore](https://f1predict.vafa.one/telemetry/)

## 2026/27 Active Aerodynamics (X-Mode & Z-Mode) (2026/27 Regs)

Moveable front and rear wings that switch between high-downforce Z-Mode (corners) and low-drag X-Mode (straights) to reduce drag and save electrical energy on long straights.

Replaces traditional DRS as the standard straight-line efficiency tool.

[Explore](https://f1predict.vafa.one/calendar/)

## Manual Override Mode (MOM) (2026/27 Regs)

The overtaking boost replacing DRS from 2026: when within 1 second of the car ahead, the trailing driver gets extra MGU-K electrical deployment up to 337 km/h while the leading car's electrical power tapers off after 290 km/h.

Delivers up to +350 kW extra electrical push for overtaking.

[Explore](https://f1predict.vafa.one/telemetry/)

## Dirty Air & Aero Wake (Aerodynamics)

Turbulent, lower-energy airflow trailing behind a Formula 1 car that reduces front downforce on the chasing car by 15–35%, causing understeer and accelerated front-tyre overheating.

Why closing from 1.0s to 0.4s is the hardest part of an overtake.

[Explore](https://f1predict.vafa.one/circuits/hungaroring/)

## Ground Effect & Venturi Tunnels (Aerodynamics)

Underfloor sculpted tunnels accelerate air beneath the car, creating a low-pressure zone (Bernoulli principle) that sucks the car to the asphalt with far less drag than top-surface wings.

Generates over 60% of a modern F1 car's total downforce.

[Explore](https://f1predict.vafa.one/constructors/red-bull/)

## Porpoising & Bouncing (Aerodynamics)

Violent vertical oscillation at high speed when ground-effect downforce pulls the floor too close to the asphalt, stalling the airflow, popping the car back up, and repeating at 4–6 Hz.

Solved via floor-edge stiffening, ride-height tuning, and FIA TD039.

[Explore](https://f1predict.vafa.one/constructors/mercedes/)

## Slipstream (Tow) (Aerodynamics)

Tucking directly behind a car on a long straight to ride its low-pressure wake, reducing aerodynamic drag and gaining +10 to +18 km/h of closing speed before the braking zone.

Crucial at Monza, Baku, Spa (Kemmel Straight), and Mexico City.

[Explore](https://f1predict.vafa.one/circuits/monza/)

## DRS Train (Race Dynamics)

A chain of 3+ cars each within 1.0s of the car ahead — because every driver gets DRS/boost simultaneously, the speed advantage cancels out and overtakes stall.

Often broken only by an aggressive undercut or tyre offset.

[Explore](https://f1predict.vafa.one/circuits/imola/)

## Outwash vs Inwash (Aerodynamics)

Outwash pushes turbulent front-tyre wake outward away from the floor and sidepods; inwash directs airflow inward toward the coke-bottle region and beam wing.

Front wing endplates and floor fences are tuned to manage tyre wake.

[Explore](https://f1predict.vafa.one/constructors/ferrari/)

## Brake Migration (BMIG) & Brake Balance (BBAL) (Car Setup)

BBAL sets the static front/rear hydraulic brake split (e.g. 56% front); Brake Migration dynamically shifts balance forward under peak braking and rearward as pedal pressure releases into the apex.

Drivers adjust BBAL corner-by-corner on the steering wheel.

[Explore](https://f1predict.vafa.one/circuits/baku/)

## Lift and Coast (LiCo) (Race Management)

Lifting off the throttle 50–150m before the normal braking point and coasting into the corner to save fuel, harvest battery energy, or cool brakes/PU temperatures.

Saves up to 0.15 kg of fuel per lap with minimal lap-time loss.

[Explore](https://f1predict.vafa.one/circuits/red-bull-ring/)

## Fuel Load Effect (Physics)

Every 10 kg of fuel costs roughly 0.30–0.35 seconds per lap. Starting a race with ~105 kg of fuel makes Lap 1 cars ~3.2 seconds slower than on low fuel at the finish.

Explains why fastest laps almost always happen in the final 5 laps.

[Explore](https://f1predict.vafa.one/records/)

## Parc Fermé (FIA Regulations)

Strict lock-down period starting from Qualifying where teams cannot change major mechanical/aero setup parameters (suspension, gear ratios, wing specs) without starting from the pit lane.

Sprint weekends open a brief Parc Fermé window between Sprint & GP Quali.

[Explore](https://f1predict.vafa.one/races/)

## Track Limits & 5-Second Penalty (FIA Regulations)

All four tyres crossing the white track-edge line counts as a strike. 3 strikes = Black & White warning flag; 4th strike = 5-second time penalty (plus lap deletion in Qualifying).

Strictly policed at Austria (Red Bull Ring), Lusail, and Austin.

[Explore](https://f1predict.vafa.one/circuits/red-bull-ring/)

## 107% Qualifying Rule (FIA Regulations)

Any driver whose Q1 lap time exceeds 107% of the fastest Q1 time fails to qualify unless FIA stewards grant permission based on free-practice pace.

Protects safety by keeping dangerously slow cars off the race grid.

[Explore](https://f1predict.vafa.one/races/)

## Speed Trap & Mini-Sectors (Timing)

Tracks are split into 3 FIA Sectors and ~20–25 Mini-Sectors (purple = overall fastest, green = personal best, yellow = slower). The Speed Trap measures peak km/h before the heaviest braking zone.

Explore exact FIA sectors & speed traps on all 78 3D Circuit pages.

[Explore](https://f1predict.vafa.one/circuits/)

## 🟢 Green Flag (FIA Flag)

Track is completely clear. Shown at the start of practice/qualifying, after a yellow-flag hazard zone ends, and when the Safety Car or VSC withdraws so full racing and overtaking resume.

Overtaking is permitted again immediately after passing the green flag.

[Explore](https://f1predict.vafa.one/telemetry/)

## 🟡 Single Yellow Flag (FIA Flag)

Hazard beside or partly on the track ahead (e.g. spun car or debris). Drivers MUST visibly reduce speed, refrain from overtaking, and be ready to change direction.

Failing to lift in a yellow zone triggers a grid or time penalty.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## 🟡🟡 Double Waved Yellow Flag (FIA Flag)

Major hazard wholly or partly blocking the track, or marshals working on track. Drivers MUST significantly reduce speed, NO overtaking, and be prepared to stop immediately.

Ignoring Double Yellows carries a severe 10s Stop/Go + 3 penalty points.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## 🔴 Red Flag (FIA Flag)

Session or Grand Prix immediately suspended due to a major crash, barrier damage, or extreme weather. Cars return slowly to the pit lane — teams are allowed a FREE tyre change and like-for-like front wing repair!

Can turn a race upside down by giving everyone a free pit stop.

[Explore](https://f1predict.vafa.one/games/?game=strategy)

## 🔵 Blue Flag (FIA Flag)

Shown to a slower car about to be lapped by a faster leader. The lapped driver must yield cleanly within 3 consecutive marshalling sectors to avoid impeding the leader.

Ignoring repeated Blue Flags earns a 5-second time penalty.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## ⚪ White Flag (FIA Flag)

Warns drivers that a much slower-moving vehicle (a crippled F1 car limping back to the pits, or an FIA medical/recovery vehicle) is on the track ahead.

Unlike IndyCar/NASCAR, in F1 White Flag does NOT mean final lap!

[Explore](https://f1predict.vafa.one/races/)

## 🟡🔴 Yellow & Red Striped Flag (FIA Flag)

Slippery surface ahead! Warns drivers of sudden grip loss caused by oil, coolant, gravel, debris, or a localized rain shower in that sector.

Common after engine blowups or cars dragging gravel onto the apex.

[Explore](https://f1predict.vafa.one/circuits/spa/)

## ⬛⬜ Black & White Flag (FIA Flag)

The 'yellow card' of Formula 1 — official final warning for unsportsmanlike conduct (weaving on straights, forcing a rival off) or reaching 3 Track Limits strikes.

One more infraction after the Black & White flag = automatic penalty.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## ⬛🟠 Black & Orange ('Meatball') Flag (FIA Flag)

Shown with a driver's car number when mechanical damage (dangling front wing, loose bodywork, fluid leak) poses a safety hazard. Driver MUST pit within 3 laps for repairs.

Ignoring the Meatball Flag leads to immediate disqualification.

[Explore](https://f1predict.vafa.one/games/?game=strategy)

## ⬛ Black Flag (FIA Flag)

Immediate Disqualification! Shown with a driver's race number for extreme rule breaches or ignoring steward orders — driver must return to the pit lane and retire immediately.

Rare in modern F1 (last notable race examples include 2007 Canada & 2024 Brazil).

[Explore](https://f1predict.vafa.one/records/)

## 🏁 Chequered Flag (FIA Flag)

Signals the official end of Practice, Qualifying, Sprint, or the Grand Prix. Drivers complete a cool-down lap and return to Parc Fermé for FIA scrutineering.

Once waved, positions are classified on the lap the leader crossed the line.

[Explore](https://f1predict.vafa.one/races/)

## 5-Second Time Penalty (FIA Penalty)

The most common in-race penalty (e.g. 4th track-limits strike, unsafe release, leaving track & gaining advantage, pit-exit white line). Must be served stationary at the next pit stop before mechanics touch the car, or added to total race time.

Touching the car 0.1s early while serving 5s triggers an extra 10s penalty!

[Explore](https://f1predict.vafa.one/games/?game=steward)

## 10-Second Time Penalty (FIA Penalty)

Standard FIA penalty for causing a collision, forcing another driver off track, moving under braking, or failing to serve a 5-second penalty correctly. Served at the next stop or added post-race.

Usually accompanied by 2 FIA Super Licence penalty points.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## Drive-Through Penalty (FIA Penalty)

Driver must enter the pit lane within 3 laps at the 80 km/h speed limit and drive straight through without stopping at their pit box — costing ~20–24 seconds of race time.

Cannot be served while the Safety Car or VSC is deployed.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## 10-Second Stop/Go Penalty (FIA Penalty)

The harshest in-race time penalty (~30–35s lost). Driver must pit within 3 laps, stop in their box for 10 full seconds with ZERO work allowed on the car, then rejoin.

Awarded for serious safety breaches like entering a closed pit lane or ignoring Double Yellows.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## Grid Place Penalties (3, 5, 10 & Back of Grid) (FIA Penalty)

Drops a driver down Sunday's starting grid for qualifying impeding (3 places), exceeding seasonal Power Unit / gearbox allocations (10 places first extra, 5 places thereafter), or carrying over an unserved penalty.

Exceeding 15+ total grid penalty places automatically sends you to the back of the grid.

[Explore](https://f1predict.vafa.one/races/)

## Pit-Lane Start Penalty (FIA Penalty)

Forced to start the Grand Prix from the pit lane after the entire grid passes Turn 1. Triggered by breaking Parc Fermé rules (changing suspension, wing specs, or PU components after Qualifying).

Teams often take a pit-lane start from P18–P20 to bolt on a brand-new engine & setup.

[Explore](https://f1predict.vafa.one/races/)

## FIA Super Licence Penalty Points & Race Ban (FIA Penalty)

Stewards attach 1 to 3 penalty points to driving offences. Points expire after 12 months — accumulating 12 points in any rolling 12-month window triggers an automatic 1-race ban!

Kevin Magnussen became the first F1 driver banned under the 12-point rule (Baku 2024).

[Explore](https://f1predict.vafa.one/drivers/kevin-magnussen/)

## Reprimands (5-Strike Grid Drop) (FIA Penalty)

Formal steward warning for minor infractions (practice impeding, weighbridge errors, non-driving protocol breaches). Receiving 5 reprimands in one season (at least 4 driving) triggers a 10-place grid drop.

Tracked across the entire championship season from Round 1 to Finale.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## Disqualification (DSQ) (FIA Penalty)

Complete removal from session or race results (0 points). Strict liability for technical breaches: underweight car, <1.0L fuel sample, excessive plank wear (>1mm), illegal DRS slot gap, or failing to use 2 dry tyre compounds.

Technical rules allow zero excuses — even a 0.2mm accidental breach equals DSQ.

[Explore](https://f1predict.vafa.one/games/?game=steward)

## Track Limits Deletion & Strike System (FIA Penalty)

All four wheels crossing completely outside the white track-edge line. In Practice/Qualifying: lap time deleted immediately. In the Race: Strikes 1–2 noted, Strike 3 = Black & White flag, Strike 4 = 5s penalty, Strike 5 = 10s penalty.

Heavily policed via optical loop sensors at Austria, Qatar, and COTA.

[Explore](https://f1predict.vafa.one/circuits/red-bull-ring/)

## Cost Cap & Sporting Fines (FIA Penalty)

Financial or wind-tunnel penalties for teams breaching the annual FIA Formula 1 Cost Cap, plus instant cash fines for pit-lane speeding in Free Practice (€100 per km/h over limit, capped at €1,000).

Red Bull received a $7M fine & 10% aero testing reduction for the 2021 minor cost-cap breach.

[Explore](https://f1predict.vafa.one/constructors/)
