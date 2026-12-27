/* Global Instant Search (Ctrl+K / Header Trigger) for F1 Battle Radar
 * Lazy-loads /search_index.json only on first open (zero page-load overhead).
 */
(function () {
  if (window.__f1GlobalSearchLoaded) return;
  window.__f1GlobalSearchLoaded = true;

  const CSS = `
.gs-trigger{display:inline-flex;align-items:center;gap:6px;background:#101018;border:1px solid #30304a;color:#b8b8d4;padding:5px 10px;border-radius:6px;font-size:12px;font-weight:700;cursor:pointer;font-family:inherit;white-space:nowrap}
.gs-trigger:hover{border-color:#00d2be;color:#fff}
.gs-kbd{background:#1d1d2e;border:1px solid #353552;border-radius:4px;padding:1px 5px;font-size:10px;font-family:ui-monospace,monospace;color:#9a9ab4}
.gs-ov{position:fixed;inset:0;background:rgba(6,6,12,.78);backdrop-filter:blur(4px);z-index:9999;display:none;align-items:flex-start;justify-content:center;padding:8vh 14px 20px}
.gs-ov.open{display:flex}
.gs-modal{width:100%;max-width:620px;background:#161624;border:1px solid #343452;border-radius:12px;box-shadow:0 24px 60px rgba(0,0,0,.65);overflow:hidden}
.gs-head{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid #28283e}
.gs-head input{flex:1;background:transparent;border:none;color:#fff;font-size:15px;outline:none}
.gs-close{background:#1f1f32;border:1px solid #353552;color:#b8b8d0;border-radius:5px;padding:3px 8px;font-size:11px;cursor:pointer;font-family:ui-monospace,monospace}
.gs-list{max-height:58vh;overflow-y:auto;padding:6px}
.gs-item{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 11px;border-radius:7px;color:#e6e6f4;text-decoration:none;font-size:13.5px}
.gs-item:hover,.gs-item.sel{background:#222236;color:#fff;text-decoration:none}
.gs-tag{font-size:10px;font-weight:800;text-transform:uppercase;padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;background:#11111a;border:1px solid #2e2e46;color:#00d2be;flex-shrink:0}
.gs-empty{padding:24px;text-align:center;color:#8e8ea8;font-size:13px}
`;

  let INDEX = null, loading = false, selIdx = 0, currentHits = [];
  let ov, inp, list;

  function inject() {
    if (!document.getElementById("gs-style")) {
      const s = document.createElement("style");
      s.id = "gs-style";
      s.textContent = CSS;
      document.head.appendChild(s);
    }
    const hdr = document.querySelector("header.site-header, header.top-nav");
    if (hdr && !document.getElementById("gs-open-btn")) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.id = "gs-open-btn";
      btn.className = "gs-trigger";
      btn.innerHTML = '<span>🔍 Search drivers, teams, circuits, games...</span><span class="gs-kbd">Ctrl+K</span>';
      btn.onclick = openModal;
      const navEl = hdr.querySelector(".nav-links");
      if (navEl) hdr.insertBefore(btn, navEl);
      else hdr.appendChild(btn);
    }
    const foot = document.querySelector("footer");
    if (foot && !foot.querySelector('a[href*="buymeacoffee.com"]')) {
      const cb = document.createElement("a");
      cb.className = "coffee-btn";
      cb.href = "https://buymeacoffee.com/vafaone";
      cb.target = "_blank";
      cb.rel = "noopener";
      cb.textContent = "☕ Buy Me a Coffee";
      foot.appendChild(cb);
    }
    if (!document.getElementById("gs-ov")) {
      ov = document.createElement("div");
      ov.id = "gs-ov";
      ov.className = "gs-ov";
      ov.innerHTML = `<div class="gs-modal" role="dialog" aria-label="Global F1 Search">
        <div class="gs-head">
          <span>🔍</span>
          <input type="search" id="gs-in" placeholder="Search 921 drivers, 187 teams, 78 circuits, 20 games, records..." autocomplete="off">
          <button type="button" class="gs-close" id="gs-esc">ESC</button>
        </div>
        <div class="gs-list" id="gs-list"><div class="gs-empty">Type to search across F1 Battle Radar...</div></div>
      </div>`;
      document.body.appendChild(ov);
      inp = document.getElementById("gs-in");
      list = document.getElementById("gs-list");
      ov.onclick = (e) => { if (e.target === ov) closeModal(); };
      document.getElementById("gs-esc").onclick = closeModal;
      inp.oninput = renderHits;
      inp.onkeydown = (e) => {
        if (e.key === "ArrowDown") { e.preventDefault(); selIdx = Math.min(selIdx + 1, Math.max(0, currentHits.length - 1)); highlight(); }
        else if (e.key === "ArrowUp") { e.preventDefault(); selIdx = Math.max(selIdx - 1, 0); highlight(); }
        else if (e.key === "Enter" && currentHits[selIdx]) { location.href = currentHits[selIdx][2]; }
      };
    }
  }

  function ensureIndex() {
    if (INDEX || loading) return;
    loading = true;
    fetch("/search_index.json")
      .then((r) => r.json())
      .then((d) => { INDEX = d; loading = false; renderHits(); })
      .catch(() => { loading = false; });
  }

  function openModal() {
    inject();
    ov.classList.add("open");
    inp.value = "";
    selIdx = 0;
    ensureIndex();
    renderHits();
    setTimeout(() => inp.focus(), 10);
  }

  function closeModal() {
    if (ov) ov.classList.remove("open");
  }

  function highlight() {
    const items = list.querySelectorAll(".gs-item");
    items.forEach((el, i) => el.classList.toggle("sel", i === selIdx));
    if (items[selIdx]) items[selIdx].scrollIntoView({ block: "nearest" });
  }

  function esc(s) { return String(s || "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

  function renderHits() {
    if (!INDEX) {
      list.innerHTML = '<div class="gs-empty">Loading F1 search index...</div>';
      return;
    }
    const q = inp.value.trim().toLowerCase();
    currentHits = q
      ? INDEX.filter((x) => x[0].toLowerCase().includes(q) || (x[3] || "").toLowerCase().includes(q)).slice(0, 18)
      : INDEX.slice(0, 12);
    selIdx = 0;
    if (!currentHits.length) {
      list.innerHTML = '<div class="gs-empty">No matching F1 drivers, teams, circuits, or games.</div>';
      return;
    }
    list.innerHTML = currentHits.map((x, i) =>
      `<a class="gs-item${i === 0 ? " sel" : ""}" href="${esc(x[2])}">
        <span><b>${esc(x[0])}</b>${x[3] ? ` <span style="color:#8e8ea8;font-size:12px">· ${esc(x[3])}</span>` : ""}</span>
        <span class="gs-tag">${esc(x[1])}</span>
      </a>`
    ).join("");
  }

  window.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (ov && ov.classList.contains("open")) closeModal(); else openModal();
    } else if (e.key === "Escape" && ov && ov.classList.contains("open")) {
      closeModal();
    }
  });

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", inject);
  else inject();

  // Auto-load animated F1 winning car SVG showcase on Homepage, Seasons, GPs & Constructors
  if (!window.__f1CarAnimLoaded) {
    const p = location.pathname;
    if (p === "/" || p === "/index.html" || /\/races\/(gp|season)\/|\/constructors\/[^/]+\//.test(p)) {
      const sc = document.createElement("script");
      sc.src = "/car-animation.js?v=3d1";
      sc.defer = true;
      document.head.appendChild(sc);
    }
  }
})();
