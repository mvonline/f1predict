#!/usr/bin/env python3
"""Generate the Interactive Zero-to-Engineer F1 Academy under docs/academy/index.html.
Organizes all 44 Knowledge Hub concepts into a 5-level learning path:
Learn -> Visualize -> Experiment -> Play -> Earn XP (shared with F1Gamification).
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar
from build_glossary import TERMS


def slugify_lesson(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "lesson"


LEVELS = [
    {
        "num": 1,
        "id": "level-1",
        "title": "Level 1 · Understanding Formula 1",
        "subtitle": "Flags, penalties, qualifying rules, track limits, and how a Grand Prix weekend works.",
        "badge": "BEGINNER",
        "color": "#00d26a",
        "cats": {"flags", "penalties", "rules"},
        "tool_url": "/calendar/",
        "tool_label": "Explore Race Calendar",
        "game_url": "/games/steward/",
        "game_label": "Play FIA Steward Verdict",
    },
    {
        "num": 2,
        "id": "level-2",
        "title": "Level 2 · Understanding the Car",
        "subtitle": "Aerodynamics, ground effect, active aero (X/Z-Mode), power units, MGU-K and dirty air.",
        "badge": "CAR TECH",
        "color": "#00d2be",
        "cats": {"aero", "power"},
        "tool_url": "/lab/",
        "tool_label": "Experiment in Predict Lab",
        "game_url": "/games/car/",
        "game_label": "Play Who Built This Car?",
    },
    {
        "num": 3,
        "id": "level-3",
        "title": "Level 3 · Race Engineering & Pit Strategy",
        "subtitle": "Undercut, overcut, tyre cliff, Safety Car deltas, double stacks, graining & blistering.",
        "badge": "PIT WALL",
        "color": "#ffd600",
        "cats": {"strategy"},
        "tool_url": "/strategy/",
        "tool_label": "Launch Strategy Calculator",
        "game_url": "/games/strategy/",
        "game_label": "Play Pit Strategy Boss",
    },
    {
        "num": 4,
        "id": "level-4",
        "title": "Level 4 · Telemetry Analysis",
        "subtitle": "Speed traps, mini-sectors, brake migration, lift-and-coast, and fuel-load lap-time physics.",
        "badge": "DATA",
        "color": "#c084fc",
        "cats": {"telemetry"},
        "tool_url": "/telemetry/",
        "tool_label": "Open Live Telemetry",
        "game_url": "/games/telemetry/",
        "game_label": "Play Telemetry Detective",
    },
]

# Level 5: Advanced Engineering capstones (connecting Predict Lab, Monte Carlo Strategy & Replays)
ADVANCED_LESSONS = [
    (
        "Monte Carlo Race Strategy & Pit-Window Modeling",
        "Simulating thousands of race outcomes with Safety Car probability, tyre degradation curves, and pit-loss deltas to find the highest-expected-value stop lap.",
        "Run live stint comparisons and Safety Car scenarios in the Strategy Calculator, then test your instincts in Rewrite F1 History.",
        "/strategy/",
        "Open Strategy Calculator",
        "/games/rewrite/",
        "Play Rewrite F1 History",
    ),
    (
        "Aero Balance, Setup Trade-offs & Lap-Time Sensitivity",
        "Balancing front/rear wing downforce, ride height, and drag coefficient across high-speed power circuits (Monza) versus high-downforce tracks (Monaco, Hungaroring).",
        "Tune car setup parameters and inspect lap-time trade-offs inside F1 Predict Lab.",
        "/lab/",
        "Open F1 Predict Lab",
        "/games/cduel/",
        "Play Circuit Showdown",
    ),
    (
        "Causal Overtake Prediction & Battle Radar ML",
        "How Battle Radar extracts strictly causal features (closing rate over 5/15/30/60s, tyre age delta, compound offset, gap stability) with zero future leakage to predict passes 90 seconds ahead.",
        "Inspect real race replays and live overtake probability curves in Battle Radar.",
        "/telemetry/",
        "Analyze Real Race Replay",
        "/games/daily/",
        "Play Daily Paddock Challenge",
    ),
]


def clean_link(link: str) -> str:
    # Upgrade legacy /games/?game=X links to dedicated /games/X/ URLs
    m = re.match(r"^/games/\?game=([a-z0-9_-]+)$", link)
    if m:
        return f"/games/{m.group(1)}/"
    return link


def main():
    os.makedirs("docs/academy", exist_ok=True)
    title = "F1 Zero-to-Engineer Academy · Interactive 5-Level Learning Path · F1 Battle Radar"
    desc = (
        "Learn Formula 1 engineering step by step across 5 levels: FIA rules & flags, aerodynamics & 2026 power units, "
        "pit strategy, telemetry analysis, and advanced race engineering. Visualize, experiment, play & earn XP."
    )

    sections_html = []
    lesson_meta = []

    for lvl in LEVELS:
        items = [t for t in TERMS if t[1] in lvl["cats"]]
        cards_html = []
        for name, cat, tag, body, note, raw_link in items:
            lid = f"l{lvl['num']}-{slugify_lesson(name)}"
            lesson_meta.append({"id": lid, "level": lvl["num"], "title": name})
            exp_url = clean_link(raw_link)
            cards_html.append(
                f'<article class="ac-card" data-lid="{lid}" data-level="{lvl["num"]}">'
                f'<div class="ac-head"><h3>{html.escape(name)}</h3><span class="ac-tag">{html.escape(tag)}</span></div>'
                f'<p class="ac-body">{html.escape(body)}</p>'
                f'<div class="ac-note">💡 {html.escape(note)}</div>'
                f'<div class="ac-actions">'
                f'<a class="ac-link" href="{exp_url}">🔬 Visualize / Explore →</a>'
                f'<a class="ac-link" href="{lvl["game_url"]}">🎮 {html.escape(lvl["game_label"])}</a>'
                f'<button class="ac-done-btn" type="button" data-complete="{lid}">✓ Mark Complete (+50 XP)</button>'
                f'</div></article>'
            )
        sections_html.append(
            f'<section class="ac-level" id="{lvl["id"]}" data-lvl="{lvl["num"]}">'
            f'<div class="ac-lvl-hdr" style="border-left-color:{lvl["color"]}">'
            f'<div><span class="ac-lvl-badge" style="color:{lvl["color"]}">{lvl["badge"]}</span>'
            f'<h2>{html.escape(lvl["title"])}</h2>'
            f'<p>{html.escape(lvl["subtitle"])}</p></div>'
            f'<div class="ac-lvl-right">'
            f'<div class="ac-lvl-prog"><span data-lvl-count="{lvl["num"]}">0/{len(items)}</span> completed</div>'
            f'<div class="ac-lvl-links"><a class="sb-btn" href="{lvl["tool_url"]}">⚙️ {html.escape(lvl["tool_label"])}</a>'
            f'<a class="sb-btn" href="{lvl["game_url"]}">🎮 {html.escape(lvl["game_label"])}</a></div>'
            f'</div></div>'
            f'<div class="ac-grid">{"".join(cards_html)}</div>'
            f'</section>'
        )

    # Level 5 Advanced Engineering
    adv_cards = []
    for name, body, note, t_url, t_lbl, g_url, g_lbl in ADVANCED_LESSONS:
        lid = f"l5-{slugify_lesson(name)}"
        lesson_meta.append({"id": lid, "level": 5, "title": name})
        adv_cards.append(
            f'<article class="ac-card" data-lid="{lid}" data-level="5">'
            f'<div class="ac-head"><h3>{html.escape(name)}</h3><span class="ac-tag">CAPSTONE</span></div>'
            f'<p class="ac-body">{html.escape(body)}</p>'
            f'<div class="ac-note">🧪 {html.escape(note)}</div>'
            f'<div class="ac-actions">'
            f'<a class="ac-link" href="{t_url}">⚙️ {html.escape(t_lbl)} →</a>'
            f'<a class="ac-link" href="{g_url}">🎮 {html.escape(g_lbl)}</a>'
            f'<button class="ac-done-btn" type="button" data-complete="{lid}">✓ Complete Capstone (+100 XP)</button>'
            f'</div></article>'
        )
    sections_html.append(
        f'<section class="ac-level" id="level-5" data-lvl="5">'
        f'<div class="ac-lvl-hdr" style="border-left-color:#ff6b66">'
        f'<div><span class="ac-lvl-badge" style="color:#ff6b66">ADVANCED</span>'
        f'<h2>Level 5 · Advanced Race Engineering</h2>'
        f'<p>Monte Carlo pit strategy, setup optimization, and causal ML battle prediction.</p></div>'
        f'<div class="ac-lvl-right">'
        f'<div class="ac-lvl-prog"><span data-lvl-count="5">0/{len(ADVANCED_LESSONS)}</span> completed</div>'
        f'<div class="ac-lvl-links"><a class="sb-btn" href="/lab/">🧪 Open Predict Lab</a>'
        f'<a class="sb-btn" href="/games/daily/">📅 Daily Challenge</a></div>'
        f'</div></div>'
        f'<div class="ac-grid">{"".join(adv_cards)}</div>'
        f'</section>'
    )

    ld_course = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": "F1 Zero-to-Engineer Academy",
        "description": desc,
        "provider": {"@type": "Organization", "name": "F1 Battle Radar", "sameAs": BASE_URL},
        "url": f"{BASE_URL}/academy/",
    }

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/academy/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/academy/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_course, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:30px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14.5px;max-width:860px}}
    .paddock-profile-hud{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--cyan);border-radius:10px;padding:10px 14px;margin-bottom:14px}}
    .pp-left{{display:flex;align-items:center;gap:10px;min-width:220px}}
    .pp-badge{{background:linear-gradient(135deg,var(--f1-red),#ff5b2e);color:#fff;font-weight:900;font-size:12px;padding:5px 9px;border-radius:6px}}
    .pp-meta{{display:flex;flex-direction:column;gap:4px;min-width:160px}}
    .pp-title{{font-weight:800;font-size:13.5px;display:flex;align-items:center;gap:8px}}
    .pp-xp{{font-size:12px;color:var(--yellow);font-weight:800}}
    .pp-bar{{height:6px;width:180px;max-width:100%;background:var(--border);border-radius:4px;overflow:hidden}}
    .pp-bar>span{{display:block;height:100%;background:linear-gradient(90deg,var(--cyan),var(--green))}}
    .pp-right{{display:flex;flex-wrap:wrap;align-items:center;gap:8px}}
    .pp-chip{{background:var(--input-bg);border:1px solid var(--border);border-radius:6px;padding:5px 9px;font-size:12px;color:var(--text-soft)}}
    .sb-btn{{background:var(--surface-hi);color:var(--text);border:1px solid var(--border-hi);border-radius:6px;padding:6px 11px;font-size:12px;font-weight:700;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:5px}}
    .sb-btn:hover{{border-color:var(--cyan);color:var(--cyan);text-decoration:none}}
    .ac-hero-bar{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px 16px;margin-bottom:20px}}
    .ac-loop{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:12.5px;font-weight:800;color:var(--cyan)}}
    .ac-pill-nav{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}}
    .ac-pill{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi);border-radius:99px;padding:6px 12px;font-size:12px;font-weight:700;cursor:pointer}}
    .ac-pill.on,.ac-pill:hover{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .ac-level{{margin-bottom:28px}}
    .ac-level.hide{{display:none}}
    .ac-lvl-hdr{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;background:var(--surface);border:1px solid var(--border);border-left:5px solid var(--cyan);border-radius:10px;padding:14px 16px;margin-bottom:12px}}
    .ac-lvl-hdr h2{{margin:2px 0 4px;font-size:20px}}
    .ac-lvl-hdr p{{margin:0;font-size:13px;color:var(--muted)}}
    .ac-lvl-badge{{font-family:ui-monospace,monospace;font-size:10.5px;font-weight:900;letter-spacing:1px}}
    .ac-lvl-right{{display:flex;flex-direction:column;align-items:flex-end;gap:6px}}
    .ac-lvl-prog{{font-size:12.5px;font-weight:800;color:var(--yellow)}}
    .ac-lvl-links{{display:flex;flex-wrap:wrap;gap:6px}}
    .ac-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(350px,1fr));gap:12px}}
    @media(max-width:520px){{.ac-grid{{grid-template-columns:1fr}}}}
    .ac-card{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:15px 16px;display:flex;flex-direction:column;gap:8px;transition:border-color .15s}}
    .ac-card.done{{border-color:var(--green);background:rgba(0,210,106,.06)}}
    .ac-head{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}}
    .ac-card h3{{margin:0;font-size:15.5px}}
    .ac-tag{{font-family:ui-monospace,monospace;font-size:10px;font-weight:800;padding:3px 7px;border-radius:4px;background:var(--surface-hi);color:var(--cyan);white-space:nowrap}}
    .ac-body{{margin:0;font-size:13.5px;color:var(--text-soft);flex:1}}
    .ac-note{{font-size:12px;color:var(--muted);background:var(--input-bg);border-radius:6px;padding:7px 9px}}
    .ac-actions{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding-top:8px;border-top:1px solid var(--border)}}
    .ac-link{{font-size:12px;font-weight:800;color:var(--cyan)}}
    .ac-done-btn{{background:var(--surface-hi);color:var(--text);border:1px solid var(--border-hi);border-radius:6px;padding:6px 10px;font-size:12px;font-weight:800;cursor:pointer}}
    .ac-done-btn:hover{{border-color:var(--green);color:var(--green)}}
    .ac-card.done .ac-done-btn{{background:rgba(0,210,106,.18);border-color:var(--green);color:var(--green)}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("glossary")}

  <h1>🎓 F1 Zero-to-Engineer Academy</h1>
  <p class="lead">A structured 5-level Formula 1 engineering curriculum built from all {len(TERMS)} Knowledge Hub concepts plus advanced capstones. Every lesson connects theory directly to live telemetry, simulators, and games.</p>

  <section class="paddock-profile-hud" id="paddock-profile-hud" aria-label="Player Profile and XP"></section>

  <section class="ac-hero-bar">
    <div class="ac-loop">📖 LEARN → 📊 VISUALIZE → ⚙️ EXPERIMENT → 🎮 PLAY → ⭐ EARN XP</div>
    <div style="font-size:13.5px;font-weight:800">Academy Progress: <span id="ac-total-prog" style="color:var(--green)">0 / {len(lesson_meta)}</span> (<span id="ac-total-pct">0%</span>)</div>
  </section>

  <div class="ac-pill-nav">
    <button class="ac-pill on" data-f="all">All 5 Levels ({len(lesson_meta)})</button>
    <button class="ac-pill" data-f="1">Level 1 · Rules &amp; Flags</button>
    <button class="ac-pill" data-f="2">Level 2 · The Car</button>
    <button class="ac-pill" data-f="3">Level 3 · Race Engineering</button>
    <button class="ac-pill" data-f="4">Level 4 · Telemetry</button>
    <button class="ac-pill" data-f="5">Level 5 · Advanced</button>
    <a class="sb-btn" href="/glossary/">📚 Searchable Glossary View</a>
  </div>

  {"".join(sections_html)}

  <footer>
    <span>F1 Battle Radar · Zero-to-Engineer Academy · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/games/daily/">Daily Challenge</a> · <a href="{BASE_URL}/games/">38 F1 Games</a> · <a href="{BASE_URL}/strategy/">Strategy Calculator</a> · <a href="{BASE_URL}/lab/">Predict Lab</a></span>
  </footer>
</div>
<script src="../games/paddock-gamification.js"></script>
<script>
(function(){{
  const DONE_KEY = 'f1academy_done_v1';
  const TOTAL = {len(lesson_meta)};
  function loadDone() {{
    try {{ return JSON.parse(localStorage.getItem(DONE_KEY) || '{{}}'); }} catch (e) {{ return {{}}; }}
  }}
  function saveDone(obj) {{
    try {{ localStorage.setItem(DONE_KEY, JSON.stringify(obj)); }} catch (e) {{}}
  }}
  function syncUI() {{
    const done = loadDone();
    let totalDone = 0;
    const perLvl = {{1:[0,0], 2:[0,0], 3:[0,0], 4:[0,0], 5:[0,0]}};
    document.querySelectorAll('.ac-card').forEach(card => {{
      const lid = card.dataset.lid;
      const lvl = Number(card.dataset.level);
      perLvl[lvl][1]++;
      const isDone = Boolean(done[lid]);
      card.classList.toggle('done', isDone);
      const btn = card.querySelector('.ac-done-btn');
      if (isDone) {{
        totalDone++;
        perLvl[lvl][0]++;
        btn.textContent = '✅ Completed';
      }} else {{
        btn.textContent = lvl === 5 ? '✓ Complete Capstone (+100 XP)' : '✓ Mark Complete (+50 XP)';
      }}
    }});
    Object.entries(perLvl).forEach(([lvl, [d, tot]]) => {{
      const el = document.querySelector(`[data-lvl-count="${{lvl}}"]`);
      if (el) el.textContent = `${{d}}/${{tot}}`;
    }});
    document.getElementById('ac-total-prog').textContent = `${{totalDone}} / ${{TOTAL}}`;
    document.getElementById('ac-total-pct').textContent = `${{Math.round((totalDone / Math.max(1, TOTAL)) * 100)}}%`;
    if (window.F1Gamification) window.F1Gamification.renderProfileHud();
  }}

  document.querySelectorAll('.ac-done-btn').forEach(btn => {{
    btn.onclick = () => {{
      const lid = btn.dataset.complete;
      const card = btn.closest('.ac-card');
      const lvl = Number(card.dataset.level);
      const done = loadDone();
      if (done[lid]) {{
        delete done[lid];
        saveDone(done);
        syncUI();
        return;
      }}
      done[lid] = new Date().toISOString().slice(0, 10);
      saveDone(done);
      if (window.F1Gamification) {{
        const xp = lvl === 5 ? 100 : 50;
        window.F1Gamification.awardXP(xp, {{
          played: true,
          correct: true,
          strategy: lvl === 3 || lvl === 5,
          telemetry: lvl === 4,
          historical: lvl === 1,
        }});
        window.F1Gamification.showToast(`🎓 Lesson Completed! <b>+${{xp}} XP</b>`, '#00d26a');
      }}
      syncUI();
    }};
  }});

  document.querySelectorAll('.ac-pill').forEach(p => {{
    p.onclick = () => {{
      document.querySelectorAll('.ac-pill').forEach(x => x.classList.remove('on'));
      p.classList.add('on');
      const f = p.dataset.f;
      document.querySelectorAll('.ac-level').forEach(sec => {{
        sec.classList.toggle('hide', f !== 'all' && sec.dataset.lvl !== f);
      }});
    }};
  }});

  syncUI();
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/academy/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/academy/index.html (5 levels, {len(lesson_meta)} interactive lessons).")


if __name__ == "__main__":
    main()
