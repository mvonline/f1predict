/* Universal Instagram Card Generator (4:5 Post 1080x1350 & 9:16 Story 1080x1920)
 * Branded for F1 Battle Radar · f1predict.vafa.one · @f1zerotoengineer
 */
(function () {
  if (window.__f1IgCardLoaded) return;
  window.__f1IgCardLoaded = true;

  function drawCard(mode) {
    const W = 1080;
    const H = mode === "story" ? 1920 : 1350;
    const cv = document.createElement("canvas");
    cv.width = W;
    cv.height = H;
    const ctx = cv.getContext("2d");

    // Background gradient
    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, "#12121e");
    bg.addColorStop(0.55, "#161626");
    bg.addColorStop(1, "#0b0b12");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Top F1 Red accent bar
    ctx.fillStyle = "#e10600";
    ctx.fillRect(0, 0, W, 16);

    // Subtle telemetry grid lines
    ctx.strokeStyle = "rgba(255,255,255,0.035)";
    ctx.lineWidth = 1;
    for (let y = 120; y < H; y += 90) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // Brand Header
    ctx.save();
    ctx.fillStyle = "#e10600";
    ctx.beginPath();
    ctx.moveTo(74, 78); ctx.lineTo(98, 78); ctx.lineTo(86, 128); ctx.lineTo(62, 128);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = "900 34px system-ui, -apple-system, sans-serif";
    ctx.fillText("F1 BATTLE RADAR", 116, 114);
    ctx.fillStyle = "#00d2be";
    ctx.font = "700 24px ui-monospace, monospace";
    ctx.textAlign = "right";
    ctx.fillText("@f1zerotoengineer", W - 64, 112);
    ctx.restore();

    // Extract page title, subtitle, and KPI stats from DOM
    const h1El = document.querySelector("h1");
    const rawTitle = (h1El ? h1El.textContent : document.title).replace(/\s+/g, " ").trim();
    const subEl = document.querySelector(".sub-n, .sub-line, .lead");
    const rawSub = (subEl ? subEl.textContent : "Formula 1 Data Encyclopedia (1950–2026)").replace(/\s+/g, " ").trim();

    // Wrap & draw Title
    ctx.fillStyle = "#ffffff";
    ctx.font = "900 58px system-ui, -apple-system, sans-serif";
    const words = rawTitle.split(" ");
    let line = "", y = mode === "story" ? 270 : 230;
    for (const w of words) {
      const test = line ? line + " " + w : w;
      if (ctx.measureText(test).width > W - 128) {
        ctx.fillText(line, 64, y);
        line = w;
        y += 68;
      } else line = test;
    }
    if (line) { ctx.fillText(line, 64, y); y += 54; }

    // Subtitle
    ctx.fillStyle = "#9898b6";
    ctx.font = "600 26px system-ui, -apple-system, sans-serif";
    ctx.fillText(rawSub.slice(0, 68) + (rawSub.length > 68 ? "…" : ""), 64, y);
    y += 56;

    // Collect KPI cards (or Comparator bar rows)
    const kpis = [];
    document.querySelectorAll(".kpi").forEach((el) => {
      const k = (el.querySelector(".k")?.textContent || "").trim();
      const v = (el.querySelector(".v")?.textContent || "").trim();
      const s = (el.querySelector(".s")?.textContent || "").trim();
      if (k && v) kpis.push([k, v, s]);
    });
    if (!kpis.length) {
      document.querySelectorAll(".bar-row").forEach((el) => {
        const lbl = (el.querySelector(".b-lbl")?.textContent || "").trim();
        const va = (el.querySelector(".bv-a")?.textContent || "").trim();
        const vb = (el.querySelector(".bv-b")?.textContent || "").trim();
        if (lbl) kpis.push([lbl, `${va} vs ${vb}`, ""]);
      });
    }

    const showKpis = kpis.slice(0, 6);
    const cols = 2;
    const cardW = (W - 128 - 28) / cols;
    const cardH = mode === "story" ? 210 : 175;

    showKpis.forEach(([k, v, s], idx) => {
      const col = idx % cols;
      const row = Math.floor(idx / cols);
      const cx = 64 + col * (cardW + 28);
      const cy = y + row * (cardH + 24);
      ctx.fillStyle = "#1a1a2a";
      ctx.strokeStyle = "#2f2f48";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(cx, cy, cardW, cardH, 18);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#9898b6";
      ctx.font = "800 21px ui-monospace, monospace";
      ctx.fillText(k.toUpperCase().slice(0, 26), cx + 26, cy + 48);

      ctx.fillStyle = idx === 0 ? "#ffd600" : idx === 1 ? "#ff5b57" : "#00d2be";
      ctx.font = "900 46px system-ui, -apple-system, sans-serif";
      ctx.fillText(v.slice(0, 18), cx + 26, cy + 116);

      if (s) {
        ctx.fillStyle = "#b8b8d0";
        ctx.font = "600 20px system-ui, sans-serif";
        ctx.fillText(s.slice(0, 34), cx + 26, cy + 156);
      }
    });

    // Footer Banner
    const fy = H - 110;
    ctx.fillStyle = "#181826";
    ctx.fillRect(0, fy, W, 110);
    ctx.fillStyle = "#e10600";
    ctx.fillRect(0, fy, W, 4);
    ctx.fillStyle = "#ffffff";
    ctx.font = "800 26px ui-monospace, monospace";
    ctx.fillText("f1predict.vafa.one", 64, fy + 64);
    ctx.fillStyle = "#00d2be";
    ctx.textAlign = "right";
    ctx.fillText("📸 Follow @f1zerotoengineer", W - 64, fy + 64);

    const a = document.createElement("a");
    const slug = (location.pathname.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "") || "f1-card");
    a.download = `f1zerotoengineer-${slug}-${mode}.png`;
    a.href = cv.toDataURL("image/png");
    a.click();
  }

  function injectButtons() {
    if (location.pathname === "/" || location.pathname === "/index.html") return;
    const h1 = document.querySelector("h1");
    if (!h1 || document.getElementById("ig-card-bar")) return;
    const bar = document.createElement("div");
    bar.id = "ig-card-bar";
    bar.style.cssText = "display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 14px";
    const mkBtn = (label, mode) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = label;
      b.style.cssText = "background:#181826;border:1px solid #32324c;color:#e6e6f6;padding:6px 12px;border-radius:6px;font-size:12px;font-weight:700;cursor:pointer";
      b.onmouseenter = () => { b.style.borderColor = "#e10600"; b.style.color = "#fff"; };
      b.onmouseleave = () => { b.style.borderColor = "#32324c"; b.style.color = "#e6e6f6"; };
      b.onclick = () => drawCard(mode);
      return b;
    };
    bar.appendChild(mkBtn("📸 Download IG Post (4:5)", "post"));
    bar.appendChild(mkBtn("📱 Download IG Story (9:16)", "story"));
    h1.insertAdjacentElement("afterend", bar);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", injectButtons);
  else injectButtons();
})();
