"""Curated datasets for 6 new F1 Paddock Games:
- Famous Team Radio Quiz (30 iconic F1 quotes)
- FIA Steward Verdict (20 realistic racing incident cases)
- Guess That Real F1 Engine (12 real MP3 audio clips)
- F1 Connections 4x4 (8 full puzzle boards = 32 categories)
"""

RADIO_QUOTES = [
    {"q": "Leave me alone, I know what I'm doing!", "who": "Kimi Räikkönen", "ctx": "2012 Abu Dhabi GP (Lotus)", "opts": ["Kimi Räikkönen", "Fernando Alonso", "Max Verstappen", "Sebastian Vettel"]},
    {"q": "Multi 21, Seb! Yeah, Multi 21!", "who": "Mark Webber", "ctx": "2013 Malaysian GP (Red Bull)", "opts": ["Mark Webber", "Daniel Ricciardo", "David Coulthard", "Christian Horner"]},
    {"q": "GP2 engine! GP2! Aargh!", "who": "Fernando Alonso", "ctx": "2015 Japanese GP (McLaren-Honda)", "opts": ["Fernando Alonso", "Jenson Button", "Lando Norris", "Carlos Sainz"]},
    {"q": "Bono, my tyres are gone!", "who": "Lewis Hamilton", "ctx": "Classic Mercedes Radio (before setting a fastest lap!)", "opts": ["Lewis Hamilton", "Valtteri Bottas", "George Russell", "Nico Rosberg"]},
    {"q": "I am stupid. I am stupid. I switch off everything.", "who": "Charles Leclerc", "ctx": "2019 Azerbaijan GP Qualifying (Ferrari)", "opts": ["Charles Leclerc", "Carlos Sainz", "Sebastian Vettel", "Lando Norris"]},
    {"q": "Simply lovely!", "who": "Max Verstappen", "ctx": "Signature victory radio (Red Bull Racing)", "opts": ["Max Verstappen", "Lando Norris", "Oscar Piastri", "Daniel Ricciardo"]},
    {"q": "Smooth operator! Smooooth operator!", "who": "Carlos Sainz", "ctx": "2019 British / Brazilian GP (McLaren & Ferrari)", "opts": ["Carlos Sainz", "Charles Leclerc", "Sergio Pérez", "Fernando Alonso"]},
    {"q": "No Michael, no, no, Michael! That was so not right!", "who": "Toto Wolff", "ctx": "2021 Abu Dhabi GP Final Lap (Mercedes)", "opts": ["Toto Wolff", "Christian Horner", "Mattia Binotto", "Fred Vasseur"]},
    {"q": "To whom it may concern, f*** you!", "who": "Valtteri Bottas", "ctx": "2019 Australian GP Victory (Mercedes)", "opts": ["Valtteri Bottas", "Kevin Magnussen", "Kimi Räikkönen", "Max Verstappen"]},
    {"q": "Fernando is faster than you. Can you confirm you understood that message?", "who": "Rob Smedley", "ctx": "2010 German GP (to Felipe Massa at Ferrari)", "opts": ["Rob Smedley", "Peter Bonnington", "Gianpiero Lambiase", "Andrea Stella"]},
    {"q": "Suck my balls, mate!", "who": "Kevin Magnussen", "ctx": "2017 Hungarian GP (to Nico Hülkenberg)", "opts": ["Kevin Magnussen", "Romain Grosjean", "Guenther Steiner", "Yuki Tsunoda"]},
    {"q": "All the time you have to leave a space!", "who": "Fernando Alonso", "ctx": "2012 Bahrain GP (Ferrari)", "opts": ["Fernando Alonso", "Sebastian Vettel", "Lewis Hamilton", "Nico Rosberg"]},
    {"q": "Is that Glock?! Is that Glock going slowly?!", "who": "Martin Brundle", "ctx": "2008 Brazilian GP Final Corner (ITV Commentary)", "opts": ["Martin Brundle", "David Croft", "Murray Walker", "James Allen"]},
    {"q": "Gloves and steering wheel! Hey! Steering wheel! Somebody tell him to give it to me!", "who": "Kimi Räikkönen", "ctx": "2017 Azerbaijan GP Red Flag (Ferrari)", "opts": ["Kimi Räikkönen", "Sebastian Vettel", "Daniel Ricciardo", "Romain Grosjean"]},
    {"q": "Karma!", "who": "Fernando Alonso", "ctx": "2017 Italian GP (after Jolyon Palmer retired)", "opts": ["Fernando Alonso", "Max Verstappen", "Esteban Ocon", "Pierre Gasly"]},
    {"q": "Box now, box! Stay out! Stay out! IN IN IN IN IN!", "who": "Peter Bonnington / Mercedes", "ctx": "2018 German GP (Lewis Hamilton pit-entry chaos)", "opts": ["Peter Bonnington / Mercedes", "Ferrari Pit Wall", "Gianpiero Lambiase", "Will Joseph"]},
    {"q": "Stop inventing! Stop inventing!", "who": "Carlos Sainz", "ctx": "2022 British GP (refusing Ferrari's 10-car-length order)", "opts": ["Carlos Sainz", "Charles Leclerc", "Fernando Alonso", "George Russell"]},
    {"q": "Du bist Weltmeister! You are the World Champion!", "who": "Christian Horner", "ctx": "2010 Abu Dhabi GP (to Sebastian Vettel)", "opts": ["Christian Horner", "Helmut Marko", "Toto Wolff", "Ross Brawn"]},
    {"q": "We are checking...", "who": "Ferrari Pit Wall", "ctx": "Iconic Scuderia Ferrari race engineer response", "opts": ["Ferrari Pit Wall", "McLaren Pit Wall", "Haas Pit Wall", "Alpine Pit Wall"]},
    {"q": "I think Ericsson hit us!", "who": "Romain Grosjean (Engineer)", "ctx": "2018 Azerbaijan GP (behind the Safety Car!)", "opts": ["Romain Grosjean (Engineer)", "Kevin Magnussen", "Lance Stroll", "Pastor Maldonado"]},
    {"q": "No, Kimi, you will not have the drink.", "who": "Ferrari Race Engineer", "ctx": "2018 Hungarian GP (to Kimi Räikkönen)", "opts": ["Ferrari Race Engineer", "Lotus Race Engineer", "McLaren Race Engineer", "Sauber Race Engineer"]},
    {"q": "He fok-smashed my door!", "who": "Guenther Steiner", "ctx": "2019 British GP (Haas Drive to Survive)", "opts": ["Guenther Steiner", "Toto Wolff", "Otmar Szafnauer", "Franz Tost"]},
    {"q": "Mein Gott muss das sein! So ein Bockmist aber auch!", "who": "Sebastian Vettel", "ctx": "2019 Brazilian GP (after Ferrari teammate clash)", "opts": ["Sebastian Vettel", "Nico Rosberg", "Michael Schumacher", "Mick Schumacher"]},
    {"q": "Plan E? What is Plan E? Explode?", "who": "Charles Leclerc", "ctx": "Ferrari Alphabet Strategy Radio", "opts": ["Charles Leclerc", "Carlos Sainz", "Sebastian Vettel", "Lewis Hamilton"]},
    {"q": "It's Friday then... it's Saturday, Sunday, what?!", "who": "Lando Norris", "ctx": "Iconic McLaren paddock sing-along", "opts": ["Lando Norris", "Daniel Ricciardo", "Oscar Piastri", "Alex Albon"]},
    {"q": "For what?! FOR WHAT?!", "who": "Kimi Räikkönen", "ctx": "2020 Russian GP (hearing he got a 5-second penalty)", "opts": ["Kimi Räikkönen", "Max Verstappen", "Yuki Tsunoda", "Fernando Alonso"]},
    {"q": "I'm hanging here like a cow!", "who": "Nico Hülkenberg", "ctx": "2018 Abu Dhabi GP (upside down against the barrier)", "opts": ["Nico Hülkenberg", "Romain Grosjean", "Sergio Pérez", "Lance Stroll"]},
    {"q": "Honestly, what are we doing here? Racing or ping pong?", "who": "Sebastian Vettel", "ctx": "2016 Russian GP (after Daniil Kvyat hit him twice)", "opts": ["Sebastian Vettel", "Fernando Alonso", "Max Verstappen", "Lewis Hamilton"]},
    {"q": "Get in there, Lewis!", "who": "Peter Bonnington (Bono)", "ctx": "Signature Mercedes victory call", "opts": ["Peter Bonnington (Bono)", "Toto Wolff", "Gianpiero Lambiase", "Will Joseph"]},
    {"q": "Not bad for a number two driver!", "who": "Mark Webber", "ctx": "2010 British GP Victory (Red Bull)", "opts": ["Mark Webber", "Rubens Barrichello", "Valtteri Bottas", "Sergio Pérez"]},
    {"q": "Bwoah, it's the same for everyone.", "who": "Kimi Räikkönen", "ctx": "Signature Kimi Räikkönen interview & radio", "opts": ["Kimi Räikkönen", "Valtteri Bottas", "Mika Häkkinen", "Max Verstappen"]},
    {"q": "Is the race over? Yes, you won!", "who": "Max Verstappen & GP", "ctx": "2022 Japanese GP Championship Confusion", "opts": ["Max Verstappen & GP", "Charles Leclerc", "Lando Norris", "Lewis Hamilton"]},
    {"q": "I've got damage! No, wait, I'm fine!", "who": "Lando Norris", "ctx": "McLaren race radio", "opts": ["Lando Norris", "Oscar Piastri", "Daniel Ricciardo", "Carlos Sainz"]},
    {"q": "Valtteri, it's James...", "who": "James Vowles", "ctx": "2018 Russian GP (Mercedes team order to Bottas)", "opts": ["James Vowles", "Toto Wolff", "Peter Bonnington", "Andrew Shovlin"]},
    {"q": "I'm moving up and down, side to side, like a rollercoaster!", "who": "Lando Norris", "ctx": "2020 Austrian GP celebration radio", "opts": ["Lando Norris", "Daniel Ricciardo", "Alex Albon", "George Russell"]},
    {"q": "Yes boys! Come on! What a win!", "who": "Daniel Ricciardo", "ctx": "2021 Italian GP Victory (McLaren 1-2 at Monza)", "opts": ["Daniel Ricciardo", "Lando Norris", "Max Verstappen", "Pierre Gasly"]},
    {"q": "Oh my God! What did we just do?!", "who": "Pierre Gasly", "ctx": "2020 Italian GP Maiden Victory (AlphaTauri)", "opts": ["Pierre Gasly", "Esteban Ocon", "Sergio Pérez", "Carlos Sainz"]},
    {"q": "Let's go!! First win in Formula 1!!", "who": "Oscar Piastri", "ctx": "2024 Hungarian GP Maiden Victory (McLaren)", "opts": ["Oscar Piastri", "Lando Norris", "George Russell", "Kimi Antonelli"]},
    {"q": "Blue flags! Honestly, what is he doing?!", "who": "Sebastian Vettel", "ctx": "Classic Sebastian Vettel lapping traffic radio", "opts": ["Sebastian Vettel", "Fernando Alonso", "Max Verstappen", "Lewis Hamilton"]},
    {"q": "Mein seat is full of water! Must be the water.", "who": "Charles Leclerc & Ferrari", "ctx": "2025 Australian GP (Ferrari instant classic radio)", "opts": ["Charles Leclerc & Ferrari", "Lewis Hamilton", "Carlos Sainz", "Lando Norris"]},
    {"q": "Yabba Dabba Doo!!", "who": "Jenson Button", "ctx": "2009 World Championship Victory (Brawn GP)", "opts": ["Jenson Button", "Lewis Hamilton", "Rubens Barrichello", "Damon Hill"]},
    {"q": "Ring-a-ding-ding-ding-ding!", "who": "Sebastian Vettel", "ctx": "Red Bull V8 victory celebration radio", "opts": ["Sebastian Vettel", "Mark Webber", "Daniel Ricciardo", "Max Verstappen"]},
    {"q": "I have no power! No power!", "who": "Charles Leclerc", "ctx": "2019 Bahrain GP (losing maiden win from P1)", "opts": ["Charles Leclerc", "Carlos Sainz", "Max Verstappen", "Lando Norris"]},
    {"q": "Copy, we are looking into it.", "who": "Ferrari Race Engineer", "ctx": "Classic Scuderia Ferrari telemetry radio", "opts": ["Ferrari Race Engineer", "Red Bull Race Engineer", "Mercedes Race Engineer", "Williams Race Engineer"]},
]

STEWARD_CASES = [
    {
        "title": "Lap 1 · Turn 1 · Three-Wide Squeeze With Light Wheel Contact",
        "ctx": "Car A (inside) and Car B (middle) touch wheels slightly at Turn 1 on Lap 1. Both continue cleanly with no damage or positions lost.",
        "opts": ["✅ No Further Action (Lap 1 Racing Incident)", "⏱️ 10-Second Stop/Go Penalty", "⬛ Black Flag Disqualification"],
        "why": "Stewards apply leniency on Lap 1 Turn 1 when cars are bunched up and no driver is predominantly to blame."
    },
    {
        "title": "Lap 28 · Monza Chicane · Cutting Track & Keeping the Position",
        "ctx": "Car A brakes too late, cuts across the Turn 1–2 escape road, rejoins ahead of Car B, and refuses to give the place back.",
        "opts": ["⏱️ 5-Second Time Penalty (Leaving Track & Gaining Advantage)", "✅ No Further Action", "🏁 3-Place Grid Drop Next Race Only"],
        "why": "Leaving the track and gaining a lasting advantage without returning the position carries a standard 5-second (or 10s) time penalty."
    },
    {
        "title": "Lap 32 · Pit Lane · Unsafe Release Into Fast Lane",
        "ctx": "Team releases Car A straight into the path of Car B in the fast lane, forcing Car B to slam on the brakes to avoid a collision.",
        "opts": ["⏱️ 5-Second Time Penalty (Unsafe Release)", "✅ Racing Incident", "⬛ Disqualification"],
        "why": "Unsafe releases that force an oncoming car in the fast lane to take evasive action carry a 5-second penalty (or team fine in practice)."
    },
    {
        "title": "Qualifying Q3 · Impeding a Car on a Flying Lap",
        "ctx": "Car A is on a slow cool-down lap and stays on the racing line at the apex, forcing Car B on a flying Q3 lap to lift and abort.",
        "opts": ["📉 3-Place Grid Penalty for Sunday's Race", "⏱️ 5-Second Pit Penalty in Q3", "✅ No Further Action"],
        "why": "Unnecessarily impeding a driver on a flying qualifying lap carries the standard FIA 3-place grid drop."
    },
    {
        "title": "Lap 41 · Austria · 4th Track Limits Violation",
        "ctx": "Car A already received the Black & White warning flag (3 strikes) and puts all four wheels beyond the white line at Turn 10 a 4th time.",
        "opts": ["⏱️ 5-Second Time Penalty", "✅ Warning Only (5th Strike Is Penalty)", "⬛ Disqualification"],
        "why": "Under FIA track-limits rules: 3 strikes = Black & White flag, 4th strike = 5-second penalty, 5th strike = 10-second penalty."
    },
    {
        "title": "Lap 19 · Baku · Moving Under Braking & Causing Collision",
        "ctx": "Car A reacts late to Car B's dive on the straight, jerks left in the braking zone, and punts Car B into the barrier.",
        "opts": ["⏱️ 10-Second Time Penalty + Penalty Points", "✅ No Further Action", "⚠️ Reprimand Only"],
        "why": "Causing a collision by moving erratically under braking is heavily penalized (standard 10-second time penalty + 2 penalty points)."
    },
    {
        "title": "Race Start · Jump Start (Car Moves Before Lights Out)",
        "ctx": "Car A's clutch slips and the car creeps 30cm forward before the 5 red lights extinguish, triggering the FIA transponder.",
        "opts": ["⏱️ 5-Second (or 10s) Time Penalty for False Start", "✅ No Further Action If They Stop Again", "⬛ Instant Disqualification"],
        "why": "Moving before the start signal triggers the FIA false-start penalty (5s or 10s depending on severity/re-stopping)."
    },
    {
        "title": "Lap 54 · Silverstone · Ignoring Double Waved Yellow Flags",
        "ctx": "Marshals are on track recovering a crashed car under Double Yellows. Telemetry shows Car A did NOT lift off the throttle at all.",
        "opts": ["🛑 10-Second Stop/Go Penalty (or 5-Place Grid Drop)", "✅ No Further Action", "⚠️ $5,000 Fine Only"],
        "why": "Failing to significantly reduce speed for Double Waved Yellows is a serious safety breach carrying a 10-second Stop/Go penalty + 3 penalty points."
    },
    {
        "title": "Post-Race Scrutineering · Insufficient Fuel Sample (0.3L Instead of 1.0L)",
        "ctx": "Car A finishes P2 on track, but FIA scrutineers can only extract 0.3 litres of fuel instead of the mandatory 1.0-litre sample.",
        "opts": ["⬛ Disqualification (DSQ) From Race Results", "⏱️ 5-Second Time Penalty", "📉 3-Place Grid Drop Next Race"],
        "why": "Technical regulation breaches (insufficient fuel sample, underweight car, illegal plank wear) carry strict Disqualification."
    },
    {
        "title": "Lap 22 · Pit Exit · Crossing the Solid White Pit-Exit Line",
        "ctx": "Rejoining from a pit stop, Car A's left tyres cross fully over the solid white pit-exit blend line onto the live racing track.",
        "opts": ["⏱️ 5-Second Time Penalty", "✅ Allowed If No Car Is Near", "⬛ Black Flag"],
        "why": "Crossing the solid white pit-exit line with any part of the tyre outside the line is a clear breach carrying a 5-second penalty."
    },
    {
        "title": "Lap 35 · Safety Car · Overtaking Before the Safety Car Line",
        "ctx": "On a Safety Car restart, Car B accelerates early and passes Car A 50 metres BEFORE the green Safety Car control line.",
        "opts": ["⏱️ 10-Second Penalty (Unless Place Given Back Immediately)", "✅ Legal Once SC Lights Go Out", "⚠️ Warning Only"],
        "why": "Overtaking is strictly forbidden until crossing the Safety Car line (Line 1) on restarts."
    },
    {
        "title": "Lap 14 · Pit Lane Speeding (+18 km/h Over 80 km/h Limit)",
        "ctx": "Car A forgets to press the pit limiter until 20m past the entry line, clocking 98 km/h in an 80 km/h pit lane during the race.",
        "opts": ["⏱️ 5-Second (or 10s) Time Penalty", "✅ €100 Fine Only (Race Speeding)", "⬛ Disqualification"],
        "why": "While practice speeding is a cash fine, speeding in the pit lane during the Grand Prix carries a 5s or 10s time penalty."
    },
    {
        "title": "Lap 44 · Dry Race · Finishing Without Using 2 Dry Compounds",
        "ctx": "Dry race from start to finish. Car A started on Mediums, pitted for another set of Mediums, and crossed the line P4.",
        "opts": ["⬛ Disqualification (DSQ)", "⏱️ 5-Second Time Penalty", "✅ Allowed Because They Pitted Once"],
        "why": "In a dry Grand Prix, every driver MUST use at least two different dry slick specifications or face automatic Disqualification."
    },
    {
        "title": "Lap 31 · Serving a 5s Penalty — Mechanic Touches Jack at 4.5s",
        "ctx": "Car A stops to serve a 5-second penalty, but the rear jack touches the car after only 4.5 seconds.",
        "opts": ["⏱️ Additional 10-Second Time Penalty (Failure to Serve Correctly)", "✅ Close Enough — No Penalty", "⬛ Instant Disqualification"],
        "why": "Touching the car with any tool or jack before the full 5.0 seconds elapse triggers a separate 10-second penalty!"
    },
    {
        "title": "Lap 26 · Weaving 3 Times on the Main Straight to Break Tow",
        "ctx": "Car A weaves left, right, and left again down the main straight while Car B is closing fast with DRS.",
        "opts": ["⚠️ Black & White Flag (Then 5s Penalty If Repeated)", "✅ Unlimited Weaving Is Legal", "⬛ Instant Disqualification"],
        "why": "Only ONE defensive move is permitted off the racing line; weaving repeatedly to break the tow earns a Black & White flag, then a 5s penalty."
    },
    {
        "title": "Lap 12 · Clean Outside Pass — Rival Runs Out of Road at Exit",
        "ctx": "Car A is fully ahead at the apex on the inside line. Car B tries to hang around the outside, runs onto the kerb, and loses 1 spot.",
        "opts": ["✅ No Further Action (Apex Right Belonged to Inside Car)", "⏱️ 10-Second Penalty to Car A", "⬛ Disqualification"],
        "why": "Under FIA Driving Standards Guidelines, when the inside overtaking car is ahead at the apex and stays under control, it has the right to the racing line."
    },
    {
        "title": "Lap 47 · Blue Flags Ignored for 5 Consecutive Marshalling Sectors",
        "ctx": "A lapped backmarker ignores 5 consecutive Blue Flags, costing the race leader 2.5 seconds.",
        "opts": ["⏱️ 5-Second Time Penalty + Penalty Points", "✅ No Penalty — Backmarkers Can Race Leaders", "⬛ Disqualification"],
        "why": "Lapped cars must let faster leaders pass at the first safe opportunity; ignoring repeated Blue Flags earns a 5-second penalty."
    },
    {
        "title": "Post-Race · Rear Wing DRS Slot Opens 0.2mm Wider Than 85mm Limit",
        "ctx": "FIA gauge test shows Car A's DRS opening exceeds the 85mm maximum by 0.2mm due to a loose bolt.",
        "opts": ["⬛ Disqualification From Session (Strict Technical Liability)", "✅ Allowed Because It Was Accidental", "⏱️ 5-Second Penalty"],
        "why": "FIA technical regulations are strict liability — even an accidental 0.2mm DRS breach results in Disqualification (like Brazil 2021 Qualy)."
    },
    {
        "title": "Lap 39 · Entering a Closed Pit Lane During Safety Car",
        "ctx": "Race Control displays 'PIT LANE CLOSED' due to a stranded car near pit entry. Car A pits anyway.",
        "opts": ["🛑 10-Second Stop/Go Penalty", "⏱️ 5-Second Time Penalty", "✅ Allowed Under Safety Car"],
        "why": "Entering a closed pit lane carries the mandatory 10-second Stop/Go penalty (as Hamilton & Giovinazzi received at Monza 2020)."
    },
    {
        "title": "Lap 52 · Pushing Rival Off Track While Defending on Straight",
        "ctx": "Car B has its front axle alongside Car A's mirror on the straight, and Car A squeezes Car B completely onto the grass.",
        "opts": ["⏱️ 5-Second (or 10s) Penalty for Forcing Another Driver Off Track", "✅ Clean Hard Racing", "⚠️ Post-Race Fine Only"],
        "why": "When a rival has a significant portion of the car alongside on a straight, you MUST leave at least one full car's width to the white line."
    },
]

SOUND_QUIZ_CLIPS = [
    {"name": "Renault R29 — Fernando Alonso (2009)", "ans": "2.4L V8 (Renault RS27)", "mp3": "/assets/audio/alonso_renault_r29_2009.mp3", "opts": ["2.4L V8 (Renault RS27)", "3.0L V12", "1.6L V6 Hybrid", "1950s Straight-8"]},
    {"name": "Ferrari F60 (2009)", "ans": "2.4L V8 (Ferrari 056)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/a/aa/Ferrari_F60_%282009%29.ogg/Ferrari_F60_%282009%29.ogg.mp3", "opts": ["2.4L V8 (Ferrari 056)", "1.5L 1980s Turbo", "1950s Straight-8", "1.6L V6 Hybrid"]},
    {"name": "Williams-Renault FW18 (1996)", "ans": "3.0L V10 (Renault RS8)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/5/50/Williams-Renault_FW18_%281996%29.ogg/Williams-Renault_FW18_%281996%29.ogg.mp3", "opts": ["3.0L V10 (Renault RS8)", "1950s Straight-8", "1.6L V6 Hybrid", "Cosworth DFV V8"]},
    {"name": "Alfa Romeo 182 (1982)", "ans": "3.0L V12 (Alfa Romeo)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/7/7a/Alfa_Romeo_182_%281982%29.ogg/Alfa_Romeo_182_%281982%29.ogg.mp3", "opts": ["3.0L V12 (Alfa Romeo)", "1.6L V6 Hybrid", "2.4L V8", "1950s Straight-8"]},
    {"name": "McLaren-Honda MP4/4 (1988)", "ans": "1.5L V6 Turbo (Honda)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/c/c7/McLaren-Honda_MP4_4_%281988%29_driven_by_Bruno_Senna.ogg/McLaren-Honda_MP4_4_%281988%29_driven_by_Bruno_Senna.ogg.mp3", "opts": ["1.5L V6 Turbo (Honda)", "3.0L V10", "3.0L V12", "1950s Straight-8"]},
    {"name": "Lotus-Cosworth 79 (1978)", "ans": "3.0L Cosworth DFV V8", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/f/f8/Lotus-Cosworth_79_%281978%29.ogg/Lotus-Cosworth_79_%281978%29.ogg.mp3", "opts": ["3.0L Cosworth DFV V8", "3.0L V10", "1.6L V6 Hybrid", "2.4L 18,000 RPM V8"]},
    {"name": "Mercedes-Benz W196 (1954)", "ans": "2.5L Straight-8 (1950s)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/4/45/Mercedes-Benz_W196_%281954%29.ogg/Mercedes-Benz_W196_%281954%29.ogg.mp3", "opts": ["2.5L Straight-8 (1950s)", "3.0L V10", "2.4L V8", "1.6L V6 Hybrid"]},
    {"name": "Brawn-Mercedes BGP 001 (2009)", "ans": "2.4L V8 (Mercedes)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/9/95/Brawn-Mercedes_BGP_001_%282009%29.ogg/Brawn-Mercedes_BGP_001_%282009%29.ogg.mp3", "opts": ["2.4L V8 (Mercedes)", "1950s Straight-8", "1.5L 1980s Turbo", "1.6L V6 Hybrid"]},
    {"name": "Red Bull-Cosworth RB1 (2005)", "ans": "3.0L V10 (Cosworth)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/d/d2/Red_Bull-Cosworth_RB1_%282005%29.ogg/Red_Bull-Cosworth_RB1_%282005%29.ogg.mp3", "opts": ["3.0L V10 (Cosworth)", "1950s Straight-8", "1.6L V6 Hybrid", "Cosworth DFV"]},
    {"name": "2021 Turkish GP Trackside", "ans": "1.6L V6 Turbo-Hybrid", "mp3": "/assets/audio/turkish_gp_2021_v6.mp3", "opts": ["1.6L V6 Turbo-Hybrid", "3.0L V12", "3.0L V10", "1950s Straight-8"]},
    {"name": "Renault F1 Brno Flyby (2010)", "ans": "2.4L V8 (Renault RS27)", "mp3": "/assets/audio/renault_f1_brno_2010.mp3", "opts": ["2.4L V8 (Renault RS27)", "1950s Straight-8", "1.6L V6 Hybrid", "Cosworth DFV"]},
    {"name": "McLaren-Mercedes MP4-23 Burnout (2008)", "ans": "2.4L V8 (Mercedes)", "mp3": "/assets/audio/mclaren_mp4_23_burnout_2008.mp3", "opts": ["2.4L V8 (Mercedes)", "3.0L V12", "1950s Straight-8", "1.6L V6 Hybrid"]},
    {"name": "Renault R29 Pit Lane Warm-Up (2009)", "ans": "2.4L V8 (Renault RS27)", "mp3": "/assets/audio/renault_r29_piquet_2009.mp3", "opts": ["2.4L V8 (Renault RS27)", "3.0L V12", "1.6L V6 Hybrid", "Cosworth DFV"]},
    {"name": "2011 Australian GP V8 Grid Flyby", "ans": "2.4L V8 Pack (2011)", "mp3": "/assets/audio/aus_gp_2011_v8.mp3", "opts": ["2.4L V8 Pack (2011)", "1.6L V6 Hybrid", "1950s Straight-8", "1.5L 1980s Turbo"]},
    {"name": "Ferrari V8 Drift & Revs (2011)", "ans": "2.4L V8 (Ferrari 056)", "mp3": "/assets/audio/ferrari_v8_fisichella_2011.mp3", "opts": ["2.4L V8 (Ferrari 056)", "1.6L V6 Hybrid", "1950s Straight-8", "Cosworth DFV"]},
    {"name": "2021 Turkish GP Corner Exit", "ans": "1.6L V6 Turbo-Hybrid", "mp3": "/assets/audio/turkish_gp_2021_v6_2.mp3", "opts": ["1.6L V6 Turbo-Hybrid", "3.0L V10", "2.4L V8", "3.0L V12"]},
    {"name": "Red Bull-Renault RB5 (2009)", "ans": "2.4L V8 (Renault RS27)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/3/3e/Red_Bull-Renault_RB5_%282009%29.ogg/Red_Bull-Renault_RB5_%282009%29.ogg.mp3", "opts": ["2.4L V8 (Renault RS27)", "1950s Straight-8", "1.6L V6 Hybrid", "1.5L 1980s Turbo"]},
    {"name": "Benetton-Ford B192 (1992)", "ans": "3.5L V8 (Ford HB)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/5/5b/Benetton-Ford_B192_%281992%29.ogg/Benetton-Ford_B192_%281992%29.ogg.mp3", "opts": ["3.5L V8 (Ford HB)", "1.6L V6 Hybrid", "1950s Straight-8", "1.5L 1980s Turbo"]},
    {"name": "Tyrrell-Cosworth P34 6-Wheeler (1976)", "ans": "3.0L Cosworth DFV V8", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/f/fb/Tyrrell-Cosworth_P34_%281976%29.ogg/Tyrrell-Cosworth_P34_%281976%29.ogg.mp3", "opts": ["3.0L Cosworth DFV V8", "3.0L V10", "2.4L V8", "1.6L V6 Hybrid"]},
    {"name": "BRM P578 (1962)", "ans": "1.5L BRM V8 (1960s)", "mp3": "https://upload.wikimedia.org/wikipedia/commons/transcoded/4/4c/BRM_P578_%281962%29.ogg/BRM_P578_%281962%29.ogg.mp3", "opts": ["1.5L BRM V8 (1960s)", "3.0L V10", "1.6L V6 Hybrid", "2.4L V8"]},
]

CONNECTIONS_BOARDS = [
    [
        {"cat": "Ferrari World Champions", "col": "#ffd600", "items": ["Michael Schumacher", "Niki Lauda", "Kimi Räikkönen", "Alberto Ascari"]},
        {"cat": "Iconic Street Circuits", "col": "#00d2be", "items": ["Monaco", "Baku", "Singapore", "Las Vegas"]},
        {"cat": "F1 Pit-Wall Terms", "col": "#ff6b66", "items": ["Undercut", "Overcut", "Double-Stack", "Box Box"]},
        {"cat": "Drivers Who Never Won a WDC", "col": "#c084fc", "items": ["Stirling Moss", "Rubens Barrichello", "David Coulthard", "Gilles Villeneuve"]},
    ],
    [
        {"cat": "Famous F1 Corners", "col": "#ffd600", "items": ["Eau Rouge", "130R", "Parabolica", "Maggotts"]},
        {"cat": "McLaren World Champions", "col": "#00d2be", "items": ["Ayrton Senna", "Alain Prost", "Mika Häkkinen", "Lando Norris"]},
        {"cat": "F1 Engine Manufacturers", "col": "#ff6b66", "items": ["Cosworth", "Honda", "Renault", "Mercedes"]},
        {"cat": "Tyre Compounds & Issues", "col": "#c084fc", "items": ["Graining", "Blistering", "Intermediates", "Tyre Cliff"]},
    ],
    [
        {"cat": "Red Bull Race Winners", "col": "#ffd600", "items": ["Max Verstappen", "Sebastian Vettel", "Daniel Ricciardo", "Mark Webber"]},
        {"cat": "Historic Defunct F1 Teams", "col": "#00d2be", "items": ["Brawn GP", "Jordan", "Tyrrell", "Minardi"]},
        {"cat": "British F1 Champions", "col": "#ff6b66", "items": ["Lewis Hamilton", "Jackie Stewart", "Jim Clark", "Jenson Button"]},
        {"cat": "FIA Flags & Signals", "col": "#c084fc", "items": ["Red Flag", "Blue Flag", "Black & Orange", "Chequered Flag"]},
    ],
    [
        {"cat": "Italian F1 Circuits", "col": "#ffd600", "items": ["Monza", "Imola", "Mugello", "Pescara"]},
        {"cat": "4+ Time World Champions", "col": "#00d2be", "items": ["Juan Manuel Fangio", "Alain Prost", "Sebastian Vettel", "Max Verstappen"]},
        {"cat": "F1 Aerodynamic Devices", "col": "#ff6b66", "items": ["DRS", "Blown Diffuser", "F-Duct", "Active Aero"]},
        {"cat": "2026–2027 F1 Grid Teams", "col": "#c084fc", "items": ["Cadillac", "Audi", "Aston Martin", "Haas"]},
    ],
    [
        {"cat": "Brazilian F1 Icons", "col": "#ffd600", "items": ["Ayrton Senna", "Nelson Piquet", "Emerson Fittipaldi", "Felipe Massa"]},
        {"cat": "High-Altitude / Night GPs", "col": "#00d2be", "items": ["Mexico City", "Yas Marina", "Bahrain", "Jeddah"]},
        {"cat": "Williams World Champions", "col": "#ff6b66", "items": ["Nigel Mansell", "Damon Hill", "Jacques Villeneuve", "Alan Jones"]},
        {"cat": "Qualifying & Race Formats", "col": "#c084fc", "items": ["Q1 Knockout", "Sprint Shootout", "Formation Lap", "Parc Fermé"]},
    ],
    [
        {"cat": "Spanish & French Stars", "col": "#ffd600", "items": ["Fernando Alonso", "Carlos Sainz", "Pierre Gasly", "Esteban Ocon"]},
        {"cat": "F1 Power Unit Components", "col": "#00d2be", "items": ["MGU-K", "Turbocharger", "Energy Store", "ICE"]},
        {"cat": "Circuits With Huge Elevation", "col": "#ff6b66", "items": ["Spa-Francorchamps", "Red Bull Ring", "Interlagos", "Portimão"]},
        {"cat": "1-Time World Champions", "col": "#c084fc", "items": ["Nico Rosberg", "Jenson Button", "Kimi Räikkönen", "Mario Andretti"]},
    ],
]

CORNER_QUIZ = [
    {"corner": "Eau Rouge & Raidillon", "clue": "Blind, steep uphill left-right-left compression taken flat-out at 300+ km/h.", "ans": "Spa-Francorchamps", "opts": ["Spa-Francorchamps", "Silverstone", "Suzuka", "Monza"]},
    {"corner": "130R", "clue": "Legendary 310 km/h flat-out left-hander with a 130-metre radius leading into the final chicane.", "ans": "Suzuka", "opts": ["Suzuka", "Interlagos", "Barcelona", "Red Bull Ring"]},
    {"corner": "Parabolica (Curva Alboreto)", "clue": "Long, sweeping 180-degree right-hander launching cars onto the 350 km/h main straight.", "ans": "Monza", "opts": ["Monza", "Imola", "Mugello", "Bahrain"]},
    {"corner": "Fairmont Hairpin (Loews)", "clue": "The slowest corner in Formula 1 (~48 km/h), requiring special high-lock steering racks.", "ans": "Monaco", "opts": ["Monaco", "Baku", "Singapore", "Montreal"]},
    {"corner": "Wall of Champions", "clue": "Infamous outside concrete wall at the exit of the final Turn 13–14 chicane.", "ans": "Montreal (Gilles Villeneuve)", "opts": ["Montreal (Gilles Villeneuve)", "Baku", "Jeddah", "Melbourne"]},
    {"corner": "Maggotts & Becketts", "clue": "Ultra-fast flowing left-right-left-right sequence pulling over 5G of lateral force.", "ans": "Silverstone", "opts": ["Silverstone", "Suzuka", "COTA", "Zandvoort"]},
    {"corner": "Senna S (Descida do Lago)", "clue": "Downhill, cambered left-right opening chicane named after Brazil's greatest hero.", "ans": "Interlagos", "opts": ["Interlagos", "Mexico City", "Portimão", "Imola"]},
    {"corner": "Turn 8 (Diabolica)", "clue": "Famous quadruple-apex, high-speed anti-clockwise left-hander that punishes front-right tyres.", "ans": "Istanbul Park", "opts": ["Istanbul Park", "Sepang", "Shanghai", "Lusail"]},
    {"corner": "Castle Section (Turn 8)", "clue": "Ultra-narrow 7.6-metre uphill kink winding past medieval fortress walls.", "ans": "Baku City Circuit", "opts": ["Baku City Circuit", "Monaco", "Singapore", "Jeddah"]},
    {"corner": "Tamburello", "clue": "Historic high-speed left-hander converted into a fast chicane in 1995.", "ans": "Imola", "opts": ["Imola", "Monza", "Zandvoort", "Barcelona"]},
    {"corner": "Pouhon", "clue": "Downhill, double-apex left-hander taken at ~280 km/h through the Ardennes forest.", "ans": "Spa-Francorchamps", "opts": ["Spa-Francorchamps", "Nürburgring", "Red Bull Ring", "Hockenheim"]},
    {"corner": "Swimming Pool Chicane", "clue": "Lightning-quick left-right flick skimming millimetres past harbourside Armco barriers.", "ans": "Monaco", "opts": ["Monaco", "Miami", "Las Vegas", "Singapore"]},
    {"corner": "Spoon Curve", "clue": "Deceptive double-apex left-hander whose exit speed defines your entire back-straight run.", "ans": "Suzuka", "opts": ["Suzuka", "Shanghai", "Sepang", "Fuji"]},
    {"corner": "Copse Corner", "clue": "High-speed 290 km/h right-hander where Hamilton & Verstappen famously collided in 2021.", "ans": "Silverstone", "opts": ["Silverstone", "Monza", "Zandvoort", "Spa-Francorchamps"]},
    {"corner": "Hugenholtzbocht (Turn 3)", "clue": "Steeply 19-degree banked hairpin allowing multiple racing lines side-by-side.", "ans": "Zandvoort", "opts": ["Zandvoort", "Indianapolis", "Red Bull Ring", "Jeddah"]},
    {"corner": "Ascari Chicane (Variante Ascari)", "clue": "High-speed left-right-left kerb-hopping chicane in the woods of Sector 3.", "ans": "Monza", "opts": ["Monza", "Imola", "Montreal", "Melbourne"]},
    {"corner": "Turn 1 (Big Red)", "clue": "Dramatic blind uphill left-hand hairpin with a huge wide-entry overtaking zone.", "ans": "COTA (Austin)", "opts": ["COTA (Austin)", "Red Bull Ring", "Bahrain", "Mexico City"]},
    {"corner": "Foro Sol Stadium Section", "clue": "Slow, atmospheric infield complex passing right through a 30,000-seat baseball stadium.", "ans": "Mexico City", "opts": ["Mexico City", "Interlagos", "Miami", "Las Vegas"]},
    {"corner": "Turn 1–2 Snail (Snail Corner)", "clue": "Endless tightening 270-degree right-hander that shreds front-left tyres.", "ans": "Shanghai", "opts": ["Shanghai", "Bahrain", "Yas Marina", "Sepang"]},
    {"corner": "Blanchimont", "clue": "Terrifying 320 km/h flat-out left-hand sweep leading straight into the Bus Stop chicane.", "ans": "Spa-Francorchamps", "opts": ["Spa-Francorchamps", "Silverstone", "Suzuka", "Monza"]},
]

TYRE_QUIZ = [
    {"track": "Monaco · Q3 Flying Lap (Dry, 28°C)", "clue": "Zero tyre deg, maximum mechanical grip needed for 1 flying lap around tight streets.", "ans": "🔴 Soft (C5)", "opts": ["🔴 Soft (C5)", "⚪ Hard (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Silverstone · 30-Lap Final Stint (Dry, 38°C)", "clue": "Extreme high-speed lateral loads through Copse & Maggotts — durability is critical.", "ans": "⚪ Hard (C1)", "opts": ["⚪ Hard (C1)", "🔴 Soft (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Spa-Francorchamps · Heavy Standing Water & Aquaplaning", "clue": "Deep rivers across Kemmel Straight; cars are aquaplaning on Intermediates.", "ans": "🔵 Full Wet", "opts": ["🔵 Full Wet", "🟢 Intermediate", "🔴 Soft", "⚪ Hard"]},
    {"track": "Interlagos · Damp Track, Light Rain, No Standing Water", "clue": "Surface is wet and greasy, spray is moderate, no deep puddles on the racing line.", "ans": "🟢 Intermediate", "opts": ["🟢 Intermediate", "🔵 Full Wet", "🔴 Soft", "⚪ Hard"]},
    {"track": "Bahrain · Opening Race Stint (Night, High Abrasion)", "clue": "Rough tarmac destroys Softs in 9 laps; balanced pace + 18-lap stint life needed.", "ans": "🟡 Medium (C2)", "opts": ["🟡 Medium (C2)", "🔴 Soft (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Las Vegas · 2-Lap Late Safety Car Sprint (9°C Cold Night)", "clue": "Freezing track temperature — Hards take 3 laps to warm up, instant grip is vital!", "ans": "🔴 Soft (C5)", "opts": ["🔴 Soft (C5)", "⚪ Hard (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Lusail (Qatar) · High-Speed 25-Lap Race Stint", "clue": "Relentless 260 km/h right-handers chew through front-left rubber rapidly.", "ans": "⚪ Hard (C1)", "opts": ["⚪ Hard (C1)", "🔴 Soft (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Suzuka · Rain Easing, Drying Surface Still Damp", "clue": "Standing water has cleared, Full Wets are overheating badly, still too wet for slicks.", "ans": "🟢 Intermediate", "opts": ["🟢 Intermediate", "🔵 Full Wet", "⚪ Hard", "🔴 Soft"]},
    {"track": "Monza · 1-Stop Race Stint (32 Laps, Low Deg)", "clue": "Smooth tarmac, low corner energy, need consistent traction to run 32 laps to the flag.", "ans": "⚪ Hard (C3)", "opts": ["⚪ Hard (C3)", "🔴 Soft (C5)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Austria Sprint Race (24 Laps, Dry, 34°C)", "clue": "No mandatory pit stop — Softs die by Lap 16, Hards are too slow off the line.", "ans": "🟡 Medium (C4)", "opts": ["🟡 Medium (C4)", "🔴 Soft (C5)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Singapore · 18-Lap Opening Stint on Smooth Street Tarmac", "clue": "Need good launch traction and stability without graining early in humid heat.", "ans": "🟡 Medium (C4)", "opts": ["🟡 Medium (C4)", "⚪ Hard (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
    {"track": "Melbourne · Final 5-Lap Restart Shootout (Dry)", "clue": "Only 5 laps left after Red Flag — pure peak grip and standing-start launch matters most.", "ans": "🔴 Soft (C5)", "opts": ["🔴 Soft (C5)", "⚪ Hard (C3)", "🟢 Intermediate", "🔵 Full Wet"]},
]

# Expand Tyre Compound Detective to 108+ unique realistic circuit/weather/stint scenarios
_TYRE_CIRCUITS = [
    "Monza", "Monaco", "Silverstone", "Spa-Francorchamps", "Suzuka", "Interlagos",
    "Bahrain", "Jeddah", "Melbourne", "Barcelona", "Montreal", "Red Bull Ring",
    "Hungaroring", "Zandvoort", "Baku", "Singapore", "COTA", "Mexico City",
    "Las Vegas", "Lusail", "Yas Marina", "Imola", "Miami", "Shanghai",
]
for _c in _TYRE_CIRCUITS:
    TYRE_QUIZ.append({"track": f"{_c} · Q3 Shootout (Dry, 1 Flying Lap)", "clue": f"Track is dry and rubbered in at {_c}. Maximum single-lap peak grip required for Pole Position.", "ans": "🔴 Soft", "opts": ["🔴 Soft", "🟡 Medium", "⚪ Hard", "🟢 Intermediate"]})
    TYRE_QUIZ.append({"track": f"{_c} · Long 30-Lap Final Stint (Dry, High Fuel/Deg)", "clue": f"You need maximum durability to reach the chequered flag at {_c} without a second pit stop.", "ans": "⚪ Hard", "opts": ["⚪ Hard", "🔴 Soft", "🟢 Intermediate", "🔵 Full Wet"]})
    TYRE_QUIZ.append({"track": f"{_c} · Light Rain Shower, Greasy Surface", "clue": f"Steady drizzle at {_c} — slicks are sliding everywhere, no deep standing water yet.", "ans": "🟢 Intermediate", "opts": ["🟢 Intermediate", "🔵 Full Wet", "🔴 Soft", "⚪ Hard"]})
    TYRE_QUIZ.append({"track": f"{_c} · Torrential Cloudburst & Aquaplaning", "clue": f"Rivers of standing water crossing the racing line at {_c}; extreme aquaplaning risk.", "ans": "🔵 Full Wet", "opts": ["🔵 Full Wet", "🟢 Intermediate", "🟡 Medium", "🔴 Soft"]})

LIVERY_QUIZ = [
    {"era": "2009", "colors": ["#F4F6F8", "#B8FF00", "#14141C"], "ans": "Brawn GP (BGP 001)", "opts": ["Brawn GP (BGP 001)", "Aston Martin", "Sauber Kick", "Williams"]},
    {"era": "1972–1986", "colors": ["#111116", "#D4AF37", "#111116"], "ans": "Lotus JPS (72 / 79 / 97T)", "opts": ["Lotus JPS (72 / 79 / 97T)", "Mercedes W11", "Renault R30", "Haas"]},
    {"era": "1988–1991", "colors": ["#F5F5F8", "#E10600", "#181820"], "ans": "McLaren-Honda (MP4/4)", "opts": ["McLaren-Honda (MP4/4)", "Ferrari F2004", "Haas VF-24", "Alfa Romeo"]},
    {"era": "2005–2006", "colors": ["#38B6FF", "#FFD600", "#003882"], "ans": "Renault (R25 / R26 — Alonso)", "opts": ["Renault (R25 / R26 — Alonso)", "Williams FW14B", "Benetton B194", "Red Bull RB20"]},
    {"era": "2021 Monaco", "colors": ["#6CC4EE", "#FF8000", "#14141C"], "ans": "McLaren Gulf Special (MCL35M)", "opts": ["McLaren Gulf Special (MCL35M)", "Alpine A524", "Williams FW46", "Renault R26"]},
    {"era": "1998–2001", "colors": ["#FFD600", "#14141C", "#FFD600"], "ans": "Jordan (Buzzin' Hornets)", "opts": ["Jordan (Buzzin' Hornets)", "Renault R.S.19", "Lotus 99T", "Minardi"]},
    {"era": "2020", "colors": ["#14161D", "#00D2BE", "#C8CFD8"], "ans": "Mercedes-AMG W11 (Black Arrow)", "opts": ["Mercedes-AMG W11 (Black Arrow)", "Aston Martin AMR24", "Lotus JPS", "Sauber C44"]},
    {"era": "1992–1993", "colors": ["#003DA5", "#FFD600", "#FFFFFF"], "ans": "Williams Canon (FW14B)", "opts": ["Williams Canon (FW14B)", "Renault R25", "Red Bull RB9", "Benetton B195"]},
    {"era": "2017–2020", "colors": ["#F596C8", "#FFFFFF", "#005AFF"], "ans": "Force India / Racing Point (BWT Pink)", "opts": ["Force India / Racing Point (BWT Pink)", "Alpine A524", "Sauber", "Haas"]},
    {"era": "2024–2026", "colors": ["#FF8000", "#14141C", "#FF8000"], "ans": "McLaren Papaya (MCL38 / MCL39)", "opts": ["McLaren Papaya (MCL38 / MCL39)", "Arrows A21", "Spyker F8-VII", "Renault"]},
    {"era": "2014–2018", "colors": ["#F4F6F8", "#003DA5", "#E10600"], "ans": "Williams Martini Racing", "opts": ["Williams Martini Racing", "Haas", "BAR Honda", "AlphaTauri"]},
    {"era": "2021–2026", "colors": ["#006F62", "#CEDC00", "#0A201D"], "ans": "Aston Martin Aramco", "opts": ["Aston Martin Aramco", "Jaguar Racing", "Caterham", "Lotus 1960s"]},
    {"era": "1994", "colors": ["#00A8E8", "#00D26A", "#FFFFFF"], "ans": "Benetton (B194 — Schumacher)", "opts": ["Benetton (B194 — Schumacher)", "Sauber", "Brawn GP", "Williams"]},
    {"era": "1997–2005", "colors": ["#C4C8D0", "#14141C", "#E10600"], "ans": "McLaren-Mercedes West (MP4/13)", "opts": ["McLaren-Mercedes West (MP4/13)", "Mercedes W05", "Sauber C24", "Toyota TF105"]},
    {"era": "2004", "colors": ["#DC0000", "#FFFFFF", "#DC0000"], "ans": "Ferrari F2004 (Rosso Corsa)", "opts": ["Ferrari F2004 (Rosso Corsa)", "Alfa Romeo", "McLaren MP4/4", "Maserati"]},
    {"era": "2024–2025", "colors": ["#14141C", "#52E252", "#14141C"], "ans": "Stake F1 Team Kick Sauber", "opts": ["Stake F1 Team Kick Sauber", "Aston Martin", "Brawn GP", "Jaguar"]},
    {"era": "2010–2026", "colors": ["#162654", "#FFD600", "#E10600"], "ans": "Red Bull Racing (RB9 / RB19 / RB20)", "opts": ["Red Bull Racing (RB9 / RB19 / RB20)", "Toro Rosso", "Williams FW14B", "Renault"]},
    {"era": "2022–2026", "colors": ["#0093CC", "#FF69B4", "#141828"], "ans": "Alpine (BWT Blue & Pink)", "opts": ["Alpine (BWT Blue & Pink)", "Racing Point", "Williams", "Benetton"]},
    {"era": "2000–2004", "colors": ["#004225", "#FFFFFF", "#E10600"], "ans": "Jaguar Racing (R1–R5)", "opts": ["Jaguar Racing (R1–R5)", "Aston Martin", "Lotus 49", "Caterham"]},
    {"era": "2018–2023", "colors": ["#FFFFFF", "#900020", "#181418"], "ans": "Alfa Romeo Racing (C38–C43)", "opts": ["Alfa Romeo Racing (C38–C43)", "Ferrari", "Haas", "Toyota"]},
]

FANTASY_2026 = {
    "budget": 100,
    "drivers": [
        {"name": "Kimi Antonelli", "team": "Mercedes", "cost": 32, "pts": 442},
        {"name": "Max Verstappen", "team": "Red Bull", "cost": 31, "pts": 341},
        {"name": "George Russell", "team": "Mercedes", "cost": 27, "pts": 294},
        {"name": "Lewis Hamilton", "team": "Ferrari", "cost": 26, "pts": 275},
        {"name": "Charles Leclerc", "team": "Ferrari", "cost": 26, "pts": 270},
        {"name": "Lando Norris", "team": "McLaren", "cost": 25, "pts": 265},
        {"name": "Oscar Piastri", "team": "McLaren", "cost": 24, "pts": 245},
        {"name": "Isack Hadjar", "team": "Red Bull", "cost": 18, "pts": 144},
        {"name": "Fernando Alonso", "team": "Aston Martin", "cost": 17, "pts": 118},
        {"name": "Carlos Sainz", "team": "Williams", "cost": 16, "pts": 102},
        {"name": "Pierre Gasly", "team": "Alpine", "cost": 14, "pts": 74},
        {"name": "Alex Albon", "team": "Williams", "cost": 13, "pts": 68},
        {"name": "Oliver Bearman", "team": "Haas", "cost": 12, "pts": 58},
        {"name": "Nico Hülkenberg", "team": "Audi", "cost": 11, "pts": 46},
        {"name": "Franco Colapinto", "team": "Alpine", "cost": 10, "pts": 38},
        {"name": "Liam Lawson", "team": "Racing Bulls", "cost": 10, "pts": 34},
    ],
    "teams": [
        {"name": "Mercedes", "cost": 38, "pts": 736},
        {"name": "Ferrari", "cost": 33, "pts": 545},
        {"name": "McLaren", "cost": 31, "pts": 510},
        {"name": "Red Bull", "cost": 30, "pts": 485},
        {"name": "Aston Martin", "cost": 21, "pts": 185},
        {"name": "Williams", "cost": 19, "pts": 170},
        {"name": "Alpine", "cost": 16, "pts": 112},
        {"name": "Haas", "cost": 14, "pts": 92},
        {"name": "Racing Bulls", "cost": 13, "pts": 76},
        {"name": "Audi", "cost": 12, "pts": 64},
    ],
}



