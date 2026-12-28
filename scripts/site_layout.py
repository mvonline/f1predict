#!/usr/bin/env python3
"""Single-source-of-truth layout template for all F1 Battle Radar pages.
Provides the unified stylesheet link, favicon, canonical top navigation header,
footer, and analytics/table-tools scripts so every page shares one exact design system.
"""

import os as _os
import re as _re

BASE_URL = "https://f1predict.vafa.one"


def _detect_game_count() -> int:
    try:
        src = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "build_games.py"), encoding="utf-8").read()
        cnt = len(_re.findall(r'class="g-tab[^"]*"\s+data-game="', src))
        return cnt if cnt > 0 else 26
    except Exception:
        return 26


GAME_COUNT = _detect_game_count()

FAVICON_TAG = (
    "<link rel=\"icon\" type=\"image/svg+xml\" href=\"data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Crect width='32' height='32' rx='6' fill='%2312121A'/%3E"
    "%3Cpolygon points='10,6 22,6 18,26 6,26' fill='%23E10600'/%3E"
    "%3Ccircle cx='22' cy='22' r='4' fill='%2300D2BE'/%3E%3C/svg%3E\">"
)

CRITICAL_CSS = (
    "<style id=\"f1-crit\">"
    ":root{--bg:#0d0d14;--surface:#151521;--surface-hi:#1d1d2d;--input-bg:#0e0e16;--card:#151521;--card-hi:#1f1f30;"
    "--border:#27273b;--border-hi:#353552;--f1-red:#e10600;--red-soft:#ff6b66;--text:#f3f3f8;--text-soft:#d2d2e4;"
    "--muted:#9696b0;--green:#00d26a;--yellow:#ffd600;--cyan:#00d2be;--orange:#ff8700;--on-accent:#fff}"
    "html[data-theme=\"light\"]{--bg:#ebe5d8;--surface:#f5f0e5;--surface-hi:#e3dbcb;--input-bg:#faf6ed;--card:#f5f0e5;"
    "--card-hi:#ede6d7;--border:#cfc6b4;--border-hi:#bfb49d;--f1-red:#c41812;--red-soft:#b41610;--text:#1c1a16;"
    "--text-soft:#36322b;--muted:#585246;--green:#0a7f42;--yellow:#966400;--cyan:#0b7369;--orange:#c26400;--on-accent:#fff}"
    "*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,system-ui,sans-serif;line-height:1.55}"
    ".wrap{width:100%;max-width:1640px;margin:0 auto;padding:14px 20px 56px}"
    "header.site-header,header.top-nav{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:10px 14px;margin:0 0 20px;border-bottom:1.5px solid var(--border)}"
    "</style>"
)

THEME_HEAD = (
    '<meta name="robots" content="index,follow,max-image-preview:large">\n  '
    '<meta property="og:site_name" content="F1 Battle Radar">\n  '
    '<meta name="twitter:card" content="summary_large_image">\n  '
    '<script>(function(){try{if(localStorage.getItem("f1_theme")==="light"){document.documentElement.setAttribute("data-theme","light");document.documentElement.style.background="#ebe5d8";}}catch(e){}})();</script>\n  '
    f'{CRITICAL_CSS}\n  '
    '<link rel="preload" href="/site-theme.css?v=th9" as="style" onload="this.onload=null;this.rel=\'stylesheet\'">\n  '
    '<noscript><link rel="stylesheet" href="/site-theme.css?v=th9"></noscript>\n  '
    f'{FAVICON_TAG}'
)

CF_BEACON = (
    "<script defer src='/table-tools.js?v=th9'></script>"
    "<script defer src='/global-search.js?v=th9'></script>"
)

NAV_GROUPS = [
    ("LIVE", [
        (f"{BASE_URL}/telemetry/", "⚡ Telemetry", "live"),
        (f"{BASE_URL}/lab/", "🧪 Lab", "lab"),
        (f"{BASE_URL}/games/", "🎮 Games", "games"),
        (f"{BASE_URL}/predict/", "🔮 Predict", "predict"),
    ]),
    ("STATS", [
        (f"{BASE_URL}/standings/", "📊 Standings", "standings"),
        (f"{BASE_URL}/compare/", "⚔️ Compare", "compare"),
        (f"{BASE_URL}/records/", "🏆 Records", "records"),
        (f"{BASE_URL}/simulator/", "🔄 What-If", "simulator"),
        (f"{BASE_URL}/query/", "🗄️ SQL Lab", "query"),
    ]),
    ("WIKI", [
        (f"{BASE_URL}/races/", "🏁 Races", "races"),
        (f"{BASE_URL}/drivers/", "🏎️ Drivers", "drivers"),
        (f"{BASE_URL}/constructors/", "🏭 Teams", "constructors"),
        (f"{BASE_URL}/circuits/", "🗺️ Circuits", "circuits"),
        (f"{BASE_URL}/atlas/", "🌍 Atlas", "atlas"),
        (f"{BASE_URL}/on-this-day/", "📅 On This Day", "on-this-day"),
    ]),
    ("GUIDE", [
        (f"{BASE_URL}/glossary/", "🧠 Knowledge", "glossary"),
        (f"{BASE_URL}/wheel/", "🎛️ Wheel", "wheel"),
        (f"{BASE_URL}/sounds/", "🔊 Sounds", "sounds"),
        (f"{BASE_URL}/strategy/", "🛞 Strategy", "strategy"),
        (f"{BASE_URL}/calendar/", "📅 2027", "calendar"),
    ]),
]


def nav_bar(active: str = "") -> str:
    groups_html = []
    for grp_lbl, links in NAV_GROUPS:
        items = "".join(
            f'<a class="nav-link{" active" if key == active else ""}" href="{href}">{label}</a>'
            for href, label, key in links
        )
        groups_html.append(
            f'<div class="nav-group"><span class="nav-glbl">{grp_lbl}</span>{items}</div>'
        )
    return (
        f'<header class="site-header">'
        f'<a class="brand" href="{BASE_URL}/"><span class="brand-dot"></span><span>F1 BATTLE RADAR</span></a>'
        f'<nav class="nav-links" aria-label="Primary Navigation">{"".join(groups_html)}</nav>'
        f"</header>"
    )
