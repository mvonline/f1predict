#!/usr/bin/env python3
"""Generate the Interactive F1 Tier List Maker (S / A / B / C / D) under docs/tierlist/index.html.
Supports 3 decks (Greatest F1 Drivers, Iconic Circuits, Legendary Teams), Drag & Drop + 1-click mobile ranking,
and Copy Shareable Text Ranking.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar

DECKS = {
    "drivers": {
        "label": "🏎️ F1 Drivers (Top 24)",
        "items": [
            "Max Verstappen", "Lewis Hamilton", "Michael Schumacher", "Ayrton Senna",
            "Alain Prost", "Juan Manuel Fangio", "Sebastian Vettel", "Niki Lauda",
            "Fernando Alonso", "Jim Clark", "Jackie Stewart", "Charles Leclerc",
            "Lando Norris", "Oscar Piastri", "George Russell", "Kimi Räikkönen",
            "Mika Häkkinen", "Nelson Piquet", "Nigel Mansell", "Gilles Villeneuve",
            "Carlos Sainz", "Daniel Ricciardo", "Valtteri Bottas", "Nico Rosberg",
        ],
    },
    "circuits": {
        "label": "🗺️ F1 Circuits (Top 20)",
        "items": [
            "Spa-Francorchamps", "Suzuka", "Silverstone", "Monza", "Monaco",
            "Interlagos", "Imola", "Red Bull Ring", "Montreal", "Zandvoort",
            "Singapore", "Bahrain", "Jeddah", "Austin (COTA)", "Mexico City",
            "Melbourne", "Baku", "Hungaroring", "Las Vegas", "Miami",
        ],
    },
    "teams": {
        "label": "🏭 F1 Constructors (Top 16)",
        "items": [
            "Ferrari", "McLaren", "Mercedes", "Red Bull", "Williams", "Lotus",
            "Renault / Alpine", "Aston Martin", "Brabham", "Tyrrell", "Benetton",
            "Brawn GP", "Jordan", "Sauber", "Haas", "Racing Bulls",
        ],
    },
}


def main():
    os.makedirs("docs/tierlist", exist_ok=True)
    title = "F1 Tier List Maker (S / A / B / C / D) · Rank Drivers, Circuits & Teams · F1 Battle Radar"
    desc = "Build your own Formula 1 S/A/B/C/D Tier List for F1 Drivers, Circuits, and Constructors with drag-and-drop and instant sharing!"

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/tierlist/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/tierlist/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/tierlist/","applicationCategory":"GameApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .tl-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:16px}}
    .tl-btn{{background:var(--surface);border:1px solid var(--border-hi);color:var(--text);padding:7px 13px;border-radius:7px;font-size:12.5px;font-weight:800;cursor:pointer}}
    .tl-btn.on,.tl-btn.pri{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .tl-btn:hover{{border-color:var(--cyan)}}
    .tier-board{{display:flex;flex-direction:column;gap:8px;margin-bottom:18px}}
    .tier-row{{display:grid;grid-template-columns:72px 1fr;min-height:66px;background:var(--surface);border:1px solid var(--border);border-radius:8px;overflow:hidden}}
    .tier-row.over{{border-color:var(--cyan);box-shadow:0 0 0 2px rgba(0,210,190,.25)}}
    .tier-lbl{{display:flex;align-items:center;justify-content:center;font-weight:900;font-size:24px;color:var(--input-bg);font-family:ui-monospace,monospace}}
    .t-S{{background:var(--red-soft)}} .t-A{{background:#ff9f2e}} .t-B{{background:var(--yellow)}} .t-C{{background:var(--green)}} .t-D{{background:#00a8e8}}
    .tier-zone{{display:flex;flex-wrap:wrap;gap:7px;padding:10px;align-items:center}}
    .pool-box{{background:var(--surface);border:1px dashed var(--border-hi);border-radius:10px;padding:14px}}
    .pool-box h3{{margin:0 0 10px;font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.7px}}
    .tl-chip{{background:var(--surface-hi);border:1px solid var(--border-hi);border-radius:6px;padding:6px 11px;font-size:13px;font-weight:800;color:#fff;cursor:grab;user-select:none;display:inline-flex;align-items:center;gap:6px}}
    .tl-chip:hover{{border-color:var(--cyan)}}
    .tl-chip.sel{{border-color:var(--yellow);background:var(--surface);color:var(--yellow)}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("tierlist")}

  <h1>🏅 F1 Tier List Maker (S / A / B / C / D)</h1>
  <p class="lead">Drag &amp; drop any F1 Driver, Circuit, or Constructor into a tier — or click an item and then click a tier row (works on mobile too!).</p>

  <div class="tl-bar">
    <button class="tl-btn on" data-deck="drivers">🏎️ Drivers</button>
    <button class="tl-btn" data-deck="circuits">🗺️ Circuits</button>
    <button class="tl-btn" data-deck="teams">🏭 Constructors</button>
    <button class="tl-btn pri" id="tl-copy" style="margin-left:auto">📋 Copy Tier List</button>
    <button class="tl-btn" id="tl-reset">↺ Reset</button>
  </div>

  <section class="tier-board" id="tier-board">
    <div class="tier-row" data-tier="S"><div class="tier-lbl t-S">S</div><div class="tier-zone" id="z-S"></div></div>
    <div class="tier-row" data-tier="A"><div class="tier-lbl t-A">A</div><div class="tier-zone" id="z-A"></div></div>
    <div class="tier-row" data-tier="B"><div class="tier-lbl t-B">B</div><div class="tier-zone" id="z-B"></div></div>
    <div class="tier-row" data-tier="C"><div class="tier-lbl t-C">C</div><div class="tier-zone" id="z-C"></div></div>
    <div class="tier-row" data-tier="D"><div class="tier-lbl t-D">D</div><div class="tier-zone" id="z-D"></div></div>
  </section>

  <section class="pool-box">
    <h3>Unranked Pool (Drag or click an item, then click a Tier row above)</h3>
    <div class="tier-zone" id="z-pool"></div>
  </section>

  <footer>
    <span>F1 Battle Radar · F1 Tier List Maker · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/games/">🎮 {GAME_COUNT} F1 Games</a> · <a href="{BASE_URL}/compare/">⚔️ Compare</a> · <a href="{BASE_URL}/chain/">🔗 Six Degrees</a></span>
  </footer>
</div>
<script>
(function(){{
  const DECKS = {json.dumps(DECKS)};
  let deckKey = 'drivers', selectedEl = null, draggedEl = null;

  function makeChip(name) {{
    const el = document.createElement('div');
    el.className = 'tl-chip';
    el.draggable = true;
    el.textContent = name;
    el.addEventListener('dragstart', () => {{ draggedEl = el; }});
    el.addEventListener('dragend', () => {{ draggedEl = null; }});
    el.addEventListener('click', (e) => {{
      e.stopPropagation();
      if (selectedEl === el) {{ el.classList.remove('sel'); selectedEl = null; return; }}
      if (selectedEl) selectedEl.classList.remove('sel');
      selectedEl = el;
      el.classList.add('sel');
    }});
    return el;
  }}

  function loadDeck(k) {{
    deckKey = k;
    selectedEl = null;
    document.querySelectorAll('[data-deck]').forEach(b => b.classList.toggle('on', b.dataset.deck === k));
    ['S','A','B','C','D','pool'].forEach(z => document.getElementById('z-' + z).innerHTML = '');
    const pool = document.getElementById('z-pool');
    DECKS[k].items.forEach(n => pool.appendChild(makeChip(n)));
  }}

  document.querySelectorAll('.tier-row').forEach(row => {{
    const zone = row.querySelector('.tier-zone');
    row.addEventListener('dragover', e => {{ e.preventDefault(); row.classList.add('over'); }});
    row.addEventListener('dragleave', () => row.classList.remove('over'));
    row.addEventListener('drop', e => {{
      e.preventDefault(); row.classList.remove('over');
      if (draggedEl) zone.appendChild(draggedEl);
    }});
    row.addEventListener('click', () => {{
      if (selectedEl) {{
        zone.appendChild(selectedEl);
        selectedEl.classList.remove('sel');
        selectedEl = null;
      }}
    }});
  }});

  document.querySelectorAll('[data-deck]').forEach(b => b.onclick = () => loadDeck(b.dataset.deck));
  document.getElementById('tl-reset').onclick = () => loadDeck(deckKey);
  document.getElementById('tl-copy').onclick = () => {{
    const lines = [`🏅 My F1 Tier List (${{DECKS[deckKey].label}}):`];
    ['S','A','B','C','D'].forEach(t => {{
      const names = Array.from(document.getElementById('z-' + t).children).map(c => c.textContent);
      if (names.length) lines.push(`${{t}}: ${{names.join(', ')}}`);
    }});
    lines.push('Build yours: https://f1predict.vafa.one/tierlist/');
    navigator.clipboard.writeText(lines.join('\\n')).then(() => {{
      const b = document.getElementById('tl-copy');
      b.textContent = '✅ Copied!';
      setTimeout(() => b.textContent = '📋 Copy Tier List', 1800);
    }});
  }};

  loadDeck('drivers');
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/tierlist/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print("Generated docs/tierlist/index.html (3 F1 Tier List decks).")


if __name__ == "__main__":
    main()
