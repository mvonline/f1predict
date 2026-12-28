/* F1 Predict Lab v0.2 — Quasi-Steady-State Point-Mass Physics Engine (2026 FIA Config)
 * Exact browser port of Phase 0 validated solver + v0.2 Brake Balance, Track Wetness,
 * Gear (1-8), RPM, and Tyre Temp telemetry traces.
 * Zero server required: solves a full 320-node lap in <10ms on desktop browsers.
 */
(function (root) {
  function computeAero(cfg, fw, rw, rh, straightMode) {
    const a = cfg.aero;
    const rhDiff = rh - a.opt_rh_mm;
    const stall = Math.max(0, 17.5 - rh);
    const rhEff = 1.0 - 0.0085 * Math.abs(rhDiff) - 0.018 * Math.pow(stall, 1.5);
    const clFloor = a.cl_floor_base * Math.max(0.75, rhEff);
    const clFw = a.cl_fw_range * (fw / 100.0);
    const clRw = a.cl_rw_range * (rw / 100.0);
    let clTot = clFloor + clFw + clRw;
    const rwN = rw / 100.0;
    let cdTot = a.cd_base + a.cd_fw_range * (fw / 100.0) + a.cd_rw_range * rwN + a.cd_quad_rw * rwN * rwN + 0.003 * Math.max(0, rh - 20.0);
    if (straightMode) {
      clTot *= a.straight_cl_mult;
      cdTot *= a.straight_cd_mult;
    }
    const balPct = 100.0 * (0.44 * clFloor + clFw) / Math.max(clTot, 1e-6);
    const balErr = Math.abs(balPct - a.opt_balance_pct);
    const balGripMult = Math.max(0.92, 1.0 - 0.0045 * balErr);
    return { cl: clTot, cd: cdTot, balPct, balGripMult, ld: clTot / Math.max(cdTot, 1e-6) };
  }

  function mgukPowerW(cfg, vMs, mode, overtake, socMj) {
    if (socMj <= 0.05) return 0;
    const vKph = vMs * 3.6;
    const pMax = cfg.mguk_max_kw * 1000.0;
    let mScale = mode === "attack" ? 1.0 : mode === "harvest" ? 0.62 : 0.88;
    let rampS = cfg.mguk_ramp_start_kph;
    const rampE = cfg.mguk_ramp_end_kph;
    if (overtake) {
      rampS = cfg.overtake_ramp_end_kph;
      mScale = 1.0;
    }
    let frac = 1.0;
    if (vKph >= rampE) frac = 0.0;
    else if (vKph > rampS) frac = Math.max(0, (rampE - vKph) / Math.max(rampE - rampS, 1));
    return pMax * mScale * frac;
  }

  function speedToGearRpm(kph) {
    // Realistic 8-speed F1 gear ratio mapping
    const caps = [105, 145, 185, 222, 258, 294, 326, 365];
    let g = 8;
    for (let i = 0; i < caps.length; i++) {
      if (kph <= caps[i]) { g = i + 1; break; }
    }
    const lo = g === 1 ? 0 : caps[g - 2] * 0.74;
    const hi = caps[g - 1];
    const frac = Math.max(0, Math.min(1, (kph - lo) / Math.max(20, hi - lo)));
    const rpm = Math.round(6800 + frac * 5400);
    return { gear: g, rpm };
  }

  function simulateLap(cfg, geom, setup, energy) {
    const en = energy || { soc_init_pct: 75, mode: "balanced", overtake: false };
    const fw = Number(setup.fw ?? 50);
    const rw = Number(setup.rw ?? 50);
    const rh = Number(setup.rh ?? 20);
    const brakeBal = Number(setup.brake_bal ?? 56);
    const wetness = setup.wetness || "dry";
    const comp = setup.compound || "SOFT";
    const tyreAge = Number(setup.tyre_age ?? 0);
    const fuelKg = Number(setup.fuel_kg ?? 4);
    const trackTemp = Number(setup.track_temp ?? 35);

    const tyre = cfg.tyres[comp] || cfg.tyres.SOFT;
    const mass = cfg.base_mass_kg + fuelKg;
    const g = cfg.g;
    const rho = cfg.air_density;

    // Wetness grip factor (slicks lose massive grip on damp/wet tarmac)
    const wetMult = wetness === "wet" ? 0.66 : wetness === "damp" ? 0.84 : 1.0;
    // Brake balance penalty: optimal ~56% front; extreme forward bias causes front lockup
    const brkErr = Math.abs(brakeBal - 56.0);
    const brkMult = Math.max(0.84, 1.0 - 0.014 * brkErr);

    const tempPen = 1.0 - 0.0012 * Math.abs(trackTemp - 36.0);
    const agePen = 1.0 - (tyreAge * tyre.deg_s_per_lap * 0.014) - (0.004 * Math.max(0, tyreAge - tyre.cliff_lap));
    const muEffBase = tyre.mu0 * Math.max(0.82, tempPen) * Math.max(0.78, agePen) * wetMult;

    const aeroC = computeAero(cfg, fw, rw, rh, false);
    const aeroS = computeAero(cfg, fw, rw, rh, true);
    const muEff = muEffBase * aeroC.balGripMult;

    const n = geom.n;
    const ds = geom.ds;
    const ks = geom.k;
    const fzRef = 780.0 * g;

    // Step A: Lateral corner speed limit
    const vLat = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const k = ks[i];
      if (k < 0.0008) { vLat[i] = 108.0; continue; }
      let v = 45.0;
      for (let it = 0; it < 5; it++) {
        const fz = mass * g + 0.5 * rho * aeroC.cl * v * v;
        const mu = muEff * Math.max(0.72, 1.0 - tyre.k_load * (fz - fzRef) / fzRef);
        v = Math.min(108.0, Math.sqrt(maxPos((mu * fz) / (mass * k))));
      }
      vLat[i] = v;
    }

    // Step B: Forward acceleration pass (2-lap wrap-around)
    const vFwd = Float64Array.from(vLat);
    let soc = ((en.soc_init_pct ?? 75) / 100.0) * cfg.battery_cap_mj;
    const mode = en.mode || "balanced";
    const overtake = Boolean(en.overtake);
    const iceW = cfg.ice_power_kw * 1000.0;
    let deployMj = 0, harvestMj = 0;
    const socTrace = new Float32Array(n);
    const clipFlags = new Uint8Array(n);

    for (let pass = 0; pass < 2; pass++) {
      if (pass === 1) {
        deployMj = 0;
        harvestMj = 0;
        soc = ((en.soc_init_pct ?? 75) / 100.0) * cfg.battery_cap_mj;
      }
      for (let i = 0; i < n; i++) {
        const nxt = (i + 1) % n;
        const v = Math.max(12.0, vFwd[i]);
        const k = ks[i];
        const isStraight = (k < 0.0022 && v > 55.0);
        const cl = isStraight ? aeroS.cl : aeroC.cl;
        const cd = isStraight ? aeroS.cd : aeroC.cd;
        const fz = mass * g + 0.5 * rho * cl * v * v;
        const mu = muEff * Math.max(0.72, 1.0 - tyre.k_load * (fz - fzRef) / fzRef);
        const aLat = v * v * k;
        const aGrip = (mu * fz) / mass;
        const aLongGrip = Math.sqrt(Math.max(0, aGrip * aGrip - aLat * aLat));

        const pElec = mgukPowerW(cfg, v, mode, overtake, soc);
        if (pass === 1 && isStraight && v * 3.6 > 280.0 && pElec < cfg.mguk_max_kw * 500.0) {
          clipFlags[i] = 1;
        }
        const fDrag = 0.5 * rho * cd * v * v;
        const aEng = ((iceW + pElec) / v - fDrag) / mass;
        const aLong = Math.min(aLongGrip, aEng);
        const vNext = Math.sqrt(Math.max(100.0, v * v + 2.0 * aLong * ds));
        vFwd[nxt] = Math.min(vLat[nxt], vNext);

        const dt = ds / Math.max(12.0, 0.5 * (v + vFwd[nxt]));
        if (pass === 1) {
          if (aLong > 0.2 && pElec > 0) {
            const de = Math.min((pElec * dt) / 1e6, soc);
            soc = Math.max(0, soc - de);
            deployMj += de;
          } else if (isStraight && v * 3.6 > 315.0 && harvestMj < cfg.harvest_cap_mj && soc < cfg.battery_cap_mj) {
            const he = Math.min(0.18 * cfg.mguk_max_kw * 1000.0 * dt / 1e6, cfg.harvest_cap_mj - harvestMj, cfg.battery_cap_mj - soc);
            soc += he;
            harvestMj += he;
          }
          socTrace[i] = (100.0 * soc) / cfg.battery_cap_mj;
        }
      }
    }

    // Step C: Backward braking pass with Brake Balance lockup factor
    const vFin = Float64Array.from(vFwd);
    for (let pass = 0; pass < 2; pass++) {
      for (let i = n - 1; i >= 0; i--) {
        const prv = (i - 1 + n) % n;
        const v = Math.max(12.0, vFin[i]);
        const k = ks[prv];
        const fz = mass * g + 0.5 * rho * aeroC.cl * v * v;
        const muB = muEff * 1.12 * brkMult * maxPos(0.72, 1.0 - tyre.k_load * (fz - fzRef) / fzRef);
        const aLat = v * v * k;
        const aTot = (muB * fz) / mass;
        const aBrk = Math.sqrt(Math.max(0, aTot * aTot - aLat * aLat));
        const fDrag = 0.5 * rho * aeroC.cd * v * v;
        const aDec = Math.min(5.4 * g, aBrk) + fDrag / mass;
        const vPrevMax = Math.sqrt(v * v + 2.0 * aDec * ds);
        if (vFin[prv] > vPrevMax) vFin[prv] = vPrevMax;
      }
    }

    // Braking harvest + throttle/brake/gear/rpm/tyreTemp + time integration
    const vKph = new Float32Array(n);
    const throttle = new Float32Array(n);
    const brake = new Float32Array(n);
    const gear = new Uint8Array(n);
    const rpm = new Uint16Array(n);
    const tyreTemp = new Float32Array(n);
    const cumT = new Float32Array(n);
    let lapS = 0, topKph = 0, minKph = 999;
    const sectors = [0, 0, 0];
    let cornerS = 0, straightS = 0;
    let curTyreT = 82 + (trackTemp - 30) * 0.6;

    for (let i = 0; i < n; i++) {
      const nxt = (i + 1) % n;
      const v0 = vFin[i], v1 = vFin[nxt];
      const vAvg = Math.max(10.0, 0.5 * (v0 + v1));
      const dt = ds / vAvg;
      const dv = v1 - v0;
      if (dv < -1.2 && harvestMj < cfg.harvest_cap_mj) {
        const he = Math.min(cfg.mguk_max_kw * 1000.0 * 0.88 * dt / 1e6, cfg.harvest_cap_mj - harvestMj);
        harvestMj += he;
        soc = Math.min(cfg.battery_cap_mj, soc + he);
        socTrace[i] = (100.0 * soc) / cfg.battery_cap_mj;
      }
      const kph = v0 * 3.6;
      vKph[i] = kph;
      if (kph > topKph) topKph = kph;
      if (kph < minKph) minKph = kph;

      const gr = speedToGearRpm(kph);
      gear[i] = gr.gear;
      rpm[i] = gr.rpm;

      if (dv < -0.6) {
        brake[i] = Math.min(100, Math.abs(dv / dt) / (4.5 * g) * 100);
        throttle[i] = 0;
        curTyreT = Math.min(122, curTyreT + 1.1);
      } else if (dv > 0.1 || ks[i] < 0.0022) {
        throttle[i] = 100;
        brake[i] = 0;
        curTyreT = Math.max(78, curTyreT - 0.25);
      } else {
        throttle[i] = 55;
        brake[i] = 0;
        curTyreT = Math.min(122, curTyreT + 0.65);
      }
      tyreTemp[i] = curTyreT;
      cumT[i] = lapS;
      lapS += dt;
      sectors[Math.min(2, Math.floor((3 * i) / n))] += dt;
      if (ks[i] < 0.0022) straightS += dt; else cornerS += dt;
    }

    return {
      lap_s: lapS,
      sectors,
      corner_s: cornerS,
      straight_s: straightS,
      top_kph: topKph,
      min_kph: minKph,
      deploy_mj: deployMj,
      harvest_mj: harvestMj,
      soc_end_pct: (100.0 * soc) / cfg.battery_cap_mj,
      aero_c: aeroC,
      aero_s: aeroS,
      v_kph: vKph,
      throttle,
      brake,
      gear,
      rpm,
      tyre_temp: tyreTemp,
      soc_trace: socTrace,
      clip: clipFlags,
      cum_t: cumT,
    };
  }

  function maxPos(a, b) { return b === undefined ? Math.max(10.0, a) : Math.max(a, b); }

  function explainDelta(refRes, curRes) {
    const dNet = curRes.lap_s - refRes.lap_s;
    const dCor = curRes.corner_s - refRes.corner_s;
    const dStr = curRes.straight_s - refRes.straight_s;
    const dTop = curRes.top_kph - refRes.top_kph;
    const fmt = (x) => (x >= 0 ? "+" : "") + x.toFixed(3) + "s";
    const corTxt = dCor < -0.01 ? `Gained ${Math.abs(dCor).toFixed(2)}s in corners` : dCor > 0.01 ? `Lost ${dCor.toFixed(2)}s in corners` : "Neutral in corners";
    const strTxt = dStr < -0.01 ? `gained ${Math.abs(dStr).toFixed(2)}s on straights (${dTop >= 0 ? "+" : ""}${dTop.toFixed(1)} km/h)` : dStr > 0.01 ? `lost ${dStr.toFixed(2)}s on straights (${dTop >= 0 ? "+" : ""}${dTop.toFixed(1)} km/h)` : "neutral on straights";
    const netTxt = Math.abs(dNet) < 0.005 ? "Identical to reference lap." : dNet < 0 ? `Net ${Math.abs(dNet).toFixed(3)}s FASTER than reference.` : `Net ${dNet.toFixed(3)}s SLOWER than reference.`;
    return {
      line1: `Corners: ${corTxt} (${fmt(dCor)})`,
      line2: `Straights: ${strTxt} (${fmt(dStr)})`,
      line3: `Verdict: ${netTxt}`,
    };
  }

  function optimizeSetup(cfg, geom, baseSetup, energy) {
    let best = { lap_s: 9999, fw: baseSetup.fw, rw: baseSetup.rw, rh: 20, brake_bal: 56 };
    for (let rw = 10; rw <= 95; rw += 5) {
      const fw = Math.min(98, Math.max(8, Math.round(rw * 0.92 + 4)));
      const r = simulateLap(cfg, geom, { ...baseSetup, fw, rw, rh: 20, brake_bal: 56 }, energy);
      if (r.lap_s < best.lap_s) best = { lap_s: r.lap_s, fw, rw, rh: 20, brake_bal: 56 };
    }
    return best;
  }

  function simulateRacePlan(cfg, track, plan) {
    const totalLaps = track.laps;
    const baseLap = track.ref_sim.lap_s + 2.8;
    const fuelStart = 105.0;
    const fuelBurn = fuelStart / totalLaps;
    const fuelSens = 0.029;
    let totalS = 0, lapIdx = 0;
    const lapTimes = [], compTrace = [], pitLaps = [];
    for (let s = 0; s < plan.stints.length; s++) {
      const st = plan.stints[s];
      const t = cfg.tyres[st.compound] || cfg.tyres.MEDIUM;
      const baseOff = st.compound === "SOFT" ? 0.0 : st.compound === "MEDIUM" ? 0.55 : 1.05;
      if (s > 0) { totalS += track.pit_loss_s; pitLaps.push(lapIdx); }
      for (let age = 0; age < st.laps && lapIdx < totalLaps; age++) {
        const fuelKg = Math.max(2, fuelStart - lapIdx * fuelBurn);
        const cliff = Math.max(0, age - t.cliff_lap);
        const deg = age * t.deg_s_per_lap + cliff * cliff * 0.045;
        const warmUp = (age === 0 && s > 0) ? (st.compound === "HARD" ? 0.65 : st.compound === "MEDIUM" ? 0.35 : 0.15) : 0;
        const lt = baseLap + baseOff + fuelKg * fuelSens + deg + warmUp;
        totalS += lt; lapTimes.push(lt); compTrace.push(st.compound); lapIdx++;
      }
    }
    const uncS = totalS * 0.0018 + pitLaps.length * 0.6;
    return { total_s: totalS, unc_s: uncS, lap_times: lapTimes, compounds: compTrace, pit_laps: pitLaps };
  }

  function simulateUndercut(cfg, track, p) {
    const tOld = cfg.tyres[p.oldCompound] || cfg.tyres.SOFT;
    const oldDeg = p.tyreAge * tOld.deg_s_per_lap + Math.max(0, p.tyreAge - tOld.cliff_lap) * 0.25;
    const freshGain = 0.85 + oldDeg * 0.72 + (p.newCompound === "SOFT" ? 0.45 : p.newCompound === "MEDIUM" ? 0.15 : -0.15);
    const warmUpCost = p.newCompound === "HARD" ? 0.75 : p.newCompound === "MEDIUM" ? 0.38 : 0.15;
    const trafficCost = p.traffic ? 1.15 : 0.0;
    const netGain = freshGain - warmUpCost - trafficCost + (p.pitDeltaS || 0);
    const margin = netGain - p.gapS;
    const prob = Math.round(100 / (1 + Math.exp(-margin * 1.45)));
    let verdict = "COVERED — Defender stays ahead", tone = "bad";
    if (prob >= 65) { verdict = "UNDERCUT ON — Chaser jumps ahead!"; tone = "good"; }
    else if (prob >= 42) { verdict = "MARGINAL — Wheel-to-wheel at pit exit"; tone = "mid"; }
    return { freshGain, warmUpCost, trafficCost, netGain, margin, prob, verdict, tone };
  }

  root.F1LabEngine = { computeAero, mgukPowerW, simulateLap, explainDelta, optimizeSetup, simulateRacePlan, simulateUndercut };
})(window);
