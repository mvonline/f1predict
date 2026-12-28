#!/usr/bin/env python3
"""Generate the Formula 1 Circuits Wiki static site under docs/circuits/:
- docs/circuits/index.html (Interactive directory of all 78 active & historic F1 circuits)
- docs/circuits/<slug>/index.html (78 individual circuit encyclopedia pages with:
  * Interactive 3D Rotatable Elevation Track Viewer (Sectors, Mini-Sectors, Speed Trap)
  * Elevation Cross-Section Profile Chart
  * Deep Technical Engineering Specs (Aero, Braking, Tyres, Speed Trap, Pit Loss)
  * Winners across all years (1950-2026), Driver/Constructor leaderboards, Layout History
  * Direct links to F1 Battle Radar telemetry replays)
"""
import hashlib
import html
import json
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from circuits_wiki_active import ACTIVE_AND_MODERN
from circuits_wiki_historic import HISTORIC_CLASSIC
from circuits_tech_data import get_circuit_tech
from site_layout import THEME_HEAD, CF_BEACON, nav_bar as shared_nav_bar

BASE_URL = "https://f1predict.vafa.one"
RAW_PATH = "data/circuits_raw.json"

# CF_BEACON imported from site_layout

COUNTRY_FLAG = {
    "Australia": "🇦🇺", "Austria": "🇦🇹", "Azerbaijan": "🇦🇿", "Bahrain": "🇧🇭",
    "Belgium": "🇧🇪", "Brazil": "🇧🇷", "Canada": "🇨🇦", "China": "🇨🇳",
    "France": "🇫🇷", "Germany": "🇩🇪", "Hungary": "🇭🇺", "India": "🇮🇳",
    "Italy": "🇮🇹", "Japan": "🇯🇵", "Korea": "🇰🇷", "Malaysia": "🇲🇾",
    "Mexico": "🇲🇽", "Monaco": "🇲🇨", "Morocco": "🇲🇦", "Netherlands": "🇳🇱",
    "Portugal": "🇵🇹", "Qatar": "🇶🇦", "Russia": "🇷🇺", "Saudi Arabia": "🇸🇦",
    "Singapore": "🇸🇬", "South Africa": "🇿🇦", "Spain": "🇪🇸", "Sweden": "🇸🇪",
    "Switzerland": "🇨🇭", "Turkey": "🇹🇷", "UAE": "🇦🇪", "United Arab Emirates": "🇦🇪",
    "UK": "🇬🇧", "United Kingdom": "🇬🇧", "USA": "🇺🇸", "United States": "🇺🇸",
    "Argentina": "🇦🇷",
}

CIRCUIT_SESSION_MATCH = {
    "albert_park": ["melbourne"], "americas": ["austin"], "bahrain": ["sakhir"],
    "baku": ["baku"], "catalunya": ["catalunya", "barcelona"], "hungaroring": ["hungaroring", "budapest"],
    "imola": ["imola"], "interlagos": ["interlagos", "são paulo", "sao paulo"], "istanbul": ["istanbul"],
    "jeddah": ["jeddah"], "losail": ["lusail", "losail"], "madring": ["madring"],
    "marina_bay": ["singapore", "marina bay"], "miami": ["miami"],
    "monaco": ["monte carlo", "monaco"], "monza": ["monza"],
    "portimao": ["portimao", "portimão", "algarve"],
    "red_bull_ring": ["spielberg", "red bull ring"],
    "ricard": ["paul ricard", "le castellet"], "rodriguez": ["mexico city"],
    "sepang": ["kuala lumpur", "sepang"], "shanghai": ["shanghai"],
    "silverstone": ["silverstone"], "sochi": ["sochi"],
    "spa": ["spa-francorchamps", "spa"], "suzuka": ["suzuka"],
    "vegas": ["las vegas"], "villeneuve": ["montreal"],
    "yas_marina": ["yas marina", "abu dhabi"], "zandvoort": ["zandvoort"],
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "circuit"


def circuit_slug(cid: str) -> str:
    return cid.replace("_", "-").lower()


def load_replay_sessions():
    main_sessions = []
    if os.path.exists("docs/demos/sessions.json"):
        main_sessions = json.load(open("docs/demos/sessions.json")).get("sessions", [])
    classic_sessions = []
    if os.path.exists("docs/classic/demos/sessions.json"):
        classic_sessions = json.load(open("docs/classic/demos/sessions.json")).get("sessions", [])

    main_sorted = sorted(main_sessions, key=lambda x: (x["year"], x["session_key"]))
    used = set()
    main_with_slug = []
    for s in main_sorted:
        base = f"{s['year']}-{slugify(s['circuit'])}-gp"
        sl = base if base not in used else f"{base}-{s['session_key']}"
        used.add(sl)
        s_copy = dict(s)
        s_copy["race_slug"] = sl
        s_copy["track_file"] = f"docs/demos/track_{s['session_key']}.json"
        s_copy["is_classic"] = False
        main_with_slug.append(s_copy)

    classic_with_info = []
    for s in sorted(classic_sessions, key=lambda x: (x["year"], x["session_key"])):
        s_copy = dict(s)
        s_copy["race_slug"] = None
        s_copy["track_file"] = f"docs/classic/demos/track_{s['session_key']}.json"
        s_copy["is_classic"] = True
        classic_with_info.append(s_copy)

    return main_with_slug + classic_with_info


def match_sessions_for_circuit(cid: str, all_sessions: list) -> list:
    patterns = CIRCUIT_SESSION_MATCH.get(cid, [])
    if not patterns:
        return []
    matched = []
    for s in all_sessions:
        cname = (s.get("circuit") or "").lower()
        if any(p in cname for p in patterns):
            matched.append(s)
    matched.sort(key=lambda x: (x["year"], x["session_key"]), reverse=True)
    return matched


def sample_elevation(profile: list, t: float) -> float:
    """Smooth periodic cosine interpolation over normalized elevation profile [0..1]."""
    n = len(profile)
    if n == 0:
        return 0.0
    pos = (t % 1.0) * n
    i0 = int(pos) % n
    i1 = (i0 + 1) % n
    frac = pos - int(pos)
    mu = (1.0 - math.cos(frac * math.pi)) * 0.5
    return profile[i0] * (1.0 - mu) + profile[i1] * mu


def build_3d_track_points(cid: str, sessions: list, tech: dict, n_pts: int = 120):
    """Return (points_xyz_list, is_real_gps, speed_trap_idx).
    Each point is [x, y, z_norm, curvature_0_1] centered in [-1, 1].
    """
    raw_xy = None
    for s in sessions:
        tf = s.get("track_file")
        if tf and os.path.exists(tf):
            try:
                pts = json.load(open(tf))
                if pts and len(pts) >= 20:
                    raw_xy = [(p["x"], p["y"]) for p in pts]
                    break
            except Exception:
                pass

    is_real_gps = raw_xy is not None
    if is_real_gps:
        # Resample to ~n_pts evenly
        step = max(1, len(raw_xy) / n_pts)
        xy = [raw_xy[int(i * step) % len(raw_xy)] for i in range(n_pts)]
    else:
        # Deterministic realistic closed F1 circuit spline seeded by circuitId
        h = int(hashlib.md5(cid.encode("utf-8")).hexdigest()[:8], 16)
        a2 = 0.22 + ((h & 0xFF) / 255.0) * 0.20
        a3 = 0.10 + (((h >> 8) & 0xFF) / 255.0) * 0.16
        a4 = 0.05 + (((h >> 16) & 0xFF) / 255.0) * 0.10
        p2 = (((h >> 24) & 0xFF) / 255.0) * math.tau
        p3 = ((h % 97) / 97.0) * math.tau
        p4 = ((h % 53) / 53.0) * math.tau
        xy = []
        for i in range(n_pts):
            th = (i / n_pts) * math.tau
            r = 1.0 + a2 * math.cos(2 * th + p2) + a3 * math.sin(3 * th + p3) + a4 * math.cos(4 * th + p4)
            xy.append((r * math.cos(th), r * math.sin(th) * 0.72))

    # Normalize x, y to [-1, 1] preserving aspect ratio
    xs = [p[0] for p in xy]
    ys = [p[1] for p in xy]
    cx = (min(xs) + max(xs)) / 2.0
    cy = (min(ys) + max(ys)) / 2.0
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-6)
    norm_xy = [((x - cx) / (span * 0.52), (y - cy) / (span * 0.52)) for x, y in xy]

    # Compute local curvature (for speed/braking heatmap & finding longest straight for Speed Trap)
    curvs = []
    m = len(norm_xy)
    for i in range(m):
        x0, y0 = norm_xy[(i - 2) % m]
        x1, y1 = norm_xy[i]
        x2, y2 = norm_xy[(i + 2) % m]
        v1x, v1y = x1 - x0, y1 - y0
        v2x, v2y = x2 - x1, y2 - y1
        n1 = math.hypot(v1x, v1y) + 1e-9
        n2 = math.hypot(v2x, v2y) + 1e-9
        dot = max(-1.0, min(1.0, (v1x * v2x + v1y * v2y) / (n1 * n2)))
        ang = math.acos(dot)  # 0 = straight, pi = hairpin
        curvs.append(min(1.0, ang / 1.15))

    # Find longest low-curvature straight segment for speed trap marker
    best_len, best_end = -1, m // 3
    cur_len = 0
    for i in range(m * 2):
        if curvs[i % m] < 0.18:
            cur_len += 1
            if cur_len > best_len:
                best_len = cur_len
                best_end = (i - 1) % m
        else:
            cur_len = 0
    speed_trap_idx = best_end

    elev_prof = tech.get("elev_profile") or [0.2, 0.5, 0.8, 0.4, 0.2]
    pts_3d = []
    for i, (nx, ny) in enumerate(norm_xy):
        z = sample_elevation(elev_prof, i / m)
        pts_3d.append([round(nx, 4), round(ny, 4), round(z, 3), round(curvs[i], 3)])
    return pts_3d, is_real_gps, speed_trap_idx


def build_mini_svg(track_file: str, w: int = 96, h: int = 60, pad: int = 6) -> str:
    if not track_file or not os.path.exists(track_file):
        return ""
    try:
        pts = json.load(open(track_file))
    except Exception:
        return ""
    if not pts or len(pts) < 10:
        return ""
    step = max(1, len(pts) // 120)
    sampled = pts[::step]
    xs = [p["x"] for p in sampled]
    ys = [p["y"] for p in sampled]
    dx = max(max(xs) - min(xs), 1e-6)
    dy = max(max(ys) - min(ys), 1e-6)
    scale = min((w - 2 * pad) / dx, (h - 2 * pad) / dy)
    ox = (w - dx * scale) / 2.0
    oy = (h - dy * scale) / 2.0
    poly = " ".join(f"{ox + (p['x'] - min(xs)) * scale:.1f},{oy + (p['y'] - min(ys)) * scale:.1f}" for p in sampled)
    return (
        f'<svg class="mini-track" viewBox="0 0 {w} {h}" aria-hidden="true">'
        f'<polygon points="{poly}" fill="none" stroke="#e10600" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>'
        f"</svg>"
    )


def rating_bars(val: int, max_val: int = 5, color: str = "#e10600") -> str:
    bars = []
    for i in range(1, max_val + 1):
        bg = color if i <= val else "#252538"
        bars.append(f'<span class="rbar" style="background:{bg}"></span>')
    return f'<span class="rbars" aria-label="{val} out of {max_val}">{"".join(bars)} <b>{val}/{max_val}</b></span>'


def nav_bar(active: str = "circuits") -> str:
    return shared_nav_bar(active)


SHARED_NAV_CSS = """
  .top-nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid #e10600;margin-bottom:20px}
  .brand{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}
  .brand:hover{text-decoration:none}
  .brand-dot{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}
  .nav-links{display:flex;flex-wrap:wrap;gap:6px}
  .nav-link{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none;transition:border-color .15s,color .15s}
  .nav-link:hover{border-color:#e10600;color:#fff;text-decoration:none}
  .nav-link.active{border-color:#e10600;background:rgba(225,6,0,.16);color:#fff}
"""


VIEWER_3D_JS = r"""
(function(){
  const D = window.__TRACK3D__;
  if (!D) return;
  const cv = document.getElementById('track3d');
  const ctx = cv.getContext('2d');
  const ecv = document.getElementById('elevChart');
  const ectx = ecv.getContext('2d');
  const pts = D.pts; // [x, y, zNorm, curv]
  const N = pts.length;

  let yaw = 0.65, pitch = 0.68, zoom = 2.45, elevScale = 2.0, panX = 0, panY = 0;
  let autoRot = true, colorMode = 'sectors', showMini = true, showTrap = true;
  let dragging = false, panning = false, lx = 0, ly = 0;

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = cv.clientWidth || 720, h = cv.clientHeight || 390;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const ew = ecv.clientWidth || 720, eh = ecv.clientHeight || 135;
    ecv.width = Math.round(ew * dpr); ecv.height = Math.round(eh * dpr);
    ectx.setTransform(dpr, 0, 0, dpr, 0, 0);
    drawElev(ew, eh);
  }

  function lerpColor(t) {
    // 0 -> cyan, 0.5 -> yellow, 1 -> red
    t = Math.max(0, Math.min(1, t));
    if (t < 0.5) {
      const u = t * 2;
      return `rgb(${Math.round(0 + 255*u)},${Math.round(210 + 4*u)},${Math.round(190*(1-u))})`;
    }
    const u = (t - 0.5) * 2;
    return `rgb(${Math.round(255 - 30*u)},${Math.round(214*(1-u))},${Math.round(0)})`;
  }

  function segColor(i) {
    const f = i / N;
    if (colorMode === 'sectors') {
      return f < 1/3 ? '#E10600' : (f < 2/3 ? '#00D2BE' : '#FFD600');
    }
    if (colorMode === 'elevation') {
      return lerpColor(pts[i][2]);
    }
    // speed mode: low curvature = green/cyan (fast), high curvature = red (braking/corner)
    return lerpColor(pts[i][3]);
  }

  function proj(x, y, z, w, h) {
    const cy = Math.cos(yaw), sy = Math.sin(yaw);
    const cp = Math.cos(pitch), sp = Math.sin(pitch);
    const rx = x * cy - y * sy;
    const ry = x * sy + y * cy;
    const rz = z * 0.42 * elevScale;
    const ty = ry * cp - rz * sp;
    const tz = ry * sp + rz * cp;
    const dist = 3.5;
    const sc = (Math.min(w, h) * 0.46 * zoom) / (dist - ty * 0.48);
    return { sx: w * 0.5 + panX + rx * sc, sy: h * 0.56 + panY - tz * sc, depth: ty };
  }

  function draw3D() {
    const w = cv.clientWidth || 720, h = cv.clientHeight || 390;
    ctx.clearRect(0, 0, w, h);

    // Subtle 3D ground grid
    ctx.strokeStyle = 'rgba(110,110,150,0.14)';
    ctx.lineWidth = 1;
    for (let g = -1.2; g <= 1.21; g += 0.4) {
      const a = proj(g, -1.2, 0, w, h), b = proj(g, 1.2, 0, w, h);
      ctx.beginPath(); ctx.moveTo(a.sx, a.sy); ctx.lineTo(b.sx, b.sy); ctx.stroke();
      const c = proj(-1.2, g, 0, w, h), d = proj(1.2, g, 0, w, h);
      ctx.beginPath(); ctx.moveTo(c.sx, c.sy); ctx.lineTo(d.sx, d.sy); ctx.stroke();
    }

    const topP = [], botP = [];
    for (let i = 0; i < N; i++) {
      const [x, y, z] = pts[i];
      topP.push(proj(x, y, z, w, h));
      botP.push(proj(x, y, 0, w, h));
    }

    // Ground shadow
    const lt = document.documentElement.getAttribute('data-theme') === 'light';
    ctx.beginPath();
    for (let i = 0; i < N; i++) {
      const p = botP[i];
      if (i === 0) ctx.moveTo(p.sx, p.sy); else ctx.lineTo(p.sx, p.sy);
    }
    ctx.closePath();
    ctx.strokeStyle = lt ? 'rgba(60,50,35,0.2)' : 'rgba(0,0,0,0.45)';
    ctx.lineWidth = 6;
    ctx.stroke();

    // Elevation curtain (painter's order by depth)
    const segs = [];
    for (let i = 0; i < N; i++) {
      const j = (i + 1) % N;
      segs.push({ i, j, depth: (topP[i].depth + topP[j].depth) * 0.5 });
    }
    segs.sort((a, b) => a.depth - b.depth);

    for (const s of segs) {
      const col = segColor(s.i);
      const t0 = topP[s.i], t1 = topP[s.j], b0 = botP[s.i], b1 = botP[s.j];
      // Translucent vertical elevation wall
      ctx.beginPath();
      ctx.moveTo(b0.sx, b0.sy); ctx.lineTo(t0.sx, t0.sy);
      ctx.lineTo(t1.sx, t1.sy); ctx.lineTo(b1.sx, b1.sy);
      ctx.closePath();
      ctx.fillStyle = col;
      ctx.globalAlpha = lt ? 0.22 : 0.16;
      ctx.fill();
      ctx.globalAlpha = 1.0;

      // Track casing + colored ribbon
      ctx.beginPath(); ctx.moveTo(t0.sx, t0.sy); ctx.lineTo(t1.sx, t1.sy);
      ctx.strokeStyle = lt ? '#c4baa6' : '#0e0e14'; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(t0.sx, t0.sy); ctx.lineTo(t1.sx, t1.sy);
      ctx.strokeStyle = col; ctx.lineWidth = 4.2; ctx.lineCap = 'round'; ctx.stroke();
    }

    // Mini-sector ticks
    if (showMini) {
      const ms = D.miniSectors || 20;
      for (let k = 0; k < ms; k++) {
        const idx = Math.floor((k / ms) * N);
        const p = topP[idx];
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, 2.7, 0, Math.PI * 2);
        ctx.fillStyle = lt ? '#1c1a16' : '#ffffff';
        ctx.fill();
        ctx.strokeStyle = lt ? '#f5f0e5' : '#0e0e14';
        ctx.lineWidth = 1;
        ctx.stroke();
      }
    }

    // Sector boundary markers (S1/S2/S3)
    const secLabels = [
      { idx: 0, txt: 'S/F · S1', col: '#E10600' },
      { idx: Math.floor(N / 3), txt: 'S2', col: '#00D2BE' },
      { idx: Math.floor((2 * N) / 3), txt: 'S3', col: '#FFD600' },
    ];
    ctx.font = '700 11px ui-monospace, monospace';
    for (const sl of secLabels) {
      const p = topP[sl.idx];
      ctx.beginPath(); ctx.arc(p.sx, p.sy, 5.5, 0, Math.PI * 2);
      ctx.fillStyle = sl.col; ctx.fill();
      ctx.strokeStyle = lt ? '#f5f0e5' : '#fff'; ctx.lineWidth = 1.8; ctx.stroke();
      ctx.fillStyle = lt ? 'rgba(245,240,229,0.95)' : 'rgba(14,14,20,0.88)';
      const tw = ctx.measureText(sl.txt).width + 10;
      ctx.fillRect(p.sx + 8, p.sy - 10, tw, 18);
      ctx.strokeStyle = sl.col; ctx.lineWidth = 1;
      ctx.strokeRect(p.sx + 8, p.sy - 10, tw, 18);
      ctx.fillStyle = lt ? '#1c1a16' : '#fff';
      ctx.fillText(sl.txt, p.sx + 13, p.sy + 3);
    }

    // Speed Trap marker
    if (showTrap) {
      const tp = topP[D.trapIdx % N];
      const lbl = `⚡ ${D.trapKph} km/h`;
      ctx.beginPath(); ctx.arc(tp.sx, tp.sy, 7, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(255,135,0,0.28)'; ctx.fill();
      ctx.beginPath(); ctx.arc(tp.sx, tp.sy, 4.5, 0, Math.PI * 2);
      ctx.fillStyle = '#FF8700'; ctx.fill();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5; ctx.stroke();
      const tw = ctx.measureText(lbl).width + 12;
      ctx.fillStyle = 'rgba(255,135,0,0.92)';
      ctx.fillRect(tp.sx - tw / 2, tp.sy - 28, tw, 18);
      ctx.fillStyle = '#0e0e14';
      ctx.fillText(lbl, tp.sx - tw / 2 + 6, tp.sy - 15);
    }
  }

  function drawElev(w, h) {
    ectx.clearRect(0, 0, w, h);
    const padL = 44, padR = 14, padT = 16, padB = 24;
    const iw = w - padL - padR, ih = h - padT - padB;
    const minAlt = D.baseAlt;
    const maxAlt = D.baseAlt + D.elevDelta;
    const lt = document.documentElement.getAttribute('data-theme') === 'light';

    // Grid lines
    ectx.strokeStyle = lt ? 'rgba(90,82,68,0.22)' : 'rgba(120,120,160,0.16)';
    ectx.lineWidth = 1;
    ectx.font = '10.5px ui-monospace, monospace';
    ectx.fillStyle = lt ? '#585246' : '#8e8ea8';
    for (let k = 0; k <= 2; k++) {
      const yy = padT + (ih * k) / 2;
      ectx.beginPath(); ectx.moveTo(padL, yy); ectx.lineTo(w - padR, yy); ectx.stroke();
      const altVal = Math.round(maxAlt - (D.elevDelta * k) / 2);
      ectx.fillText(altVal + 'm', 4, yy + 3);
    }

    // Sector backgrounds
    const sCols = lt
      ? ['rgba(196,24,18,0.09)', 'rgba(11,115,105,0.09)', 'rgba(150,100,0,0.09)']
      : ['rgba(225,6,0,0.08)', 'rgba(0,210,190,0.08)', 'rgba(255,214,0,0.08)'];
    for (let s = 0; s < 3; s++) {
      ectx.fillStyle = sCols[s];
      ectx.fillRect(padL + (iw * s) / 3, padT, iw / 3, ih);
      ectx.fillStyle = lt ? ['#c41812', '#0b7369', '#966400'][s] : ['#ff6b66', '#00d2be', '#ffd600'][s];
      ectx.fillText('SECTOR ' + (s + 1), padL + (iw * s) / 3 + 6, h - 6);
    }

    // Elevation curve
    ectx.beginPath();
    for (let i = 0; i <= N; i++) {
      const p = pts[i % N];
      const xx = padL + (i / N) * iw;
      const yy = padT + ih * (1 - p[2]);
      if (i === 0) ectx.moveTo(xx, yy); else ectx.lineTo(xx, yy);
    }
    ectx.strokeStyle = lt ? '#0b7369' : '#00d2be';
    ectx.lineWidth = 2.4;
    ectx.stroke();

    // Fill under curve
    ectx.lineTo(padL + iw, padT + ih);
    ectx.lineTo(padL, padT + ih);
    ectx.closePath();
    const grad = ectx.createLinearGradient(0, padT, 0, padT + ih);
    grad.addColorStop(0, lt ? 'rgba(11,115,105,0.28)' : 'rgba(0,210,190,0.32)');
    grad.addColorStop(1, lt ? 'rgba(11,115,105,0.03)' : 'rgba(0,210,190,0.02)');
    ectx.fillStyle = grad;
    ectx.fill();

    // Speed trap vertical marker
    const tx = padL + (D.trapIdx / N) * iw;
    ectx.strokeStyle = lt ? '#b85c00' : '#FF8700';
    ectx.setLineDash([4, 3]);
    ectx.beginPath(); ectx.moveTo(tx, padT); ectx.lineTo(tx, padT + ih); ectx.stroke();
    ectx.setLineDash([]);
    ectx.fillStyle = lt ? '#b85c00' : '#FF8700';
    ectx.fillText('⚡ ' + D.trapKph + ' km/h', Math.min(tx + 4, w - 92), padT + 11);
  }

  function loop() {
    if (autoRot && !dragging) yaw += 0.0045;
    draw3D();
    requestAnimationFrame(loop);
  }

  // Pointer drag to orbit 3D (Shift+Drag or Right-Click to pan when zoomed in)
  cv.addEventListener('contextmenu', (e) => e.preventDefault());
  cv.addEventListener('pointerdown', (e) => {
    dragging = true;
    panning = e.shiftKey || e.button === 2;
    autoRot = false;
    lx = e.clientX; ly = e.clientY;
    cv.setPointerCapture(e.pointerId);
    const btn = document.getElementById('btn-auto');
    if (btn) btn.classList.remove('on');
  });
  cv.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    if (panning) {
      panX += (e.clientX - lx);
      panY += (e.clientY - ly);
    } else {
      yaw += (e.clientX - lx) * 0.01;
      pitch = Math.max(0.12, Math.min(1.52, pitch + (e.clientY - ly) * 0.008));
    }
    lx = e.clientX; ly = e.clientY;
  });
  cv.addEventListener('pointerup', () => { dragging = false; panning = false; });
  cv.addEventListener('wheel', (e) => {
    e.preventDefault();
    const factor = e.deltaY > 0 ? 0.88 : 1.14;
    zoom = Math.max(0.45, Math.min(6.0, zoom * factor));
  }, { passive: false });

  // UI controls
  document.querySelectorAll('[data-cmode]').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('[data-cmode]').forEach(x => x.classList.remove('on'));
    b.classList.add('on');
    colorMode = b.dataset.cmode;
  }));
  const btnAuto = document.getElementById('btn-auto');
  if (btnAuto) btnAuto.addEventListener('click', () => { autoRot = !autoRot; btnAuto.classList.toggle('on', autoRot); });
  const btnMini = document.getElementById('btn-mini');
  if (btnMini) btnMini.addEventListener('click', () => { showMini = !showMini; btnMini.classList.toggle('on', showMini); });
  const btnTrap = document.getElementById('btn-trap');
  if (btnTrap) btnTrap.addEventListener('click', () => { showTrap = !showTrap; btnTrap.classList.toggle('on', showTrap); });
  const btnZin = document.getElementById('btn-zin');
  if (btnZin) btnZin.addEventListener('click', () => { zoom = Math.min(6.0, zoom * 1.35); });
  const btnZout = document.getElementById('btn-zout');
  if (btnZout) btnZout.addEventListener('click', () => { zoom = Math.max(0.45, zoom / 1.35); });
  const btnReset = document.getElementById('btn-reset3d');
  if (btnReset) btnReset.addEventListener('click', () => { yaw = 0.65; pitch = 0.68; zoom = 2.45; panX = 0; panY = 0; elevScale = 2.0; document.getElementById('elev-range').value = '2.0'; });
  const rng = document.getElementById('elev-range');
  if (rng) rng.addEventListener('input', () => { elevScale = parseFloat(rng.value); });

  window.addEventListener('resize', resize);
  window.addEventListener('f1-theme-change', resize);
  resize();
  loop();
})();
"""


def load_f1db_name_maps():
    drv_map, con_map = {}, {}
    if os.path.exists("data/f1db/f1db-drivers.json"):
        for d in json.load(open("data/f1db/f1db-drivers.json", encoding="utf-8")):
            drv_map[d["name"].lower()] = d["id"]
            if d.get("fullName"):
                drv_map[d["fullName"].lower()] = d["id"]
    if os.path.exists("data/f1db/f1db-constructors.json"):
        for c in json.load(open("data/f1db/f1db-constructors.json", encoding="utf-8")):
            con_map[c["name"].lower()] = c["id"]
            if c.get("fullName"):
                con_map[c["fullName"].lower()] = c["id"]
    return drv_map, con_map


def link_driver(name: str, drv_map: dict, bold: bool = False) -> str:
    if not name or name in ("—", "TBD", "--"):
        return html.escape(name or "—")
    parts = []
    for p in [x.strip() for x in name.split("/") if x.strip()]:
        did = drv_map.get(p.lower(), "")
        inner = f"<b>{html.escape(p)}</b>" if bold else html.escape(p)
        parts.append(f'<a href="{BASE_URL}/drivers/{did}/">{inner}</a>' if did else inner)
    return " / ".join(parts)


def link_constructor(name: str, con_map: dict, bold: bool = False) -> str:
    if not name or name in ("—", "TBD", "--"):
        return html.escape(name or "—")
    cid = con_map.get(name.lower(), "")
    inner = f"<b>{html.escape(name)}</b>" if bold else html.escape(name)
    return f'<a href="{BASE_URL}/constructors/{cid}/">{inner}</a>' if cid else inner


def render_circuit_page(c: dict, wiki: dict, tech: dict, races: list, sessions: list, related: list, drv_map: dict, con_map: dict) -> str:
    cid = c["circuitId"]
    slug = circuit_slug(cid)
    name = c["circuitName"]
    loc = c.get("Location", {})
    locality = loc.get("locality") or ""
    country = loc.get("country") or ""
    lat = loc.get("lat") or ""
    lng = loc.get("long") or ""
    flag = COUNTRY_FLAG.get(country, "🏁")
    wiki_url = c.get("url") or ""
    url = f"{BASE_URL}/circuits/{slug}/"

    is_active = wiki["status"] == "active"
    status_badge = (
        '<span class="badge active">🟢 ACTIVE · 2027 F1 CALENDAR</span>'
        if is_active
        else '<span class="badge historic">🏛 HISTORIC / OFF-CALENDAR</span>'
    )

    total_gps = len(races)
    years = [r["year"] for r in races]
    first_yr = min(years) if years else wiki.get("opened")
    last_yr = max(years) if years else wiki.get("opened")
    span_str = f"{first_yr}–{last_yr}" if first_yr and last_yr and first_yr != last_yr else str(first_yr or "2026")

    driver_wins = Counter()
    driver_win_years = {}
    constructor_wins = Counter()
    pole_counts = Counter()
    for r in races:
        for w in [x.strip() for x in r["winner"].split("/")]:
            driver_wins[w] += 1
            driver_win_years.setdefault(w, []).append(r["year"])
        constructor_wins[r["constructor"]] += 1
        if r.get("pole") and r["pole"].get("driver"):
            pole_counts[r["pole"]["driver"]] += 1

    top_drv_name, top_drv_cnt = driver_wins.most_common(1)[0] if driver_wins else ("TBD", 0)
    top_con_name, top_con_cnt = constructor_wins.most_common(1)[0] if constructor_wins else ("TBD", 0)
    top_pole_name, top_pole_cnt = pole_counts.most_common(1)[0] if pole_counts else ("--", 0)

    lr = wiki["lap_record"]
    lr_str = f"{lr['time']} ({lr['driver']}, {lr['year']})"

    pts_3d, is_real_gps, trap_idx = build_3d_track_points(cid, sessions, tech)
    mesh_tag = "🛰️ Real GPS Telemetry 3D Mesh" if is_real_gps else "🗺️ Reconstructed 3D Elevation Model"
    track3d_payload = {
        "pts": pts_3d,
        "baseAlt": tech["altitude_m"],
        "elevDelta": tech["elev_change_m"],
        "trapIdx": trap_idx,
        "trapKph": tech["speed_trap_kph"],
        "miniSectors": tech["mini_sectors"],
    }

    title = f"{name} · 3D Elevation Map, F1 Winners ({span_str}), Speed Traps & Technical Wiki"
    desc = (
        f"Complete Formula 1 technical encyclopedia for {name} ({locality}, {country}): "
        f"interactive 3D rotatable elevation map (Δ{tech['elev_change_m']}m), {tech['speed_trap_kph']} km/h speed trap, "
        f"sectors & {tech['mini_sectors']} mini-sectors, layout history, lap record ({lr['time']}), and all {total_gps} GP winners."
    )

    ld_place = {
        "@context": "https://schema.org",
        "@type": "SportsActivityLocation",
        "name": name,
        "url": url,
        "description": wiki["summary"],
        "address": {"@type": "PostalAddress", "addressLocality": locality, "addressCountry": country},
    }
    if lat and lng:
        ld_place["geo"] = {"@type": "GeoCoordinates", "latitude": lat, "longitude": lng}
    if wiki_url:
        ld_place["sameAs"] = wiki_url

    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "F1 Battle Radar", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "F1 Circuits Wiki", "item": f"{BASE_URL}/circuits/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }

    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f"Who has the most Formula 1 wins at {name}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": (
                        f"{top_drv_name} holds the record with {top_drv_cnt} wins at {name}, "
                        f"while {top_con_name} leads constructors with {top_con_cnt} victories."
                        if top_drv_cnt > 0
                        else f"{name} makes its Formula 1 debut in 2026."
                    ),
                },
            },
            {
                "@type": "Question",
                "name": f"What is the elevation change and speed trap at {name}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"{name} sits at {tech['altitude_m']} m altitude with {tech['elev_change_m']} m of elevation change (max grade {tech['max_grade_pct']}%). Peak speed trap reaches ~{tech['speed_trap_kph']} km/h at {tech['speed_trap_loc']}.",
                },
            },
            {
                "@type": "Question",
                "name": f"What is the official F1 lap record at {name}?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"The official F1 race lap record at {name} is {lr['time']}, set by {lr['driver']} in {lr['year']} ({lr['car']}).",
                },
            },
        ],
    }

    # Replay links
    replay_html = ""
    if sessions:
        chips = []
        for s in sessions:
            if s["is_classic"]:
                href = f"{BASE_URL}/?session={s['session_key']}"
                chips.append(f'<a class="replay-chip" href="{href}">▶ {s["year"]} Telemetry Replay</a>')
            else:
                rp_href = f"{BASE_URL}/races/{s['race_slug']}/"
                live_href = f"{BASE_URL}/?session={s['session_key']}"
                chips.append(
                    f'<span class="replay-pair">'
                    f'<a class="replay-chip" href="{live_href}">▶ {s["year"]} Live Telemetry</a>'
                    f'<a class="replay-sub" href="{rp_href}">Report</a>'
                    f"</span>"
                )
        replay_html = (
            '<section class="card-panel">'
            '<h2>📡 Interactive F1 Battle Radar Telemetry Replays</h2>'
            '<p class="muted" style="margin:0 0 10px;font-size:13px">Launch real telemetry replay, ML overtake predictions, undercut radar, and lap-by-lap charts for this circuit:</p>'
            f'<div class="replay-chips">{"".join(chips)}</div>'
            "</section>"
        )

    # Sector cards
    sec_colors = ["#E10600", "#00D2BE", "#FFD600"]
    sec_cards = []
    for idx, sc in enumerate(tech["sectors"]):
        col = sec_colors[idx % 3]
        sec_cards.append(
            f'<div class="sec-card" style="border-top:3px solid {col}">'
            f'<div class="sec-hdr"><span style="color:{col}">SECTOR {sc["s"]}</span> · {html.escape(sc["name"])}</div>'
            f'<p>{html.escape(sc["desc"])}</p>'
            f"</div>"
        )

    tech_notes_html = "".join(f"<li>{html.escape(n)}</li>" for n in tech.get("tech_notes", []))

    drv_rows = [
        f"<tr><td>{link_driver(drv, drv_map, bold=True)}</td><td class='num'>{cnt}</td><td class='yrs'>{', '.join(str(y) for y in sorted(driver_win_years[drv]))}</td></tr>"
        for drv, cnt in driver_wins.most_common(8)
    ]
    con_rows = [
        f"<tr><td>{link_constructor(con, con_map, bold=True)}</td><td class='num'>{cnt}</td></tr>"
        for con, cnt in constructor_wins.most_common(8)
    ]

    corners_html = "".join(f'<span class="corner-chip">{html.escape(cn)}</span>' for cn in wiki.get("signature_corners", []))
    layout_items = "".join(
        f'<div class="tl-item"><div class="tl-year">{html.escape(str(lc["year"]))}</div><div class="tl-body">{html.escape(lc["change"])}</div></div>'
        for lc in wiki.get("layout_changes", [])
    )
    facts_items = "".join(f"<li>{html.escape(ft)}</li>" for ft in wiki.get("facts", []))

    race_rows = []
    for r in races:
        pole_txt = link_driver(r["pole"]["driver"], drv_map) if r.get("pole") else "—"
        fl = r.get("fastest_lap")
        fl_txt = (
            f"{html.escape(fl['time'])} <span class='sub-drv'>({link_driver(fl['driver'], drv_map)})</span>"
            if fl and fl.get("time")
            else "—"
        )
        yr_link = f'<a href="{BASE_URL}/races/season/{r["year"]}/"><b>{r["year"]}</b></a>'
        gp_link = f'<a href="{BASE_URL}/races/gp/{r["year"]}-r{r["round"]:02d}/">{html.escape(r["raceName"])}</a>'
        race_rows.append(
            f"<tr><td>{yr_link}</td><td>{gp_link}</td><td>{link_driver(r['winner'], drv_map, bold=True)}</td>"
            f"<td>{link_constructor(r['constructor'], con_map)}</td><td>{pole_txt}</td><td>{html.escape(str(r.get('laps') or '—'))}</td>"
            f"<td class='mono'>{html.escape(r.get('time') or '—')}</td><td class='mono'>{fl_txt}</td></tr>"
        )
    winners_table_html = (
        f'<div class="table-wrap"><table>'
        f"<thead><tr><th>Year</th><th>Grand Prix</th><th>Winner</th><th>Constructor</th><th>Pole</th><th>Laps</th><th>Time</th><th>Fastest Lap</th></tr></thead>"
        f"<tbody>{''.join(race_rows)}</tbody></table></div>"
        if race_rows
        else '<p class="muted">Inaugural Formula 1 World Championship Grand Prix scheduled for 2026.</p>'
    )

    rel_chips = "".join(
        f'<a class="chip" href="{BASE_URL}/circuits/{circuit_slug(rc["circuitId"])}/">'
        f'{COUNTRY_FLAG.get(rc["Location"]["country"], "🏁")} {html.escape(rc["circuitName"])}</a>'
        for rc in related
    )

    maps_link = f' · <a href="https://www.google.com/maps?q={lat},{lng}" target="_blank" rel="noopener">📍 {lat}, {lng}</a>' if lat and lng else ""
    wiki_ref = f' · <a href="{html.escape(wiki_url)}" target="_blank" rel="noopener">Wikipedia ↗</a>' if wiki_url else ""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_place, separators=(",", ":"))}</script>
  <script type="application/ld+json">{json.dumps(ld_crumb, separators=(",", ":"))}</script>
  <script type="application/ld+json">{json.dumps(ld_faq, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.6}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
    {SHARED_NAV_CSS}
    .crumb{{font-size:12px;color:var(--muted);margin-bottom:14px}}
    .hero{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:22px}}
    .badge{{display:inline-block;font-size:11px;font-weight:800;letter-spacing:.7px;padding:4px 10px;border-radius:99px;margin-bottom:10px;font-family:ui-monospace,monospace}}
    .badge.active{{background:rgba(0,210,106,.14);color:var(--green);border:1px solid rgba(0,210,106,.38)}}
    .badge.historic{{background:rgba(255,214,0,.12);color:var(--yellow);border:1px solid rgba(255,214,0,.35)}}
    h1{{margin:0 0 6px;font-size:30px;line-height:1.2}}
    .loc-line{{font-size:13.5px;color:var(--muted);margin:0 0 12px}}
    .summary{{color:var(--text);margin:0;font-size:15px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:10px;margin:18px 0}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 14px}}
    .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.6px}}
    .kpi .v{{font-size:19px;font-weight:800;margin-top:4px;color:var(--text)}}
    .kpi .s{{font-size:11.5px;color:var(--muted);margin-top:2px}}
    h2{{font-size:17px;margin:26px 0 12px;color:var(--text);border-left:3px solid var(--f1-red);padding-left:10px}}
    .card-panel{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:16px 18px;margin:18px 0}}
    .card-panel h2{{margin-top:0}}
    .muted{{color:var(--muted)}}
    /* 3D Track Viewer */
    .v3d-bar{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:space-between;margin-bottom:10px}}
    .v3d-ctrls{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
    .vbtn{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi);border-radius:5px;padding:5px 10px;font-size:11.5px;font-weight:700;cursor:pointer;font-family:ui-monospace,monospace}}
    .vbtn:hover{{border-color:var(--f1-red);color:var(--text)}}
    .vbtn.on{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .v3d-range{{display:inline-flex;align-items:center;gap:6px;font-size:11.5px;color:var(--muted);font-family:ui-monospace,monospace;background:var(--input-bg);border:1px solid var(--border);padding:4px 9px;border-radius:5px}}
    .v3d-range input{{width:72px;accent-color:var(--cyan)}}
    #track3d{{width:100%;height:390px;display:block;background:radial-gradient(circle at 50% 42%,var(--surface-hi) 0%,var(--bg) 78%);border:1px solid var(--border);border-radius:8px;cursor:grab;touch-action:none}}
    #track3d:active{{cursor:grabbing}}
    #elevChart{{width:100%;height:135px;display:block;background:var(--input-bg);border:1px solid var(--border);border-radius:8px;margin-top:10px}}
    .v3d-legend{{display:flex;flex-wrap:wrap;gap:12px;margin-top:8px;font-size:11.5px;color:var(--muted);font-family:ui-monospace,monospace}}
    .dot{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:middle}}
    /* Technical Engineering Grid */
    .tech-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-bottom:16px}}
    .t-box{{background:var(--surface-hi);border:1px solid var(--border);border-radius:7px;padding:11px 13px}}
    .t-box .tk{{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}}
    .t-box .tv{{font-size:15px;font-weight:800;color:var(--text);margin-top:3px}}
    .t-box .ts{{font-size:11.5px;color:var(--muted);margin-top:2px}}
    .rbars{{display:inline-flex;align-items:center;gap:3px;font-family:ui-monospace,monospace;font-size:12px}}
    .rbar{{display:inline-block;width:16px;height:7px;border-radius:2px}}
    .sec-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin:12px 0 14px}}
    .sec-card{{background:var(--surface-hi);border:1px solid var(--border);border-radius:7px;padding:12px 14px}}
    .sec-hdr{{font-size:12px;font-weight:800;font-family:ui-monospace,monospace;margin-bottom:5px;color:var(--text)}}
    .sec-card p{{margin:0;font-size:13px;color:var(--text-soft)}}
    .replay-chips{{display:flex;flex-wrap:wrap;gap:8px}}
    .replay-pair{{display:inline-flex;border-radius:6px;overflow:hidden;border:1px solid var(--border-hi)}}
    .replay-chip{{display:inline-block;background:var(--f1-red);color:#fff;font-weight:700;font-size:12.5px;padding:7px 12px;text-decoration:none}}
    .replay-chip:hover{{filter:brightness(1.1);text-decoration:none}}
    .replay-chip.classic{{background:var(--surface-hi);border:1px solid var(--border-hi);border-radius:6px;color:var(--cyan)}}
    .replay-sub{{display:inline-block;background:var(--surface-hi);color:var(--text-soft);font-size:12px;padding:7px 10px;text-decoration:none;border-left:1px solid var(--border-hi)}}
    .replay-sub:hover{{background:var(--border);color:var(--text);text-decoration:none}}
    .two-col{{display:grid;grid-template-columns:1.25fr 1fr;gap:16px;margin:18px 0}}
    @media(max-width:780px){{.two-col{{grid-template-columns:1fr}}}}
    .table-wrap{{overflow-x:auto;border:1px solid var(--border);border-radius:8px}}
    table{{width:100%;border-collapse:collapse;background:var(--surface);font-size:13px}}
    th,td{{padding:9px 11px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}}
    th{{background:var(--surface-hi);color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.5px;white-space:nowrap}}
    tr:last-child td{{border-bottom:none}}
    tr:hover td{{background:var(--surface-hi)}}
    .num{{font-family:ui-monospace,monospace;font-weight:800;color:var(--cyan);white-space:nowrap}}
    .yrs{{font-size:11.5px;color:var(--muted);font-family:ui-monospace,monospace}}
    .mono{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .sub-drv{{color:var(--muted);font-family:system-ui,sans-serif;font-size:11.5px}}
    .corners{{display:flex;flex-wrap:wrap;gap:8px}}
    .corner-chip{{background:var(--surface-hi);border:1px solid var(--border-hi);padding:6px 11px;border-radius:6px;font-size:12.5px;color:var(--text);font-weight:600}}
    .timeline{{border-left:2px solid var(--f1-red);margin-left:8px;padding-left:18px;display:flex;flex-direction:column;gap:14px}}
    .tl-item{{position:relative}}
    .tl-item::before{{content:"";position:absolute;left:-24px;top:5px;width:10px;height:10px;border-radius:50%;background:var(--f1-red);border:2px solid var(--bg)}}
    .tl-year{{font-family:ui-monospace,monospace;font-weight:800;color:var(--cyan);font-size:13px}}
    .tl-body{{color:var(--text);font-size:14px;margin-top:2px}}
    .facts-list{{margin:0;padding-left:20px;color:var(--text)}}
    .facts-list li{{margin-bottom:8px}}
    .chips{{display:flex;flex-wrap:wrap;gap:7px;margin-top:8px}}
    .chip{{background:var(--surface);border:1px solid var(--border);padding:6px 11px;border-radius:5px;font-size:12.5px;color:var(--text)}}
    .chip:hover{{border-color:var(--f1-red);color:#fff;text-decoration:none}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {nav_bar("circuits")}
  <nav class="crumb"><a href="{BASE_URL}/">F1 Battle Radar</a> / <a href="{BASE_URL}/circuits/">F1 Circuits Wiki</a> / {html.escape(name)}</nav>

  <section class="hero">
    {status_badge}
    <h1>{flag} {html.escape(name)}</h1>
    <p class="loc-line">{html.escape(locality)}, {html.escape(country)} · {html.escape(wiki["continent"])} · Opened {wiki["opened"]}{maps_link}{wiki_ref}</p>
    <p class="summary">{html.escape(wiki["summary"])}</p>
  </section>

  <section class="kpis" aria-label="Circuit Key Facts">
    <div class="kpi"><div class="k">F1 GPs Hosted</div><div class="v" style="color:var(--f1-red)">{total_gps}</div><div class="s">{html.escape(span_str)}</div></div>
    <div class="kpi"><div class="k">Circuit Length</div><div class="v">{wiki["length_km"]:.3f} km</div><div class="s">{wiki["turns"]} turns · {html.escape(wiki["direction"])}</div></div>
    <div class="kpi"><div class="k">Elevation Change</div><div class="v" style="color:var(--cyan)">Δ {tech["elev_change_m"]:.1f} m</div><div class="s">Alt {tech["altitude_m"]} m · Max grade {tech["max_grade_pct"]}%</div></div>
    <div class="kpi"><div class="k">Speed Trap</div><div class="v" style="color:var(--orange)">{tech["speed_trap_kph"]} km/h</div><div class="s">Avg {tech["avg_speed_kph"]} km/h · {tech["full_throttle_pct"]}% full throttle</div></div>
    <div class="kpi"><div class="k">Official Lap Record</div><div class="v" style="font-size:17px">{html.escape(lr["time"])}</div><div class="s">{html.escape(lr["driver"])} ({lr["year"]}, {html.escape(lr["car"])})</div></div>
    <div class="kpi"><div class="k">Most Wins</div><div class="v" style="font-size:16px">{html.escape(top_drv_name)} ({top_drv_cnt})</div><div class="s">Team: {html.escape(top_con_name)} ({top_con_cnt}) · Poles: {html.escape(top_pole_name)} ({top_pole_cnt})</div></div>
  </section>

  <section class="card-panel" aria-label="Interactive 3D Elevation Track Map">
    <div class="v3d-bar">
      <h2 style="margin:0">🌐 Interactive 3D Track &amp; Elevation Map <span class="muted" style="font-size:12px;font-weight:500">({mesh_tag})</span></h2>
      <div class="v3d-ctrls">
        <button class="vbtn on" data-cmode="sectors">Sectors (S1/S2/S3)</button>
        <button class="vbtn" data-cmode="elevation">Elevation Heatmap</button>
        <button class="vbtn" data-cmode="speed">Speed / Braking</button>
        <button class="vbtn on" id="btn-mini">Mini-Sectors ({tech["mini_sectors"]})</button>
        <button class="vbtn on" id="btn-trap">⚡ Speed Trap</button>
        <button class="vbtn on" id="btn-auto">↻ Auto-Rotate</button>
        <label class="v3d-range">3D Relief <input type="range" id="elev-range" min="0.5" max="4.0" step="0.25" value="2.0"></label>
        <button class="vbtn" id="btn-zin" title="Zoom in (up to 6x)">🔍+</button>
        <button class="vbtn" id="btn-zout" title="Zoom out">🔍−</button>
        <button class="vbtn" id="btn-reset3d" title="Reset camera">Reset</button>
      </div>
    </div>
    <canvas id="track3d"></canvas>
    <canvas id="elevChart"></canvas>
    <div class="v3d-legend">
      <span>🖱️ Drag to rotate 360° &amp; tilt · Scroll to zoom</span>
      <span><i class="dot" style="background:var(--f1-red)"></i>Sector 1</span>
      <span><i class="dot" style="background:var(--cyan)"></i>Sector 2</span>
      <span><i class="dot" style="background:var(--yellow)"></i>Sector 3</span>
      <span><i class="dot" style="background:#fff"></i>{tech["mini_sectors"]} Mini-Sectors</span>
      <span><i class="dot" style="background:var(--orange)"></i>Speed Trap: {tech["speed_trap_kph"]} km/h ({html.escape(tech["speed_trap_loc"])})</span>
    </div>
  </section>

  <section class="card-panel" aria-label="Technical Engineering Specs">
    <h2>⚙️ Technical Engineering, Sectors &amp; Setup Profile</h2>
    <div class="tech-grid">
      <div class="t-box"><div class="tk">Aero / Downforce Spec</div><div class="tv">{html.escape(tech["downforce"])}</div><div class="ts">DRS Zones: {tech["drs_zones"]} · {tech["gear_shifts"]} gear shifts/lap</div></div>
      <div class="t-box"><div class="tk">Speed Trap &amp; Duty Cycle</div><div class="tv" style="color:var(--orange)">{tech["speed_trap_kph"]} km/h</div><div class="ts">{html.escape(tech["speed_trap_loc"])}</div></div>
      <div class="t-box"><div class="tk">Braking Severity ({html.escape(tech["braking"])})</div><div class="tv" style="font-size:13.5px">{html.escape(tech["hardest_brake"])}</div><div class="ts">Pit-lane time loss: ~{tech["pit_loss_s"]} s</div></div>
      <div class="t-box"><div class="tk">Elevation &amp; Altitude</div><div class="tv" style="color:var(--cyan)">{tech["altitude_m"]} m ASL (Δ{tech["elev_change_m"]:.1f} m)</div><div class="ts">Steepest gradient: {tech["max_grade_pct"]}%</div></div>
      <div class="t-box"><div class="tk">Tyre Stress</div><div class="tv">{rating_bars(tech["tyre_stress"], 5, "#E10600")}</div><div class="ts">Thermal &amp; structural tyre load</div></div>
      <div class="t-box"><div class="tk">Track Abrasion</div><div class="tv">{rating_bars(tech["abrasion"], 5, "#FFD600")}</div><div class="ts">Asphalt roughness &amp; wear</div></div>
      <div class="t-box"><div class="tk">Lateral G-Force Load</div><div class="tv">{rating_bars(tech["lateral"], 5, "#00D2BE")}</div><div class="ts">High-speed cornering energy</div></div>
      <div class="t-box"><div class="tk">Timing Segmentation</div><div class="tv">3 FIA Sectors · {tech["mini_sectors"]} Mini-Sectors</div><div class="ts">Circuit type: {html.escape(wiki["type"])}</div></div>
    </div>
    <div class="sec-grid">{"".join(sec_cards)}</div>
    <ul class="facts-list">{tech_notes_html}</ul>
  </section>

  {replay_html}

  <section class="two-col">
    <div>
      <h2>🏆 Most Wins by Driver</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Driver</th><th>Wins</th><th>Years</th></tr></thead>
          <tbody>{"".join(drv_rows) if drv_rows else '<tr><td colspan="3" class="muted">Debuting in 2026</td></tr>'}</tbody>
        </table>
      </div>
    </div>
    <div>
      <h2>🏎 Most Wins by Constructor</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Constructor</th><th>Wins</th></tr></thead>
          <tbody>{"".join(con_rows) if con_rows else '<tr><td colspan="2" class="muted">Debuting in 2026</td></tr>'}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="card-panel">
    <h2>🎯 Signature Corners &amp; Track Sections</h2>
    <div class="corners">{corners_html}</div>
  </section>

  <section class="card-panel">
    <h2>📐 Layout Changes &amp; Historical Evolution</h2>
    <div class="timeline">{layout_items}</div>
  </section>

  <section class="card-panel">
    <h2>📚 Key Records, Trivia &amp; Milestones</h2>
    <ul class="facts-list">{facts_items}</ul>
  </section>

  <section>
    <h2>🏁 All Formula 1 World Championship Winners at {html.escape(name)} ({total_gps})</h2>
    {winners_table_html}
  </section>

  <section style="margin-top:28px">
    <h2>🗺️ Explore More Formula 1 Circuits</h2>
    <div class="chips">{rel_chips}</div>
  </section>

  <footer>
    <span>F1 Battle Radar · F1 Circuits Encyclopedia (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/circuits/">All 78 F1 Circuits</a> · <a href="{BASE_URL}/races/">Races (1950–2026)</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a></span>
  </footer>
</div>
<script>window.__TRACK3D__={json.dumps(track3d_payload, separators=(",", ":"))};</script>
<script>{VIEWER_3D_JS}</script>
{CF_BEACON}
</body>
</html>
"""


def render_directory_page(entries: list) -> str:
    total_circuits = len(entries)
    active_count = sum(1 for e in entries if e["wiki"]["status"] == "active")
    historic_count = total_circuits - active_count
    total_gps = sum(len(e["races"]) for e in entries)

    entries_sorted = sorted(
        entries,
        key=lambda e: (0 if e["wiki"]["status"] == "active" else 1, -len(e["races"]), e["circuit"]["circuitName"]),
    )

    cards_html = []
    for e in entries_sorted:
        c = e["circuit"]
        w = e["wiki"]
        t = e["tech"]
        races = e["races"]
        cid = c["circuitId"]
        slug = circuit_slug(cid)
        name = c["circuitName"]
        loc = c["Location"]
        country = loc.get("country") or ""
        locality = loc.get("locality") or ""
        flag = COUNTRY_FLAG.get(country, "🏁")
        gp_cnt = len(races)
        years = [r["year"] for r in races]
        first_yr = min(years) if years else w["opened"]
        last_yr = max(years) if years else w["opened"]
        span = f"{first_yr}–{last_yr}" if first_yr != last_yr else str(first_yr)

        dw = Counter()
        for r in races:
            for dr in [x.strip() for x in r["winner"].split("/")]:
                dw[dr] += 1
        top_drv, top_cnt = dw.most_common(1)[0] if dw else ("2026 Debut", 0)
        top_str = f"🏆 {top_drv} ({top_cnt})" if top_cnt > 0 else "🆕 2026 Debut"

        has_replay = len(e["sessions"]) > 0
        mini_svg = ""
        for s in e["sessions"]:
            if os.path.exists(s["track_file"]):
                mini_svg = build_mini_svg(s["track_file"])
                if mini_svg:
                    break

        st = w["status"]
        badge = '<span class="pill active">ACTIVE</span>' if st == "active" else '<span class="pill historic">HISTORIC</span>'
        replay_pill = '<span class="pill replay">📡 3D+GPS</span>' if has_replay else '<span class="pill map3d">🌐 3D</span>'
        search_blob = f"{name} {locality} {country} {w['continent']} {top_drv} {st}".lower()

        cards_html.append(
            f'<a class="c-card" href="{BASE_URL}/circuits/{slug}/" '
            f'data-status="{st}" data-continent="{html.escape(w["continent"])}" '
            f'data-gps="{gp_cnt}" data-len="{w["length_km"]}" data-elev="{t["elev_change_m"]}" '
            f'data-trap="{t["speed_trap_kph"]}" data-last="{last_yr}" '
            f'data-name="{html.escape(name.lower())}" data-search="{html.escape(search_blob)}">'
            f'<div class="c-top"><div class="c-badges">{badge}{replay_pill}</div>{mini_svg}</div>'
            f'<div class="c-name">{flag} {html.escape(name)}</div>'
            f'<div class="c-loc">{html.escape(locality)}, {html.escape(country)}</div>'
            f'<div class="c-meta"><span><b>{gp_cnt}</b> GPs ({span})</span><span>{w["length_km"]:.2f} km · Δ{t["elev_change_m"]:.0f}m</span></div>'
            f'<div class="c-win"><span>{html.escape(top_str)}</span><span class="trap-tag">⚡ {t["speed_trap_kph"]} km/h</span></div>'
            f"</a>"
        )

    most_gps_c = max(entries, key=lambda e: len(e["races"]))
    longest_c = max(entries, key=lambda e: e["wiki"]["length_km"])
    shortest_c = min(entries, key=lambda e: e["wiki"]["length_km"])
    highest_elev_c = max(entries, key=lambda e: e["tech"]["elev_change_m"])

    title = f"Formula 1 Circuits Wiki · All {total_circuits} Active & Historic F1 Tracks (3D Elevation Maps & 1950–2026 Winners)"
    desc = (
        f"Complete technical encyclopedia of all {total_circuits} Formula 1 World Championship circuits "
        f"({active_count} active 2027 tracks & {historic_count} historic venues) with interactive 3D rotatable elevation maps, "
        f"sectors, mini-sectors, speed traps, layout changes, and {total_gps}+ winners."
    )

    ld_list = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Formula 1 Circuits Wiki (1950–2026)",
        "url": f"{BASE_URL}/circuits/",
        "description": desc,
    }

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/circuits/">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/circuits/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps(ld_list, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
    {SHARED_NAV_CSS}
    h1{{margin:0 0 8px;font-size:30px}}
    h2{{font-size:18px;margin:30px 0 12px;border-left:3px solid var(--f1-red);padding-left:10px}}
    .lead{{color:var(--text-soft);max-width:900px;margin:0 0 18px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:16px 0 22px}}
    .kpi{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 15px}}
    .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.6px}}
    .kpi .v{{font-size:24px;font-weight:900;margin-top:3px}}
    .filters{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px;margin-bottom:18px;display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .filters input,.filters select{{background:var(--bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:8px 11px;font-size:13px}}
    .filters input{{flex:1 1 220px;min-width:190px}}
    .f-group{{display:flex;flex-wrap:wrap;gap:6px}}
    .f-btn{{background:var(--surface-hi);color:var(--text-soft);border:1px solid var(--border-hi);border-radius:6px;padding:7px 11px;font-size:12px;font-weight:700;cursor:pointer}}
    .f-btn:hover{{border-color:var(--f1-red);color:#fff}}
    .f-btn.on{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .count-bar{{font-size:12.5px;color:var(--muted);margin:0 0 12px;font-family:ui-monospace,monospace}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(275px,1fr));gap:12px}}
    .c-card{{display:flex;flex-direction:column;background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px;color:#fff;text-decoration:none;transition:border-color .15s,transform .12s}}
    .c-card:hover{{border-color:var(--f1-red);transform:translateY(-2px);text-decoration:none}}
    .c-top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;min-height:26px;margin-bottom:8px}}
    .c-badges{{display:flex;flex-wrap:wrap;gap:5px}}
    .pill{{font-size:10px;font-weight:800;padding:2px 7px;border-radius:4px;font-family:ui-monospace,monospace;letter-spacing:.5px}}
    .pill.active{{background:rgba(0,210,106,.15);color:var(--green);border:1px solid rgba(0,210,106,.35)}}
    .pill.historic{{background:rgba(255,214,0,.12);color:var(--yellow);border:1px solid rgba(255,214,0,.3)}}
    .pill.replay{{background:rgba(0,210,190,.12);color:var(--cyan);border:1px solid rgba(0,210,190,.3)}}
    .pill.map3d{{background:rgba(154,154,176,.14);color:var(--text-soft);border:1px solid rgba(154,154,176,.3)}}
    .mini-track{{width:64px;height:40px;flex-shrink:0;opacity:.9}}
    .c-name{{font-size:15.5px;font-weight:800;line-height:1.25}}
    .c-loc{{font-size:12.5px;color:var(--muted);margin-top:3px}}
    .c-meta{{display:flex;justify-content:space-between;gap:8px;margin-top:10px;padding-top:9px;border-top:1px solid var(--border);font-size:11.5px;color:var(--text-soft);font-family:ui-monospace,monospace}}
    .c-win{{display:flex;justify-content:space-between;align-items:center;font-size:12px;color:var(--cyan);margin-top:6px;font-weight:600}}
    .trap-tag{{color:var(--orange);font-family:ui-monospace,monospace;font-size:11px}}
    .super-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}}
    .super-card{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:13px 15px}}
    .super-card .k{{font-size:11px;color:var(--muted);text-transform:uppercase}}
    .super-card .v{{font-size:17px;font-weight:800;margin:4px 0 2px}}
    .super-card .s{{font-size:12px;color:var(--muted)}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {nav_bar("circuits")}
  <h1>🗺️ Formula 1 Circuits Wiki (1950–2026)</h1>
  <p class="lead">The complete technical encyclopedia of every Formula 1 World Championship circuit — all <strong>{active_count} active 2027 calendar tracks</strong> and <strong>{historic_count} historic / off-calendar venues</strong>. Every circuit page features an <strong>interactive 3D rotatable elevation map</strong>, FIA sectors &amp; mini-sectors, speed traps, technical engineering specs, layout evolution timelines, and full 1950–2026 winners.</p>

  <section class="kpis">
    <div class="kpi"><div class="k">Total F1 Circuits</div><div class="v">{total_circuits}</div></div>
    <div class="kpi"><div class="k">Active (2027 Calendar)</div><div class="v" style="color:var(--green)">{active_count}</div></div>
    <div class="kpi"><div class="k">Historic / Off-Calendar</div><div class="v" style="color:var(--yellow)">{historic_count}</div></div>
    <div class="kpi"><div class="k">Championship GPs</div><div class="v" style="color:var(--f1-red)">{total_gps:,}</div></div>
  </section>

  <section class="filters" aria-label="Filter circuits">
    <input type="search" id="q" placeholder="Search circuit, country, city, or top winner (e.g. Spa, Monza, Senna, Japan)..." autocomplete="off">
    <div class="f-group" id="status-btns">
      <button class="f-btn on" data-st="all">All ({total_circuits})</button>
      <button class="f-btn" data-st="active">🟢 Active ({active_count})</button>
      <button class="f-btn" data-st="historic">🏛 Historic ({historic_count})</button>
    </div>
    <select id="sel-cont" aria-label="Filter by continent">
      <option value="all">All Continents</option>
      <option value="Europe">Europe</option>
      <option value="Asia">Asia</option>
      <option value="North America">North America</option>
      <option value="South America">South America</option>
      <option value="Middle East">Middle East</option>
      <option value="Oceania">Oceania</option>
      <option value="Africa">Africa</option>
    </select>
    <select id="sel-sort" aria-label="Sort circuits">
      <option value="active_gps">Sort: Active First, Most GPs</option>
      <option value="gps">Sort: Most GPs Hosted</option>
      <option value="elev">Sort: Biggest Elevation Change (Δm)</option>
      <option value="trap">Sort: Highest Speed Trap (km/h)</option>
      <option value="recent">Sort: Most Recent GP</option>
      <option value="len_desc">Sort: Longest Track</option>
      <option value="len_asc">Sort: Shortest Track</option>
      <option value="az">Sort: A → Z</option>
    </select>
  </section>

  <div class="count-bar" id="count-bar">Showing {total_circuits} of {total_circuits} Formula 1 circuits</div>
  <div class="grid" id="grid">{"".join(cards_html)}</div>

  <h2>📊 All-Time Formula 1 Circuit Superlatives</h2>
  <div class="super-grid">
    <div class="super-card">
      <div class="k">Most Championship GPs Hosted</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(most_gps_c['circuit']['circuitId'])}/">{html.escape(most_gps_c['circuit']['circuitName'])}</a></div>
      <div class="s">{len(most_gps_c['races'])} Grands Prix (1950–2026)</div>
    </div>
    <div class="super-card">
      <div class="k">Longest Circuit Ever</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(longest_c['circuit']['circuitId'])}/">{html.escape(longest_c['circuit']['circuitName'])}</a></div>
      <div class="s">{longest_c['wiki']['length_km']:.3f} km per lap</div>
    </div>
    <div class="super-card">
      <div class="k">Biggest Elevation Change</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(highest_elev_c['circuit']['circuitId'])}/">{html.escape(highest_elev_c['circuit']['circuitName'])}</a></div>
      <div class="s">Δ {highest_elev_c['tech']['elev_change_m']:.1f} m (Active max: Spa 102.2 m)</div>
    </div>
    <div class="super-card">
      <div class="k">Fastest Speed Trap</div>
      <div class="v"><a href="{BASE_URL}/circuits/monza/">Autodromo Nazionale di Monza</a></div>
      <div class="s">356 km/h peak · 257 km/h race average</div>
    </div>
    <div class="super-card">
      <div class="k">Shortest Circuit Ever</div>
      <div class="v"><a href="{BASE_URL}/circuits/{circuit_slug(shortest_c['circuit']['circuitId'])}/">{html.escape(shortest_c['circuit']['circuitName'])}</a></div>
      <div class="s">{shortest_c['wiki']['length_km']:.3f} km ({shortest_c['circuit']['Location']['country']})</div>
    </div>
    <div class="super-card">
      <div class="k">Highest Altitude Circuit</div>
      <div class="v"><a href="{BASE_URL}/circuits/rodriguez/">Autódromo Hermanos Rodríguez</a></div>
      <div class="s">2,285 meters above sea level (~25% thinner air)</div>
    </div>
  </div>

  <footer>
    <span>F1 Battle Radar · Complete F1 Circuits Encyclopedia (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/">Live Telemetry</a> · <a href="{BASE_URL}/races/">Races (1950–2026)</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a></span>
  </footer>
</div>
<script>
(function(){{
  const grid = document.getElementById('grid');
  const cards = Array.from(grid.children);
  const qEl = document.getElementById('q');
  const contEl = document.getElementById('sel-cont');
  const sortEl = document.getElementById('sel-sort');
  const countEl = document.getElementById('count-bar');
  const stBtns = Array.from(document.querySelectorAll('#status-btns .f-btn'));
  let activeSt = 'all';

  function apply() {{
    const q = qEl.value.trim().toLowerCase();
    const cont = contEl.value;
    const sort = sortEl.value;
    const visible = [];
    for (const c of cards) {{
      const okSt = activeSt === 'all' || c.dataset.status === activeSt;
      const okCont = cont === 'all' || c.dataset.continent === cont;
      const okQ = !q || c.dataset.search.includes(q);
      const show = okSt && okCont && okQ;
      c.style.display = show ? '' : 'none';
      if (show) visible.push(c);
    }}
    const cmp = {{
      active_gps: (a,b) => (a.dataset.status === b.dataset.status ? Number(b.dataset.gps) - Number(a.dataset.gps) : (a.dataset.status === 'active' ? -1 : 1)),
      gps: (a,b) => Number(b.dataset.gps) - Number(a.dataset.gps),
      elev: (a,b) => Number(b.dataset.elev) - Number(a.dataset.elev),
      trap: (a,b) => Number(b.dataset.trap) - Number(a.dataset.trap),
      recent: (a,b) => Number(b.dataset.last) - Number(a.dataset.last) || Number(b.dataset.gps) - Number(a.dataset.gps),
      len_desc: (a,b) => Number(b.dataset.len) - Number(a.dataset.len),
      len_asc: (a,b) => Number(a.dataset.len) - Number(b.dataset.len),
      az: (a,b) => a.dataset.name.localeCompare(b.dataset.name),
    }}[sort];
    visible.sort(cmp);
    for (const c of visible) grid.appendChild(c);
    countEl.textContent = `Showing ${{visible.length}} of ${{cards.length}} Formula 1 circuits`;
  }}

  stBtns.forEach(btn => btn.addEventListener('click', () => {{
    stBtns.forEach(b => b.classList.remove('on'));
    btn.classList.add('on');
    activeSt = btn.dataset.st;
    apply();
  }}));
  qEl.addEventListener('input', apply);
  contEl.addEventListener('change', apply);
  sortEl.addEventListener('change', apply);
}})();
</script>
{CF_BEACON}
</body>
</html>
"""


def main():
    if not os.path.exists(RAW_PATH):
        raise SystemExit(f"Missing {RAW_PATH}. Run scripts/fetch_circuits_data.py first.")

    raw = json.load(open(RAW_PATH, encoding="utf-8"))
    drv_map, con_map = load_f1db_name_maps()
    wiki_map = {**ACTIVE_AND_MODERN, **HISTORIC_CLASSIC}
    all_sessions = load_replay_sessions()

    entries = []
    for c in raw["circuits"]:
        cid = c["circuitId"]
        if cid not in wiki_map:
            raise SystemExit(f"Missing encyclopedia entry for circuitId={cid}")
        w = wiki_map[cid]
        t = get_circuit_tech(cid, w)
        races = raw["races_by_circuit"].get(cid, [])
        sessions = match_sessions_for_circuit(cid, all_sessions)
        entries.append({"circuit": c, "wiki": w, "tech": t, "races": races, "sessions": sessions})

    os.makedirs("docs/circuits", exist_ok=True)
    with open("docs/circuits/index.html", "w", encoding="utf-8") as out:
        out.write(render_directory_page(entries))

    sitemap_entries = [f"{BASE_URL}/circuits/"]
    for e in entries:
        c, w, t = e["circuit"], e["wiki"], e["tech"]
        cid = c["circuitId"]
        slug = circuit_slug(cid)

        same_country = [
            x["circuit"] for x in entries
            if x["circuit"]["circuitId"] != cid
            and x["circuit"]["Location"]["country"] == c["Location"]["country"]
        ]
        same_cont = [
            x["circuit"] for x in entries
            if x["circuit"]["circuitId"] != cid
            and x["wiki"]["continent"] == w["continent"]
            and x["circuit"] not in same_country
        ]
        same_cont.sort(key=lambda x: (0 if wiki_map[x["circuitId"]]["status"] == "active" else 1, -len(raw["races_by_circuit"].get(x["circuitId"], []))))
        related = (same_country + same_cont)[:12]

        out_dir = os.path.join("docs", "circuits", slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as out:
            out.write(render_circuit_page(c, w, t, e["races"], e["sessions"], related, drv_map, con_map))
        sitemap_entries.append(f"{BASE_URL}/circuits/{slug}/")

    with open("data/circuits_sitemap_urls.json", "w", encoding="utf-8") as out:
        json.dump(sitemap_entries, out, indent=2)

    print(f"Generated docs/circuits/index.html and {len(entries)} 3D+Technical circuit wiki pages.")


if __name__ == "__main__":
    main()
