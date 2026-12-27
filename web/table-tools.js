/* Universal F1 Table Filter & Sort Enhancer (f1predict.vafa.one)
 * Automatically adds live search/column filtering and F1-aware column sorting
 * to every data <table> on the site (including dynamically rendered tables).
 */
(function () {
  if (window.__f1TableToolsLoaded) return;
  window.__f1TableToolsLoaded = true;

  const CSS = `
.f1tbl-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 8px;padding:8px 10px;background:var(--surface);border:1px solid var(--border);border-radius:7px}
.f1tbl-bar input,.f1tbl-bar select{background:var(--input-bg);color:var(--text);border:1px solid var(--border-hi);border-radius:5px;padding:6px 9px;font-size:12.5px;outline:none}
.f1tbl-bar input:focus,.f1tbl-bar select:focus{border-color:var(--cyan)}
.f1tbl-bar input{flex:1 1 180px;min-width:140px}
.f1tbl-cnt{font-family:ui-monospace,monospace;font-size:11.5px;color:var(--muted);margin-left:auto;white-space:nowrap}
.f1tbl-rst{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi);border-radius:5px;padding:5px 9px;font-size:11.5px;font-weight:700;cursor:pointer;display:none}
.f1tbl-rst:hover{border-color:var(--f1-red);color:var(--text)}
.f1tbl-rst.show{display:inline-block}
th.f1tbl-th{cursor:pointer;user-select:none;position:relative;padding-right:20px!important;transition:color .12s,background .12s}
th.f1tbl-th:hover{color:var(--text)!important;background:var(--surface-hi)!important}
th.f1tbl-th::after{content:"⇅";position:absolute;right:6px;top:50%;transform:translateY(-50%);font-size:10px;opacity:.45}
th.f1tbl-th.asc{color:var(--cyan)!important}
th.f1tbl-th.asc::after{content:"▲";opacity:1;color:var(--cyan)}
th.f1tbl-th.desc{color:var(--f1-red)!important}
th.f1tbl-th.desc::after{content:"▼";opacity:1;color:var(--f1-red)}
`;

  function injectStyle() {
    if (document.getElementById("f1tbl-style")) return;
    const s = document.createElement("style");
    s.id = "f1tbl-style";
    s.textContent = CSS;
    document.head.appendChild(s);
  }

  function cellText(tr, idx) {
    const td = tr.children[idx];
    return td ? (td.textContent || "").replace(/\s+/g, " ").trim() : "";
  }

  // Parse F1 cell values into sortable keys: numbers, positions (P1 🥇, P2 🥈, WDC P2), lap times (1:23.456), gains (+5/-2), or text
  function parseSortKey(raw) {
    const s = raw.replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\uFE0F]/gu, "").replace(/\s+/g, " ").trim();
    if (!s || s === "—" || s === "-" || s === "N/A") return { t: 2, v: "" }; // empty last

    // Lap / race time: H:MM:SS.mmm or M:SS.mmm
    const tm = s.match(/^(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)$/);
    if (tm) {
      const h = tm[1] ? parseFloat(tm[1]) : 0;
      const m = parseFloat(tm[2]);
      const sec = parseFloat(tm[3]);
      return { t: 0, v: h * 3600 + m * 60 + sec };
    }

    // Gap time like +4.123s or +1 Lap
    const gapS = s.match(/^\+(\d+(?:\.\d+)?)s$/i);
    if (gapS) return { t: 0, v: parseFloat(gapS[1]) };

    // Positions & numeric badges: "P1", "P2", "WDC P1", "WCC P2", "R5", "+5", "-3", "2021–2026"
    const pos = s.match(/^(?:WDC\s+|WCC\s+)?(?:P|R|#)?([+-]?\d[\d,]*(?:\.\d+)?)(?:\s*(?:km\/h|km|m|%|pts|laps?|s|×|–\d{4}|-\d{4}))?$/i);
    if (pos) {
      return { t: 0, v: parseFloat(pos[1].replace(/,/g, "")) };
    }

    // Pure signed number
    const num = s.match(/^([+-]?\d[\d,]*(?:\.\d+)?)$/);
    if (num) return { t: 0, v: parseFloat(num[1].replace(/,/g, "")) };

    return { t: 1, v: s.toLowerCase() };
  }

  function enhanceTable(table) {
    if (!table || table.dataset.f1Enhanced === "1" || table.dataset.noEnhance === "1") return;
    const thead = table.querySelector("thead");
    const tbody = table.querySelector("tbody");
    if (!thead || !tbody) return;

    const ths = Array.from(thead.querySelectorAll("tr:last-child th"));
    const rows = Array.from(tbody.querySelectorAll("tr"));
    if (ths.length < 2 || rows.length < 2) return;

    table.dataset.f1Enhanced = "1";
    const origOrder = rows.slice();

    // Build filter toolbar right before the table's scroll wrapper (or table itself)
    const host = table.closest(".table-wrap") || table;
    if (host.previousElementSibling && host.previousElementSibling.classList.contains("f1tbl-bar")) {
      host.previousElementSibling.remove();
    }
    const bar = document.createElement("div");
    bar.className = "f1tbl-bar";

    const input = document.createElement("input");
    input.type = "search";
    input.placeholder = "🔍 Filter table rows...";
    input.setAttribute("aria-label", "Filter table rows");

    const colSel = document.createElement("select");
    colSel.setAttribute("aria-label", "Filter by column");
    const optAll = document.createElement("option");
    optAll.value = "-1";
    optAll.textContent = "All Columns";
    colSel.appendChild(optAll);
    ths.forEach((th, i) => {
      const opt = document.createElement("option");
      opt.value = String(i);
      opt.textContent = (th.textContent || "").trim() || `Col ${i + 1}`;
      colSel.appendChild(opt);
    });

    const rstBtn = document.createElement("button");
    rstBtn.type = "button";
    rstBtn.className = "f1tbl-rst";
    rstBtn.textContent = "Reset";

    const cnt = document.createElement("span");
    cnt.className = "f1tbl-cnt";
    cnt.textContent = `${rows.length} rows`;

    bar.appendChild(input);
    bar.appendChild(colSel);
    bar.appendChild(rstBtn);
    bar.appendChild(cnt);
    host.parentNode.insertBefore(bar, host);

    let sortCol = -1;
    let sortDir = 0; // 0 none, 1 asc, -1 desc

    function updateResetVisibility() {
      const active = input.value.trim() !== "" || colSel.value !== "-1" || sortCol !== -1;
      rstBtn.classList.toggle("show", active);
    }

    function applyFilter() {
      const q = input.value.trim().toLowerCase();
      const col = parseInt(colSel.value, 10);
      let vis = 0;
      const curRows = Array.from(tbody.querySelectorAll("tr"));
      for (const tr of curRows) {
        let match = true;
        if (q) {
          if (col >= 0) {
            match = cellText(tr, col).toLowerCase().includes(q);
          } else {
            match = (tr.textContent || "").toLowerCase().includes(q);
          }
        }
        tr.style.display = match ? "" : "none";
        if (match) vis++;
      }
      cnt.textContent = q ? `Showing ${vis} / ${curRows.length} rows` : `${curRows.length} rows`;
      updateResetVisibility();
    }

    function applySort(colIdx) {
      if (sortCol === colIdx) {
        sortDir = sortDir === 1 ? -1 : 1;
      } else {
        sortCol = colIdx;
        sortDir = 1;
      }
      ths.forEach((th, i) => {
        th.classList.toggle("asc", i === sortCol && sortDir === 1);
        th.classList.toggle("desc", i === sortCol && sortDir === -1);
      });

      const curRows = Array.from(tbody.querySelectorAll("tr"));
      const keyed = curRows.map((tr, idx) => ({
        tr,
        idx,
        k: parseSortKey(cellText(tr, colIdx)),
      }));
      keyed.sort((a, b) => {
        // Always push empty ("—") to bottom regardless of direction
        if (a.k.t === 2 && b.k.t !== 2) return 1;
        if (b.k.t === 2 && a.k.t !== 2) return -1;
        if (a.k.t !== b.k.t) return a.k.t - b.k.t; // numbers before text (e.g., P1..P20 before DNF/DNS)
        let cmp = 0;
        if (a.k.t === 0) {
          cmp = a.k.v - b.k.v;
        } else {
          cmp = String(a.k.v).localeCompare(String(b.k.v), undefined, { numeric: true });
        }
        return cmp !== 0 ? cmp * sortDir : a.idx - b.idx;
      });
      const frag = document.createDocumentFragment();
      for (const item of keyed) frag.appendChild(item.tr);
      tbody.appendChild(frag);
      updateResetVisibility();
    }

    ths.forEach((th, i) => {
      th.classList.add("f1tbl-th");
      th.title = "Click to sort";
      th.addEventListener("click", () => applySort(i));
    });

    input.addEventListener("input", applyFilter);
    colSel.addEventListener("change", applyFilter);
    rstBtn.addEventListener("click", () => {
      input.value = "";
      colSel.value = "-1";
      sortCol = -1;
      sortDir = 0;
      ths.forEach((th) => th.classList.remove("asc", "desc"));
      const frag = document.createDocumentFragment();
      for (const tr of origOrder) {
        tr.style.display = "";
        frag.appendChild(tr);
      }
      tbody.appendChild(frag);
      cnt.textContent = `${origOrder.length} rows`;
      updateResetVisibility();
    });
  }

  function enhanceAll(root) {
    injectStyle();
    const tables = (root || document).querySelectorAll("table");
    tables.forEach(enhanceTable);
  }

  window.enhanceF1Tables = enhanceAll;

  function boot() {
    enhanceAll(document);
    if (typeof MutationObserver !== "undefined" && document.body) {
      const obs = new MutationObserver((muts) => {
        for (const m of muts) {
          for (const n of m.addedNodes) {
            if (n.nodeType !== 1) continue;
            if (n.tagName === "TABLE") enhanceTable(n);
            else if (n.querySelectorAll) {
              const ts = n.querySelectorAll("table");
              if (ts.length) ts.forEach(enhanceTable);
            }
          }
        }
      });
      obs.observe(document.body, { childList: true, subtree: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
