/* Animated F1 Winning Car SVG Showcase (f1predict.vafa.one)
 * Drives the authentic livery-painted F1 car SVG smoothly onto the page on:
 * - Homepage (/): Interactive Iconic Championship Cars Showcase (1988–2026)
 * - Season pages (/races/season/<year>/): That season's championship-winning car
 * - Grand Prix pages (/races/gp/<year>-r<round>/): That Grand Prix's winning car
 * - Constructor pages (/constructors/<id>/): That constructor's signature F1 car
 */
(function () {
  if (window.__f1CarAnimLoaded) return;
  window.__f1CarAnimLoaded = true;

  const LIVERIES = [
    ["ferrari",       "#DC0000", "#FFD600", "#14141C", "#FFFFFF"],
    ["red bull",      "#1E3264", "#FFD600", "#E10600", "#FFFFFF"],
    ["mclaren",       "#FF8000", "#14141C", "#00D2BE", "#FFFFFF"],
    ["mercedes",      "#1E242B", "#00D2BE", "#C8CFD8", "#FFFFFF"],
    ["williams",      "#005AFF", "#FFD600", "#0C1838", "#FFFFFF"],
    ["aston martin",  "#006F62", "#CEDC00", "#0B2420", "#FFFFFF"],
    ["alpine",        "#0093CC", "#FF69B4", "#121828", "#FFFFFF"],
    ["renault",       "#FFD600", "#00A3E0", "#14141C", "#14141C"],
    ["brawn",         "#F4F6F8", "#B8FF00", "#14141C", "#14141C"],
    ["lotus",         "#141418", "#D4AF37", "#004225", "#D4AF37"],
    ["benetton",      "#00A8E8", "#00D26A", "#FFD600", "#FFFFFF"],
    ["brabham",       "#1A2648", "#FFFFFF", "#E10600", "#FFFFFF"],
    ["tyrrell",       "#0047AB", "#FFFFFF", "#121828", "#FFFFFF"],
    ["sauber",        "#52E252", "#14141C", "#FFFFFF", "#14141C"],
    ["alfa romeo",    "#900020", "#FFFFFF", "#181418", "#FFFFFF"],
    ["haas",          "#E6E6EE", "#E10600", "#181822", "#181822"],
    ["racing bulls",  "#2B45C8", "#FFFFFF", "#E10600", "#FFFFFF"],
    ["alphatauri",    "#2B3D54", "#FFFFFF", "#141824", "#FFFFFF"],
    ["toro rosso",    "#1C2F6B", "#E10600", "#FFD600", "#FFFFFF"],
    ["force india",   "#F596C8", "#FFFFFF", "#181824", "#181824"],
    ["racing point",  "#F596C8", "#005AFF", "#181824", "#181824"],
    ["jordan",        "#FFD600", "#14141C", "#E10600", "#14141C"],
    ["honda",         "#F2F2F7", "#E10600", "#14141C", "#14141C"],
    ["cooper",        "#004225", "#FFFFFF", "#14141C", "#FFFFFF"],
    ["maserati",      "#B8001F", "#FFFFFF", "#181418", "#FFFFFF"],
    ["matra",         "#0055A4", "#FFFFFF", "#E10600", "#FFFFFF"],
  ];

  const ICONIC_CARS = [
    { yr: 2026, team: "McLaren",  car: "McLaren MCL40",          driver: "2026 New Regs Era",   c: ["#FF8000", "#14141C", "#00D2BE", "#FFFFFF"] },
    { yr: 2025, team: "McLaren",  car: "McLaren MCL39",          driver: "2025 WCC Champion",   c: ["#FF8000", "#14141C", "#00D2BE", "#FFFFFF"] },
    { yr: 2024, team: "Red Bull", car: "Red Bull RB20",          driver: "Max Verstappen (WDC)", c: ["#1E3264", "#FFD600", "#E10600", "#FFFFFF"] },
    { yr: 2021, team: "Red Bull", car: "Red Bull RB16B",         driver: "Abu Dhabi Thriller",  c: ["#1E3264", "#FFD600", "#E10600", "#FFFFFF"] },
    { yr: 2020, team: "Mercedes", car: "Mercedes-AMG W11",       driver: "Fastest F1 Car Ever", c: ["#16181F", "#00D2BE", "#C8CFD8", "#FFFFFF"] },
    { yr: 2009, team: "Brawn GP", car: "Brawn BGP 001",          driver: "Jenson Button (WDC)", c: ["#F4F6F8", "#B8FF00", "#14141C", "#14141C"] },
    { yr: 2004, team: "Ferrari",  car: "Ferrari F2004 (V10)",    driver: "Michael Schumacher",  c: ["#DC0000", "#FFFFFF", "#14141C", "#FFFFFF"] },
    { yr: 1992, team: "Williams", car: "Williams FW14B",         driver: "Nigel Mansell",       c: ["#005AFF", "#FFD600", "#FFFFFF", "#FFFFFF"] },
    { yr: 1988, team: "McLaren",  car: "McLaren MP4/4",          driver: "Senna & Prost (15/16)", c: ["#F4F4F8", "#E10600", "#14141C", "#14141C"] },
  ];

  function pickLivery(text) {
    const low = String(text || "").toLowerCase();
    for (const row of LIVERIES) {
      if (low.includes(row[0])) return row.slice(1);
    }
    return ["#E10600", "#FFFFFF", "#181826", "#FFFFFF"];
  }

  const CSS = `
.f1car-stage{position:relative;overflow:hidden;background:linear-gradient(180deg,#151522 0%,#12121b 70%,#1b1b28 100%);border:1px solid #2c2c44;border-radius:12px;padding:14px 18px 18px;margin:0 0 20px}
.f1car-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px;position:relative;z-index:2}
.f1car-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.f1car-badge{background:rgba(225,6,0,.18);border:1px solid rgba(225,6,0,.5);color:#ff7874;font-family:ui-monospace,monospace;font-size:10.5px;font-weight:900;padding:3px 8px;border-radius:4px;letter-spacing:.6px;text-transform:uppercase}
.f1car-title{font-weight:900;font-size:15px;color:#fff}
.f1car-sub{font-size:12px;color:#9a9ab4}
.f1car-pills{display:flex;flex-wrap:wrap;gap:5px}
.f1car-yr{background:#101018;border:1px solid #2e2e46;color:#c8c8de;padding:4px 8px;border-radius:5px;font-family:ui-monospace,monospace;font-size:11px;font-weight:800;cursor:pointer}
.f1car-yr:hover,.f1car-yr.on{border-color:#e10600;background:rgba(225,6,0,.18);color:#fff}
.f1car-track{position:relative;height:112px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden}
.f1car-asphalt{position:absolute;left:0;right:0;bottom:0;height:26px;background:repeating-linear-gradient(90deg,#1e1e2c 0 28px,#232334 28px 56px);border-top:2px solid #2f2f46}
.f1car-kerb{position:absolute;left:0;right:0;bottom:26px;height:5px;background:repeating-linear-gradient(90deg,#e10600 0 22px,#f4f4f8 22px 44px);opacity:.78}
.f1car-runner{position:relative;z-index:2;width:360px;max-width:92%;cursor:pointer;transform:translateX(-140%);animation:f1DriveIn 1.15s cubic-bezier(.16,1,.3,1) forwards}
.f1car-runner.zoom-out{animation:f1ZoomOut .65s cubic-bezier(.7,0,1,.4) forwards}
.f1car-runner svg{width:100%;height:auto;display:block;filter:drop-shadow(0 8px 14px rgba(0,0,0,.65))}
.f1car-wheel{transform-box:fill-box;transform-origin:center;animation:f1WheelSpin 1.15s cubic-bezier(.16,1,.3,1) forwards}
.f1car-speed{animation:f1SpeedFade 1.15s ease-out forwards}
@keyframes f1DriveIn{0%{transform:translateX(-140%) skewX(-3deg)}75%{transform:translateX(3%) skewX(0deg)}100%{transform:translateX(0) skewX(0deg)}}
@keyframes f1ZoomOut{0%{transform:translateX(0) scale(1)}100%{transform:translateX(170%) skewX(-5deg)}}
@keyframes f1WheelSpin{0%{transform:rotate(-720deg)}100%{transform:rotate(0deg)}}
@keyframes f1SpeedFade{0%{opacity:.95}70%{opacity:.45}100%{opacity:0}}
@media(prefers-reduced-motion:reduce){.f1car-runner,.f1car-wheel,.f1car-speed{animation:none!important;transform:none!important}}
`;

  function injectCss() {
    if (document.getElementById("f1car-anim-css")) return;
    const s = document.createElement("style");
    s.id = "f1car-anim-css";
    s.textContent = CSS;
    document.head.appendChild(s);
  }

  function buildCarSvg(colors, yearLabel) {
    const [c1, c2, c3, txtCol] = colors;
    const uid = "g" + Math.random().toString(36).slice(2, 8);
    return `<svg viewBox="0 0 380 96" role="img" aria-label="${yearLabel} Formula 1 Winning Car">
      <defs>
        <linearGradient id="${uid}" x1="0" y1="0" x2="1" y2="0.4">
          <stop offset="0%" stop-color="${c1}"/>
          <stop offset="72%" stop-color="${c1}"/>
          <stop offset="100%" stop-color="${c3}"/>
        </linearGradient>
      </defs>
      <!-- Aero Speed Trails -->
      <g class="f1car-speed" stroke="${c2}" stroke-linecap="round">
        <line x1="2" y1="30" x2="42" y2="30" stroke-width="2.5" opacity="0.85"/>
        <line x1="10" y1="46" x2="54" y2="46" stroke-width="2" opacity="0.65"/>
        <line x1="4" y1="62" x2="48" y2="62" stroke-width="2.5" opacity="0.75"/>
      </g>
      <!-- Underfloor shadow -->
      <ellipse cx="195" cy="84" rx="142" ry="6" fill="rgba(0,0,0,0.55)"/>
      <!-- Rear Wing + DRS Endplate -->
      <path d="M44 20 L74 20 L70 50 L50 50 Z" fill="${c3}" stroke="${c2}" stroke-width="1.6"/>
      <rect x="40" y="16" width="38" height="7" rx="2" fill="${c1}" stroke="${c2}" stroke-width="1"/>
      <rect x="44" y="25" width="30" height="3.5" rx="1" fill="${c2}"/>
      <!-- Floor & Diffuser -->
      <path d="M58 68 L314 68 L318 74 L56 74 Z" fill="#12121a" stroke="#2f2f46" stroke-width="1"/>
      <!-- Main Chassis / Engine Cover / Airbox / Sidepod / Nosecone -->
      <path d="M68 50 L114 26 L166 24 L188 40 L248 44 L334 57 L350 65 L322 70 L72 70 Z" fill="url(#${uid})"/>
      <!-- Livery Racing Stripe -->
      <path d="M96 54 L172 37 L254 50 L328 60 L324 66 L248 58 L168 46 L90 62 Z" fill="${c2}" opacity="0.95"/>
      <!-- Sidepod Intake -->
      <path d="M188 48 L216 48 L212 63 L184 63 Z" fill="#0d0d14"/>
      <!-- Halo & Driver Helmet -->
      <circle cx="182" cy="40" r="7.5" fill="${c2}" stroke="#12121a" stroke-width="1.5"/>
      <path d="M185 38 L191 39 L188 43 L184 42 Z" fill="#12121a"/>
      <path d="M164 41 Q194 23 220 43" fill="none" stroke="${c3}" stroke-width="4.2" stroke-linecap="round"/>
      <!-- Front Wing -->
      <path d="M326 62 L368 59 L370 69 L322 71 Z" fill="${c2}"/>
      <path d="M336 65 L368 63" stroke="${c1}" stroke-width="2.5"/>
      <!-- Year / Number Badge on Engine Cover -->
      <text x="132" y="45" fill="${txtCol}" font-family="ui-monospace,monospace" font-weight="900" font-size="12">${yearLabel}</text>
      <!-- Rear Wheel -->
      <g class="f1car-wheel">
        <circle cx="98" cy="67" r="19" fill="#14141d" stroke="#2d2d40" stroke-width="2.5"/>
        <circle cx="98" cy="67" r="15" fill="none" stroke="${c2}" stroke-width="1.8" stroke-dasharray="14 8"/>
        <circle cx="98" cy="67" r="9.5" fill="${c3}" stroke="#888" stroke-width="1.2"/>
        <line x1="98" y1="58" x2="98" y2="76" stroke="${c2}" stroke-width="1.8"/>
        <line x1="89" y1="67" x2="107" y2="67" stroke="${c2}" stroke-width="1.8"/>
        <circle cx="98" cy="67" r="3" fill="#e10600"/>
      </g>
      <!-- Front Wheel -->
      <g class="f1car-wheel">
        <circle cx="292" cy="68" r="18" fill="#14141d" stroke="#2d2d40" stroke-width="2.5"/>
        <circle cx="292" cy="68" r="14" fill="none" stroke="${c2}" stroke-width="1.8" stroke-dasharray="13 8"/>
        <circle cx="292" cy="68" r="9" fill="${c3}" stroke="#888" stroke-width="1.2"/>
        <line x1="292" y1="59" x2="292" y2="77" stroke="${c2}" stroke-width="1.8"/>
        <line x1="283" y1="68" x2="301" y2="68" stroke="${c2}" stroke-width="1.8"/>
        <circle cx="292" cy="68" r="3" fill="#e10600"/>
      </g>
    </svg>`;
  }

  function mountStage(anchorEl, opts) {
    injectCss();
    const box = document.createElement("section");
    box.className = "f1car-stage";
    box.innerHTML = `<div class="f1car-head">
      <div class="f1car-meta">
        <span class="f1car-badge" id="f1c-badge">${opts.badge}</span>
        <span class="f1car-title" id="f1c-title">${opts.title}</span>
        <span class="f1car-sub" id="f1c-sub">${opts.sub}</span>
      </div>
      <div class="f1car-pills" id="f1c-pills"></div>
    </div>
    <div class="f1car-track">
      <div class="f1car-kerb"></div>
      <div class="f1car-asphalt"></div>
      <div class="f1car-runner" id="f1c-runner" title="Click car to launch!">${buildCarSvg(opts.colors, opts.year)}</div>
    </div>`;
    anchorEl.insertAdjacentElement("afterend", box);

    const runner = box.querySelector("#f1c-runner");
    function driveCar(colors, year, title, sub, badge) {
      if (title) box.querySelector("#f1c-title").textContent = title;
      if (sub) box.querySelector("#f1c-sub").textContent = sub;
      if (badge) box.querySelector("#f1c-badge").textContent = badge;
      runner.classList.remove("zoom-out");
      runner.style.animation = "none";
      runner.innerHTML = buildCarSvg(colors, year);
      void runner.offsetWidth;
      runner.style.animation = "";
    }

    runner.onclick = () => {
      runner.classList.add("zoom-out");
      setTimeout(() => {
        runner.classList.remove("zoom-out");
        runner.style.animation = "none";
        void runner.offsetWidth;
        runner.style.animation = "";
      }, 680);
    };

    if (opts.interactive) {
      const pills = box.querySelector("#f1c-pills");
      pills.innerHTML = ICONIC_CARS.map((c, i) =>
        `<button type="button" class="f1car-yr${i === 0 ? " on" : ""}" data-ci="${i}">${c.yr}</button>`
      ).join("");
      pills.querySelectorAll(".f1car-yr").forEach((b) => {
        b.onclick = () => {
          pills.querySelectorAll(".f1car-yr").forEach((x) => x.classList.remove("on"));
          b.classList.add("on");
          const item = ICONIC_CARS[Number(b.dataset.ci)];
          driveCar(item.c, item.yr, item.car, `· ${item.driver}`, `${item.yr} CHAMPION CAR`);
        };
      });
    }
  }

  function init() {
    const p = location.pathname;
    if (p === "/" || p === "/index.html") {
      const hero = document.querySelector(".hero-hub");
      if (hero) {
        const first = ICONIC_CARS[0];
        mountStage(hero, {
          badge: `${first.yr} CHAMPION CAR`,
          title: first.car,
          sub: `· ${first.driver} (Click a year or click the car to launch!)`,
          colors: first.c,
          year: first.yr,
          interactive: true,
        });
      }
      return;
    }

    // GP Race Page (/races/gp/YYYY-rNN/)
    const gpM = p.match(/\/races\/gp\/(\d{4})-r\d+/);
    if (gpM) {
      const yr = gpM[1];
      const podium = document.querySelector(".podium-bar");
      const firstRow = document.querySelector("table tbody tr");
      const teamTxt = firstRow ? (firstRow.children[2]?.textContent || "").trim() : "";
      const drvTxt = firstRow ? (firstRow.children[1]?.textContent || "").trim() : "";
      if (podium && teamTxt) {
        mountStage(podium, {
          badge: `${yr} RACE WINNER`,
          title: `${teamTxt} (${yr})`,
          sub: `· Driven to P1 by ${drvTxt}`,
          colors: pickLivery(teamTxt),
          year: yr,
        });
      }
      return;
    }

    // Season Page (/races/season/YYYY/)
    const sM = p.match(/\/races\/season\/(\d{4})/);
    if (sM) {
      const yr = sM[1];
      const h1 = document.querySelector("h1");
      const firstTeamCell = document.querySelector("table tbody tr td:nth-child(5), table tbody tr td:nth-child(4)");
      const teamTxt = firstTeamCell ? firstTeamCell.textContent.trim() : "Ferrari";
      if (h1) {
        mountStage(h1, {
          badge: `${yr} SEASON`,
          title: `${yr} Formula 1 World Championship`,
          sub: "· Click car to launch!",
          colors: pickLivery(teamTxt),
          year: yr,
        });
      }
      return;
    }

    // Constructor Page (/constructors/<id>/)
    const cM = p.match(/\/constructors\/([^/]+)\//);
    if (cM) {
      const hero = document.querySelector(".hero");
      const h1 = document.querySelector("h1");
      if (hero && h1) {
        const name = h1.textContent.trim();
        mountStage(hero, {
          badge: "CONSTRUCTOR LIVERY",
          title: name,
          sub: "· Click car to rev & launch!",
          colors: pickLivery(name),
          year: "F1",
        });
      }
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
