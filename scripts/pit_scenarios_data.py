"""105 distinct, realistic Formula 1 Pit-Wall Strategy Scenarios for Pit Strategy Boss."""

PIT_SCENARIOS = [
    # --- 1-15: Safety Car & VSC Windows ---
    {
        "cat": "Safety Car",
        "title": "Lap 53/58 · Abu Dhabi · Late Safety Car Deployed!",
        "ctx": "You are P2, 1.2s behind the leader on 40-lap Hards. P3 is 18s behind — a completely free pit window under SC.",
        "opts": ["🔴 BOX NOW for Fresh Softs", "⚪ Stay Out on 40-Lap Hards", "🟡 Box for Used Mediums"],
        "why": "With an 18s cushion to P3, boxing under SC costs zero track position and arms you with fresh Softs for the restart sprint."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 31/78 · Monaco · Virtual Safety Car (VSC)",
        "ctx": "You lead by 1.8s on 31-lap Mediums. P2 is right behind you and P3–P6 are within 14s. Pit loss under VSC is 13s.",
        "opts": ["⚪ Stay Out & Protect Track Position", "🔴 Box & Rejoin in P6 Traffic", "🟡 Double-Stack with Teammate"],
        "why": "At Monaco, track position is king — surrendering P1 into traffic under VSC throws away an almost guaranteed victory."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 12/57 · Bahrain · Early Full Safety Car",
        "ctx": "You started P9 on Softs (now 12 laps old, heavy rear deg). Pit loss under SC is only 12s instead of 23s.",
        "opts": ["⚪ BOX NOW for Fresh Hards (Cheap Stop)", "🔴 Stay Out on Worn Softs", "🟢 Fit Intermediates Just in Case"],
        "why": "Bahrain is brutal on Softs; grabbing a cheap 12s stop onto Hards under an early SC sets up a massive strategic advantage."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 44/52 · Silverstone · Safety Car After High-Speed Crash",
        "ctx": "You lead on 24-lap Hards. P2 is 2.1s behind and P3 is 3.8s behind. You have a fresh set of Softs in the garage.",
        "opts": ["🔴 BOX NOW for Fresh Softs", "⚪ Stay Out on 24-Lap Hards", "🟡 Box for Used Hards"],
        "why": "Silverstone's fast corners punish old Hards on restarts. Even if you drop 1–2 spots, fresh Softs will slice past old Hards within 2 laps."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 38/61 · Singapore · VSC Ending Any Second",
        "ctx": "VSC has been active for 2 laps. You are approaching pit entry in P4 when your engineer spots marshals clearing the final debris.",
        "opts": ["⏳ Stay Out — Don't Risk VSC Ending Mid-Pit", "🔴 Dive into Pit Lane Immediately", "⚪ Slow Down to Wait for Full SC"],
        "why": "Pitting right as VSC ends gives you a full 28s green-flag pit loss instead of a 16s VSC discount — one of the costliest traps in F1."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 48/53 · Monza · Late Safety Car (5 Laps Left)",
        "ctx": "You are P1 with 19s over P2. Both of you already used 2 compounds. Track debris looks heavy at Ascari.",
        "opts": ["🔴 BOX NOW for Fresh Softs (Keep P1)", "⚪ Stay Out & Hope Race Ends Under SC", "🟡 Box for Hards"],
        "why": "With a 19s gap under SC you retain P1 AND have fresh Softs ready if the race restarts for a 1-lap shootout."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 19/50 · Jeddah · Safety Car on Lap 19",
        "ctx": "You started P6 on Mediums. Everyone in the top 10 can easily reach Lap 50 on a single set of Hards from here.",
        "opts": ["⚪ BOX NOW for Hards & Run to the Flag", "🟡 Stay Out to Lead 5 Laps, Pit Under Green", "🔴 Box for Softs & Plan a 2-Stop"],
        "why": "Jeddah has very low tyre deg — pitting under a Lap 19 SC onto Hards turns the race into a free 1-stop to the chequered flag."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 28/70 · Montreal · Wall of Champions Safety Car",
        "ctx": "You are P3, 1.5s behind your P2 teammate. Both of you need to pit for Hards. P4 is 9 seconds behind you.",
        "opts": ["⚡ Double-Stack Both Cars Under SC", "⏳ Leave P3 Out Until Green Flag", "🔴 Put P3 on Softs for 42 Laps"],
        "why": "With a 9s buffer to P4, a clean 3s double-stack still keeps both cars ahead of P4 and saves ~10s over pitting under green."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 55/66 · Barcelona · VSC With 11 Laps Remaining",
        "ctx": "You are P5 on 25-lap Hards, 1.4s behind P4, with a 15s gap to P6. VSC pit loss is 13s.",
        "opts": ["🔴 BOX NOW for Fresh Softs (Free Stop)", "⚪ Stay Out & Nurse Worn Hards", "🟡 Box for Used Hards"],
        "why": "Your 15s cushion to P6 covers the 13s VSC stop, letting you attack P4 on fresh Softs with 10 laps to go."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 6/58 · Melbourne · Early Safety Car on Lap 6",
        "ctx": "You qualified P14 and started on Hards. Front-runners on Mediums are staying out. SC is deployed after a Turn 3 shunt.",
        "opts": ["⚪ Stay Out & Gain Track Position on Fresh Hards", "🔴 Box Immediately for Softs", "🟡 Box for Another Set of Hards"],
        "why": "Your Hards only have 6 laps on them! Staying out inherits track position and keeps your strategic flexibility wide open."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 41/51 · Baku · Safety Car Restart Strategy",
        "ctx": "You are P2 on 18-lap Hards. You have NO fresh Softs left, only a scrub set of Softs (3 qualy laps) vs fresh Mediums.",
        "opts": ["🔴 Fit Scrub Softs for Instant Restart Warm-Up", "⚪ Stay on Cold 18-Lap Hards", "🟡 Fit Brand-New Hards"],
        "why": "Baku restarts are notorious for cold-tyre lockups. Scrub Softs switch on immediately and give massive traction out of Turn 16."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 35/71 · Mexico City · VSC During Tyre Management Phase",
        "ctx": "You are P6 on 35-lap Mediums planning a 1-stop to Hards. VSC is triggered right as you enter Sector 3.",
        "opts": ["⚪ BOX IMMEDIATELY for Hards", "⏳ Wait 3 More Laps to Extend Stint", "🔴 Box for Softs for 36 Laps"],
        "why": "You were already in your pit window! Catching the VSC in Sector 3 saves ~9 seconds compared to a green-flag stop."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 50/56 · COTA · Late VSC, 6 Laps Left",
        "ctx": "You lead by 4.2s on 20-lap Hards. P2 is on 16-lap Mediums. Pitting under VSC drops you 8s behind P2.",
        "opts": ["⚪ Stay Out & Defend the 4.2s Lead", "🔴 Box for Softs & Chase 8s in 5 Laps", "🟡 Box for Mediums"],
        "why": "With only 5 racing laps left, giving up 12s of net track position is too steep to recover on COTA's abrasive surface."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 22/72 · Zandvoort · Safety Car in Tight Pit Lane",
        "ctx": "Pit lane speed limit is 60 km/h (21s green loss, 11s SC loss). You are P7 on 22-lap Softs; P8 is 4s back.",
        "opts": ["🟡 BOX NOW for Mediums/Hards Under SC", "🔴 Stay Out on Dead Softs", "🟢 Fit Intermediates"],
        "why": "Softs at Zandvoort are finished by Lap 22. Taking the 11s SC discount avoids losing 21s under green on a narrow track."
    },
    {
        "cat": "Safety Car",
        "title": "Lap 46/57 · Miami · Safety Car Right After You Passed Pit Entry",
        "ctx": "You are P1, just passed pit entry when SC is called. P2 (4s behind) dives into the pits immediately.",
        "opts": ["🔴 BOX Next Lap Under SC to Minimize Loss", "⚪ Stay Out Forever on 30-Lap Hards", "🟡 Slow Down to 40 km/h on Track"],
        "why": "Pitting the very next lap while the pack is still bunching up minimizes position loss and avoids being a sitting duck on 30-lap Hards."
    },

    # --- 16-30: Weather & Mixed Conditions ---
    {
        "cat": "Weather",
        "title": "Lap 24/52 · Silverstone · Heavy Rain 2 Laps Away",
        "ctx": "You lead on 12-lap Mediums. Radar shows standing water hitting Sector 2 in 90 seconds. P2 just boxed for Slicks.",
        "opts": ["🟢 Stay Out 1 Lap, Then Box Straight for Inters", "🔴 Box NOW for Soft Slicks", "🔵 Box NOW for Full Wets on Dry Track"],
        "why": "Pitting for slicks right before rain forces a double stop; waiting 1 lap to jump straight to Inters saves ~22 seconds."
    },
    {
        "cat": "Weather",
        "title": "Lap 49/53 · Sochi · Sudden Rain Shower in Sector 3",
        "ctx": "You lead by 1.5s on Hards. Sector 1 & 2 are damp, Sector 3 is getting slippery. P2 pits for Intermediates.",
        "opts": ["🟢 BOX IMMEDIATELY for Intermediates", "⚪ Stay Out on Slicks & Pray It Stops", "🔴 Box for Fresh Softs"],
        "why": "When rain intensifies with 4 laps left, covering P2 onto Intermediates guarantees victory — staying on slicks risks sliding off completely."
    },
    {
        "cat": "Weather",
        "title": "Lap 16/44 · Spa-Francorchamps · Wet Sector 2, Dry Sector 1 & 3",
        "ctx": "A passing cloud dumps rain ONLY at Pouhon & Stavelot. The rest of the 7km lap is bone dry and radar clears in 4 minutes.",
        "opts": ["🟡 Stay on Slicks & Tip-Toe Through Sector 2", "🔵 Box for Full Wets", "🟢 Box for Inters Then Box Again in 3 Laps"],
        "why": "On a 7km lap, overheating Inters across 5km of dry tarmac destroys them in 2 laps — surviving 2 careful laps on slicks wins huge time."
    },
    {
        "cat": "Weather",
        "title": "Lap 33/71 · Interlagos · Drying Track After Rain",
        "ctx": "You are P5 on worn Intermediates. A dry racing line has formed, and P14 just switched to Softs and set a purple Sector 1.",
        "opts": ["🔴 BOX NOW for Slicks (Undercut the Pack)", "🟢 Stay Out 6 More Laps on Worn Inters", "🔵 Switch to Fresh Full Wets"],
        "why": "Once a backmarker sets purple sectors on slicks, the crossover point has arrived — boxing immediately jumps 2–3 cars."
    },
    {
        "cat": "Weather",
        "title": "Lap 52/78 · Monaco · Sudden Downpour Hits Portier & Tunnel",
        "ctx": "You are P2 on Hards. Rain suddenly intensifies at Mirabeau and Turn 8. P1 stayed out on slicks.",
        "opts": ["🟢 BOX NOW for Intermediates", "⚪ Gamble on Slicks Around Monaco Barriers", "🔴 Fit Soft Slicks"],
        "why": "At Monaco, slicks in sudden rain lose 10–15 seconds per lap and risk instant wall contact. Boxing first for Inters steals the lead."
    },
    {
        "cat": "Weather",
        "title": "Lap 11/53 · Suzuka · Heavy Standing Water & Aquaplaning",
        "ctx": "You are P3 on Intermediates. Spray is blinding and cars are aquaplaning through the Esses. Rain radar shows 20 more minutes of deluge.",
        "opts": ["🔵 BOX for Full Wets for Stability & Safety", "🔴 Gamble on Dry Softs", "🟢 Push Flat-Out on Overwhelmed Inters"],
        "why": "When standing water exceeds Inter drainage capacity, Full Wets prevent race-ending aquaplaning and maintain strong pace."
    },
    {
        "cat": "Weather",
        "title": "Lap 40/70 · Montreal · Track Drying Fast, Rain Coming in 15 Mins",
        "ctx": "You are P4 on Intermediates. Slicks are currently 2.5s/lap faster, and the next shower is at least 12 laps away.",
        "opts": ["🟡 BOX for Medium Slicks Now (Gain 30s)", "🟢 Nurse Intermediates on a Dry Track for 12 Laps", "🔵 Fit Full Wets Early"],
        "why": "12 laps × 2.5s = 30 seconds gained — more than enough to pay for the slick stop AND the later switch back to Inters."
    },
    {
        "cat": "Weather",
        "title": "Lap 67/71 · Interlagos · Light Drizzle With 4 Laps Left",
        "ctx": "You are P4 on dry tyres, 6s ahead of P5. Drivers on Inters are 3s/lap faster right now, and pit loss is 21s.",
        "opts": ["⚪ Stay Out on Slicks (Math Favors Staying Out)", "🟢 Pit for Inters (Lose 21s to Gain 9s)", "🔵 Pit for Full Wets"],
        "why": "With only 3 full laps after pitting, gaining 3s/lap (9s total) can never recover a 21s pit stop — nursing slicks home keeps P4."
    },
    {
        "cat": "Weather",
        "title": "Lap 3/72 · Zandvoort · Torrential Rain on Lap 2",
        "ctx": "Rain hits right after lights out. You are P8 on Softs. Half the grid stays out hoping it passes; radar says heavy rain for 8 laps.",
        "opts": ["🟢 BOX IMMEDIATELY on Lap 3 for Inters", "🔴 Stay Out 4 Laps Sliding on Softs", "⚪ Switch to Hards"],
        "why": "At Zandvoort in heavy rain, Inters are 8–10s/lap faster immediately — early pitters routinely jump from mid-pack to the podium."
    },
    {
        "cat": "Weather",
        "title": "Lap 29/63 · Imola · Wet Start Drying Into Single Dry Line",
        "ctx": "You are P2 on 29-lap Intermediates. The racing line is dry, but off-line is soaking wet. Pit exit is still damp.",
        "opts": ["🟡 BOX for Mediums & Stay Strictly on Dry Line", "🔵 Switch to Full Wets", "🔴 Push Off-Line to Overtake on Slicks"],
        "why": "Mediums warm up reliably on a drying line without graining as fast as Softs; respecting the dry line unlocks 3s/lap instantly."
    },
    {
        "cat": "Weather",
        "title": "Lap 36/58 · Melbourne · Passing Shower (5 Minutes Only)",
        "ctx": "Light drizzle begins. Track is slightly greasy, lap times only 1.2s slower. Radar confirms dry skies in 3 laps.",
        "opts": ["⚪ Stay Out on Slicks & Manage Throttle", "🟢 Box for Inters Immediately", "🔵 Box for Full Wets"],
        "why": "If lap times only drop ~1–2s for 3 laps, pitting twice (to Inters and back) wastes ~44 seconds for zero gain."
    },
    {
        "cat": "Weather",
        "title": "Lap 18/70 · Hungary · Damp Start, Track Rapidly Drying",
        "ctx": "Everyone started on Inters. On Lap 18 your engineer sees dry patches at Turn 1 and Turn 14, and you are stuck P7 in a train.",
        "opts": ["🔴 Be First to Gamble on Slicks for Clean Air", "🟢 Stay Stuck in P7 Spray for 10 Laps", "🔵 Fit Fresh Full Wets"],
        "why": "Being first onto slicks from P7 gives you clear track, warms the tyres faster, and undercuts the entire midfield train."
    },
    {
        "cat": "Weather",
        "title": "Lap 47/52 · Silverstone · Wet-to-Dry Crossover, 5 Laps Left",
        "ctx": "Track is drying fast; you are P1 on slick-worn 'inter-slicks' (bald Inters) with a 9s lead over P2 on fresh Inters.",
        "opts": ["🟢 Stay Out on Bald 'Inter-Slicks' to the Flag", "🔴 Pit for Softs & Lose 20s Lead", "🔵 Pit for Full Wets"],
        "why": "Worn Intermediates behave like quasi-slicks on a damp/drying track and save you a 20s pit stop with only 5 laps left!"
    },
    {
        "cat": "Weather",
        "title": "Lap 14/56 · Shanghai · Cold Damp Track (11°C)",
        "ctx": "Track is drying from Inters to Slicks, but asphalt temperature is only 11°C. Hards take 5 laps to switch on.",
        "opts": ["🔴 Fit Softs for Instant Warm-Up", "⚪ Fit Hards on an 11°C Damp Track", "🔵 Fit Full Wets"],
        "why": "On a freezing 11°C damp track, Hards have zero grip and risk a crash on the out-lap; Softs switch on immediately."
    },
    {
        "cat": "Weather",
        "title": "Lap 38/70 · Austria · Storm Cloud Over Turn 3 Only",
        "ctx": "Turn 3 hairpin is wet while the rest of the Red Bull Ring is dry. You are P3, 1.8s behind P2.",
        "opts": ["⚪ Stay on Slicks & Brake 15m Earlier at Turn 3", "🟢 Box for Intermediates", "🔵 Box for Full Wets"],
        "why": "One damp corner out of 10 never justifies Intermediates — braking slightly earlier at Turn 3 protects pace over the other 9 dry corners."
    },

    # --- 31-45: Undercut vs Overcut Battles ---
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 18/66 · Barcelona · Stuck 0.9s Behind P3",
        "ctx": "High tyre degradation circuit (pit loss 21s). Clean air exists 22s behind you. You can't pass on the main straight.",
        "opts": ["⚡ BOX NOW to Undercut on Fresh Hards", "⏳ Stay Out 8 More Laps in Dirty Air", "🔴 Switch to Softs & Burn Them in 6 Laps"],
        "why": "Barcelona is the textbook undercut circuit — fresh tyres are ~2.2s/lap faster, easily jumping P3 when they react a lap later."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 13/57 · Bahrain · Aggressive Early Undercut Window",
        "ctx": "You are P2, 1.6s behind P1. Rear tyre degradation is huge (0.15s/lap). P3 is 24s behind so you'll rejoin in clean air.",
        "opts": ["⚡ BOX NOW on Lap 13 to Undercut P1", "⏳ Wait Until Lap 20 to Overcut", "🔴 Fit Used Softs"],
        "why": "Bahrain's abrasive asphalt gives a massive ~3s undercut gain in a single out-lap — pitting first in clean air leaps past P1."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 27/78 · Monaco · P1 Boxes Into Midfield Traffic",
        "ctx": "You are P2, 1.4s behind P1 on Mediums. Your tyres still have great grip. P1 just boxed and rejoined behind a slow Haas.",
        "opts": ["🚀 Stay Out & Push 3 Hammer-Time Laps (Overcut!)", "⚡ Box Immediately Next Lap Into Same Traffic", "⚪ Cruise Slowly to Save Fuel"],
        "why": "At Monaco, when the leader pits into traffic, pushing in clean air on warm tyres executes the classic Overcut to emerge in P1!"
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 16/53 · Suzuka · High-Speed Deg Undercut",
        "ctx": "You are P4, 1.3s behind P3. Both on Mediums. Fresh Hards are 2.4s/lap faster through Sector 1's Esses.",
        "opts": ["⚡ BOX NOW for Hards to Undercut P3", "⏳ Stay Out 5 Laps in Dirty Air", "🔴 Box for Softs with 37 Laps Left"],
        "why": "Suzuka's high-energy corners create one of the strongest undercuts on the calendar — pitting first guarantees the jump on P3."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 21/50 · Las Vegas · Freezing 9°C Track Warm-Up",
        "ctx": "P3 just pitted ahead of you for Hards, but cold Hards take 2 full laps to reach temperature here. Your Mediums are warm and fast.",
        "opts": ["🚀 Stay Out 2 Laps & Overcut on Warm Mediums", "⚡ Box Immediately onto Cold Hards", "🔴 Pit for Softs Every 10 Laps"],
        "why": "In Las Vegas cold nights, cold Hards lose 2+ seconds on their out-lap — staying out on warm tyres flips the undercut into an Overcut!"
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 19/70 · Hungary · Trapped Behind a Slower Car in P5",
        "ctx": "Passing on track at Hungaroring is very hard. You are 0.8s behind P4, with a clean-air gap 21s behind you.",
        "opts": ["⚡ BOX NOW to Undercut Into Clean Air", "⏳ Sit 0.8s Behind Overheating Your Tyres", "⚪ Try a 0-Stop Strategy"],
        "why": "Sitting in dirty air at Budapest cooks your tyres; boxing early into clean air lets you leapfrog P4 easily."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 48/70 · Hungary · Bold Extra-Stop Chase (Hamilton 2019 Style)",
        "ctx": "You are P2, 1.1s behind P1. You can't pass on equal Hards, but P3 is 28s behind — a FREE pit stop for fresh Mediums with 22 laps left!",
        "opts": ["🔥 BOX for Fresh Mediums & Hunt P1 Down (2-Stop)", "⏳ Stay Stuck in P2 Behind P1 Until the Flag", "⚪ Pit for Used Hards"],
        "why": "With a 28s cushion to P3, switching to fresh Mediums with 22 laps left gives a 1.5s/lap pace advantage to catch and pass P1."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 32/53 · Paul Ricard / France · Verstappen 2-Stop Gamble",
        "ctx": "You lead on Hards, but front-left deg is spiking and P2 is closing. P4 is 25s behind. You have fresh Mediums available.",
        "opts": ["🔥 BOX for Fresh Mediums & Hunt Down P1/P2", "⚪ Pray Your Graining Hards Survive 21 More Laps", "🔴 Fit Used Softs for 21 Laps"],
        "why": "Taking a proactive 2nd stop onto fresh Mediums avoids hitting the tyre cliff and lets you overtake on-track in the final laps."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 15/51 · Baku · P2 Pits Early Into a 4-Car DRS Train",
        "ctx": "You lead on Mediums. P2 pits early to try an undercut, but rejoins right behind a 4-car DRS train fighting for P11.",
        "opts": ["🚀 Stay Out 3 Laps in Clean Air & Build a Safe Gap", "⚡ Panic-Box Immediately Behind the Same Train", "🔴 Fit Softs Immediately"],
        "why": "Because P2 is trapped in a DRS train, you lose zero time staying out in clean air — extend 3 laps and rejoin comfortably ahead!"
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 24/53 · Monza · Low-Deg Overcut Window",
        "ctx": "You started on Hards in P6. Cars ahead on Mediums pit on Lap 22 into midfield traffic. Your Hards are still setting personal bests.",
        "opts": ["🚀 Extend 8 Laps in Clean Air & Switch to Softs Late", "⚡ Pit Immediately on Lap 24 for Mediums", "⚪ Pit for Another Set of Hards"],
        "why": "At Monza, running long on Hards in clean air lets you overcut cars stuck in traffic and attack on fresh Softs at the end."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 14/70 · Austria · Short Lap Undercut Defense",
        "ctx": "You lead by 1.9s. P2 pits on Lap 14 for fresh Hards. On a 66-second lap, a 2s undercut is lethal if you wait 2 laps.",
        "opts": ["⚡ Cover Immediately Next Lap (Lap 15) to Keep P1", "⏳ Stay Out 5 More Laps", "🔴 Switch to Softs for 56 Laps"],
        "why": "When you hold track position and P2 pulls the undercut trigger, covering on the very next lap protects P1 before their fresh-tyre delta builds."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 22/63 · Imola · Narrow Track Undercut Trap",
        "ctx": "You are P5, 1.5s behind P4. Pit loss at Imola is huge (27.5s) and backmarkers sit 25s behind you.",
        "opts": ["⏳ Extend 4 Laps Until Backmarkers Clear Your Window", "⚡ Box Now Into Backmarker Traffic", "🔴 Fit Softs Immediately"],
        "why": "Rejoining behind backmarkers destroys your out-lap — waiting 4 laps until the pit window clears makes your stop much more effective."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 37/71 · Interlagos · Undercut With Long Pit-Exit Climb",
        "ctx": "You are P3, 1.1s behind P2 on 18-lap Mediums. P4 is 23s behind. Fresh Mediums are 1.8s/lap faster.",
        "opts": ["⚡ BOX NOW for Fresh Mediums to Undercut P2", "⏳ Wait 6 Laps for a Safety Car", "⚪ Fit Used Hards"],
        "why": "Clean air behind you + strong fresh-tyre delta at Interlagos makes the undercut against P2 almost guaranteed."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 20/56 · COTA · Undercut vs Tyre Offset",
        "ctx": "You are P2, 3.8s behind P1 — too far to undercut in 1 lap. Going 7 laps longer gives you much fresher tyres for the final stint.",
        "opts": ["⏳ Go 7 Laps Longer to Create a Tyre-Life Offset", "⚡ Box Now From 3.8s Back (Fails Undercut)", "🔴 Fit Softs for 36 Laps"],
        "why": "From 3.8s back, an undercut fails and leaves you on the same tyre age. Building a 7-lap tyre offset gives you a real overtaking chance late on."
    },
    {
        "cat": "Undercut / Overcut",
        "title": "Lap 25/61 · Singapore · Deliberately Backing Up P2 (Tactical Pace)",
        "ctx": "You lead on Mediums. P2 wants to undercut you, but if you keep the pack bunched up, P2 has no clean-air pit window.",
        "opts": ["🧠 Control the Pace to Keep Traffic Inside P2's Pit Window", "🔥 Push 100% & Burn Your Tyres Opening a Gap Behind P2", "⚡ Box Into P12 Traffic Yourself"],
        "why": "At Singapore, controlling the pace traps your rival's pit window inside midfield traffic, neutralizing their undercut threat!"
    },

    # --- 46-60: FIA Red Flag & Rules Mastery ---
    {
        "cat": "FIA Rules",
        "title": "Lap 41/70 · Austria · Red Flag Stops the Race!",
        "ctx": "You are P4 on 28-lap worn Hards with 29 laps left. All cars are parked in the fast lane under Red Flag.",
        "opts": ["🔄 Change to Fresh Mediums for FREE", "⚪ Keep 28-Lap Worn Hards", "🔵 Fit Full Wets in Dry Conditions"],
        "why": "Under FIA Red Flag rules, teams get a completely FREE tyre change in the pit lane without losing a single position!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 1/52 · Silverstone · Lap 1 Red Flag & 2-Compound Rule",
        "ctx": "You started on Mediums and race is Red Flagged on Lap 1. If you switch to Hards now, you satisfy the 2-compound rule immediately!",
        "opts": ["⚪ Switch to Hards Under Red Flag (0-Stop Possible!)", "🟡 Keep Mediums (Still Must Pit Later)", "🔴 Switch to Softs & Pit on Lap 12"],
        "why": "Switching from Mediums to Hards during a Lap 1 Red Flag satisfies the FIA 2-compound rule for FREE, unlocking a zero-stop race!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 55/58 · Melbourne · Late Red Flag (2-Lap Standing Restart)",
        "ctx": "Race is Red Flagged with 2 racing laps left. Everyone gets a free tyre change before a standing grid restart.",
        "opts": ["🔴 Fit Fresh Softs for Maximum Standing-Start Grip", "⚪ Fit Brand-New Cold Hards", "🟡 Keep 30-Lap Used Mediums"],
        "why": "For a 2-lap sprint from a standing start, fresh Softs deliver vastly superior launch traction and Turn 1 braking grip."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 34/57 · Lusail (Qatar) · Mandatory 18-Lap Tyre Stint Limit",
        "ctx": "FIA imposed a strict 18-lap max stint limit per tyre set. Your current Mediums are on Lap 17.",
        "opts": ["⚡ BOX ON LAP 18 (Mandatory — Avoid Black Flag!)", "⏳ Push 2 More Laps to Lap 20", "⚪ Ignore Limit & Finish on Same Set"],
        "why": "Exceeding an FIA safety stint cap triggers an immediate disqualification (Black Flag) — boxing on Lap 18 is non-negotiable."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 49/58 · Abu Dhabi · You Haven't Used a Second Dry Compound Yet!",
        "ctx": "You started on Hards, pitted under a Lap 25 SC for another set of Hards, and it's dry. 9 laps left in P3.",
        "opts": ["🔴 BOX NOW for Softs (Mandatory 2nd Compound!)", "⚪ Stay Out & Take P3 at the Flag", "⚪ Pit for a 3rd Set of Hards"],
        "why": "In a dry race, failing to use two different dry slick specifications results in automatic disqualification after the flag!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 18/78 · Monaco · Lap 1 Red Flag Already Satisfied 2-Compound Rule",
        "ctx": "You switched Medium→Hard under Lap 1 Red Flag. Now it's Lap 18 and everyone is crawling to nurse tyres to Lap 78.",
        "opts": ["⚪ Manage Pace Smoothly & Run All 78 Laps Without Pitting", "🔴 Pit for Softs & Drop to P16", "🟡 Pit Twice for Fresh Mediums"],
        "why": "Once the 2-compound rule is satisfied under Red Flag at Monaco, zero-stopping protects track position all the way to the finish."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 29/53 · Monza · Wet Start Means 2-Compound Dry Rule Waived!",
        "ctx": "The race started on Intermediates and dried on Lap 12 when you fitted Mediums. Your Mediums can reach the flag in P2.",
        "opts": ["🟡 Stay Out on Mediums to the Flag (Rule Waived!)", "⚪ Make an Unnecessary Pit Stop for Hards", "🔴 Pit for Softs on Lap 45"],
        "why": "Whenever a driver uses Intermediates or Wets during a race, the mandatory two-dry-compound rule is automatically waived!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 22/51 · Baku · Red Flag With Cracked Front Wing Endplate",
        "ctx": "You clipped debris on Lap 20 and lost 0.4s/lap of front downforce. Red Flag is called on Lap 22.",
        "opts": ["🔧 Replace Front Wing & Change Tyres for FREE Under Red Flag", "⏳ Leave Broken Wing On Until Next Green Stop", "🔴 Retire the Car"],
        "why": "FIA Red Flag rules allow like-for-like damaged front wing replacement in the pit lane with zero time penalty!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 19/19 · Sprint Race (Austria) · No Mandatory Pit Stop",
        "ctx": "It's a 24-lap dry Sprint Race. You are P5 on Softs, tyres dropping off slightly on Lap 15 with 9 laps left.",
        "opts": ["🔴 Manage Softs to the Flag (Never Pit in Dry Sprint)", "🟡 Box for Mediums (Lose 20s)", "⚪ Box for Hards"],
        "why": "Sprint races have no mandatory pit stop — a 20s pit stop is impossible to recover in 9 laps unless it rains."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 33/57 · Bahrain · 5-Second Time Penalty While Leading",
        "ctx": "You have a 5s penalty for track limits. You are about to make your final pit stop. Crew must wait 5s before touching the car.",
        "opts": ["⏱️ Serve 5s Cleanly at Pit Stop (Don't Touch Car Early!)", "🔧 Change Tyres Immediately & Ignore Penalty", "⏳ Skip Final Pit Stop on Dead Tyres"],
        "why": "Touching the car or jack even 0.1s early during a 5s penalty triggers an extra 10s penalty — serving it cleanly is essential."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 47/50 · Jeddah · 5-Second Penalty, Already Did Final Stop",
        "ctx": "You are P1, 3.8s ahead of P2, with a 5s penalty to be added post-race. 3 laps left and P2 is on older tyres.",
        "opts": ["🔥 Deploy Full Battery & Push to Build a 5.1s Gap", "⚡ Box to Serve 5s in Pit Lane (Lose 25s)", "⏳ Cruise to Save Engine"],
        "why": "Building the gap from 3.8s to >5.0s on track in 3 laps keeps P1 — pitting would cost 25s and drop you off the podium!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 14/52 · Silverstone · Pit Lane Entry Blocked by Crashed Car",
        "ctx": "Safety Car is out, and Race Control flashes 'PIT LANE CLOSED' while marshals recover a car at pit entry.",
        "opts": ["🚫 STAY OUT — Never Enter a Closed Pit Lane!", "⚡ Dive In Anyway for Cheap Stop", "🔴 Stop at Pit Entry Line"],
        "why": "Entering a closed pit lane carries a brutal 10-second Stop/Go penalty (costing ~32 seconds) — always stay out until it reopens!"
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 51/53 · Suzuka · Red Flag After Heavy Rain — 75% Distance Reached",
        "ctx": "Race is suspended on Lap 51 in torrential rain. You are P2. Restart looks unlikely, meaning full points will be awarded.",
        "opts": ["🔵 Fit Fresh Full Wets in Pit Lane Just in Case of Restart", "🔴 Fit Dry Softs", "⚪ Leave Car Unprepared"],
        "why": "Even if a restart is unlikely, fitting fresh Full Wets under Red Flag costs nothing and protects you if Race Control calls 2 final laps."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 44/58 · Melbourne · Double Yellows in Sector 1",
        "ctx": "You are chasing P3 by 0.6s when double waved yellows appear at Turn 2.",
        "opts": ["⚠️ Lift Clearly & Prepare to Stop (Avoid 10s Penalty)", "🔥 Keep Foot Flat to Catch P3", "⚡ Dive Into Pits Immediately"],
        "why": "Failing to visibly lift through double yellows brings an automatic heavy penalty and penalty points — safety and compliance first."
    },
    {
        "cat": "FIA Rules",
        "title": "Lap 30/66 · Barcelona · Black & Orange (Meatball) Flag Shown",
        "ctx": "Your front wing endplate is dangling dangerously and stewards show you the Black & Orange mechanical flag.",
        "opts": ["🔧 BOX Within 3 Laps for New Nose (Mandatory!)", "⏳ Ignore Flag & Hope It Falls Off", "🔥 Push Harder to Shake It Loose"],
        "why": "Ignoring a Black & Orange flag leads to disqualification — pitting promptly for a 9s nose change keeps you in the points."
    },

    # --- 61-75: Tyre Cliff, Graining, Blistering & Thermal Deg ---
    {
        "cat": "Tyre Management",
        "title": "Lap 10/50 · Las Vegas · Severe Front-Left Graining on Mediums",
        "ctx": "Track is 10°C. Your front-left Medium is graining heavily and you're losing 1.1s/lap, but graining can clear in 3–4 laps if managed.",
        "opts": ["🧠 Ease Front-Left Load 3 Laps to Clear Graining", "🔴 Push Harder to Force Heat Into Tyre", "🔵 Switch to Intermediates"],
        "why": "Pushing harder tears the grained rubber further; backing off slightly for 3 laps lets the tyre clean up and restores full pace!"
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 26/70 · Austria · Rear Tyre Blistering in 48°C Track Temp",
        "ctx": "Track temperature is scorching 48°C. Your rear Mediums are developing blisters out of Turn 1 and Turn 3.",
        "opts": ["⚪ BOX Early for Hards & Convert to a Clean 2-Stop", "🟡 Push Flat-Out Until a Rear Tyre Explodes", "🔴 Fit Softs in 48°C Heat"],
        "why": "Thermal blistering never heals — switching to Hards early prevents a sudden tyre cliff or puncture."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 46/57 · Bahrain · Approaching the Hard Tyre Cliff",
        "ctx": "You are P3 on 30-lap Hards. Lap times suddenly jumped by 0.8s in 2 laps. P4 is 19s behind on fresher tyres.",
        "opts": ["🔴 BOX NOW for Fresh Softs (11 Laps Left)", "⚪ Pray the Cliff Doesn't Cost 2.5s/Lap", "🟡 Stay Out & Defend on Canvas"],
        "why": "Once a tyre hits the cliff at Bahrain, you can lose 2.5–3s/lap — pitting immediately while you have a gap saves your podium."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 1/57 · Lusail (Qatar) · Extreme Front-Left Lateral Load",
        "ctx": "You qualified P4. High-speed right-handers (Turns 12–14) destroy Softs in 8 laps. You can pick any starting tyre.",
        "opts": ["🟡 Start on Mediums for Optimal Stint 1 Balance", "🔴 Start on Softs & Pit on Lap 7 Into Traffic", "🔵 Start on Wets"],
        "why": "Softs grain and die far too early at Lusail, dropping you into P18 traffic — Mediums are the clear race-winning starting tyre."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 16/71 · Mexico City · Thin Air = Low Downforce = Sliding",
        "ctx": "At 2,200m altitude, sliding overheats surface temps. You are P5 trying to extend Mediums to Lap 28.",
        "opts": ["🧠 Smooth Steering & Short-Shift Out of Stadium Section", "🔥 Aggressive Kerb-Riding Every Lap", "🔴 Pit on Lap 16 for Softs"],
        "why": "Smooth inputs and short-shifting prevent rear wheelspin in Mexico's thin air, easily unlocking 12 more competitive laps."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 35/52 · Silverstone · Front-Left Vibration Through Maggotts",
        "ctx": "You are P2, 4s behind P1, 22s ahead of P3. Front-left Hard has 28 laps and is vibrating slightly through high-G Copse.",
        "opts": ["🟡 Take Safe Insurance Stop for Fresh Mediums (Keep P2)", "⚪ Risk a High-Speed Front-Left Failure", "🔴 Push 100% Over Every Kerb"],
        "why": "With 22s over P3, an insurance stop keeps P2 completely safe and eliminates the risk of a 300 km/h Silverstone puncture."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 9/58 · Melbourne · Early Graining on C5 Softs",
        "ctx": "You started P11 on C5 Softs. They are graining badly by Lap 9, while Hards can easily do 49 laps here.",
        "opts": ["⚪ BOX on Lap 9 for Hards & Run to the Flag", "🔴 Stay on Dead C5 Softs Until Lap 20", "🟡 Fit Another Set of C5 Softs"],
        "why": "Melbourne allows huge Hard stints — ditching grained C5 Softs early onto Hards puts you in clean air for a strong 1-stop."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 40/66 · Barcelona · Track Evolution + Rubbered-In Line",
        "ctx": "You have 26 laps left in P4. Your teammate just switched to Mediums and is matching Hards with zero graining.",
        "opts": ["🟡 Fit Fresh Mediums for Stronger Pace & Grip", "⚪ Fit Slow Used Hards", "🔴 Fit Worn Softs for 26 Laps"],
        "why": "With rubber laid down and lighter fuel in the final third, Mediums easily last 26 laps and deliver better pace than Hards."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 29/56 · Shanghai · Severe Front-Left Wear in Turn 1–2 Snail",
        "ctx": "Shanghai's endless right-hand Turn 1–2 chews up front-left tyres. You are P3 on 14-lap Mediums with 27 laps left.",
        "opts": ["⚪ Plan a 2-Stop (Medium → Hard → Medium)", "🟡 Try a Risky 1-Stop Stretching Mediums 32 Laps", "🔴 Switch to Softs Now"],
        "why": "Shanghai's front-left wear makes a 2-stop significantly faster than crawling on dead tyres trying to force a 1-stop."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 50/58 · Abu Dhabi · Fresh Softs vs 25-Lap Hards",
        "ctx": "You are P6 on 25-lap Hards, 2.5s behind P5 (on 35-lap Hards). P7 is 14s behind. Pit loss is 21s.",
        "opts": ["⚪ Stay Out & Attack P5's Even Older Hards", "🔴 Pit for Softs (Drop to P8 Behind Traffic)", "🟡 Pit for Mediums"],
        "why": "You don't have a free pit window over P7, and your Hards are 10 laps fresher than P5's — staying out wins P5 cleanly."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 12/72 · Zandvoort · Banked Turn 3 Thermal Spike",
        "ctx": "Pushing hard in dirty air through banked Turn 3 spiked your front tyre temps to 118°C.",
        "opts": ["🧠 Drop Back 1.8s for 2 Laps to Cool Tyres, Then Attack", "🔥 Stay 0.3s Behind Cooking Fronts to 130°C", "⚡ Pit on Lap 12"],
        "why": "Dropping briefly into cleaner air cools surface temps by 10–15°C, restoring grip for a decisive DRS pass two laps later."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 23/56 · COTA · Bumpy Track + 45°C Asphalt",
        "ctx": "You are P1 on Mediums. You can either 1-stop (slow management) or 2-stop (push flat-out). Pit loss is 20s.",
        "opts": ["🔥 Commit to a 2-Stop & Push Full Pace on Fresh Rubber", "⚪ Crawl 2.5s/Lap Slower Trying to Force a 1-Stop", "🔴 Run 3 Sets of Softs"],
        "why": "On COTA's abrasive 45°C surface, a flat-out 2-stop beats a nursing 1-stop by 8–12 seconds over full race distance."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 44/61 · Singapore · Rear Traction Critical Out of Slow Corners",
        "ctx": "You are P2 chasing P1 with 17 laps left. Your rear Hards are overheating on exit out of Turn 13 & Turn 16.",
        "opts": ["🧠 Shift Brake Balance Forward +1% & Use Higher Exit Gear", "🔥 Keep Rear Brake Bias & Spin Rear Tyres", "⚡ Pit Into P7 Traffic"],
        "why": "Moving brake bias forward reduces rear thermal load and short-shifting stabilizes traction without surrendering P2."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 5/53 · Monza · Flat-Spotted Front-Left at Turn 1",
        "ctx": "You locked up heavily at Variante del Rettifilo on Lap 5. Heavy vibration is shaking your suspension and costing 0.9s/lap.",
        "opts": ["⚪ BOX Early for Hards (Avoid Suspension Failure)", "⏳ Drive 25 More Laps With Violent Vibration", "🔴 Retire Immediately"],
        "why": "Severe flat spots at Monza's 350 km/h speeds risk suspension failure — switching early to Hards salvages a long 1-stop."
    },
    {
        "cat": "Tyre Management",
        "title": "Lap 33/57 · Miami · Low-Grip Off-Line Marbles",
        "ctx": "You are defending P4 from a faster car on fresher Mediums with 8 laps left.",
        "opts": ["🛡️ Hold the Clean Inside Line & Force Rival Into Marbles", "🔄 Weave Across the Track Into Dirty Marbles", "⚡ Box for Softs"],
        "why": "At Miami, off-line marbles are like ice — defending the clean inside line makes outside overtakes nearly impossible."
    },

    # --- 76-90: Team Orders, DRS Trains & Fastest Lap ---
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 56/58 · Abu Dhabi · Free Pit Stop for Fastest Lap Point",
        "ctx": "You are P4, 9s behind P3, and 26s ahead of P5. Pit loss is 21s. P1 currently holds Fastest Lap.",
        "opts": ["🟣 BOX NOW for Fresh Softs & Steal Fastest Lap!", "⚪ Stay Out & Cruise Home in P4", "🟡 Box for Hards"],
        "why": "With a 26s buffer over P5, you keep P4 safely AND bag a guaranteed bonus point while taking it away from a rival!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 49/57 · Bahrain · Fastest Lap Temptation With Tight Gap",
        "ctx": "You lead by 19s over P2. Pit loss is 23s. Your engineer asks if you want to pit for Softs to grab Fastest Lap.",
        "opts": ["⚪ Stay Out — Never Risk 25 Points for 1 Point!", "🟣 Box for Softs & Drop Behind P2", "🟡 Box for Mediums"],
        "why": "Rule #1 of the pit wall: NEVER surrender track position or risk a pit-stop error for 1 bonus point when 25 points are in the bag."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 38/61 · Singapore · Tactical DRS Tow for P2 (Sainz 2023 Masterclass!)",
        "ctx": "You lead on worn Hards. P3 & P4 are charging on fresh Mediums 2s/lap faster. P2 (on older Hards) is 0.8s behind you.",
        "opts": ["🧠 Deliberately Keep P2 Within 1.0s to Give Them DRS Defense!", "🔥 Pull Away 2.5s & Leave P2 Defenseless Against P3/P4", "⚡ Pit for Softs"],
        "why": "Giving P2 your DRS turns P2 into a rolling shield that blocks the faster fresh-tyre cars behind — pure tactical genius!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 19/53 · Monza · Stuck in a 6-Car DRS Train (P6–P11)",
        "ctx": "You are P9 in a 6-car DRS train where nobody can overtake because everyone has DRS. Clean air exists 22s behind.",
        "opts": ["⚡ BOX Early to Break Out of the DRS Train Into Clean Air", "⏳ Sit in P9 for 20 Laps Burning Tyres", "🔴 Lift & Coast to Drop to P15"],
        "why": "Pitting early out of a DRS train gives you 2s/lap of clean-air pace, undercutting the entire train when they pit 5 laps later!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 42/66 · Barcelona · Split Strategy Team Order",
        "ctx": "You are P3 on old 24-lap Hards (1-stop). Your teammate is P4 right behind on brand-new Softs (2-stop) chasing P2.",
        "opts": ["🤝 Swap Positions Immediately — Don't Fight Different Strategies", "🛡️ Defend Aggressively & Cost Both Cars 4 Seconds", "⚡ Pit Both Cars Together"],
        "why": "Fighting a teammate on a fresher 2-stop strategy ruins both drivers' races; letting them through immediately maximizes team points."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 50/58 · Abu Dhabi · Teammate Holding Up Rival (Checo 2021 Style)",
        "ctx": "Your teammate is leading the title fight 8s behind you. Their title rival is catching you rapidly on fresh Hards.",
        "opts": ["🛡️ Defend Cleanly Through Technical Sector 3 to Cost Rival 6 Seconds", "🚪 Wave the Rival Straight Past on the Straight", "⚡ Pit Immediately Out of the Way"],
        "why": "Clean, fair defensive positioning in Sector 3 wipes out the rival's pit window and puts your teammate right back in the fight!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 31/70 · Hungary · Double-Stack Risk Under Normal Green Flag",
        "ctx": "Both your cars are 1.5s apart (P4 & P5). P6 is 2.2s behind P5. You want to pit both cars under green.",
        "opts": ["⏳ Stagger Stops by 1 Lap (Pit P4 Lap 31, P5 Lap 32)", "⚡ Double-Stack Under Green & Drop P5 Behind P6", "⚪ Keep Both Out Until Lap 55"],
        "why": "Under green flag, a 3s double-stack delay hands P5 directly to P6 — staggering by 1 lap keeps both cars ahead cleanly."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 28/50 · Jeddah · DRS Detection Line Games (Verstappen/Leclerc 2022)",
        "ctx": "You are fighting for P1 entering the final hairpin (Turn 27) where the DRS detection point sits right before the apex.",
        "opts": ["🧠 Brake Slightly Earlier to Let Rival Pass Before Detection, Then Take DRS!", "🔥 Dive Ahead Before Detection & Get Passed Easily Down the Straight", "⚡ Pit on Lap 28"],
        "why": "Being 0.1s behind at the Turn 27 DRS detection line grants a massive DRS slingshot down the main straight to reclaim P1!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 54/58 · Melbourne · Teammate 1.4s Ahead Needs DRS Protection",
        "ctx": "You are P2, teammate is P1. P3 is 0.7s behind you with DRS, while your teammate has a 5s penalty.",
        "opts": ["🛡️ Hold P3 Behind You & Manage Gap So P3 Can't Pass Either Car", "🔥 Attack Teammate Hard & Let P3 Pass Both", "⚡ Box for Softs"],
        "why": "Keeping P3 bottled up behind you protects the team's 1-2 finish and maximizes Constructors' Championship points."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 17/53 · Monza · Qualifying / Race Tow Strategy",
        "ctx": "You are P12, 1.3s behind P11. Using full battery deployment for 1 lap gets you inside the 1.0s DRS window.",
        "opts": ["⚡ Deploy Overtake Mode Now to Catch DRS Tow & Save Energy After", "⏳ Stay 1.3s Behind Forever Without DRS", "🔧 Box Early for Hards"],
        "why": "Breaking into the 1.0s DRS zone at Monza cuts drag dramatically, letting you harvest battery while staying glued to P11."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 45/70 · Austria · Track Limits Strike 3/3 Warning!",
        "ctx": "You are P3, 3.2s ahead of P4, and Race Control gives you the Black & White flag (3 strikes; 1 more = 5s penalty).",
        "opts": ["🎯 Margin 20cm Inside Turn 9 & 10 Kerbs to Protect P3", "🔥 Keep Riding Exit Kerbs to Chase P2 (6s Ahead)", "⚡ Pit for Softs"],
        "why": "You can't catch P2 (6s ahead), and one more millimeter over the line hands P3 to P4 via a 5s penalty — drive cleanly inside the lines!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 39/56 · COTA · Splitting Strategies Between Your Two Cars",
        "ctx": "Your cars are P3 & P4 behind P1 & P2. Uncertainty exists whether a 1-stop or 2-stop is faster.",
        "opts": ["🧠 Split Strategies: P3 Covers 2-Stop, P4 Extends for 1-Stop", "⚪ Put Both Cars on Identical Losing Strategy", "🔴 Fit Softs on Both"],
        "why": "Splitting strategies guarantees at least one car nails the optimal call regardless of tyre degradation or a late Safety Car!"
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 51/53 · Suzuka · Late Overtake With Battery Management",
        "ctx": "You are 0.6s behind P4 with 2 laps left. Your battery is at 35%.",
        "opts": ["🔋 Harvest Through Sector 2, Deploy 100% Out of Chicane + DRS", "⚡ Burn All 35% Immediately in Sector 1 Where You Can't Pass", "🔧 Pit for Softs"],
        "why": "Saving battery for the exit of the final chicane + main straight DRS maximizes speed delta right where overtaking actually happens."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 22/57 · Bahrain · Letting Faster Car on Different Strategy Go",
        "ctx": "You are P8 (1-stopping on Hards). A Red Bull recovering from P19 on brand-new Softs catches you rapidly.",
        "opts": ["🧠 Don't Waste 2 Seconds Fighting — Protect Your Tyres for P7 Rival", "🛡️ Burn Your Hards Defending for 1 Lap Against a 2s Faster Car", "⚡ Box Immediately"],
        "why": "Fighting a car that isn't your real race wastes tyre life and lap time against the midfield rivals you actually need to beat."
    },
    {
        "cat": "Team & DRS Tactics",
        "title": "Lap 68/70 · Montreal · Protecting P10 (Final Point) From P11",
        "ctx": "2 laps left. P11 is 0.5s behind you with DRS on the back straight. You have 40% battery left.",
        "opts": ["🔋 Save Full Battery Exclusively for Back-Straight Defense", "🔥 Use Battery Through Hairpin Only", "⚡ Pit for Fastest Lap"],
        "why": "Deploying all remaining battery down the back straight neutralizes P11's DRS speed advantage and locks in the final championship point."
    },

    # --- 91-105: Mechanical, Damage, Fuel & Iconic F1 Dilemmas ---
    {
        "cat": "Crisis Management",
        "title": "Lap 36/71 · Mexico City · Engine & Brake Temps Critical (125°C)",
        "ctx": "You are P5, 0.8s behind P4 in hot thin air. Engineer warns brakes and PU will fail in 4 laps unless cooled.",
        "opts": ["❄️ Lift & Coast + Pull Out of Slipstream on Straights for 3 Laps", "🔥 Stay Glued to P4's Exhaust Until Engine Blows", "⚡ Retire the Car Now"],
        "why": "Pulling out of the hot tow on straights and lifting 50m early drops temps rapidly while keeping you in striking distance."
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 44/53 · Monza · Minor Front Wing Endplate Lost",
        "ctx": "You brushed a wheel in P3 and lost the small right endplate. Telemetry shows only 0.15s/lap loss with 9 laps left.",
        "opts": ["⚪ Stay Out! (1.35s Total Loss << 29s Nose-Change Pit Stop)", "🔧 Box for a 29-Second Nose Change", "🔴 Retire the Car"],
        "why": "Losing 0.15s/lap over 9 laps costs just 1.35s total — pitting for a new wing costs ~29 seconds and throws away a podium!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 12/57 · Bahrain · 1.5kg Over Fuel Target Early in Race",
        "ctx": "Aggressive opening stint used 1.5kg more fuel than planned. You must finish with 1.0L sample for FIA scrutineering.",
        "opts": ["⛽ Start Gentle 30m Lift-and-Coast Now (Costs Only 0.1s/Lap)", "🔥 Ignore Fuel Until Lap 54 Then Crawl at Half Speed", "⚡ Pit to Refuel (Banned Since 2010!)"],
        "why": "Spreading gentle lift-and-coast across 45 laps barely hurts lap time, whereas running out of fuel or failing the 1L sample = DSQ!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 29/78 · Monaco · MGU-K Failure (-160 HP, Ricciardo 2018!)",
        "ctx": "You lead Monaco, but MGU-K just failed — you lost 160 HP and top 2 gears! P2 is right behind you.",
        "opts": ["🛡️ Stay Out, Focus 100% on Hairpin/Chicane Exits & Protect P1!", "🔧 Pit to Reboot Car (Drop to P18)", "🔴 Retire From the Lead"],
        "why": "At Monaco, even 160 HP down, nailing slow-corner traction makes overtaking nearly impossible — Ricciardo famously won 2018 this exact way!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 51/52 · Silverstone · Front-Left Puncture on Final Lap (Hamilton 2020!)",
        "ctx": "You lead by 30 seconds entering Hangar Straight on the FINAL lap when your front-left tyre delaminates!",
        "opts": ["🏁 Limp Home Carefully on 3 Wheels to Win!", "⚡ Dive Into Pits on Final Lap & Lose Lead", "🛑 Park the Car Immediately"],
        "why": "With a 30s lead and half a lap to go, nursing the car home on 3 wheels still crosses the line in P1!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 19/51 · Baku · Rear Wing DRS Flap Stuck Open!",
        "ctx": "Your DRS flap won't close after the straight. Entering high-speed corners with zero rear downforce is extremely dangerous.",
        "opts": ["🔧 BOX Immediately for Mechanics to Tape/Fix Flap", "🔥 Keep Racing at 330 km/h With Zero Rear Wing", "⚪ Wait 15 Laps for Scheduled Stop"],
        "why": "A stuck-open DRS flap causes instant high-speed spinouts and draws a Meatball Flag — boxing immediately prevents a massive shunt."
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 33/66 · Barcelona · Slow Puncture (-0.5 PSI/Lap) Detected",
        "ctx": "TPMS sensors show your rear-right losing 0.5 PSI every lap. You are 3 laps away from your planned pit window.",
        "opts": ["⚡ BOX IMMEDIATELY Before Tyre Deflates Mid-Corner", "⏳ Push 3 More Laps & Risk a Blowout at Turn 3", "🔥 Drive Faster to Reach Pit Window Sooner"],
        "why": "A leaking tyre can fail catastrophically at 260 km/h in Turn 3 — boxing 3 laps early loses ~1s instead of your entire race!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 41/58 · Yas Marina · 2026 Active-Aero X-Mode Stuck in Z-Mode",
        "ctx": "Your front/rear active aero is stuck in high-downforce Z-Mode, costing 14 km/h on the two long straights.",
        "opts": ["🧠 Maximize Battery Deployment on Straights & Attack in Sector 3", "🔧 Pit for a Full Hydraulic Rebuild", "🛑 Retire From P5"],
        "why": "High-downforce Z-Mode actually helps in Yas Marina's twisty Sector 3 — smart battery deployment on the straights salvages solid points."
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 25/70 · Canada · Brake-By-Wire Glitch (Rear Locking)",
        "ctx": "Rear brakes are intermittently locking into the Turn 10 hairpin. Engineer sends a multi-switch fail-safe reset.",
        "opts": ["🎛️ Apply Fail-Safe Map + Shift Brake Balance Forward +2%", "🔥 Keep Slamming Brakes Normally", "⚡ Pit for New Brake Discs"],
        "why": "Applying the steer-wheel fail-safe map and moving brake bias forward stabilizes braking immediately without losing 22s in the pits."
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 48/53 · Suzuka · Tear-Off Visor Stuck in Front Brake Duct",
        "ctx": "Front-right brake temp shoots to 1,050°C because a visor tear-off blocked the cooling duct. 5 laps left in P6.",
        "opts": ["❄️ Shift Brake Balance Rearward & Lift-Coast to Nurse Home", "🔧 Box to Pull Out Tear-Off (Drop to P13)", "🔥 Brake Later & Harder"],
        "why": "With only 5 laps left, shifting brake bias rearward and lifting early keeps the front-right alive and saves P6!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 8/50 · Jeddah · Starting P20 After Engine Penalty",
        "ctx": "You have the fastest car on the grid, starting P20 on a high-SC street circuit. Which starting tyre maximizes upside?",
        "opts": ["⚪ Start on Hards (Go Ultra-Long & Catch a Mid-Race SC)", "🔴 Start on Softs & Pit Into Traffic on Lap 10", "🟢 Start on Intermediates"],
        "why": "Starting P20 on Hards lets you clear midfield traffic while others pit early, and a mid-race SC hands you a cheap stop straight into the top 3!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 15/70 · Hungary · Qualifying P18 on Wet-to-Dry Sunday",
        "ctx": "Track is damp at the start, drying fast by Lap 12. You have nothing to lose from P18.",
        "opts": ["🚀 Pit 2 Laps Earlier Than Leaders for Slicks (Bold Undercut)", "🟢 Copy the Leaders Lap-for-Lap & Stay P18", "🔵 Start on Full Wets"],
        "why": "From P18, copying the leaders keeps you P18 — taking the early slick gamble in clean air is how backmarkers jump into the top 8!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 37/57 · Bahrain · Clutch Bite-Point Slip Warning Before Pit Stop",
        "ctx": "Telemetry detects clutch slip before your final pit stop. A stalled engine in the pit box ruins the race.",
        "opts": ["🎛️ Run Clutch Calibration Burnout on Pit Entry & Extra-Clean Launch", "🔥 Drop Clutch at Maximum RPM", "⏳ Skip Mandatory Second Compound"],
        "why": "Recalibrating the clutch bite point on pit entry prevents an anti-stall delay and ensures a crisp 2.2s getaway."
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 62/71 · Interlagos · Safety Car Restart With Lapped Cars Between P1 & P2",
        "ctx": "Race Control announces lapped cars WILL unlap themselves before the restart. You are P2 on fresh Softs, P1 is on old Hards.",
        "opts": ["🔥 Warm Front Tyres Hard on Lap 63 & Attack Immediately at Turn 1!", "⏳ Conserve Tyres for 5 Laps After Restart", "⚡ Pit Again for Mediums"],
        "why": "With lapped cars cleared out of the way, you're right on P1's gearbox — peak tyre temp at the restart line wins Turn 1 immediately!"
    },
    {
        "cat": "Crisis Management",
        "title": "Lap 1/57 · Lusail · Pit Wall Radio Fails Completely!",
        "ctx": "Your pit-to-car radio dies on Lap 15. Your tyres are degrading and your pit window is Lap 20.",
        "opts": ["📋 Watch Pit Board Every Lap & Follow Pre-Race Plan A Signals", "⚡ Guess Randomly & Dive Into Pits Unannounced", "🛑 Retire Because Radio Died"],
        "why": "F1 teams always have pit-board backup codes (BOX, PLAN A/B, GAP) — diving in unannounced means no tyres ready in the box!"
    },
]
