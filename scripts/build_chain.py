#!/usr/bin/env python3
"""Generate 'Six Degrees of F1' — Shortest Teammate Chain Finder (1950-2026) under docs/chain/:
- docs/chain/chain_graph.json (Complete F1 teammate graph across 1950-2026)
- docs/chain/index.html (Interactive BFS Teammate Chain Finder with presets & autocomplete)
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar

F1DB = "data/f1db"


def main():
    os.makedirs("docs/chain", exist_ok=True)
    drivers = json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))

    # Group drivers by (constructorId, year)
    by_cy = defaultdict(set)
    active_ids = set()
    for r in results:
        by_cy[(r["constructorId"], r["year"])].add(r["driverId"])
        active_ids.add(r["driverId"])

    drv_list = [
        [d["id"], d["name"], d.get("totalChampionshipWins") or 0, d.get("totalRaceWins") or 0]
        for d in sorted(drivers, key=lambda x: (-(x.get("totalChampionshipWins") or 0), -(x.get("totalRaceWins") or 0), -(x.get("totalRaceStarts") or 0)))
        if d["id"] in active_ids
    ]
    id_to_idx = {d[0]: i for i, d in enumerate(drv_list)}

    # Build compact edge map: (i, j) -> [constructorId, teamName, minYr, maxYr]
    edge_info = {}
    for (cid, yr), dset in by_cy.items():
        idxs = sorted(id_to_idx[d] for d in dset if d in id_to_idx)
        tname = constructors.get(cid, cid)
        for a_i in range(len(idxs)):
            for b_i in range(a_i + 1, len(idxs)):
                key = (idxs[a_i], idxs[b_i])
                if key not in edge_info:
                    edge_info[key] = [cid, tname, yr, yr]
                else:
                    edge_info[key][2] = min(edge_info[key][2], yr)
                    edge_info[key][3] = max(edge_info[key][3], yr)

    adj = defaultdict(list)
    for (a, b), (cid, tname, y0, y1) in edge_info.items():
        yr_s = str(y0) if y0 == y1 else f"{y0}–{y1}"
        adj[str(a)].append([b, cid, tname, yr_s])
        adj[str(b)].append([a, cid, tname, yr_s])

    with open("docs/chain/chain_graph.json", "w", encoding="utf-8") as out:
        json.dump({"d": drv_list, "g": adj}, out, separators=(",", ":"), ensure_ascii=False)

    title = "Six Degrees of F1 · Shortest Teammate Chain Finder (1950–2026) · F1 Battle Radar"
    desc = "Find the shortest Formula 1 teammate chain connecting any two drivers in history (1950–2026) — e.g. Ayrton Senna to Max Verstappen or Fangio to Lando Norris!"

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/chain/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/chain/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/chain/","applicationCategory":"GameApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    /* Mobile-First Styles for Six Degrees of F1 */
    h1{{margin:0 0 6px;font-size:22px;line-height:1.22}}
    .lead{{color:var(--muted);margin:0 0 14px;font-size:13.5px;line-height:1.5}}

    /* Clean wrapping preset chips (zero horizontal overflow on mobile) */
    .presets{{
      display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px;padding:0;max-width:100%;
    }}
    .pre-btn{{
      background:var(--surface);border:1px solid var(--border-hi);color:var(--text-soft);
      padding:7px 10px;border-radius:99px;font-size:12px;font-weight:700;cursor:pointer;
      min-height:36px;max-width:100%;transition:border-color .15s,color .15s,background .15s;
    }}
    .pre-btn:hover,.pre-btn:active{{border-color:var(--f1-red);color:#fff;background:rgba(225,6,0,.14)}}

    /* Mobile-first stacked picker with compact Swap button */
    .pick-grid{{
      display:grid;grid-template-columns:1fr;gap:8px;align-items:center;
      background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:12px;margin-bottom:12px;
    }}
    .pick-box{{position:relative}}
    .pick-lbl{{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.7px;margin-bottom:4px;font-family:ui-monospace,monospace;color:var(--cyan)}}
    .pick-in{{
      width:100%;background:var(--input-bg);color:#fff;border:1.5px solid var(--border-hi);border-radius:9px;
      padding:9px 12px;font-size:16px;font-weight:700;outline:none;min-height:42px;
    }}
    .pick-in:focus{{border-color:var(--f1-red)}}
    .pick-ac{{
      position:absolute;left:0;right:0;top:100%;margin-top:4px;background:var(--surface);
      border:1px solid var(--border-hi);border-radius:9px;max-height:240px;overflow-y:auto;
      z-index:40;display:none;box-shadow:0 16px 36px rgba(0,0,0,.6);
    }}
    .pick-it{{
      padding:11px 13px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;
      font-size:14px;border-bottom:1px solid var(--border);min-height:44px;
    }}
    .pick-it:hover,.pick-it:active{{background:var(--surface-hi);color:var(--cyan)}}
    .swap-wrap{{display:flex;justify-content:center;margin:-4px 0}}
    .swap-btn{{
      height:32px;padding:0 14px;border-radius:99px;background:var(--surface);border:1px solid var(--border-hi);
      color:var(--f1-red);font-size:13px;font-weight:900;cursor:pointer;display:inline-flex;
      align-items:center;gap:5px;justify-content:center;transition:border-color .15s,background .15s;
    }}
    .swap-btn:hover,.swap-btn:active{{border-color:var(--f1-red);background:rgba(225,6,0,.15)}}

    /* Result panel: centered vertical timeline stepper on mobile */
    .chain-panel{{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:14px}}
    .chain-top{{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:14px}}
    .deg-badge{{
      display:inline-flex;align-items:center;gap:5px;background:rgba(0,210,190,.16);
      border:1px solid rgba(0,210,190,.45);color:var(--cyan);font-family:ui-monospace,monospace;
      font-size:12px;font-weight:900;padding:5px 10px;border-radius:99px;white-space:nowrap;
    }}
    .copy-btn{{
      background:var(--surface);border:1px solid var(--border-hi);color:var(--text-soft);padding:6px 11px;
      border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;min-height:32px;white-space:nowrap;
    }}
    .copy-btn:hover{{border-color:var(--cyan);color:#fff}}

    .chain-flow{{display:flex;flex-direction:column;align-items:stretch;gap:0}}
    .drv-node{{
      background:var(--surface-hi);border:1.5px solid var(--border-hi);border-left:4px solid var(--f1-red);
      border-radius:10px;padding:11px 13px;display:flex;align-items:center;
      justify-content:space-between;gap:8px;position:relative;z-index:2;min-width:0;max-width:100%;
    }}
    .drv-node a{{color:#fff;font-weight:900;font-size:14.5px;line-height:1.25;min-width:0;overflow-wrap:anywhere}}
    .drv-node span{{font-size:11.5px;color:var(--yellow);font-family:ui-monospace,monospace;white-space:nowrap}}

    .edge-link{{
      display:flex;align-items:center;justify-content:center;
      padding:8px 0;position:relative;font-size:12px;color:var(--cyan);font-family:ui-monospace,monospace;
    }}
    .edge-link::before{{
      content:"";position:absolute;left:50%;transform:translateX(-50%);top:0;bottom:0;width:2px;
      background:linear-gradient(180deg,var(--f1-red),var(--cyan));opacity:.65;
    }}
    .edge-pill{{
      display:inline-flex;align-items:center;gap:6px;background:var(--surface);
      border:1px solid var(--border);border-radius:99px;padding:4px 12px;position:relative;z-index:2;
    }}
    .edge-link a{{color:var(--cyan);font-weight:800}}
    .edge-yr{{color:var(--muted);font-size:11px}}
    .edge-arr{{font-size:14px;color:var(--f1-red);font-weight:900;line-height:1}}

    /* Desktop enhancement (min-width: 760px) */
    @media(min-width:760px){{
      h1{{font-size:28px}}
      .lead{{font-size:14px;margin-bottom:16px}}
      .presets{{flex-wrap:wrap;margin:0 0 16px;padding:0;overflow:visible}}
      .pick-grid{{grid-template-columns:1fr auto 1fr;gap:14px;padding:16px;margin-bottom:18px}}
      .pick-in{{font-size:14px}}
      .swap-wrap{{margin:0}}
      .swap-btn{{width:42px;height:42px;padding:0;border-radius:50%}}
      .swap-txt{{display:none}}
      .chain-panel{{padding:22px}}
      .chain-flow{{flex-direction:row;flex-wrap:wrap;align-items:center;gap:10px}}
      .drv-node{{
        flex-direction:column;justify-content:center;text-align:center;
        min-width:160px;border-left:1.5px solid var(--border-hi);border-top:3px solid var(--f1-red);padding:12px 15px;
      }}
      .edge-link{{flex-direction:column;gap:2px;padding:0 4px}}
      .edge-link::before{{display:none}}
      .edge-pill{{background:transparent;border:none;padding:0;flex-direction:column;gap:2px}}
      .edge-arr{{font-size:18px;transform:rotate(-90deg)}}
    }}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("chain")}

  <h1>🔗 Six Degrees of F1 · Teammate Chain Finder (1950–2026)</h1>
  <p class="lead">Pick any two Formula 1 drivers in history to find the shortest teammate connection between them across 77 seasons.</p>

  <div class="presets">
    <button class="pre-btn" data-p="ayrton-senna,max-verstappen">🔥 Senna → Verstappen</button>
    <button class="pre-btn" data-p="juan-manuel-fangio,lando-norris">🏛️ Fangio → Norris</button>
    <button class="pre-btn" data-p="niki-lauda,charles-leclerc">🔴 Lauda → Leclerc</button>
    <button class="pre-btn" data-p="jim-clark,lewis-hamilton">🇬🇧 Jim Clark → Hamilton</button>
    <button class="pre-btn" data-p="michael-schumacher,oscar-piastri">👑 Schumacher → Piastri</button>
    <button class="pre-btn" data-p="gilles-villeneuve,fernando-alonso">⚡ Villeneuve → Alonso</button>
  </div>

  <section class="pick-grid">
    <div class="pick-box">
      <div class="pick-lbl">START DRIVER</div>
      <input type="search" class="pick-in" id="ch-a" placeholder="Search Start Driver..." autocomplete="off">
      <div class="pick-ac" id="ac-a"></div>
    </div>
    <div class="swap-wrap"><button type="button" class="swap-btn" id="ch-swap" title="Swap drivers" aria-label="Swap start and target drivers">⇅ <span class="swap-txt">Swap</span></button></div>
    <div class="pick-box">
      <div class="pick-lbl">TARGET DRIVER</div>
      <input type="search" class="pick-in" id="ch-b" placeholder="Search Target Driver..." autocomplete="off">
      <div class="pick-ac" id="ac-b"></div>
    </div>
  </section>

  <section class="chain-panel" id="ch-out"><p style="color:var(--muted)">Loading F1 teammate graph...</p></section>

  <footer>
    <span>F1 Battle Radar · Six Degrees of F1 (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/compare/">⚔️ Driver Comparator</a> · <a href="{BASE_URL}/games/">🎮 {GAME_COUNT} F1 Games</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  let DATA = null, IDX_BY_ID = {{}}, idxA = 0, idxB = 1;

  function wire(inId, acId, side) {{
    const inp = document.getElementById(inId), ac = document.getElementById(acId);
    inp.oninput = () => {{
      const q = inp.value.trim().toLowerCase();
      if (q.length < 2) {{ ac.style.display = 'none'; return; }}
      const hits = [];
      for (let i = 0; i < DATA.d.length && hits.length < 10; i++) {{
        if (DATA.d[i][1].toLowerCase().includes(q)) hits.push([i, DATA.d[i]]);
      }}
      if (!hits.length) {{ ac.style.display = 'none'; return; }}
      ac.innerHTML = hits.map(([i, d]) => `<div class="pick-it" data-i="${{i}}"><span><b>${{esc(d[1])}}</b></span><span style="color:var(--muted);font-size:12px">${{d[2] ? `🏆${{d[2]}} · ` : ''}}${{d[3]}}W</span></div>`).join('');
      ac.style.display = 'block';
      ac.querySelectorAll('.pick-it').forEach(it => it.onclick = () => {{
        if (side === 'a') idxA = Number(it.dataset.i); else idxB = Number(it.dataset.i);
        ac.style.display = 'none';
        solve();
      }});
    }};
    inp.onfocus = () => inp.select();
    document.addEventListener('click', e => {{ if (!inp.contains(e.target) && !ac.contains(e.target)) ac.style.display = 'none'; }});
  }}

  function solve() {{
    const dA = DATA.d[idxA], dB = DATA.d[idxB];
    document.getElementById('ch-a').value = dA[1];
    document.getElementById('ch-b').value = dB[1];
    const out = document.getElementById('ch-out');
    if (idxA === idxB) {{
      out.innerHTML = `<span class="deg-badge">0 Degrees — Same Driver!</span>`;
      return;
    }}
    // BFS shortest path
    const q = [idxA];
    const prev = new Map([[idxA, null]]);
    let found = false;
    while (q.length) {{
      const u = q.shift();
      if (u === idxB) {{ found = true; break; }}
      for (const edge of (DATA.g[String(u)] || [])) {{
        const v = edge[0];
        if (!prev.has(v)) {{
          prev.set(v, [u, edge[1], edge[2], edge[3]]);
          q.push(v);
        }}
      }}
    }}
    if (!found) {{
      out.innerHTML = `<p style="color:var(--red-soft)">No teammate chain connects <b>${{esc(dA[1])}}</b> and <b>${{esc(dB[1])}}</b> in official championship Grands Prix.</p>`;
      return;
    }}
    const steps = [];
    let cur = idxB;
    while (prev.get(cur) !== null) {{
      const [u, cid, tname, yrs] = prev.get(cur);
      steps.push([u, cur, cid, tname, yrs]);
      cur = u;
    }}
    steps.reverse();
    const shareTxt = [DATA.d[steps[0][0]][1], ...steps.map(([, v, , tname, yrs]) => `(${{tname}} ${{yrs}}) → ${{DATA.d[v][1]}}`)].join(' ') + ` [${{steps.length}}° · f1predict.vafa.one/chain/]`;
    let htmlF = `<div class="chain-top"><span class="deg-badge">✅ ${{steps.length}} Degree${{steps.length > 1 ? 's' : ''}}</span><button type="button" class="copy-btn" id="ch-copy">📋 Copy</button></div><div class="chain-flow">`;
    const mkDrv = idx => {{
      const [did, name, wdc, w] = DATA.d[idx];
      return `<div class="drv-node"><a href="${{BASE}}/drivers/${{did}}/">${{esc(name)}}</a><span>${{wdc ? `🏆 ${{wdc}}× WDC` : (w ? `🥇 ${{w}}W` : 'F1 Driver')}}</span></div>`;
    }};
    htmlF += mkDrv(steps[0][0]);
    for (const [, v, cid, tname, yrs] of steps) {{
      htmlF += `<div class="edge-link"><div class="edge-pill"><span class="edge-arr">↓</span><a href="${{BASE}}/constructors/${{cid}}/">${{esc(tname)}}</a><span class="edge-yr">${{esc(yrs)}}</span></div></div>`;
      htmlF += mkDrv(v);
    }}
    htmlF += '</div>';
    out.innerHTML = htmlF;
    const cp = document.getElementById('ch-copy');
    if (cp) cp.onclick = () => {{
      navigator.clipboard?.writeText(shareTxt).then(() => {{ cp.textContent = '✅ Copied!'; setTimeout(() => cp.textContent = '📋 Copy Chain', 1600); }});
    }};
  }}

  document.getElementById('ch-swap').onclick = () => {{ const t = idxA; idxA = idxB; idxB = t; solve(); }};

  document.querySelectorAll('.pre-btn').forEach(b => b.onclick = () => {{
    const [a, c] = b.dataset.p.split(',');
    if (IDX_BY_ID[a] != null) idxA = IDX_BY_ID[a];
    if (IDX_BY_ID[c] != null) idxB = IDX_BY_ID[c];
    solve();
  }});

  fetch('./chain_graph.json').then(r => r.json()).then(d => {{
    DATA = d;
    d.d.forEach((row, i) => IDX_BY_ID[row[0]] = i);
    idxA = IDX_BY_ID['ayrton-senna'] ?? 0;
    idxB = IDX_BY_ID['max-verstappen'] ?? 1;
    wire('ch-a', 'ac-a', 'a');
    wire('ch-b', 'ac-b', 'b');
    solve();
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/chain/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/chain/index.html ({len(drv_list)} drivers, {len(edge_info)} teammate links).")


if __name__ == "__main__":
    main()
