/* Real 3D Interactive F1 Winning Car Showcase (f1predict.vafa.one)
 * Powered by Three.js WebGL + PBR Clearcoat Studio Lighting + MIT 3D F1 GLB Model (BadCodes).
 * Mounts on:
 * - Homepage (/): Interactive 3D Iconic Championship Cars (1988–2026)
 * - GP pages (/races/gp/<year>-r<round>/): That Grand Prix's winning team livery
 * - Season pages (/races/season/<year>/): That season's championship livery
 * - Constructor pages (/constructors/<id>/): That constructor's signature 3D livery
 */
(function () {
  if (window.__f1CarAnimLoaded) return;
  window.__f1CarAnimLoaded = true;

  const LIVERIES = [
    ["ferrari",       "#D40000", "#FFD600", "#14141C"],
    ["red bull",      "#162654", "#FFD600", "#E10600"],
    ["mclaren",       "#FF8000", "#14141C", "#00D2BE"],
    ["mercedes",      "#1A2028", "#00D2BE", "#C8CFD8"],
    ["williams",      "#005AFF", "#00A3E0", "#0C1838"],
    ["aston martin",  "#00665A", "#CEDC00", "#0A1E1B"],
    ["alpine",        "#0088CC", "#FF69B4", "#121828"],
    ["renault",       "#F5C400", "#14141C", "#00A3E0"],
    ["brawn",         "#F0F2F6", "#B8FF00", "#14141C"],
    ["lotus",         "#121216", "#D4AF37", "#004225"],
    ["benetton",      "#00A8E8", "#00D26A", "#FFD600"],
    ["brabham",       "#1A2648", "#FFFFFF", "#E10600"],
    ["tyrrell",       "#0047AB", "#FFFFFF", "#121828"],
    ["sauber",        "#38D638", "#14141C", "#FFFFFF"],
    ["alfa romeo",    "#900020", "#FFFFFF", "#181418"],
    ["haas",          "#E6E6EE", "#E10600", "#181822"],
    ["racing bulls",  "#2440C8", "#FFFFFF", "#E10600"],
    ["alphatauri",    "#223348", "#FFFFFF", "#141824"],
    ["toro rosso",    "#1C2F6B", "#E10600", "#FFD600"],
    ["force india",   "#F596C8", "#FFFFFF", "#181824"],
    ["racing point",  "#F596C8", "#005AFF", "#181824"],
    ["jordan",        "#F5C400", "#14141C", "#E10600"],
    ["honda",         "#F2F2F7", "#E10600", "#14141C"],
    ["cooper",        "#004225", "#FFFFFF", "#14141C"],
    ["maserati",      "#B8001F", "#FFFFFF", "#181418"],
    ["matra",         "#0055A4", "#FFFFFF", "#E10600"],
    ["cadillac",      "#181A22", "#C8A84E", "#E10600"],
    ["audi",          "#C8CCD4", "#E10600", "#14141C"],
  ];

  const ICONIC_CARS = [
    { yr: 2026, team: "Mercedes", car: "Mercedes-AMG W17",     driver: "Kimi Antonelli (WDC & WCC)", c: ["#181E26", "#00D2BE", "#C8CFD8"] },
    { yr: 2025, team: "McLaren",  car: "McLaren MCL39",        driver: "Lando Norris (WDC & WCC)",   c: ["#FF8000", "#14141C", "#00D2BE"] },
    { yr: 2024, team: "Red Bull", car: "Red Bull RB20",        driver: "Max Verstappen (WDC)",       c: ["#162654", "#FFD600", "#E10600"] },
    { yr: 2021, team: "Red Bull", car: "Red Bull RB16B",       driver: "Max Verstappen (WDC)",       c: ["#162654", "#FFD600", "#E10600"] },
    { yr: 2020, team: "Mercedes", car: "Mercedes-AMG W11",     driver: "Lewis Hamilton (WDC & WCC)", c: ["#181C24", "#00D2BE", "#C8CFD8"] },
    { yr: 2009, team: "Brawn GP", car: "Brawn BGP 001",        driver: "Jenson Button (WDC & WCC)",  c: ["#F0F2F6", "#B8FF00", "#14141C"] },
    { yr: 2004, team: "Ferrari",  car: "Ferrari F2004 (V10)",  driver: "Michael Schumacher (WDC)",   c: ["#D40000", "#FFFFFF", "#14141C"] },
    { yr: 1992, team: "Williams", car: "Williams FW14B",       driver: "Nigel Mansell (WDC & WCC)",  c: ["#005AFF", "#FFD600", "#FFFFFF"] },
    { yr: 1988, team: "McLaren",  car: "McLaren MP4/4",        driver: "Senna & Prost (15/16 Wins)", c: ["#F4F4F8", "#E10600", "#14141C"] },
  ];

  function pickLivery(text) {
    const low = String(text || "").toLowerCase();
    for (const row of LIVERIES) {
      if (low.includes(row[0])) return row.slice(1);
    }
    return ["#D40000", "#FFFFFF", "#181826"];
  }

  const CSS = `
.f1car3d-stage{position:relative;width:100%;box-sizing:border-box;overflow:hidden;background:radial-gradient(ellipse at 50% 0%,rgba(225,6,0,.14),transparent 62%),radial-gradient(ellipse at 85% 90%,rgba(0,210,190,.11),transparent 58%),linear-gradient(180deg,#11121c 0%,#0b0c13 100%);border:1px solid #2a2b42;border-radius:14px;padding:16px 18px 14px;margin:0 0 22px;box-shadow:0 16px 40px rgba(0,0,0,.45)}
.f1car3d-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px;position:relative;z-index:3}
.f1car3d-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.f1car3d-badge{background:rgba(225,6,0,.18);border:1px solid rgba(225,6,0,.5);color:#ff7e79;font-family:ui-monospace,monospace;font-size:10.5px;font-weight:900;padding:3px 9px;border-radius:99px;letter-spacing:.7px;text-transform:uppercase}
.f1car3d-title{font-weight:900;font-size:16px;color:#fff;letter-spacing:-.2px}
.f1car3d-sub{font-size:12.5px;color:#9b9cb8}
.f1car3d-pills{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.f1car3d-yr,.f1car3d-btn{background:rgba(16,17,28,.85);border:1px solid #2e304a;color:#c9cae0;padding:4px 9px;border-radius:6px;font-family:ui-monospace,monospace;font-size:11px;font-weight:800;cursor:pointer;transition:all .18s ease}
.f1car3d-yr:hover,.f1car3d-yr.on,.f1car3d-btn:hover,.f1car3d-btn.on{border-color:#e10600;background:rgba(225,6,0,.2);color:#fff}
.f1car3d-btn.cyan:hover,.f1car3d-btn.cyan.on{border-color:#00d2be;background:rgba(0,210,190,.18);color:#fff}
.f1car3d-viewport{position:relative;width:100%;height:310px;border-radius:10px;overflow:hidden;cursor:grab;background:radial-gradient(ellipse at 50% 62%,rgba(45,48,76,.35) 0%,rgba(11,12,19,.95) 75%)}
.f1car3d-viewport:active{cursor:grabbing}
@media(max-width:680px){.f1car3d-viewport{height:240px}}
.f1car3d-viewport canvas{display:block;width:100%!important;height:100%!important}
.f1car3d-loader{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;color:#9b9cb8;font-size:12.5px;font-family:ui-monospace,monospace;background:rgba(11,12,19,.6);backdrop-filter:blur(4px);transition:opacity .45s ease;z-index:2;pointer-events:none}
.f1car3d-loader.hide{opacity:0}
.f1car3d-spin{width:28px;height:28px;border:2.5px solid rgba(255,255,255,.12);border-top-color:#e10600;border-radius:50%;animation:f1cSpin .8s linear infinite}
@keyframes f1cSpin{to{transform:rotate(360deg)}}
.f1car3d-foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin-top:8px;font-size:11px;color:#787a96}
.f1car3d-controls{display:flex;gap:6px;align-items:center}
`;

  function injectCss() {
    if (document.getElementById("f1car3d-css")) return;
    const s = document.createElement("style");
    s.id = "f1car3d-css";
    s.textContent = CSS;
    document.head.appendChild(s);
  }

  function easeOutQuint(t) {
    return 1 - Math.pow(1 - Math.max(0, Math.min(1, t)), 5);
  }

  function mountStage(anchorEl, opts) {
    injectCss();
    const box = document.createElement("section");
    box.className = "f1car3d-stage";
    box.innerHTML = `
      <div class="f1car3d-head">
        <div class="f1car3d-meta">
          <span class="f1car3d-badge" id="f1c3-badge">${opts.badge}</span>
          <span class="f1car3d-title" id="f1c3-title">${opts.title}</span>
          <span class="f1car3d-sub" id="f1c3-sub">${opts.sub}</span>
        </div>
        <div class="f1car3d-pills" id="f1c3-pills"></div>
      </div>
      <div class="f1car3d-viewport" id="f1c3-vp">
        <div class="f1car3d-loader" id="f1c3-load">
          <div class="f1car3d-spin"></div>
          <span>Loading 3D F1 Car…</span>
        </div>
      </div>
      <div class="f1car3d-foot">
        <span>🖱️ Drag to rotate 360° · Scroll to zoom · Real-time WebGL PBR Showroom</span>
        <div class="f1car3d-controls">
          <button type="button" class="f1car3d-btn" id="f1c3-drive">🎥 Cinematic Sweep</button>
          <button type="button" class="f1car3d-btn cyan" id="f1c3-explode">✦ Explode 3D</button>
          <button type="button" class="f1car3d-btn on" id="f1c3-spin">⟳ Auto-Orbit</button>
        </div>
      </div>`;
    anchorEl.insertAdjacentElement(opts.before ? "beforebegin" : "afterend", box);
    if (opts.before) box.style.margin = "26px 0 18px";

    const vp = box.querySelector("#f1c3-vp");
    const loaderEl = box.querySelector("#f1c3-load");
    const driveBtn = box.querySelector("#f1c3-drive");
    const explodeBtn = box.querySelector("#f1c3-explode");
    const spinBtn = box.querySelector("#f1c3-spin");

    let activeColors = opts.colors.slice();
    let api = null;

    if (opts.interactive) {
      const pills = box.querySelector("#f1c3-pills");
      pills.innerHTML = ICONIC_CARS.map((c, i) =>
        `<button type="button" class="f1car3d-yr${i === 0 ? " on" : ""}" data-ci="${i}">${c.yr}</button>`
      ).join("");
      pills.querySelectorAll(".f1car3d-yr").forEach((b) => {
        b.onclick = () => {
          pills.querySelectorAll(".f1car3d-yr").forEach((x) => x.classList.remove("on"));
          b.classList.add("on");
          const item = ICONIC_CARS[Number(b.dataset.ci)];
          box.querySelector("#f1c3-badge").textContent = `${item.yr} CHAMPION CAR`;
          box.querySelector("#f1c3-title").textContent = item.car;
          box.querySelector("#f1c3-sub").textContent = `· ${item.driver}`;
          activeColors = item.c.slice();
          if (api) api.setLivery(activeColors, true);
        };
      });
    }

    let started = false;
    function boot3D() {
      if (started) return;
      started = true;
      initThreeScene(vp, loaderEl, activeColors, { driveBtn, explodeBtn, spinBtn })
        .then((ctrl) => {
          api = ctrl;
          api.setLivery(activeColors, false);
        })
        .catch((err) => {
          console.warn("3D F1 car init failed:", err);
          loaderEl.innerHTML = "<span>3D WebGL unavailable on this device</span>";
        });
    }

    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          io.disconnect();
          boot3D();
        }
      }, { rootMargin: "240px" });
      io.observe(box);
    } else {
      boot3D();
    }
  }

  async function initThreeScene(vp, loaderEl, initialColors, btns) {
    const CDN = "https://esm.sh/three@0.170.0";
    const [THREE, { GLTFLoader }, { OrbitControls }, { MeshoptDecoder }, { RoomEnvironment }] = await Promise.all([
      import(CDN),
      import(`${CDN}/examples/jsm/loaders/GLTFLoader.js`),
      import(`${CDN}/examples/jsm/controls/OrbitControls.js`),
      import(`${CDN}/examples/jsm/libs/meshopt_decoder.module.js`),
      import(`${CDN}/examples/jsm/environments/RoomEnvironment.js`),
    ]);

    const w = vp.clientWidth || 800;
    const h = vp.clientHeight || 310;

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    vp.appendChild(renderer.domElement);

    const scene = new THREE.Scene();

    // Studio PBR environment reflections (gives realistic glossy clearcoat sheen)
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.85;

    const camera = new THREE.PerspectiveCamera(34, w / h, 0.1, 60);
    camera.position.set(-4.35, 1.58, 3.65);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.055;
    controls.enablePan = false;
    controls.minDistance = 1.45;
    controls.maxDistance = 12.0;
    controls.minPolarAngle = 0.25;
    controls.maxPolarAngle = Math.PI / 2 - 0.04;
    controls.target.set(0, 0.45, 0);
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.85;

    // Studio 3-point lighting
    const keyLight = new THREE.SpotLight(0xffffff, 24, 24, Math.PI / 4, 0.55, 1.4);
    keyLight.position.set(-4.5, 7.5, 5.2);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(1024, 1024);
    keyLight.shadow.bias = -0.0004;
    scene.add(keyLight);

    const rimRed = new THREE.DirectionalLight(0xff3b30, 1.6);
    rimRed.position.set(5.5, 2.8, -4.5);
    scene.add(rimRed);

    const rimCyan = new THREE.DirectionalLight(0x00d2be, 1.35);
    rimCyan.position.set(-5.0, 2.2, -5.0);
    scene.add(rimCyan);

    // Sleek dark reflective showroom floor + subtle radial ring
    const floorGeo = new THREE.CircleGeometry(9.5, 64);
    const floorMat = new THREE.MeshStandardMaterial({
      color: 0x10121c,
      roughness: 0.34,
      metalness: 0.42,
    });
    const floor = new THREE.Mesh(floorGeo, floorMat);
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = 0;
    floor.receiveShadow = true;
    scene.add(floor);

    const ringGeo = new THREE.RingGeometry(2.75, 2.81, 80);
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0xe10600,
      transparent: true,
      opacity: 0.42,
      side: THREE.DoubleSide,
    });
    const ring = new THREE.Mesh(ringGeo, ringMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.004;
    scene.add(ring);

    // Load 3D F1 GLB model
    const gltfLoader = new GLTFLoader();
    gltfLoader.setMeshoptDecoder(MeshoptDecoder);

    const gltf = await new Promise((resolve, reject) => {
      gltfLoader.load("/assets/f1-car.glb", resolve, undefined, reject);
    });

    const carRoot = new THREE.Group();
    const carModel = gltf.scene;
    carRoot.add(carModel);
    scene.add(carRoot);

    // Separate PBR materials for authentic F1 finish
    const matPrimary = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(initialColors[0]),
      metalness: 0.38,
      roughness: 0.22,
      clearcoat: 1.0,
      clearcoatRoughness: 0.07,
    });
    const matAccent = new THREE.MeshPhysicalMaterial({
      color: new THREE.Color(initialColors[1]),
      metalness: 0.28,
      roughness: 0.28,
      clearcoat: 0.85,
      clearcoatRoughness: 0.12,
    });
    const matCarbon = new THREE.MeshStandardMaterial({
      color: 0x14161f,
      metalness: 0.28,
      roughness: 0.48,
    });
    const matTire = new THREE.MeshStandardMaterial({
      color: 0x15161d,
      metalness: 0.06,
      roughness: 0.78,
    });
    const matMetal = new THREE.MeshStandardMaterial({
      color: 0x3b404e,
      metalness: 0.82,
      roughness: 0.26,
    });

    const wheels = [];
    const explodeParts = [];
    const EXPLODE_VECTORS = {
      "front-wing":       [-0.75, 0.06, 0],
      "rear-wing":        [0.72, 0.28, 0],
      "engine-cover":     [0.12, 0.52, 0],
      "halo":             [-0.08, 0.48, 0],
      "left-sidepod":     [0, 0.14, 0.55],
      "right-sidepod":    [0, 0.14, -0.55],
      "floor":            [0, -0.18, 0],
      "front-left-wheel": [-0.15, 0.04, 0.48],
      "front-right-wheel":[-0.15, 0.04, -0.48],
      "rear-left-wheel":  [0.15, 0.04, 0.48],
      "rear-right-wheel": [0.15, 0.04, -0.48],
      "mirrors":          [-0.05, 0.36, 0],
    };

    carModel.traverse((obj) => {
      if (!obj.isMesh) return;
      obj.castShadow = true;
      obj.receiveShadow = true;
      const n = (obj.name || "").toLowerCase();
      if (n.includes("wheel")) {
        obj.material = matTire;
        wheels.push(obj);
      } else if (n === "chassis" || n.includes("sidepod") || n === "engine-cover") {
        obj.material = matPrimary;
      } else if (n === "front-wing" || n === "rear-wing" || n === "halo" || n === "mirrors") {
        obj.material = matAccent;
      } else if (n === "floor") {
        obj.material = matCarbon;
      } else if (n.includes("suspension") || n === "exhaust") {
        obj.material = matMetal;
      } else {
        obj.material = matCarbon;
      }
      if (EXPLODE_VECTORS[n]) {
        explodeParts.push({
          obj,
          base: obj.position.clone(),
          delta: new THREE.Vector3(...EXPLODE_VECTORS[n]),
        });
      }
    });

    // Smooth cinematic camera sweep (grounded car, no cheesy sideways slide)
    let sweepProgress = 0;
    let sweepActive = true;
    const CAM_START = new THREE.Vector3(-5.6, 0.72, 1.35);
    const CAM_END = new THREE.Vector3(-4.25, 1.52, 3.55);
    let targetPrimary = new THREE.Color(initialColors[0]);
    let targetAccent = new THREE.Color(initialColors[1]);
    let targetRing = new THREE.Color(initialColors[1]);
    let exploded = false;
    let explodeT = 0;

    function triggerSweep() {
      sweepProgress = 0;
      sweepActive = true;
      camera.position.copy(CAM_START);
    }

    // Cancel camera sweep immediately if user drags
    controls.addEventListener("start", () => { sweepActive = false; });

    triggerSweep();
    loaderEl.classList.add("hide");

    // Controls wiring
    btns.driveBtn.onclick = () => triggerSweep();
    btns.explodeBtn.onclick = () => {
      exploded = !exploded;
      btns.explodeBtn.classList.toggle("on", exploded);
    };
    btns.spinBtn.onclick = () => {
      controls.autoRotate = !controls.autoRotate;
      btns.spinBtn.classList.toggle("on", controls.autoRotate);
    };

    // Resize handling
    const ro = new ResizeObserver(() => {
      const nw = vp.clientWidth;
      const nh = vp.clientHeight;
      if (!nw || !nh) return;
      camera.aspect = nw / nh;
      camera.updateProjectionMatrix();
      renderer.setSize(nw, nh);
    });
    ro.observe(vp);

    // Pause rendering when scrolled off-screen to save GPU/battery
    let visible = true;
    if ("IntersectionObserver" in window) {
      new IntersectionObserver((es) => {
        visible = es[0].isIntersecting;
      }).observe(vp);
    }

    const clock = new THREE.Clock();
    function tick() {
      requestAnimationFrame(tick);
      if (!visible) {
        clock.getDelta();
        return;
      }
      const dt = Math.min(clock.getDelta(), 0.05);

      // 1. Silky cinematic camera sweep from low front-wing angle to 3/4 studio hero view
      if (sweepActive) {
        sweepProgress = Math.min(1, sweepProgress + dt / 2.1);
        const eased = easeOutQuint(sweepProgress);
        camera.position.lerpVectors(CAM_START, CAM_END, eased);
        if (sweepProgress >= 1) sweepActive = false;
      }

      // 2. Smooth PBR color cross-fade when switching liveries
      matPrimary.color.lerp(targetPrimary, Math.min(1, dt * 5.0));
      matAccent.color.lerp(targetAccent, Math.min(1, dt * 5.0));
      ringMat.color.lerp(targetRing, Math.min(1, dt * 5.0));

      // 3. Smooth exploded-view transition
      const targetEx = exploded ? 1 : 0;
      if (Math.abs(explodeT - targetEx) > 0.001) {
        explodeT += (targetEx - explodeT) * Math.min(1, dt * 5.0);
        for (const p of explodeParts) {
          p.obj.position.copy(p.base).addScaledVector(p.delta, explodeT);
        }
      }

      controls.update();
      renderer.render(scene, camera);
    }
    tick();

    return {
      setLivery(colors, replaySweep) {
        targetPrimary.set(colors[0]);
        targetAccent.set(colors[1]);
        targetRing.set(colors[1]);
        if (replaySweep) triggerSweep();
      },
    };
  }

  function init() {
    const p = location.pathname;
    if (p === "/" || p === "/index.html") {
      const footer = document.querySelector("footer");
      const anchor = footer || document.querySelector(".hero-hub");
      if (anchor) {
        const first = ICONIC_CARS[0];
        mountStage(anchor, {
          badge: `${first.yr} CHAMPION CAR`,
          title: first.car,
          sub: `· ${first.driver}`,
          colors: first.c,
          interactive: true,
          before: !!footer,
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
          badge: `${yr} RACE WINNER · 3D`,
          title: `${teamTxt} (${yr})`,
          sub: `· Driven to P1 by ${drvTxt}`,
          colors: pickLivery(teamTxt),
        });
      }
      return;
    }

    // Season Page (/races/season/YYYY/)
    const sM = p.match(/\/races\/season\/(\d{4})/);
    if (sM) {
      const yr = sM[1];
      const anchor = document.querySelector(".head-row") || document.querySelector("h1");
      const firstTeamCell = document.querySelector("table tbody tr td:nth-child(6), table tbody tr td:nth-child(5)");
      const teamTxt = firstTeamCell ? firstTeamCell.textContent.trim() : "Ferrari";
      if (anchor) {
        mountStage(anchor, {
          badge: `${yr} SEASON · 3D`,
          title: `${yr} Formula 1 World Championship`,
          sub: "· Interactive 3D Championship Livery",
          colors: pickLivery(teamTxt),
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
          badge: "3D CONSTRUCTOR SHOWROOM",
          title: name,
          sub: "· Drag to inspect 360°",
          colors: pickLivery(name),
        });
      }
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
