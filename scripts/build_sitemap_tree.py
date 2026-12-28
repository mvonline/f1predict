#!/usr/bin/env python3
"""Generate an interactive visual HTML Sitemap Tree for visitors at docs/sitemap/index.html.
Parses docs/sitemap.xml automatically so every section, game, circuit, driver, constructor,
season, and Grand Prix page stays 100% in sync.
"""
import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar


def pretty_label(path: str) -> str:
    clean = path.strip("/")
    if not clean:
        return "Home (F1 Battle Radar)"
    parts = clean.split("/")
    last = parts[-1]
    return last.replace("-", " ").replace("_", " ").title()


def classify(path: str) -> tuple[str, str]:
    """Return (group_key, subgroup_label) for a URL path."""
    p = path.strip("/")
    if not p:
        return ("core", "Main Hubs")
    first = p.split("/")[0]
    if first == "games":
        return ("games", "Arcade & Daily Challenge" if p in ("games", "games/daily") else "Individual F1 Games")
    if first in ("career", "predict", "tierlist", "chain", "wheel"):
        return ("games", "Career, Predictor & Interactive")
    if first in ("academy", "glossary"):
        return ("learn", "Academy & Knowledge Hub")
    if first in ("telemetry", "lab", "strategy", "simulator", "sounds"):
        return ("engineering", "Telemetry, Physics & Strategy")
    if first in ("weekend", "calendar", "standings", "compare", "records", "evolution", "atlas", "query", "on-this-day", "classic"):
        return ("core", "Race Center & Data Tools")
    if first == "circuits":
        return ("circuits", "3D Circuits (78)")
    if first == "drivers":
        return ("drivers", "Drivers Wiki")
    if first == "constructors":
        return ("constructors", "Constructors Wiki")
    if first == "races":
        parts = p.split("/")
        if len(parts) >= 2 and parts[1] == "season":
            return ("races", "Seasons (1950–2026)")
        if len(parts) >= 2 and parts[1] == "gp":
            return ("races", "Grand Prix Reports (1950–2026)")
        return ("races", "Telemetry Race Replays (2021–2026)")
    return ("core", "Other Pages")


GROUPS_META = [
    ("core", "🏠 Race Center & Main Hubs", True),
    ("games", "🎮 F1 Games, Daily Challenge, Career & Predictor", True),
    ("learn", "🎓 F1 Academy & Engineering Knowledge Hub", True),
    ("engineering", "🧪 Telemetry, Predict Lab & Strategy Tools", True),
    ("circuits", "🗺️ 3D Circuits Encyclopedia", False),
    ("constructors", "🏭 Constructors Encyclopedia", False),
    ("drivers", "🏎️ Drivers Encyclopedia", False),
    ("races", "🏁 Races Archive, Seasons & GP Reports", False),
]


def main():
    os.makedirs("docs/sitemap", exist_ok=True)
    sm_path = "docs/sitemap.xml"
    if not os.path.exists(sm_path):
        raise SystemExit("docs/sitemap.xml not found — run scripts/build_seo.py first.")

    tree = ET.parse(sm_path)
    root = tree.getroot()
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [el.text.strip() for el in root.findall("sm:url/sm:loc", ns) if el.text]

    grouped = defaultdict(lambda: defaultdict(list))
    for u in urls:
        path = u.replace(BASE_URL, "") or "/"
        gkey, sub = classify(path)
        grouped[gkey][sub].append((path, pretty_label(path)))

    sections_html = []
    for gkey, gtitle, open_default in GROUPS_META:
        submap = grouped.get(gkey)
        if not submap:
            continue
        total_in_group = sum(len(v) for v in submap.values())
        sub_blocks = []
        for sub_name, items in submap.items():
            # Keep deterministic order; sort alphabetically for large wiki branches
            if gkey in ("drivers", "constructors", "circuits"):
                items = sorted(items, key=lambda x: (0 if x[0].count("/") <= 2 else 1, x[1]))
            li_html = "".join(
                f'<li data-q="{html.escape((lbl + " " + p).lower())}"><a href="{html.escape(p)}">{html.escape(lbl)}</a><span class="sm-path">{html.escape(p)}</span></li>'
                for p, lbl in items
            )
            sub_open = " open" if (open_default and len(items) <= 45) else ""
            sub_blocks.append(
                f'<details class="sm-sub"{sub_open}>'
                f'<summary><span class="sm-sname">{html.escape(sub_name)}</span><span class="sm-cnt">{len(items)}</span></summary>'
                f'<ul class="sm-ul">{li_html}</ul>'
                f'</details>'
            )
        top_open = " open" if open_default else ""
        sections_html.append(
            f'<details class="sm-group"{top_open}>'
            f'<summary><span class="sm-gname">{html.escape(gtitle)}</span><span class="sm-cnt">{total_in_group} pages</span></summary>'
            f'<div class="sm-gbody">{"".join(sub_blocks)}</div>'
            f'</details>'
        )

    title = "Visual Sitemap Tree · Explore All Pages · F1 Battle Radar"
    desc = (
        f"Browse the complete interactive sitemap tree of F1 Battle Radar ({len(urls):,} pages): "
        "38 F1 Games, Daily Challenge, Race Engineer Career, F1 Academy, Live Telemetry, 78 3D Circuits, 921 Drivers, 187 Constructors & 1950–2026 Races."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/sitemap/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/sitemap/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .sm-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:12px 14px;margin-bottom:18px}}
    .sm-bar input{{flex:1 1 260px;background:var(--input-bg);color:var(--text);border:1px solid var(--border-hi);border-radius:7px;padding:9px 12px;font-size:13.5px;outline:none}}
    .sm-bar input:focus{{border-color:var(--cyan)}}
    .sm-btn{{background:var(--surface-hi);color:var(--text);border:1px solid var(--border-hi);border-radius:7px;padding:8px 12px;font-size:12px;font-weight:800;cursor:pointer;text-decoration:none}}
    .sm-btn:hover{{border-color:var(--cyan);color:var(--cyan);text-decoration:none}}
    .sm-stats{{font-family:ui-monospace,monospace;font-size:12px;color:var(--cyan);font-weight:800}}
    .sm-tree{{display:flex;flex-direction:column;gap:12px}}
    .sm-group{{background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--f1-red);border-radius:10px;padding:12px 16px}}
    .sm-group > summary{{display:flex;justify-content:space-between;align-items:center;cursor:pointer;list-style:none;font-size:17px;font-weight:900;padding:2px 0}}
    .sm-group > summary::-webkit-details-marker{{display:none}}
    .sm-gbody{{margin-top:12px;padding-left:14px;border-left:2px solid var(--border-hi);display:flex;flex-direction:column;gap:10px}}
    .sm-sub{{background:var(--input-bg);border:1px solid var(--border);border-radius:8px;padding:9px 12px}}
    .sm-sub > summary{{display:flex;justify-content:space-between;align-items:center;cursor:pointer;list-style:none;font-size:14px;font-weight:800;color:var(--cyan)}}
    .sm-sub > summary::-webkit-details-marker{{display:none}}
    .sm-cnt{{font-family:ui-monospace,monospace;font-size:11px;font-weight:800;padding:2px 8px;border-radius:99px;background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border)}}
    .sm-ul{{list-style:none;margin:10px 0 2px;padding:0 0 0 14px;border-left:1px dashed var(--border-hi);display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:6px 14px}}
    .sm-ul li{{position:relative;padding:4px 0 4px 12px;font-size:13px;display:flex;flex-direction:column}}
    .sm-ul li::before{{content:"";position:absolute;left:0;top:13px;width:9px;border-top:1px dashed var(--border-hi)}}
    .sm-ul li a{{font-weight:700;color:var(--text);text-decoration:none}}
    .sm-ul li a:hover{{color:var(--cyan);text-decoration:underline}}
    .sm-path{{font-family:ui-monospace,monospace;font-size:10.5px;color:var(--muted)}}
    .hide{{display:none!important}}
    footer{{margin-top:32px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("home")}

  <h1>🌳 Visual Sitemap Tree</h1>
  <p class="lead">Complete interactive directory of all <strong>{len(urls):,} pages</strong> on F1 Battle Radar — expand any branch or search instantly to jump to any game, driver, constructor, 3D circuit, or Grand Prix.</p>

  <section class="sm-bar">
    <input type="search" id="sm-q" placeholder="🔍 Filter all {len(urls):,} pages (e.g. daily, monza, senna, ferrari, 2021, career)..." autocomplete="off">
    <span class="sm-stats" id="sm-stats">{len(urls):,} pages</span>
    <button type="button" class="sm-btn" id="btn-exp">➕ Expand All</button>
    <button type="button" class="sm-btn" id="btn-col">➖ Collapse All</button>
    <a class="sm-btn" href="/sitemap.xml" target="_blank">📄 Raw sitemap.xml</a>
  </section>

  <main class="sm-tree" id="sm-tree">
    {"".join(sections_html)}
  </main>

  <footer>
    <span>F1 Battle Radar · Visual Sitemap Tree ({len(urls):,} pages) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/">🏠 Home</a> · <a href="{BASE_URL}/games/daily/">📅 Daily Challenge</a> · <a href="{BASE_URL}/academy/">🎓 F1 Academy</a> · <a href="{BASE_URL}/sitemap.xml">XML Sitemap</a></span>
  </footer>
</div>
<script>
(function(){{
  const qEl = document.getElementById('sm-q');
  const statsEl = document.getElementById('sm-stats');
  const groups = Array.from(document.querySelectorAll('.sm-group'));
  const total = document.querySelectorAll('.sm-ul li').length;

  function applyFilter() {{
    const q = qEl.value.trim().toLowerCase();
    let visTotal = 0;
    groups.forEach(g => {{
      let gVis = 0;
      g.querySelectorAll('.sm-sub').forEach(sub => {{
        let sVis = 0;
        sub.querySelectorAll('li').forEach(li => {{
          const ok = !q || li.dataset.q.includes(q);
          li.classList.toggle('hide', !ok);
          if (ok) sVis++;
        }});
        sub.classList.toggle('hide', sVis === 0);
        if (q && sVis > 0) sub.open = true;
        gVis += sVis;
      }});
      g.classList.toggle('hide', gVis === 0);
      if (q && gVis > 0) g.open = true;
      visTotal += gVis;
    }});
    statsEl.textContent = q ? `${{visTotal.toLocaleString()}} / ${{total.toLocaleString()}} matches` : `${{total.toLocaleString()}} pages`;
  }}

  let tId = null;
  qEl.addEventListener('input', () => {{ clearTimeout(tId); tId = setTimeout(applyFilter, 120); }});
  document.getElementById('btn-exp').onclick = () => document.querySelectorAll('.sm-group, .sm-sub').forEach(d => d.open = true);
  document.getElementById('btn-col').onclick = () => document.querySelectorAll('.sm-group, .sm-sub').forEach(d => d.open = false);
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/sitemap/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/sitemap/index.html ({len(urls)} URLs in interactive tree).")


if __name__ == "__main__":
    main()
