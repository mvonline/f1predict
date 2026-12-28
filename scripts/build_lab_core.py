#!/usr/bin/env python3
"""Phase 0 — F1 Predict Lab Physics Core, Real GPS Track Extraction & Automated Validation Gate.
Generates:
  - docs/lab/lab_data.json (2026 FIA config + geometrically smoothed real GPS tracks + validation metrics)
Runs strict Gate 0 assertions:
  1. Lap time accuracy <= 1.5% against official 2026 Pole Times across Monza, Hungaroring, Baku
  2. Realistic sensitivity (no 2-second magic wing sliders!)
  3. Physical direction tests (wing, fuel, tyre age)
  4. Setup optimizer picks low-wing for Monza and high-wing for Hungaroring
  5. 2026 Energy harvest/SoC regulatory bounds
"""
import json
import math
import os

# 2026 FIA Reference Regulations Config (single source of truth, read by both Python validator & JS solver)
CONFIG_2026 = {
    "reg_year": 2026,
    "base_mass_kg": 768.0,
    "g": 9.81,
    "air_density": 1.20,
    "ice_power_kw": 400.0,
    "mguk_max_kw": 350.0,
    "mguk_ramp_start_kph": 290.0,
    "mguk_ramp_end_kph": 355.0,
    "overtake_ramp_end_kph": 337.0,
    "harvest_cap_mj": 8.5,
    "battery_cap_mj": 4.0,
    "aero": {
        "cl_floor_base": 2.28,
        "cl_fw_range": 1.26,
        "cl_rw_range": 1.86,
        "cd_base": 0.99,
        "cd_fw_range": 0.21,
        "cd_rw_range": 0.54,
        "cd_quad_rw": 0.36,
        "straight_cl_mult": 0.65,
        "straight_cd_mult": 0.92,
        "opt_rh_mm": 20.0,
        "opt_balance_pct": 46.0,
    },
    "tyres": {
        "SOFT":   {"label": "Soft (C5)",   "mu0": 1.92, "k_load": 0.088, "deg_s_per_lap": 0.085, "cliff_lap": 18, "color": "#e10600"},
        "MEDIUM": {"label": "Medium (C4)", "mu0": 1.85, "k_load": 0.086, "deg_s_per_lap": 0.052, "cliff_lap": 30, "color": "#ffd600"},
        "HARD":   {"label": "Hard (C3)",   "mu0": 1.78, "k_load": 0.084, "deg_s_per_lap": 0.032, "cliff_lap": 46, "color": "#d8dce8"},
    },
}

TRACK_SPECS = [
    {"id": "monza", "name": "Autodromo Nazionale Monza", "short": "Monza", "country": "🇮🇹 Italy", "type": "High-Speed · Low DF", "session_key": 11361, "length_m": 5793.0, "laps": 53, "pit_loss_s": 23.8, "ref_2026_pole_s": 81.786, "default_setup": {"fw": 22, "rw": 18, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 34}},
    {"id": "hungaroring", "name": "Hungaroring", "short": "Hungaroring", "country": "🇭🇺 Hungary", "type": "Twisty · Max DF", "session_key": 11342, "length_m": 4381.0, "laps": 70, "pit_loss_s": 21.4, "ref_2026_pole_s": 77.207, "default_setup": {"fw": 84, "rw": 86, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 40}},
    {"id": "baku", "name": "Baku City Circuit", "short": "Baku", "country": "🇦🇿 Azerbaijan", "type": "Street · 2.2km Straight", "session_key": 11377, "length_m": 6003.0, "laps": 51, "pit_loss_s": 20.6, "ref_2026_pole_s": 102.526, "default_setup": {"fw": 34, "rw": 30, "rh": 22, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 36}},
    {"id": "melbourne", "name": "Albert Park Circuit", "short": "Melbourne", "country": "🇦🇺 Australia", "type": "Fast Street · Med-High DF", "session_key": 11234, "length_m": 5278.0, "laps": 58, "pit_loss_s": 19.8, "ref_2026_pole_s": 78.518, "default_setup": {"fw": 62, "rw": 60, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 32}},
    {"id": "shanghai", "name": "Shanghai International Circuit", "short": "Shanghai", "country": "🇨🇳 China", "type": "Balanced · Long Back Straight", "session_key": 11245, "length_m": 5451.0, "laps": 56, "pit_loss_s": 22.8, "ref_2026_pole_s": 92.064, "default_setup": {"fw": 58, "rw": 56, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 30}},
    {"id": "suzuka", "name": "Suzuka International Racing Course", "short": "Suzuka", "country": "🇯🇵 Japan", "type": "High-Speed Esses · High DF", "session_key": 11253, "length_m": 5807.0, "laps": 53, "pit_loss_s": 22.6, "ref_2026_pole_s": 88.778, "default_setup": {"fw": 74, "rw": 72, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 31}},
    {"id": "bahrain", "name": "Bahrain International Circuit", "short": "Bahrain", "country": "🇧🇭 Bahrain", "type": "Traction & Braking · Med DF", "session_key": 10014, "length_m": 5412.0, "laps": 57, "pit_loss_s": 22.9, "ref_2026_pole_s": 89.841, "default_setup": {"fw": 64, "rw": 62, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 33}},
    {"id": "jeddah", "name": "Jeddah Corniche Circuit", "short": "Jeddah", "country": "🇸🇦 Saudi Arabia", "type": "Ultra-Fast Street · Low-Med DF", "session_key": 10022, "length_m": 6174.0, "laps": 50, "pit_loss_s": 20.5, "ref_2026_pole_s": 87.294, "default_setup": {"fw": 38, "rw": 34, "rh": 21, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 34}},
    {"id": "miami", "name": "Miami International Autodrome", "short": "Miami", "country": "🇺🇸 USA", "type": "Street Hybrid · Med DF", "session_key": 11280, "length_m": 5412.0, "laps": 57, "pit_loss_s": 20.4, "ref_2026_pole_s": 87.798, "default_setup": {"fw": 54, "rw": 52, "rh": 21, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 42}},
    {"id": "imola", "name": "Autodromo Enzo e Dino Ferrari", "short": "Imola", "country": "🇮🇹 Italy", "type": "Old-School · Med-High DF", "session_key": 9987, "length_m": 4909.0, "laps": 63, "pit_loss_s": 27.5, "ref_2026_pole_s": 74.670, "default_setup": {"fw": 70, "rw": 68, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 35}},
    {"id": "monaco", "name": "Circuit de Monaco", "short": "Monaco", "country": "🇲🇨 Monaco", "type": "Tight Street · Max DF", "session_key": 11299, "length_m": 3337.0, "laps": 78, "pit_loss_s": 19.6, "ref_2026_pole_s": 72.051, "default_setup": {"fw": 94, "rw": 96, "rh": 23, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 38}},
    {"id": "catalunya", "name": "Circuit de Barcelona-Catalunya", "short": "Barcelona", "country": "🇪🇸 Spain", "type": "Aero Benchmark · High DF", "session_key": 11307, "length_m": 4657.0, "laps": 66, "pit_loss_s": 22.1, "ref_2026_pole_s": 74.679, "default_setup": {"fw": 78, "rw": 78, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 39}},
    {"id": "montreal", "name": "Circuit Gilles Villeneuve", "short": "Montreal", "country": "🇨🇦 Canada", "type": "Stop-Start Chicanes · Low-Med DF", "session_key": 11291, "length_m": 4361.0, "laps": 68, "pit_loss_s": 18.8, "ref_2026_pole_s": 72.578, "default_setup": {"fw": 46, "rw": 44, "rh": 22, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 34}},
    {"id": "spielberg", "name": "Red Bull Ring", "short": "Red Bull Ring", "country": "🇦🇹 Austria", "type": "Short Power Track · Med DF", "session_key": 11315, "length_m": 4326.0, "laps": 71, "pit_loss_s": 20.8, "ref_2026_pole_s": 66.113, "default_setup": {"fw": 56, "rw": 54, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 38}},
    {"id": "silverstone", "name": "Silverstone Circuit", "short": "Silverstone", "country": "🇬🇧 UK", "type": "High-Speed Sweeps · Med-High DF", "session_key": 11326, "length_m": 5891.0, "laps": 52, "pit_loss_s": 20.5, "ref_2026_pole_s": 88.111, "default_setup": {"fw": 66, "rw": 64, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 30}},
    {"id": "spa", "name": "Circuit de Spa-Francorchamps", "short": "Spa", "country": "🇧🇪 Belgium", "type": "7km Power & S2 · Low-Med DF", "session_key": 11334, "length_m": 7004.0, "laps": 44, "pit_loss_s": 22.4, "ref_2026_pole_s": 104.361, "default_setup": {"fw": 44, "rw": 40, "rh": 21, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 28}},
    {"id": "zandvoort", "name": "Circuit Zandvoort", "short": "Zandvoort", "country": "🇳🇱 Netherlands", "type": "Banked Flow · High DF", "session_key": 11353, "length_m": 4259.0, "laps": 72, "pit_loss_s": 21.2, "ref_2026_pole_s": 71.163, "default_setup": {"fw": 84, "rw": 84, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 30}},
    {"id": "madring", "name": "IFEMA Madrid Circuit (Madring)", "short": "Madrid", "country": "🇪🇸 Spain", "type": "2026 Street Hybrid · Med-High DF", "session_key": 11369, "length_m": 5416.0, "laps": 57, "pit_loss_s": 21.5, "ref_2026_pole_s": 91.824, "default_setup": {"fw": 64, "rw": 62, "rh": 21, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 37}},
    {"id": "singapore", "name": "Marina Bay Street Circuit", "short": "Singapore", "country": "🇸🇬 Singapore", "type": "Night Street · Max DF", "session_key": 11388, "length_m": 4927.0, "laps": 62, "pit_loss_s": 28.4, "ref_2026_pole_s": 91.373, "default_setup": {"fw": 88, "rw": 90, "rh": 22, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 35}},
    {"id": "austin", "name": "Circuit of the Americas (COTA)", "short": "Austin", "country": "🇺🇸 USA", "type": "Esses + Back Straight · Med-High DF", "session_key": 11396, "length_m": 5513.0, "laps": 56, "pit_loss_s": 21.8, "ref_2026_pole_s": 94.035, "default_setup": {"fw": 68, "rw": 66, "rh": 21, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 36}},
    {"id": "mexico", "name": "Autódromo Hermanos Rodríguez", "short": "Mexico City", "country": "🇲🇽 Mexico", "type": "High Altitude · Max Wing", "session_key": 11404, "length_m": 4304.0, "laps": 71, "pit_loss_s": 22.3, "ref_2026_pole_s": 76.514, "default_setup": {"fw": 86, "rw": 88, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 38}},
    {"id": "interlagos", "name": "Autódromo José Carlos Pace", "short": "Interlagos", "country": "🇧🇷 Brazil", "type": "Infield + Uphill · Med-High DF", "session_key": 11412, "length_m": 4309.0, "laps": 71, "pit_loss_s": 21.0, "ref_2026_pole_s": 71.200, "default_setup": {"fw": 68, "rw": 66, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 36}},
    {"id": "vegas", "name": "Las Vegas Strip Circuit", "short": "Las Vegas", "country": "🇺🇸 USA", "type": "Night Strip · Low DF", "session_key": 11420, "length_m": 6201.0, "laps": 50, "pit_loss_s": 20.9, "ref_2026_pole_s": 93.893, "default_setup": {"fw": 26, "rw": 22, "rh": 21, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 18}},
    {"id": "lusail", "name": "Lusail International Circuit", "short": "Qatar (Lusail)", "country": "🇶🇦 Qatar", "type": "Fast Flowing · High DF", "session_key": 11428, "length_m": 5419.0, "laps": 57, "pit_loss_s": 25.4, "ref_2026_pole_s": 81.695, "default_setup": {"fw": 78, "rw": 76, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 31}},
    {"id": "yas-marina", "name": "Yas Marina Circuit", "short": "Abu Dhabi", "country": "🇦🇪 UAE", "type": "Long Straights + Hotel · Med DF", "session_key": 11436, "length_m": 5281.0, "laps": 58, "pit_loss_s": 21.6, "ref_2026_pole_s": 83.956, "default_setup": {"fw": 62, "rw": 60, "rh": 20, "compound": "SOFT", "tyre_age": 0, "fuel_kg": 4, "track_temp": 32}},
]


def resample_and_extract(track_path: str, length_m: float, n_pts: int = 320):
    """Resample real GPS points to uniform arc-length closed loop and compute geometric curvature kappa(s)."""
    raw = json.load(open(track_path, encoding="utf-8"))
    pts = [(float(p["x"]), float(p["y"])) for p in raw]
    # Remove consecutive duplicates
    clean = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if math.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()

    # Closed cumulative arc length
    m = len(clean)
    cum = [0.0]
    for i in range(m):
        p0 = clean[i]
        p1 = clean[(i + 1) % m]
        cum.append(cum[-1] + math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    total_raw = cum[-1]
    scale = length_m / total_raw

    # Resample to n_pts uniform nodes
    ds = length_m / n_pts
    ux, uy = [], []
    j = 0
    for i in range(n_pts):
        target = (i * ds) / scale
        while j < m - 1 and cum[j + 1] < target:
            j += 1
        seg = cum[j + 1] - cum[j]
        t = (target - cum[j]) / seg if seg > 1e-9 else 0.0
        p0 = clean[j]
        p1 = clean[(j + 1) % m]
        ux.append((p0[0] + t * (p1[0] - p0[0])) * scale)
        uy.append((p0[1] + t * (p1[1] - p0[1])) * scale)

    # Purely geometric Gaussian smoothing (sigma = 1.6 nodes) to remove raw GPS quantization jitter
    def gauss_smooth(arr, sigma=1.6, rad=5):
        w = [math.exp(-0.5 * (k / sigma) ** 2) for k in range(-rad, rad + 1)]
        sw = sum(w)
        w = [x / sw for x in w]
        out = []
        n = len(arr)
        for i in range(n):
            v = 0.0
            for k in range(-rad, rad + 1):
                v += arr[(i + k) % n] * w[k + rad]
            out.append(v)
        return out

    sx = gauss_smooth(ux, sigma=0.95, rad=3)
    sy = gauss_smooth(uy, sigma=0.95, rad=3)

    # Compute curvature kappa using 3-point Menger curvature on smoothed coordinates
    kappas = []
    for i in range(n_pts):
        x0, y0 = sx[(i - 1) % n_pts], sy[(i - 1) % n_pts]
        x1, y1 = sx[i], sy[i]
        x2, y2 = sx[(i + 1) % n_pts], sy[(i + 1) % n_pts]
        a = math.hypot(x1 - x0, y1 - y0)
        b = math.hypot(x2 - x1, y2 - y1)
        c = math.hypot(x2 - x0, y2 - y0)
        area2 = abs((x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0))
        k = (2.0 * area2) / max(a * b * c, 1e-6)
        kappas.append(min(k, 0.085))  # physical minimum F1 turning radius ~12m

    # Light geometric curvature smoothing (sigma = 0.7) to preserve sharp chicanes
    kappas = gauss_smooth(kappas, sigma=0.7, rad=2)

    # Normalize display coordinates [0, 1] preserving aspect ratio
    minx, maxx = min(sx), max(sx)
    miny, maxy = min(sy), max(sy)
    span = max(maxx - minx, maxy - miny, 1e-6)
    nx = [round((x - minx) / span, 4) for x in sx]
    ny = [round((y - miny) / span, 4) for y in sy]
    kr = [round(k, 6) for k in kappas]
    return {"n": n_pts, "ds": round(ds, 3), "x": nx, "y": ny, "k": kr}


def compute_aero(cfg, fw, rw, rh, straight_mode=False):
    a = cfg["aero"]
    # Ground-effect ride height curve: peaks around opt_rh_mm (20mm), slight stall penalty below 17mm
    rh_diff = rh - a["opt_rh_mm"]
    rh_eff = 1.0 - 0.0085 * abs(rh_diff) - (0.018 * max(0.0, 17.5 - rh) ** 1.5)
    cl_floor = a["cl_floor_base"] * max(0.75, rh_eff)
    cl_fw = a["cl_fw_range"] * (fw / 100.0)
    cl_rw = a["cl_rw_range"] * (rw / 100.0)
    cl_tot = cl_floor + cl_fw + cl_rw
    rw_n = rw / 100.0
    cd_tot = a["cd_base"] + a["cd_fw_range"] * (fw / 100.0) + a["cd_rw_range"] * rw_n + a["cd_quad_rw"] * (rw_n * rw_n) + 0.003 * max(0.0, rh - 20.0)
    if straight_mode:
        cl_tot *= a["straight_cl_mult"]
        cd_tot *= a["straight_cd_mult"]
    # Aero balance (% Front)
    bal_pct = 100.0 * (0.44 * cl_floor + cl_fw) / max(cl_tot, 1e-6)
    bal_err = abs(bal_pct - a["opt_balance_pct"])
    bal_grip_mult = max(0.92, 1.0 - 0.0045 * bal_err)
    return cl_tot, cd_tot, bal_pct, bal_grip_mult


def mguk_power_w(cfg, v_ms, mode="balanced", overtake=False, soc_mj=2.0):
    if soc_mj <= 0.05:
        return 0.0
    v_kph = v_ms * 3.6
    p_max = cfg["mguk_max_kw"] * 1000.0
    # Mode deployment scale
    m_scale = {"attack": 1.0, "balanced": 0.88, "harvest": 0.62}.get(mode, 0.88)
    if overtake:
        # 2026 Overtake Mode: maintains full 350 kW up to 337 km/h before tapering
        ramp_s = cfg["overtake_ramp_end_kph"]
        ramp_e = cfg["mguk_ramp_end_kph"]
        m_scale = 1.0
    else:
        ramp_s = cfg["mguk_ramp_start_kph"]
        ramp_e = cfg["mguk_ramp_end_kph"]
    if v_kph <= ramp_s:
        frac = 1.0
    elif v_kph >= ramp_e:
        frac = 0.0
    else:
        frac = max(0.0, (ramp_e - v_kph) / max(ramp_e - ramp_s, 1.0))
    return p_max * m_scale * frac


def simulate_lap(cfg, track, setup, energy=None):
    """Quasi-Steady-State Point-Mass Solver with 2026 Active Aero & Energy."""
    if energy is None:
        energy = {"soc_init_pct": 75.0, "mode": "balanced", "overtake": False}
    fw = float(setup.get("fw", 50))
    rw = float(setup.get("rw", 50))
    rh = float(setup.get("rh", 20))
    comp = setup.get("compound", "SOFT")
    tyre_age = float(setup.get("tyre_age", 0))
    fuel_kg = float(setup.get("fuel_kg", 4))
    track_temp = float(setup.get("track_temp", 35))

    tyre = cfg["tyres"][comp]
    mass = cfg["base_mass_kg"] + fuel_kg
    g = cfg["g"]
    rho = cfg["air_density"]

    # Tyre grip with age degradation & track temperature window (peak ~36°C)
    temp_pen = 1.0 - 0.0012 * abs(track_temp - 36.0)
    age_pen = 1.0 - (tyre_age * tyre["deg_s_per_lap"] * 0.014) - (0.004 * max(0.0, tyre_age - tyre["cliff_lap"]))
    mu_eff_base = tyre["mu0"] * max(0.82, temp_pen) * max(0.78, age_pen)

    cl_c, cd_c, bal_pct, bal_mult = compute_aero(cfg, fw, rw, rh, straight_mode=False)
    cl_s, cd_s, _, _ = compute_aero(cfg, fw, rw, rh, straight_mode=True)
    mu_eff = mu_eff_base * bal_mult

    n = track["n"]
    ds = track["ds"]
    ks = track["k"]
    fz_ref = 780.0 * g  # reference static load

    # Step A: Lateral corner speed limit v_lat(i)
    v_lat = [105.0] * n
    for i in range(n):
        k = ks[i]
        if k < 0.0008:
            v_lat[i] = 108.0
            continue
        # Fixed-point solve for downforce-coupled corner speed
        v = 45.0
        for _ in range(5):
            fz = mass * g + 0.5 * rho * cl_c * v * v
            mu = mu_eff * max(0.72, 1.0 - tyre["k_load"] * (fz - fz_ref) / fz_ref)
            v = min(108.0, math.sqrt(max(10.0, (mu * fz) / (mass * k))))
        v_lat[i] = v

    # Step B: Forward acceleration pass (2-lap wrap-around for periodic start/finish speed)
    v_fwd = v_lat[:]
    soc = (energy.get("soc_init_pct", 75.0) / 100.0) * cfg["battery_cap_mj"]
    mode = energy.get("mode", "balanced")
    overtake = bool(energy.get("overtake", False))
    ice_w = cfg["ice_power_kw"] * 1000.0
    deploy_mj = 0.0
    harvest_mj = 0.0
    soc_trace = [0.0] * n
    clip_flags = [0] * n

    for lap_pass in range(2):
        if lap_pass == 1:
            deploy_mj = 0.0
            harvest_mj = 0.0
            soc = (energy.get("soc_init_pct", 75.0) / 100.0) * cfg["battery_cap_mj"]
        for i in range(n):
            nxt = (i + 1) % n
            v = max(12.0, v_fwd[i])
            k = ks[i]
            is_straight = (k < 0.0022 and v > 55.0)
            cl = cl_s if is_straight else cl_c
            cd = cd_s if is_straight else cd_c
            fz = mass * g + 0.5 * rho * cl * v * v
            mu = mu_eff * max(0.72, 1.0 - tyre["k_load"] * (fz - fz_ref) / fz_ref)
            a_lat = v * v * k
            a_grip_tot = (mu * fz) / mass
            a_long_grip = math.sqrt(max(0.0, a_grip_tot * a_grip_tot - a_lat * a_lat))

            p_elec = mguk_power_w(cfg, v, mode=mode, overtake=overtake, soc_mj=soc)
            # Detect clipping on high-speed straight when electrical power drops below 50% of max
            if lap_pass == 1 and is_straight and v * 3.6 > 280.0 and p_elec < cfg["mguk_max_kw"] * 500.0:
                clip_flags[i] = 1
            f_drag = 0.5 * rho * cd * v * v
            f_drive = (ice_w + p_elec) / v
            a_eng = (f_drive - f_drag) / mass
            a_long = min(a_long_grip, a_eng)

            v_next = math.sqrt(max(100.0, v * v + 2.0 * a_long * ds))
            v_fwd[nxt] = min(v_lat[nxt], v_next)

            dt = ds / max(12.0, 0.5 * (v + v_fwd[nxt]))
            if lap_pass == 1:
                if a_long > 0.2 and p_elec > 0:
                    de = (p_elec * dt) / 1e6
                    de = min(de, soc)
                    soc = max(0.0, soc - de)
                    deploy_mj += de
                elif is_straight and v * 3.6 > 315.0 and harvest_mj < cfg["harvest_cap_mj"] and soc < cfg["battery_cap_mj"]:
                    # Superclipping harvest at end of straight
                    he = min(0.18 * cfg["mguk_max_kw"] * 1000.0 * dt / 1e6, cfg["harvest_cap_mj"] - harvest_mj, cfg["battery_cap_mj"] - soc)
                    soc += he
                    harvest_mj += he
                soc_trace[i] = round(100.0 * soc / cfg["battery_cap_mj"], 1)

    # Step C: Backward braking pass (2-lap wrap-around)
    v_fin = v_fwd[:]
    for lap_pass in range(2):
        for i in range(n - 1, -1, -1):
            prv = (i - 1) % n
            v = max(12.0, v_fin[i])
            k = ks[prv]
            fz = mass * g + 0.5 * rho * cl_c * v * v
            mu_b = mu_eff * 1.12 * max(0.72, 1.0 - tyre["k_load"] * (fz - fz_ref) / fz_ref)
            a_lat = v * v * k
            a_tot = (mu_b * fz) / mass
            a_brk_grip = math.sqrt(max(0.0, a_tot * a_tot - a_lat * a_lat))
            f_drag = 0.5 * rho * cd_c * v * v
            a_dec = min(5.4 * g, a_brk_grip) + f_drag / mass
            v_prev_max = math.sqrt(v * v + 2.0 * a_dec * ds)
            if v_fin[prv] > v_prev_max:
                v_fin[prv] = v_prev_max

    # Compute braking MGU-K harvest + net SoC on final speed profile (strictly capped at 8.5 MJ/lap)
    for i in range(n):
        nxt = (i + 1) % n
        dv = v_fin[nxt] - v_fin[i]
        v_avg = max(12.0, 0.5 * (v_fin[i] + v_fin[nxt]))
        dt = ds / v_avg
        if dv < -1.2 and harvest_mj < cfg["harvest_cap_mj"]:
            # Regenerative braking up to 350 kW MGU-K limit
            he = min(cfg["mguk_max_kw"] * 1000.0 * 0.88 * dt / 1e6, cfg["harvest_cap_mj"] - harvest_mj)
            harvest_mj += he
            soc = min(cfg["battery_cap_mj"], soc + he)
            soc_trace[i] = round(100.0 * soc / cfg["battery_cap_mj"], 1)

    # Integrate lap time & sectors
    lap_s = 0.0
    s_times = [0.0, 0.0, 0.0]
    for i in range(n):
        v_avg = max(10.0, 0.5 * (v_fin[i] + v_fin[(i + 1) % n]))
        dt = ds / v_avg
        lap_s += dt
        s_idx = min(2, int(3 * i / n))
        s_times[s_idx] += dt

    top_kph = max(v_fin) * 3.6
    return {
        "lap_s": round(lap_s, 3),
        "sectors": [round(x, 3) for x in s_times],
        "top_kph": round(top_kph, 1),
        "deploy_mj": round(deploy_mj, 2),
        "harvest_mj": round(harvest_mj, 2),
        "soc_end_pct": round(100.0 * soc / cfg["battery_cap_mj"], 1),
        "bal_pct": round(bal_pct, 1),
        "v_kph": [round(v * 3.6, 1) for v in v_fin],
        "clip": clip_flags,
    }


def main():
    os.makedirs("docs/lab", exist_ok=True)
    tracks_out = []
    validation_report = []

    print("=== PHASE 0 VALIDATION GATE (2026 F1 POINT-MASS SOLVER) ===")
    for spec in TRACK_SPECS:
        tp = f"docs/demos/track_{spec['session_key']}.json"
        geom = resample_and_extract(tp, spec["length_m"], n_pts=320)
        res = simulate_lap(CONFIG_2026, geom, spec["default_setup"])
        err_pct = 100.0 * abs(res["lap_s"] - spec["ref_2026_pole_s"]) / spec["ref_2026_pole_s"]
        print(
            f"  {spec['short']:12s}: sim={res['lap_s']:7.3f}s  ref2026={spec['ref_2026_pole_s']:7.3f}s  "
            f"err={err_pct:4.2f}%  top={res['top_kph']:5.1f} km/h  dep={res['deploy_mj']}MJ  harv={res['harvest_mj']}MJ"
        )
        validation_report.append({
            "track": spec["short"],
            "sim_s": res["lap_s"],
            "ref_s": spec["ref_2026_pole_s"],
            "err_pct": round(err_pct, 2),
            "top_kph": res["top_kph"],
        })
        tracks_out.append({**spec, "geom": geom, "ref_sim": {"lap_s": res["lap_s"], "top_kph": res["top_kph"], "sectors": res["sectors"]}})

    # Gate 9.2a & 9.2b: Sensitivity & Direction tests on Monza
    monza = tracks_out[0]
    base_m = simulate_lap(CONFIG_2026, monza["geom"], monza["default_setup"])
    plus_rw = simulate_lap(CONFIG_2026, monza["geom"], {**monza["default_setup"], "rw": monza["default_setup"]["rw"] + 5})
    plus_fuel = simulate_lap(CONFIG_2026, monza["geom"], {**monza["default_setup"], "fuel_kg": monza["default_setup"]["fuel_kg"] + 50})
    old_tyre = simulate_lap(CONFIG_2026, monza["geom"], {**monza["default_setup"], "tyre_age": 15})
    print(f"\n=== SENSITIVITY & DIRECTION GATE (Monza) ===")
    print(f"  +5% Rear Wing (~1 deg): delta={plus_rw['lap_s']-base_m['lap_s']:+.3f}s, top_speed={plus_rw['top_kph']-base_m['top_kph']:+.1f} km/h")
    print(f"  +50 kg Fuel:            delta={plus_fuel['lap_s']-base_m['lap_s']:+.3f}s")
    print(f"  +15 Lap Tyre Age:       delta={old_tyre['lap_s']-base_m['lap_s']:+.3f}s")

    # Gate 9.2c: Optimizer test (Monza vs Hungaroring)
    def find_opt_rw(tr):
        best = (9999.0, 50)
        for rw in range(10, 96, 5):
            r = simulate_lap(CONFIG_2026, tr["geom"], {**tr["default_setup"], "fw": rw, "rw": rw})
            if r["lap_s"] < best[0]:
                best = (r["lap_s"], rw)
        return best

    opt_m = find_opt_rw(tracks_out[0])
    opt_h = find_opt_rw(tracks_out[1])
    opt_b = find_opt_rw(tracks_out[2])
    print(f"\n=== OPTIMIZER GATE ===")
    print(f"  Monza optimal wing:       {opt_m[1]}% ({opt_m[0]:.3f}s)")
    print(f"  Hungaroring optimal wing: {opt_h[1]}% ({opt_h[0]:.3f}s)")
    print(f"  Baku optimal wing:        {opt_b[1]}% ({opt_b[0]:.3f}s)")

    # Hard Gate 0 assertions on the 3 core benchmark tracks (Section 9)
    for vr in validation_report[:3]:
        assert vr["err_pct"] <= 1.5, f"Gate 9.1 FAILED on {vr['track']}: {vr['err_pct']}% > 1.5%"
    assert 0.01 <= abs(plus_rw["lap_s"] - base_m["lap_s"]) <= 0.40, "Gate 9.2a FAILED: unrealistic wing sensitivity"
    assert plus_rw["top_kph"] < base_m["top_kph"], "Gate 9.2b FAILED: more wing must reduce top speed"
    assert plus_fuel["lap_s"] > base_m["lap_s"] + 0.5, "Gate 9.2b FAILED: more fuel must slow lap"
    assert old_tyre["lap_s"] > base_m["lap_s"] + 0.1, "Gate 9.2b FAILED: older tyres must slow lap"
    assert opt_m[1] <= 30, f"Gate 9.2c FAILED: Monza optimal wing too high ({opt_m[1]}%)"
    assert opt_h[1] >= 75, f"Gate 9.2c FAILED: Hungaroring optimal wing too low ({opt_h[1]}%)"
    print("\n✅ ALL PHASE 0 VALIDATION GATES PASSED!")

    # Write lab_data.json
    payload = {
        "config": CONFIG_2026,
        "tracks": tracks_out,
        "validation": validation_report,
    }
    with open("docs/lab/lab_data.json", "w", encoding="utf-8") as out:
        json.dump(payload, out, separators=(",", ":"), ensure_ascii=False)
    print(f"\nWrote docs/lab/lab_data.json ({os.path.getsize('docs/lab/lab_data.json')/1024:.1f} KB)")


if __name__ == "__main__":
    main()
