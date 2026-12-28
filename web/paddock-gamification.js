/* F1 Zero to Engineer — Shared Paddock Gamification, Daily Challenge & Share Card Engine
 * Browser-local profile (XP, 100 levels, streaks, achievements) + deterministic Daily Paddock Challenge
 * + 1080x1920 Story & 1080x1350 Post PNG share card exporter.
 */
(function (global) {
  'use strict';

  const PROFILE_KEY = 'f1paddock_profile_v1';
  const DAILY_VERSION = 'f1-daily-v1';
  const BASE_URL = 'https://f1predict.vafa.one';

  const LEVEL_TITLES = [
    [1, 5, 'Rookie Fan'],
    [6, 10, 'Paddock Regular'],
    [11, 20, 'F4 Driver'],
    [21, 30, 'F3 Driver'],
    [31, 40, 'F2 Driver'],
    [41, 50, 'F1 Rookie'],
    [51, 60, 'Race Winner'],
    [61, 75, 'World Champion'],
    [76, 90, 'F1 Legend'],
    [91, 100, 'Paddock Master'],
  ];

  const ACHIEVEMENTS = [
    {
      id: 'daily_rookie',
      icon: '📅',
      name: 'Daily Starter',
      desc: 'Complete your first Daily Paddock Challenge',
      progress: (p) => [Object.keys(p.dailyHistory || {}).length, 1],
    },
    {
      id: 'triple_crown',
      icon: '👑',
      name: 'Triple Crown',
      desc: 'Win in all three game categories (Paddock, Reflex, Trivia)',
      progress: (p) => {
        const c = p.catsWon || {};
        const n = (c.paddock ? 1 : 0) + (c.reflex ? 1 : 0) + (c.trivia ? 1 : 0);
        return [n, 3];
      },
    },
    {
      id: 'lightning_reflexes',
      icon: '⚡',
      name: 'Lightning Reflexes',
      desc: 'React in under 200 ms in Lights-Out Start',
      progress: (p) => [(p.stats.bestReactMs > 0 && p.stats.bestReactMs < 200) ? 1 : 0, 1],
    },
    {
      id: 'master_strategist',
      icon: '🧠',
      name: 'Master Strategist',
      desc: 'Complete 20 strategy scenarios correctly',
      progress: (p) => [p.stats.strategyCorrect || 0, 20],
    },
    {
      id: 'rain_master',
      icon: '🌧️',
      name: 'Rain Master',
      desc: 'Complete 5 wet-weather challenges',
      progress: (p) => [p.stats.rainCorrect || 0, 5],
    },
    {
      id: 'data_scientist',
      icon: '📈',
      name: 'Data Scientist',
      desc: 'Solve 50 telemetry or qualifying gap questions',
      progress: (p) => [p.stats.telemetryCorrect || 0, 50],
    },
    {
      id: 'perfect_pit_crew',
      icon: '🔧',
      name: 'Perfect Pit Crew',
      desc: 'Complete a pit stop in under 1.80 seconds',
      progress: (p) => [(p.stats.bestPitMs > 0 && p.stats.bestPitMs < 1800) ? 1 : 0, 1],
    },
    {
      id: 'walking_encyclopedia',
      icon: '📚',
      name: 'Walking Encyclopedia',
      desc: 'Answer 500 historical F1 questions correctly',
      progress: (p) => [p.stats.historicalCorrect || 0, 500],
    },
    {
      id: 'always_on_track',
      icon: '🔥',
      name: 'Always on Track',
      desc: 'Maintain a 30-day Daily Paddock Challenge streak',
      progress: (p) => [p.bestDailyStreak || 0, 30],
    },
  ];

  function defaultProfile() {
    const legacyBest = Number(localStorage.getItem('f1games_best') || 0);
    const legacyReact = Number(localStorage.getItem('f1games_react_ms') || 0);
    const legacyPit = Number(localStorage.getItem('f1games_pit_ms') || 0);
    return {
      xp: 0,
      dailyStreak: 0,
      bestDailyStreak: 0,
      lastDailyDate: null,
      dailyHistory: {},
      catsWon: { paddock: false, reflex: false, trivia: false },
      stats: {
        totalPlayed: 0,
        totalCorrect: 0,
        bestStreak: legacyBest,
        bestReactMs: legacyReact,
        bestPitMs: legacyPit,
        strategyCorrect: 0,
        rainCorrect: 0,
        telemetryCorrect: 0,
        historicalCorrect: 0,
      },
      achievements: {},
    };
  }

  function loadProfile() {
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      if (!raw) return defaultProfile();
      const parsed = JSON.parse(raw);
      const base = defaultProfile();
      return {
        ...base,
        ...parsed,
        catsWon: { ...base.catsWon, ...(parsed.catsWon || {}) },
        stats: { ...base.stats, ...(parsed.stats || {}) },
        dailyHistory: parsed.dailyHistory || {},
        achievements: parsed.achievements || {},
      };
    } catch (e) {
      return defaultProfile();
    }
  }

  function saveProfile(p) {
    try {
      localStorage.setItem(PROFILE_KEY, JSON.stringify(p));
    } catch (e) {
      // ignore quota errors
    }
  }

  // Smooth XP curve: level 1 at 0 XP, level 100 around ~50,000 XP
  function xpForLevel(lvl) {
    if (lvl <= 1) return 0;
    return Math.floor(100 * (lvl - 1) + 4 * (lvl - 1) * (lvl - 1));
  }

  function getLevelInfo(xp) {
    let level = 1;
    for (let l = 1; l <= 100; l++) {
      if (xp >= xpForLevel(l)) level = l;
      else break;
    }
    const curFloor = xpForLevel(level);
    const nextCeil = level < 100 ? xpForLevel(level + 1) : curFloor;
    const pct = level >= 100 ? 100 : Math.max(0, Math.min(100, Math.round(((xp - curFloor) / Math.max(1, nextCeil - curFloor)) * 100)));
    let title = 'Paddock Master';
    for (const [lo, hi, t] of LEVEL_TITLES) {
      if (level >= lo && level <= hi) { title = t; break; }
    }
    return { level, title, xp, curFloor, nextCeil, pct };
  }

  function showToast(msg, accent) {
    let wrap = document.getElementById('f1-toast-wrap');
    if (!wrap) {
      wrap = document.createElement('div');
      wrap.id = 'f1-toast-wrap';
      wrap.style.cssText = 'position:fixed;right:18px;bottom:18px;z-index:9999;display:flex;flex-direction:column;gap:8px;max-width:340px;pointer-events:none';
      document.body.appendChild(wrap);
    }
    const el = document.createElement('div');
    el.style.cssText = `background:var(--surface-hi,#1d1d2d);color:var(--text,#f3f3f8);border:1px solid ${accent || 'var(--cyan,#00d2be)'};border-left:4px solid ${accent || 'var(--cyan,#00d2be)'};padding:10px 14px;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.45);font-size:13px;font-weight:700;animation:fadeIn .2s ease`;
    el.innerHTML = msg;
    wrap.appendChild(el);
    setTimeout(() => { el.style.opacity = '0'; el.style.transition = 'opacity .3s'; setTimeout(() => el.remove(), 320); }, 3600);
  }

  function checkAchievements(p) {
    const newlyUnlocked = [];
    for (const a of ACHIEVEMENTS) {
      if (p.achievements[a.id]) continue;
      const [cur, goal] = a.progress(p);
      if (cur >= goal) {
        p.achievements[a.id] = new Date().toISOString().slice(0, 10);
        newlyUnlocked.push(a);
      }
    }
    for (const a of newlyUnlocked) {
      showToast(`${a.icon} Achievement Unlocked: <b>${a.name}</b>`, '#ffd600');
    }
    return newlyUnlocked;
  }

  function awardXP(amount, meta) {
    const p = loadProfile();
    const prevLvl = getLevelInfo(p.xp).level;
    p.xp += Math.max(0, Math.round(amount));
    if (meta) {
      if (meta.played) p.stats.totalPlayed += 1;
      if (meta.correct) p.stats.totalCorrect += 1;
      if (meta.cat && meta.correct && meta.cat in p.catsWon) p.catsWon[meta.cat] = true;
      if (meta.strategy && meta.correct) p.stats.strategyCorrect += 1;
      if (meta.rain && meta.correct) p.stats.rainCorrect += 1;
      if (meta.telemetry && meta.correct) p.stats.telemetryCorrect += 1;
      if (meta.historical && meta.correct) p.stats.historicalCorrect += 1;
      if (meta.reactMs && meta.reactMs > 0 && (!p.stats.bestReactMs || meta.reactMs < p.stats.bestReactMs)) {
        p.stats.bestReactMs = meta.reactMs;
      }
      if (meta.pitMs && meta.pitMs > 0 && (!p.stats.bestPitMs || meta.pitMs < p.stats.bestPitMs)) {
        p.stats.bestPitMs = meta.pitMs;
      }
      if (meta.streak && meta.streak > (p.stats.bestStreak || 0)) {
        p.stats.bestStreak = meta.streak;
      }
    }
    const newInfo = getLevelInfo(p.xp);
    if (newInfo.level > prevLvl) {
      showToast(`🏆 Level Up! <b>Level ${newInfo.level} · ${newInfo.title}</b>`, '#00d26a');
    }
    checkAchievements(p);
    saveProfile(p);
    renderProfileHud();
    return p;
  }

  // Deterministic PRNG for Daily Paddock Challenge
  function hashStr(str) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function todayIso() {
    const d = new Date();
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
  }

  function offsetDateIso(iso, deltaDays) {
    const [y, m, d] = iso.split('-').map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d));
    dt.setUTCDate(dt.getUTCDate() + deltaDays);
    return dt.toISOString().slice(0, 10);
  }

  function challengeNumber(iso) {
    const epoch = Date.UTC(2026, 0, 1);
    const [y, m, d] = iso.split('-').map(Number);
    const cur = Date.UTC(y, m - 1, d);
    return Math.max(1, Math.floor((cur - epoch) / 86400000) + 1);
  }

  function seededPick(arr, rng) {
    return arr[Math.floor(rng() * arr.length)];
  }

  function seededShuffle(arr, rng) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function recordDailyCompletion(dateIso, roundResults, totalXp) {
    const p = loadProfile();
    const alreadyDone = Boolean(p.dailyHistory[dateIso] && p.dailyHistory[dateIso].completed);
    p.dailyHistory[dateIso] = {
      completed: true,
      results: roundResults,
      xp: totalXp,
      score: roundResults.filter((r) => r === 'ok').length,
      maxScore: roundResults.length,
    };
    const today = todayIso();
    if (!alreadyDone) {
      if (dateIso === today) {
        const yesterday = offsetDateIso(today, -1);
        if (p.lastDailyDate === yesterday) p.dailyStreak = (p.dailyStreak || 0) + 1;
        else if (p.lastDailyDate !== today) p.dailyStreak = 1;
        p.lastDailyDate = today;
        if (p.dailyStreak > (p.bestDailyStreak || 0)) p.bestDailyStreak = p.dailyStreak;
      }
      const prevLvl = getLevelInfo(p.xp).level;
      p.xp += totalXp;
      const newInfo = getLevelInfo(p.xp);
      if (newInfo.level > prevLvl) {
        showToast(`🏆 Level Up! <b>Level ${newInfo.level} · ${newInfo.title}</b>`, '#00d26a');
      }
    }
    checkAchievements(p);
    saveProfile(p);
    renderProfileHud();
    return p;
  }

  function renderProfileHud() {
    const el = document.getElementById('paddock-profile-hud');
    if (!el) return;
    const p = loadProfile();
    const info = getLevelInfo(p.xp);
    const unlocked = Object.keys(p.achievements || {}).length;
    el.innerHTML = `
      <div class="pp-left">
        <span class="pp-badge">LVL ${info.level}</span>
        <div class="pp-meta">
          <div class="pp-title">${info.title} <span class="pp-xp">${info.xp.toLocaleString()} XP</span></div>
          <div class="pp-bar"><span style="width:${info.pct}%"></span></div>
        </div>
      </div>
      <div class="pp-right">
        <span class="pp-chip" title="Daily Paddock Challenge streak">📅 Daily: <b>${p.dailyStreak || 0}d</b></span>
        <span class="pp-chip" title="Unlocked achievements">🏅 <b>${unlocked}/${ACHIEVEMENTS.length}</b></span>
        <button class="sb-btn" id="btn-open-profile" type="button">👤 Profile &amp; Badges</button>
      </div>
    `;
    const btn = document.getElementById('btn-open-profile');
    if (btn) btn.onclick = openProfileModal;
  }

  function openProfileModal() {
    const existing = document.getElementById('f1-profile-modal');
    if (existing) existing.remove();
    const p = loadProfile();
    const info = getLevelInfo(p.xp);
    const modal = document.createElement('div');
    modal.id = 'f1-profile-modal';
    modal.style.cssText = 'position:fixed;inset:0;z-index:9998;background:rgba(8,8,14,.78);display:flex;align-items:center;justify-content:center;padding:16px';
    const achHtml = ACHIEVEMENTS.map((a) => {
      const [cur, goal] = a.progress(p);
      const done = Boolean(p.achievements[a.id]) || cur >= goal;
      const pct = Math.min(100, Math.round((Math.min(cur, goal) / Math.max(1, goal)) * 100));
      return `<div style="padding:10px 12px;border-radius:8px;border:1px solid ${done ? 'var(--green,#00d26a)' : 'var(--border,#27273b)'};background:${done ? 'rgba(0,210,106,.09)' : 'var(--input-bg,#0e0e16)'}">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
          <strong style="font-size:13.5px">${a.icon} ${a.name}</strong>
          <span style="font-size:11px;font-weight:800;color:${done ? 'var(--green,#00d26a)' : 'var(--muted,#9696b0)'}">${done ? 'UNLOCKED ✓' : `${Math.min(cur, goal)}/${goal}`}</span>
        </div>
        <div style="font-size:12px;color:var(--muted,#9696b0);margin:3px 0 6px">${a.desc}</div>
        <div style="height:5px;border-radius:4px;background:var(--border,#27273b);overflow:hidden"><div style="height:100%;width:${pct}%;background:${done ? 'var(--green,#00d26a)' : 'var(--cyan,#00d2be)'}"></div></div>
      </div>`;
    }).join('');

    modal.innerHTML = `<div style="background:var(--surface,#151521);border:1px solid var(--border-hi,#353552);border-radius:12px;max-width:720px;width:100%;max-height:88vh;overflow:auto;padding:20px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
        <div>
          <div style="font-size:11px;font-weight:800;letter-spacing:1.2px;color:var(--cyan,#00d2be)">PADDOCK DRIVER PROFILE</div>
          <h2 style="margin:2px 0 0;font-size:22px">Level ${info.level} · ${info.title}</h2>
        </div>
        <button id="f1-pm-close" class="sb-btn" type="button">✕ Close</button>
      </div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-bottom:14px">
        <div style="background:var(--input-bg,#0e0e16);border:1px solid var(--border,#27273b);border-radius:8px;padding:10px"><div style="font-size:11px;color:var(--muted)">TOTAL XP</div><div style="font-size:20px;font-weight:900;color:var(--yellow)">${info.xp.toLocaleString()}</div></div>
        <div style="background:var(--input-bg,#0e0e16);border:1px solid var(--border,#27273b);border-radius:8px;padding:10px"><div style="font-size:11px;color:var(--muted)">DAILY STREAK</div><div style="font-size:20px;font-weight:900;color:var(--orange)">🔥 ${p.dailyStreak || 0}d</div></div>
        <div style="background:var(--input-bg,#0e0e16);border:1px solid var(--border,#27273b);border-radius:8px;padding:10px"><div style="font-size:11px;color:var(--muted)">BEST LIGHTS</div><div style="font-size:20px;font-weight:900;color:var(--cyan)">${p.stats.bestReactMs ? p.stats.bestReactMs + ' ms' : '--'}</div></div>
        <div style="background:var(--input-bg,#0e0e16);border:1px solid var(--border,#27273b);border-radius:8px;padding:10px"><div style="font-size:11px;color:var(--muted)">BEST PIT STOP</div><div style="font-size:20px;font-weight:900;color:var(--green)">${p.stats.bestPitMs ? (p.stats.bestPitMs / 1000).toFixed(2) + 's' : '--'}</div></div>
      </div>
      <h3 style="margin:12px 0 8px;font-size:14px;text-transform:uppercase;letter-spacing:.8px;color:var(--text-soft)">🏅 Achievements</h3>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px;margin-bottom:14px">${achHtml}</div>
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;padding-top:10px;border-top:1px solid var(--border,#27273b);font-size:12px;color:var(--muted)">
        <span>💾 Progress is stored locally in this browser on this device.</span>
        <div style="display:flex;gap:6px">
          <button id="f1-pm-export" class="sb-btn" type="button">⬇ Export JSON</button>
          <button id="f1-pm-card" class="sb-btn" type="button">📸 Profile Card</button>
        </div>
      </div>
    </div>`;
    document.body.appendChild(modal);
    modal.onclick = (e) => { if (e.target === modal) modal.remove(); };
    document.getElementById('f1-pm-close').onclick = () => modal.remove();
    document.getElementById('f1-pm-export').onclick = () => {
      const blob = new Blob([JSON.stringify(p, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `f1-paddock-profile-${todayIso()}.json`;
      a.click();
    };
    document.getElementById('f1-pm-card').onclick = () => {
      openShareCardModal({
        gameTitle: 'PADDOCK PROFILE',
        scoreBig: `LVL ${info.level}`,
        rankLabel: info.title.toUpperCase(),
        gridLines: [
          `${info.xp.toLocaleString()} XP · 🔥 ${p.dailyStreak || 0}-DAY STREAK`,
          `🏅 ${Object.keys(p.achievements || {}).length}/${ACHIEVEMENTS.length} ACHIEVEMENTS`,
        ],
        url: `${BASE_URL}/games/`,
      });
    };
  }

  // Branded Canvas PNG Share Card (1080x1920 Stories & 1080x1350 Posts)
  function renderShareCardCanvas(opts, format) {
    const W = 1080;
    const H = format === 'story' ? 1920 : 1350;
    const c = document.createElement('canvas');
    c.width = W;
    c.height = H;
    const g = c.getContext('2d');

    // Background gradient
    const bg = g.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#0d0d16');
    bg.addColorStop(0.55, '#151526');
    bg.addColorStop(1, '#1d0d14');
    g.fillStyle = bg;
    g.fillRect(0, 0, W, H);

    // Top racing stripe
    g.fillStyle = '#E10600';
    g.fillRect(0, 0, W, 18);
    g.fillStyle = '#00D2BE';
    g.fillRect(0, 18, W * 0.38, 6);

    // Subtle diagonal grid accent
    g.strokeStyle = 'rgba(255,255,255,0.04)';
    g.lineWidth = 2;
    for (let x = -H; x < W + H; x += 90) {
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x + H * 0.4, H);
      g.stroke();
    }

    const cy = H * 0.5;
    g.textAlign = 'center';

    // Brand header
    g.fillStyle = '#00D2BE';
    g.font = '800 32px system-ui, -apple-system, Segoe UI, sans-serif';
    g.fillText('F1 ZERO TO ENGINEER', W / 2, format === 'story' ? 240 : 140);

    g.fillStyle = '#FFFFFF';
    g.font = '900 54px system-ui, -apple-system, Segoe UI, sans-serif';
    g.fillText((opts.gameTitle || 'F1 PADDOCK ARCADE').toUpperCase().slice(0, 28), W / 2, format === 'story' ? 320 : 215);

    if (opts.subtitle) {
      g.fillStyle = '#9696b0';
      g.font = '700 30px system-ui, -apple-system, Segoe UI, sans-serif';
      g.fillText(opts.subtitle, W / 2, format === 'story' ? 375 : 265);
    }

    // Score hero box
    const boxY = format === 'story' ? 470 : 330;
    const boxH = format === 'story' ? 440 : 350;
    g.fillStyle = 'rgba(21, 21, 33, 0.92)';
    g.strokeStyle = '#E10600';
    g.lineWidth = 4;
    g.beginPath();
    g.roundRect(110, boxY, W - 220, boxH, 28);
    g.fill();
    g.stroke();

    g.fillStyle = '#FFD600';
    g.font = '900 132px system-ui, -apple-system, Segoe UI, sans-serif';
    g.fillText(opts.scoreBig || '0 / 0', W / 2, boxY + (format === 'story' ? 210 : 175));

    g.fillStyle = '#00D2BE';
    g.font = '800 40px system-ui, -apple-system, Segoe UI, sans-serif';
    g.fillText(opts.rankLabel || 'RACE ENGINEER', W / 2, boxY + (format === 'story' ? 310 : 265));

    // Emoji / summary lines
    const lines = opts.gridLines || [];
    let ly = boxY + boxH + (format === 'story' ? 140 : 100);
    g.fillStyle = '#F3F3F8';
    for (const line of lines.slice(0, 6)) {
      g.font = '700 44px system-ui, -apple-system, Segoe UI, sans-serif';
      g.fillText(line, W / 2, ly);
      ly += 70;
    }

    // Footer CTA
    const footY = H - (format === 'story' ? 210 : 140);
    g.fillStyle = '#FFFFFF';
    g.font = '800 38px system-ui, -apple-system, Segoe UI, sans-serif';
    g.fillText('Can you beat me?', W / 2, footY);

    g.fillStyle = '#00D2BE';
    g.font = '700 32px ui-monospace, SFMono-Regular, monospace';
    g.fillText((opts.url || `${BASE_URL}/games/`).replace(/^https?:\/\//, ''), W / 2, footY + 56);

    g.fillStyle = '#9696b0';
    g.font = '700 26px system-ui, -apple-system, Segoe UI, sans-serif';
    g.fillText('@f1zerotoengineer', W / 2, footY + 104);

    return c;
  }

  function openShareCardModal(opts) {
    const existing = document.getElementById('f1-share-modal');
    if (existing) existing.remove();
    const modal = document.createElement('div');
    modal.id = 'f1-share-modal';
    modal.style.cssText = 'position:fixed;inset:0;z-index:9998;background:rgba(8,8,14,.82);display:flex;align-items:center;justify-content:center;padding:16px';
    let curFormat = 'post';
    modal.innerHTML = `<div style="background:var(--surface,#151521);border:1px solid var(--border-hi,#353552);border-radius:12px;max-width:520px;width:100%;padding:18px;text-align:center">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <strong style="font-size:15px">📸 Download Shareable Result Card</strong>
        <button id="f1-sc-close" class="sb-btn" type="button">✕</button>
      </div>
      <div style="display:flex;justify-content:center;gap:8px;margin-bottom:12px">
        <button class="sb-btn" id="f1-sc-post" type="button">Post (1080×1350)</button>
        <button class="sb-btn" id="f1-sc-story" type="button">Story (1080×1920)</button>
      </div>
      <div id="f1-sc-preview" style="display:flex;justify-content:center;margin-bottom:12px"></div>
      <div style="display:flex;justify-content:center;gap:8px">
        <button class="next-btn" id="f1-sc-dl" type="button">⬇ Download PNG</button>
      </div>
    </div>`;
    document.body.appendChild(modal);
    modal.onclick = (e) => { if (e.target === modal) modal.remove(); };
    document.getElementById('f1-sc-close').onclick = () => modal.remove();

    let latestCanvas = null;
    function draw() {
      latestCanvas = renderShareCardCanvas(opts, curFormat);
      const wrap = document.getElementById('f1-sc-preview');
      wrap.innerHTML = '';
      latestCanvas.style.cssText = 'max-height:420px;width:auto;border-radius:10px;border:1px solid var(--border-hi,#353552)';
      wrap.appendChild(latestCanvas);
    }
    document.getElementById('f1-sc-post').onclick = () => { curFormat = 'post'; draw(); };
    document.getElementById('f1-sc-story').onclick = () => { curFormat = 'story'; draw(); };
    document.getElementById('f1-sc-dl').onclick = () => {
      if (!latestCanvas) return;
      const a = document.createElement('a');
      a.href = latestCanvas.toDataURL('image/png');
      a.download = `f1zerotoengineer-${curFormat}-${todayIso()}.png`;
      a.click();
    };
    draw();
  }

  global.F1Gamification = {
    DAILY_VERSION,
    ACHIEVEMENTS,
    loadProfile,
    saveProfile,
    getLevelInfo,
    awardXP,
    showToast,
    hashStr,
    mulberry32,
    todayIso,
    offsetDateIso,
    challengeNumber,
    seededPick,
    seededShuffle,
    recordDailyCompletion,
    renderProfileHud,
    openProfileModal,
    openShareCardModal,
  };
})(window);
