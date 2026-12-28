/* Global Instant Search (Ctrl+K / Header Trigger) for F1 Battle Radar
 * Lazy-loads /search_index.json only on first open (zero page-load overhead).
 */
(function () {
  if (window.__f1GlobalSearchLoaded) return;
  window.__f1GlobalSearchLoaded = true;

  const CSS = `
.gs-trigger{display:inline-flex;align-items:center;gap:6px;background:var(--input-bg);border:1px solid var(--border-hi);color:var(--text-soft);padding:5px 10px;border-radius:6px;font-size:12px;font-weight:700;cursor:pointer;font-family:inherit;white-space:nowrap}
.gs-trigger:hover{border-color:var(--cyan);color:var(--text)}
.gs-kbd{background:var(--surface-hi);border:1px solid var(--border-hi);border-radius:4px;padding:1px 5px;font-size:10px;font-family:ui-monospace,monospace;color:var(--muted)}
.gs-ov{position:fixed;inset:0;background:rgba(6,6,12,.72);backdrop-filter:blur(4px);z-index:9999;display:none;align-items:flex-start;justify-content:center;padding:8vh 14px 20px}
.gs-ov.open{display:flex}
.gs-modal{width:100%;max-width:620px;background:var(--surface);border:1px solid var(--border-hi);border-radius:12px;box-shadow:0 24px 60px rgba(0,0,0,.45);overflow:hidden}
.gs-head{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--border)}
.gs-head input{flex:1;background:transparent;border:none;color:var(--text);font-size:15px;outline:none}
.gs-close{background:var(--surface-hi);border:1px solid var(--border-hi);color:var(--text-soft);border-radius:5px;padding:3px 8px;font-size:11px;cursor:pointer;font-family:ui-monospace,monospace}
.gs-list{max-height:58vh;overflow-y:auto;padding:6px}
.gs-item{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 11px;border-radius:7px;color:var(--text);text-decoration:none;font-size:13.5px}
.gs-item:hover,.gs-item.sel{background:var(--surface-hi);color:var(--text);text-decoration:none}
.gs-tag{font-size:10px;font-weight:800;text-transform:uppercase;padding:2px 6px;border-radius:4px;font-family:ui-monospace,monospace;background:var(--input-bg);border:1px solid var(--border);color:var(--cyan);flex-shrink:0}
.gs-empty{padding:24px;text-align:center;color:var(--muted);font-size:13px}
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
    if (hdr && !hdr.dataset.navUpgraded) {
      hdr.dataset.navUpgraded = "1";
      const path = location.pathname;
      const MENU_GROUPS = [
        {
          id: "live", label: "⚡ Live & Play",
          items: [
            ["⚡ Live Telemetry", "/telemetry/", "137 full race replays"],
            ["🧪 F1 Predict Lab", "/lab/", "2026 physics, aero & energy sim"],
            ["🎮 Paddock Games", "/games/", "35 interactive F1 games"],
            ["🔮 2027 Predictor", "/predict/", "Predict the 2027 grid"],
          ],
        },
        {
          id: "stats", label: "📊 Stats & Lab",
          items: [
            ["📊 Standings", "/standings/", "1950–2026 WDC & WCC"],
            ["⚔️ Compare H2H", "/compare/", "Driver & team duels"],
            ["🏆 Records & Race", "/records/", "All-time + chart race"],
            ["📈 Speed Evolution", "/evolution/", "All 78 circuits (1950–2026)"],
            ["🔄 What-If Sim", "/simulator/", "Alternate points rules"],
            ["🗄️ SQLite Lab", "/query/", "Live browser SQL studio"],
            ["🔗 Six Degrees", "/chain/", "Teammate chain finder"],
            ["🏅 Tier List", "/tierlist/", "Rank F1 legends"],
          ],
        },
        {
          id: "wiki", label: "📚 F1 Wiki",
          items: [
            ["🏁 Races Archive", "/races/", "1,172 GPs + Q1/Q2/Q3"],
            ["🏎️ Drivers Wiki", "/drivers/", "921 F1 drivers"],
            ["🏭 Constructors", "/constructors/", "187 teams & 947 car photos"],
            ["🗺️ 3D Circuits", "/circuits/", "78 3D elevation tracks"],
            ["🌍 3D Earth Atlas", "/atlas/", "NASA 3D globe · 52 nations"],
            ["📅 On This Day", "/on-this-day/", "Daily F1 races & birthdays"],
          ],
        },
        {
          id: "guide", label: "🧭 Guide & Audio",
          items: [
            ["🧠 F1 Knowledge", "/glossary/", "Aero, Flags & Penalties"],
            ["🎛️ Steering Wheels", "/wheel/", "5 real team layouts"],
            ["🔊 Real Sounds", "/sounds/", "37 real F1 audio clips"],
            ["🛞 Pit Strategy", "/strategy/", "1-stop vs 2-stop calc"],
            ["📅 2027 Calendar", "/calendar/", "24 rounds + .ics export"],
          ],
        },
      ];

      const isAct = (href) => path === href || (href !== "/" && path.startsWith(href));

      // 1. Upgrade Desktop Nav into 4 clean dropdowns
      let navEl = hdr.querySelector(".nav-links");
      if (!navEl) {
        navEl = document.createElement("nav");
        navEl.className = "nav-links";
        hdr.appendChild(navEl);
      }
      navEl.innerHTML = MENU_GROUPS.map((g) => {
        const hasAct = g.items.some((x) => isAct(x[1]));
        const itemsHtml = g.items.map(([lbl, href, sub]) =>
          `<a class="f1-dd-item${isAct(href) ? " active" : ""}" href="${href}"><span>${lbl}<small>${sub}</small></span></a>`
        ).join("");
        return `<div class="f1-dd" data-dd="${g.id}">
          <button type="button" class="f1-dd-btn${hasAct ? " has-active" : ""}" aria-expanded="false">${g.label} <span class="f1-dd-chev">▾</span></button>
          <div class="f1-dd-menu">${itemsHtml}</div>
        </div>`;
      }).join("");

      const dds = Array.from(navEl.querySelectorAll(".f1-dd"));
      let ddCloseTimer = null;
      let ddPinned = null;
      function closeAllDD() {
        if (ddCloseTimer) { clearTimeout(ddCloseTimer); ddCloseTimer = null; }
        ddPinned = null;
        dds.forEach((d) => {
          d.classList.remove("open");
          d.querySelector(".f1-dd-btn").setAttribute("aria-expanded", "false");
        });
      }
      function openDD(d) {
        if (ddCloseTimer) { clearTimeout(ddCloseTimer); ddCloseTimer = null; }
        dds.forEach((x) => {
          const isTarget = x === d;
          x.classList.toggle("open", isTarget);
          x.querySelector(".f1-dd-btn").setAttribute("aria-expanded", isTarget ? "true" : "false");
        });
      }
      dds.forEach((d) => {
        const b = d.querySelector(".f1-dd-btn");
        b.onclick = (e) => {
          e.stopPropagation();
          if (ddPinned === d && d.classList.contains("open")) {
            closeAllDD();
          } else {
            openDD(d);
            ddPinned = d;
          }
        };
        d.addEventListener("mouseenter", () => {
          if (window.innerWidth > 920) {
            if (ddPinned && ddPinned !== d) ddPinned = null;
            openDD(d);
          }
        });
        d.addEventListener("mouseleave", () => {
          if (window.innerWidth > 920 && ddPinned !== d) {
            if (ddCloseTimer) clearTimeout(ddCloseTimer);
            ddCloseTimer = setTimeout(() => {
              if (ddPinned !== d) {
                d.classList.remove("open");
                b.setAttribute("aria-expanded", "false");
              }
            }, 260);
          }
        });
      });
      document.addEventListener("click", (e) => {
        if (!navEl.contains(e.target)) closeAllDD();
      });

      // 2. Right cluster: Theme Toggle + Search + Mobile Hamburger
      const right = document.createElement("div");
      right.className = "f1-hdr-right";

      const tBtn = document.createElement("button");
      tBtn.type = "button";
      tBtn.id = "f1-theme-btn";
      tBtn.className = "f1-theme-btn";
      tBtn.setAttribute("aria-label", "Toggle Light/Dark Theme");

      const sBtn = document.createElement("button");
      sBtn.type = "button";
      sBtn.id = "gs-open-btn";
      sBtn.className = "gs-trigger";
      sBtn.innerHTML = '<span>🔍</span><span class="gs-txt">Search F1...</span><span class="gs-kbd">Ctrl+K</span>';
      sBtn.onclick = openModal;

      const mBtn = document.createElement("button");
      mBtn.type = "button";
      mBtn.className = "f1-burger";
      mBtn.setAttribute("aria-label", "Open Menu");
      mBtn.innerHTML = "☰ Menu";

      right.appendChild(tBtn);
      right.appendChild(sBtn);
      right.appendChild(mBtn);
      hdr.appendChild(right);

      // 3. Mobile Slide-In App Drawer
      const drOv = document.createElement("div");
      drOv.className = "f1-drawer-ov";
      const dr = document.createElement("aside");
      dr.className = "f1-drawer";
      dr.setAttribute("aria-label", "Mobile Navigation");
      dr.innerHTML = `<div class="f1-drawer-hd"><span>🏁 F1 BATTLE RADAR</span><button type="button" class="f1-drawer-x" aria-label="Close">×</button></div>
        <div class="f1-drawer-body">
          <div style="display:flex;gap:8px">
            <button type="button" id="dr-search" class="f1-dr-search"><span>🔍 Search F1...</span><span>⌘K</span></button>
            <button type="button" id="dr-theme-btn" class="f1-dr-theme" aria-label="Toggle Theme">☀️</button>
          </div>
          ${MENU_GROUPS.map((g) => `<div><div class="f1-dr-grp-t">${g.label}</div><div class="f1-dr-grid">${g.items.map(([lbl, href]) => `<a class="f1-dr-link${isAct(href) ? " active" : ""}" href="${href}">${lbl}</a>`).join("")}</div></div>`).join("")}
        </div>`;
      document.body.appendChild(drOv);
      document.body.appendChild(dr);

      const drThemeBtn = dr.querySelector("#dr-theme-btn");
      function getTheme() {
        try { return localStorage.getItem("f1_theme") === "light" ? "light" : "dark"; } catch (e) { return "dark"; }
      }
      function applyTheme(mode) {
        const isLight = mode === "light";
        document.documentElement.setAttribute("data-theme", isLight ? "light" : "dark");
        document.documentElement.style.background = isLight ? "#ebe5d8" : "";
        try { localStorage.setItem("f1_theme", isLight ? "light" : "dark"); } catch (e) {}
        const icon = isLight ? "🌙" : "☀️";
        const tip = isLight ? "Switch to Dark Mode" : "Switch to Light Mode";
        tBtn.textContent = icon;
        tBtn.title = tip;
        if (drThemeBtn) { drThemeBtn.textContent = icon; drThemeBtn.title = tip; }
        window.dispatchEvent(new CustomEvent("f1-theme-change", { detail: isLight ? "light" : "dark" }));
      }
      applyTheme(getTheme());
      const toggleTheme = () => applyTheme(document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light");
      tBtn.onclick = toggleTheme;
      if (drThemeBtn) drThemeBtn.onclick = toggleTheme;

      let lockedScrollY = 0;
      function openDrawer() {
        lockedScrollY = window.scrollY || document.documentElement.scrollTop || 0;
        drOv.classList.add("open");
        dr.classList.add("open");
        document.documentElement.classList.add("f1-lock");
        document.body.classList.add("f1-lock");
        document.body.style.position = "fixed";
        document.body.style.top = `-${lockedScrollY}px`;
        document.body.style.left = "0";
        document.body.style.right = "0";
        document.body.style.width = "100%";
      }
      function closeDrawer() {
        if (!dr.classList.contains("open")) return;
        drOv.classList.remove("open");
        dr.classList.remove("open");
        document.documentElement.classList.remove("f1-lock");
        document.body.classList.remove("f1-lock");
        document.body.style.position = "";
        document.body.style.top = "";
        document.body.style.left = "";
        document.body.style.right = "";
        document.body.style.width = "";
        window.scrollTo(0, lockedScrollY);
      }
      mBtn.onclick = openDrawer;
      drOv.onclick = closeDrawer;
      dr.querySelector(".f1-drawer-x").onclick = closeDrawer;
      dr.querySelector("#dr-search").onclick = () => { closeDrawer(); openModal(); };
      window.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeAllDD(); closeDrawer(); } });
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
          <input type="search" id="gs-in" placeholder="Search 921 drivers, 187 teams, 78 circuits, 35 games, records..." autocomplete="off">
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
})();
