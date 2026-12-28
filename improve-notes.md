# F1 Battle Radar improvement notes

The strongest opportunity for **F1 Zero to Engineer** is to connect the archive, telemetry, engineering simulations and games. A fan should be able to discover a race, understand a decision, try it themselves and come back tomorrow for a fresh challenge.

- [Current strengths and opportunities](#current-strengths-and-opportunities)
- [New games](#new-games)
- [Arcade improvements](#arcade-improvements)
- [F1 Academy](#f1-academy)
- [Editorial content](#editorial-content)
- [Driver and circuit pages](#driver-and-circuit-pages)
- [Race weekend experience](#race-weekend-experience)
- [Navigation](#navigation)
- [Development roadmap](#development-roadmap)
- [Technical review](#technical-review)

## Current strengths and opportunities

| Section | Potential out of 5 | Opportunity |
|---|---:|---|
| Telemetry and Battle Radar | 5 | Interactive race analysis |
| F1 Predict Lab | 5 | Engineering challenges |
| Games | 4 | Progression and replayability |
| Historical encyclopedia | 4 | Storytelling and discovery |
| Strategy calculator | 4 | Real race scenarios |
| Knowledge Hub | 3 | Structured learning |
| Weekend Predictor | 4 | Competition and leagues |
| Community features | 2 | Social engagement |

These ratings are editorial judgments based on a repository review. Visitor analytics and retention data were unavailable. The scenarios, scores and targets below are illustrative. Verify historical details and calibrate simulation targets before publication.

Three experiences could define the project.

- **F1 Daily** gives fans a shared two-minute challenge every day.
- **Zero to Engineer Academy** takes beginners through progressively deeper engineering concepts.
- **Race Engineer Career** lets players apply those lessons across a season and compete with friends.

## New games

### 1. Race Engineer Career Mode

Make this the long-term flagship. Start as a junior engineer managing tyres, then earn responsibility for fuel, battery deployment, weather calls, safety cars, driver instructions, development, budgets and two-car strategy.

```text
BRITISH GRAND PRIX                     LAP 34 / 52
Position       P3             Gap ahead       1.8 s
Gap behind     16.4 s         Tyres           Medium, 24 laps
Chance of rain 65%            Battery         43%

Driver radio
“I'm losing the rear tyres. What are we doing?”

[ Box for hards ]    [ Extend three laps ]
[ Wait for rain ]    [ Push for an undercut ]
```

Carry the consequences of each decision into the next lap and the rest of the season. Reuse the Strategy Calculator, Predict Lab, telemetry engine and 105 Pit Strategy Boss scenarios. Start with one playable race before building a full season.

| Rank | Responsibility |
|---|---|
| Junior Engineer | Tyre decisions |
| Performance Engineer | Setup and telemetry |
| Race Engineer | Complete race management |
| Chief Strategist | Two-car strategy |
| Technical Director | Car development |
| Team Principal | Entire team management |

### 2. Rewrite F1 History

Pause a historical race at a decisive moment. Reveal only what the player could have known at that point. Ask for a decision, then show what actually happened, the simulated alternative, estimated positions gained or lost, the engineering explanation and a link to the original race page. Label recorded events and simulated outcomes separately.

| Race | Player challenge |
|---|---|
| Abu Dhabi 2021 | Manage the final safety car |
| Russia 2021 | Decide when Norris should switch to intermediates |
| Brazil 2008 | Protect Hamilton's championship |
| Monaco 2022 | Manage Ferrari's wet-weather strategy |
| Germany 2019 | Survive changing conditions |
| Hungary 2021 | Decide when to change to slicks |
| Sakhir 2020 | Manage Russell's pit strategy |
| Canada 2011 | Recover through a chaotic wet race |

Promote each challenge with a question such as *Could you have won the 2021 Russian GP for Lando Norris?* Link directly to the decision and keep the result hidden until the player commits.

### 3. Telemetry Detective

Show two anonymous driver traces aligned by distance. Ask players to identify where time was gained or lost, then highlight the relevant section of the graph and explain the evidence.

**Example round** — Driver B lost 0.240 seconds through Turn 1. Which explanation does the trace support?

- A. Earlier braking
- B. Lower corner exit speed
- C. Insufficient battery deployment
- D. Higher aerodynamic drag

Other rounds could ask players to find the later braking point, locate a time loss, recognize lift and coast, identify a faster qualifying lap or guess a circuit from its speed trace. Explore wheelspin, missed apexes and possible energy clipping only where the data supports those conclusions. Avoid scoring a hidden cause as certain when several explanations fit.

### 4. Build the Fastest F1 Car

Turn Predict Lab into a weekly circuit competition with a fixed budget, constraints and measurable goals.

```text
MONZA ENGINEERING CHALLENGE
Budget remaining       $4,200,000
Target lap             1:21.500
Personal best          1:22.143

Front wing             ━━━●━━━━━━
Rear wing              ━━●━━━━━━━
Ride height            ━━━━●━━━━━
Brake balance          ━━━━━●━━━━
ERS deployment         ━━━━━━━●━━

[ Run simulation ]

Top speed              351 km/h
Cornering              74/100
Tyre wear              82/100
Energy usage           91/100
```

Rotate objectives across qualifying pace, tyre life, wet-weather setup, straight-line speed, race-distance performance and fastest car under budget. Explain the trade-offs behind each result.

### 5. Team Radio Simulator

Expand Famous Team Radio into a timed communication game. Use original scripted dialogue and show the consequences of delayed or poor responses.

> “I'm losing power on the straights!”

Offer instructions to change energy deployment, lift and coast, change brake balance, box immediately or investigate telemetry. Give players enough evidence to choose and explain what the engineer should check next.

### 6. FIA Steward Academy

Expand Steward Verdict into an investigation. Provide an incident animation, onboard perspectives, circuit layout, positions, braking traces, relevant season-specific rules and comparable decisions.

Let players select a racing incident, no further action, a five-second or ten-second penalty, a drive-through or a grid penalty as appropriate. Reveal the historical decision and reasoning after voting. Add community voting percentages once shared storage is available.

### 7. Additional game ideas

| Game | Concept | Effort | Priority |
|---|---|---|---|
| Guess the Race | Identify a GP from five historical clues | Low | Very high |
| F1 Career Path | Reveal career details progressively | Low | High |
| Championship Survivor | Make decisions across a championship | High | High |
| Build Your Dream Team | Pick historical drivers and cars within budget | Medium | Very high |
| F1 Auction | Bid for drivers, engineers and upgrades | Medium | High |
| Find the Racing Line | Draw an ideal line through corners | Medium | Very high |
| Guess the Track by Elevation | Identify elevation profiles | Low | High |
| F1 Transfer Market | Manage contracts and team changes | High | Medium |
| Pit Crew Manager | Coordinate an entire pit crew | Medium | High |
| F1 Geography | Locate historic circuits on a world map | Low | High |
| Guess the Lap Time | Estimate times from circuit and car details | Low | Medium |
| F1 Data Detective | Solve historical statistical mysteries | Medium | High |
| Who Am I? | Guess drivers from progressive clues | Low | High |
| Design a Circuit | Create a track and simulate its characteristics | High | High |
| F1 Escape Room | Solve connected engineering puzzles | Medium | Medium |
| Spot the Regulation Violation | Identify illegal car design features | Medium | High |
| Race Control | Decide flags, safety cars and restarts | Medium | Very high |

## Arcade improvements

### Daily Paddock Challenge

Give everyone the same five questions each day. Use a date and a versioned question set to generate repeatable rounds on GitHub Pages. Save personal stats and daily streaks locally. Include a challenge archive, spoiler-free sharing and a weekly championship.

```text
DAILY PADDOCK CHALLENGE       #142 · December 28
🟩 Guess the Driver                         100 XP
🟩 Identify the Circuit                     100 XP
🟨 Team Radio                                50 XP
🟩 Strategy Decision                        100 XP
⬜ Telemetry Detective                       -- XP

12-day streak                           350/500 XP
```

### Player progression

Expand the existing best streak, reaction time and pit-stop records into a persistent profile. Keep arcade levels separate from career responsibilities. Explain that browser-local progress stays on that device.

| Level | Title |
|---|---|
| 1–5 | Rookie Fan |
| 6–10 | Paddock Regular |
| 11–20 | F4 Driver |
| 21–30 | F3 Driver |
| 31–40 | F2 Driver |
| 41–50 | F1 Rookie |
| 51–60 | Race Winner |
| 61–75 | World Champion |
| 76–90 | F1 Legend |
| 91–100 | Paddock Master |

### Achievements

- **Triple Crown** — Win in three game categories.
- **Lightning Reflexes** — React in under 200 ms.
- **Master Strategist** — Complete 20 strategy scenarios correctly.
- **Rain Master** — Complete five wet-weather challenges.
- **Data Scientist** — Solve 50 telemetry questions.
- **Perfect Pit Crew** — Complete a pit stop in under 1.8 seconds.
- **Walking Encyclopedia** — Answer 500 historical questions.
- **Always on Track** — Maintain a 30-day streak.

### Difficulty and eras

Offer Rookie for beginners, Intermediate for regular viewers, Expert for dedicated fans, Engineer for technical challenges and Legendary for historians. Let players select eras such as the 1980s, V10 era, hybrid era and modern F1.

### Shareable results

The current Copy Score action points to the arcade homepage. Give each game a dedicated URL and each challenge a stable ID so a friend can play the same round. Offer downloadable cards in 1080 × 1920 for Stories and 1080 × 1350 for posts on @f1zerotoengineer.

```text
     F1 ZERO TO ENGINEER
     TELEMETRY DETECTIVE
           9 / 10
        RACE ENGINEER

        🟩🟩🟩🟩🟩
        🟩🟩🟥🟩🟩

       Can you beat me?
      f1predict.vafa.one
```

## F1 Academy

Organize the 44 Knowledge Hub entries into a learning path. Each lesson should let fans **learn → visualize → experiment → play → earn XP**. An undercut lesson could explain the concept, visualize the time gap, launch the strategy calculator, offer a pit-wall challenge and open the relevant lap of a real replay.

| Level | Curriculum |
|---|---|
| 1. Understanding Formula 1 | Weekend format, qualifying, championship points, flags, safety cars, compounds, basic strategy and overtaking |
| 2. Understanding the car | Aerodynamics, downforce, drag, wings, ground effect, suspension, brakes, power units, energy recovery and active aero |
| 3. Race engineering | Undercut, overcut, degradation, fuel correction, track evolution, pit loss, safety car probability, dirty air and temperature management |
| 4. Telemetry analysis | Speed traces, throttle, brakes, racing lines, delta time, corner entry and exit, energy management and performance loss |
| 5. Advanced engineering | Vehicle dynamics, load transfer, tyre slip angle, aerodynamic balance, suspension geometry, simulation models, Monte Carlo strategy and machine learning |

## Editorial content

Create **F1 Explained**. Use database-generated charts and tables alongside editorial interpretation, sources and methodology. Link each story to a relevant game, lesson or replay.

### Race analysis

- How did Button win Canada 2011?
- Why did Norris lose Russia 2021?
- What went wrong with Ferrari at Monaco 2022?
- How did Mercedes dominate the early hybrid era?
- Why is Singapore so physically demanding?
- Why is overtaking so difficult at Monaco?

### Engineering articles

- Why does an F1 car produce sparks?
- What makes a qualifying lap different from a race lap?
- Why do drivers weave behind the safety car?
- What causes tyre graining and blistering?
- Why do F1 cars sometimes struggle behind another car?
- How does an F1 differential work?
- How much does fuel affect lap time?
- What happens when an F1 battery runs low?

### Data-driven investigations

- Which drivers gained the most positions on opening laps?
- Which circuits produce the most overtakes?
- Who performs best in wet conditions?
- Which teammates were closest in qualifying?
- Which championship was the most competitive?
- Which pole sitters converted the fewest wins?
- Which teams historically performed best after regulation changes?

## Driver and circuit pages

**Driver profiles** should combine career timelines, championship progression, teammate comparisons, qualifying versus race performance, comeback races, signature victories, circuit performance, milestones and an interactive career map. Offer driver-specific quizzes and relevant telemetry replays. An Alonso profile could lead straight into a career quiz, teammate comparison or race replay.

**Circuit guides** should combine existing 3D geometry with corner guides, elevation profiles, racing lines, braking zones, overtaking opportunities, recommended setups, pit-loss estimates, famous incidents and historical layouts. Connect them to strategy simulations and circuit-specific challenges.

In **Drive Like an Engineer**, let the visitor select a corner and explore braking, positioning, apex and exit technique.

## Race weekend experience

Make the homepage a Grand Prix hub during race weekends. Feature the event countdown, schedule and circuit guide.

| Stage | Example activities for Suzuka |
|---|---|
| Before | Lock predictions, try a Japanese GP quiz, optimize a Suzuka setup and explore classic races |
| During | Follow Battle Radar, telemetry, strategy and team radio where live data is available |
| After | Review results, standings and analysis, recreate the decisive strategy and see prediction scores |

Expand Weekend Predictor with season points, accuracy history, private friend leagues, head-to-head picks, confidence multipliers and championship predictions. Add picks for driver of the day, first retirement, winning margin and pit-stop count. Private leagues and verified global rankings require shared backend storage.

## Navigation

| Destination | Contents |
|---|---|
| Race Center | Calendar, results, standings and Battle Radar |
| Play | Arcade, daily challenge, career mode and multiplayer |
| Learn | Academy, engineering articles and glossary |
| Engineering Lab | Setup, aerodynamics, strategy and telemetry |
| Explore | Drivers, teams, circuits, records and comparisons |
| Predict | Weekend predictions, leagues and leaderboards |

Give the homepage four prominent actions. Keep the historical database accessible through search and Explore.

- Play Today's Challenge
- Explore the Next Grand Prix
- Become a Race Engineer
- Analyze a Real Race

## Development roadmap

Prioritize replayability in the existing arcade. Use the daily challenge and shareable results to test demand while developing the larger career experience.

| Order | Feature | Estimated effort | Expected impact | Status |
|---:|---|---|---|---|
| 1 | Daily challenges and streaks | Low | Very high | Done (`/games/daily/`, 14-day archive, streaks, spoiler-free share) |
| 2 | Individual game URLs and shareable images | Low | Very high | Done (38 `/games/<slug>/` pages + `sitemap.xml` + 1080×1920 / 1080×1350 PNG cards) |
| 3 | XP, achievements and profiles | Medium | Very high | Done (`paddock-gamification.js`: 100 levels, 9 achievements, HUD & JSON export) |
| 4 | Rewrite F1 History | Medium | Very high | Done (`/games/rewrite/`, 8 iconic races separating history vs simulation) |
| 5 | Interactive F1 Academy | Medium | Very high | Done (`/academy/`, 5 levels, 47 interactive lessons with XP & tool/game links) |
| 6 | Telemetry Detective | Medium | Very high | Done (`/games/telemetry/`, distance-aligned speed/throttle traces) |
| 7 | Race weekend hub | Medium | High | Done (`/weekend/`: dedicated Race Weekend Hub with live next-GP countdown, 24-round preview & Before/During/After flow; clean homepage) |
| 8 | Engineering Lab challenges | Medium | High | Done (`/lab/`: 6 rotating circuit setup challenges, live constraint chips, +150 XP & share card) |
| 9 | Prediction leagues | High | High | Done (`/predict/`: serverless Friend Leagues via invite links, 2× Joker, DOTD/Margin/Stops, season scoring & accuracy) |
| 10 | Race Engineer Career Mode | High | Very high | Done (`/career/`: 6-race Junior Engineer → Team Principal season, R&D upgrades, consequential pit-wall radio & XP) |

Track daily challenge completion, next-day returns, shared challenge opens and how often a lesson leads to a game or replay. Use those results to revisit priorities.

## Technical review

The shared Rust prediction engine, causal feature extraction, ML integration and static deployment provide a useful foundation. The issues below were fixed and covered by unit/regression tests (`cargo test`: 10/10 passing).

| Priority | Risk | Status | Fix implemented |
|---|---|---|---|
| High | [Live polling](src/server.rs) advances one timestamp across independently fetched feeds, dropping late events | Fixed | Added `LiveEventDeduplicator` with a 30s overlapping window, event deduplication and bounded reordering |
| High | [Outcome resolution](src/engine.rs) can count a pit-related position change after the 45-second suppression expires within a 90-second alert | Fixed | Pending alerts are invalidated (`CANCELLED`) whenever either driver pits at or after the alert timestamp |
| High | [Replay cache](src/openf1.rs) treats the first downloaded file as proof of a complete session | Fixed | Atomic `.tmp` writes + `.complete` marker and `is_session_cached` validation across all required endpoints |
| Medium | [Replay switching](src/server.rs) can let an older slow request replace a newer session | Fixed | Monotonic `generation` counter in `ActiveStream` discards superseded switches before playback starts |
| Medium | [Interval handling](src/engine.rs) can reuse stale gaps after missing measurements | Fixed | Clears `d.interval_s = None` when an interval measurement is missing or non-positive |
| Medium | [Outcome timing](src/engine.rs) can award an overtake after the 90-second deadline | Fixed | Enforces `elapsed_ms > 90_000` before evaluating an overtake |
| Low | Python bytecode under `scripts/__pycache__/` is tracked | Fixed | Untracked `scripts/__pycache__/` from git and added `__pycache__/` and `*.py[cod]` to `.gitignore` |

Remaining architectural follow-up: split [web/index.html](web/index.html) into maintainable JavaScript modules as new frontend features are added.
