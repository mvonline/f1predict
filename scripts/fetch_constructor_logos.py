#!/usr/bin/env python3
"""Fetch real F1 constructor logos (current + historical era logos) via Wikipedia
and Wikimedia Commons APIs, verifying every image URL and caching to data/constructor_logos.json.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

UA = "f1predict-wiki/1.0 (https://f1predict.vafa.one)"

# Map F1DB constructorId -> English Wikipedia article title(s)
WIKI_PAGES = {
    "ferrari": "Scuderia Ferrari",
    "mclaren": "McLaren",
    "mercedes": "Mercedes-Benz in Formula One",
    "red-bull": "Red Bull Racing",
    "williams": "Williams Racing",
    "aston-martin": "Aston Martin in Formula One",
    "alpine": "Alpine F1 Team",
    "haas": "Haas F1 Team",
    "racing-bulls": "Racing Bulls",
    "audi": "Audi in Formula One",
    "cadillac": "Cadillac Formula 1 Team",
    "sauber": "Sauber Motorsport",
    "lotus": "Team Lotus",
    "lotus-f1": "Lotus F1",
    "brabham": "Brabham",
    "renault": "Renault in Formula One",
    "benetton": "Benetton Formula",
    "tyrrell": "Tyrrell Racing",
    "brawn": "Brawn GP",
    "cooper": "Cooper Car Company",
    "brm": "British Racing Motors",
    "jordan": "Jordan Grand Prix",
    "toro-rosso": "Scuderia Toro Rosso",
    "alphatauri": "Scuderia AlphaTauri",
    "alfa-romeo": "Alfa Romeo in Formula One",
    "maserati": "Maserati in motorsport",
    "vanwall": "Vanwall",
    "matra": "Matra",
    "force-india": "Force India",
    "racing-point": "Racing Point F1 Team",
    "bmw-sauber": "BMW Sauber",
    "honda": "Honda in Formula One",
    "toyota": "Toyota Racing",
    "ligier": "Équipe Ligier",
    "minardi": "Minardi",
    "arrows": "Arrows Grand Prix International",
    "bar": "British American Racing",
    "jaguar": "Jaguar Racing",
    "stewart": "Stewart Grand Prix",
    "prost": "Prost Grand Prix",
    "march": "March Engineering",
    "shadow": "Shadow Racing Cars",
    "wolf": "Walter Wolf Racing",
    "hesketh": "Hesketh Racing",
    "marussia": "Marussia F1",
    "caterham": "Caterham F1",
    "hrt": "HRT Formula 1 Team",
    "virgin": "Virgin Racing",
    "super-aguri": "Super Aguri F1",
    "spyker": "Spyker F1",
    "midland": "Midland F1 Racing",
    "manor": "Manor Racing",
    "toleman": "Toleman",
    "larrousse": "Larrousse",
    "footwork": "Footwork Arrows",
    "dallara": "Dallara",
    "lola": "Lola Cars",
    "porsche": "Porsche in Formula One",
    "surtees": "Surtees",
    "penske": "Team Penske",
    "fittipaldi": "Fittipaldi Automotive",
    "ensign": "Ensign Racing",
    "ats": "ATS (wheels)",
    "osella": "Osella",
    "zakspeed": "Zakspeed",
    "coloni": "Scuderia Coloni",
    "onyx": "Onyx Grand Prix",
    "leyton-house": "Leyton House Racing",
    "pacific": "Pacific Racing",
    "simtek": "Simtek",
    "forti": "Forti",
}


def api_get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def extract_infobox_logo(wikitext: str) -> list:
    """Extract logo filename(s) from Wikipedia infobox wikitext."""
    hits = []
    for pat in [
        r"\|\s*logo\s*=\s*(?:\[\[)?(?:File:|Image:)?([^|\n\]\}]+?\.(?:svg|png|jpg|jpeg))",
        r"\|\s*image\s*=\s*(?:\[\[)?(?:File:|Image:)?([^|\n\]\}]+?(?:logo|emblem|badge|crest)[^|\n\]\}]+?\.(?:svg|png|jpg|jpeg))",
    ]:
        for m in re.finditer(pat, wikitext, re.IGNORECASE):
            fn = m.group(1).strip()
            if fn and fn not in hits:
                hits.append(fn)
    return hits


def resolve_file_urls(filenames: list, wiki_host: str = "en.wikipedia.org") -> dict:
    """Resolve File:<name> -> thumburl/url on given Wikipedia host (falls back to Commons automatically)."""
    out = {}
    unique = list(dict.fromkeys(filenames))
    for i in range(0, len(unique), 35):
        batch = "|".join("File:" + fn for fn in unique[i:i+35])
        url = (
            f"https://{wiki_host}/w/api.php?action=query&format=json"
            "&prop=imageinfo&iiprop=url&iiurlwidth=240&titles=" + urllib.parse.quote(batch)
        )
        data = api_get(url)
        norm = {n["to"]: n["from"] for n in data.get("query", {}).get("normalized", [])}
        for p in data.get("query", {}).get("pages", {}).values():
            if "imageinfo" in p:
                info = p["imageinfo"][0]
                t = p["title"]
                orig = norm.get(t, t).replace("File:", "")
                clean = t.replace("File:", "")
                u = info.get("thumburl") or info.get("url")
                if u:
                    out[orig] = u
                    out[clean] = u
        time.sleep(0.15)
    return out


def search_commons_era_logos(query: str, limit: int = 8) -> list:
    url = (
        "https://commons.wikimedia.org/w/api.php?action=query&format=json"
        "&generator=search&gsrnamespace=6&gsrlimit=" + str(limit) +
        "&gsrsearch=" + urllib.parse.quote(query) +
        "&prop=imageinfo&iiprop=url&iiurlwidth=220"
    )
    try:
        data = api_get(url)
    except Exception:
        return []
    res = []
    for p in (data.get("query", {}).get("pages", {}) or {}).values():
        t = p.get("title", "")
        if not any(t.lower().endswith(ext) for ext in (".svg", ".png")):
            continue
        if "imageinfo" in p:
            u = p["imageinfo"][0].get("thumburl") or p["imageinfo"][0].get("url")
            if u:
                res.append({"file": t.replace("File:", ""), "url": u})
    return res


def main():
    os.makedirs("data", exist_ok=True)
    # 1. Fetch wikitext of all mapped Wikipedia pages in batches of 25
    titles = list(WIKI_PAGES.values())
    title_to_cids = {}
    for cid, t in WIKI_PAGES.items():
        title_to_cids.setdefault(t, []).append(cid)

    cid_logo_files = {}
    for i in range(0, len(titles), 25):
        batch = "|".join(titles[i:i+25])
        url = (
            "https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1"
            "&prop=revisions&rvprop=content&rvslots=main&rvsection=0&titles=" + urllib.parse.quote(batch)
        )
        data = api_get(url)
        redir_map = {r["to"]: r["from"] for r in data.get("query", {}).get("redirects", [])}
        for p in data.get("query", {}).get("pages", {}).values():
            t = p.get("title", "")
            orig_t = redir_map.get(t, t)
            cids = title_to_cids.get(orig_t) or title_to_cids.get(t) or []
            revs = p.get("revisions") or []
            if not revs:
                continue
            txt = revs[0].get("slots", {}).get("main", {}).get("*", "")
            fns = extract_infobox_logo(txt)
            for cid in cids:
                if fns:
                    cid_logo_files[cid] = fns[0]
        time.sleep(0.2)

    resolved = resolve_file_urls(list(cid_logo_files.values()))
    logos = {}
    for cid, fn in cid_logo_files.items():
        u = resolved.get(fn) or resolved.get(fn.replace("_", " "))
        if u:
            logos[cid] = {"main": u, "file": fn, "eras": []}

    # 2. Fetch historical era logos for major constructors from en.wikipedia & it.wikipedia (verified filenames)
    # Format: (from_yr, to_yr, filename, label, wiki_host)
    ERA_QUERIES = {
        "ferrari": [
            (1950, 1988, "Ferrari logo 1931.svg", "1950–1988 Enzo Ferrari Classic Shield", "it.wikipedia.org"),
            (1989, 2001, "Logo della Scuderia Ferrari (vecchio).svg", "1989–2001 Classic Scuderia Shield", "it.wikipedia.org"),
            (2002, 2023, "Ferrari.svg", "2002–2023 Modern Scuderia Ferrari", "it.wikipedia.org"),
            (2024, 2026, "Scuderia Ferrari HP logo 24.svg", "2024–2026 Scuderia Ferrari HP", "en.wikipedia.org"),
        ],
        "mclaren": [
            (1966, 1980, "McLaren's Speedy Kiwi 1967.svg", "1966–1980 Bruce McLaren Speedy Kiwi", "en.wikipedia.org"),
            (1981, 1996, "Mclaren logo (old).png", "1981–1996 Marlboro Era", "en.wikipedia.org"),
            (1997, 2006, "McLaren Speedmark.svg", "1997–2006 West / Speedmark Era", "en.wikipedia.org"),
            (2007, 2013, "Vodafone McLaren Mercedes Logo.svg", "2007–2013 Vodafone McLaren Mercedes", "en.wikipedia.org"),
            (2014, 2020, "McLaren 2018 logo.svg", "2014–2020 McLaren Honda / Renault", "en.wikipedia.org"),
            (2021, 2026, "Mclaren Logo 2021.svg", "2021–2026 McLaren Racing Papaya Era", "en.wikipedia.org"),
        ],
        "mercedes": [
            (1954, 1955, "Mercedes-Logo.svg", "1954–1955 Classic Silver Arrows", "en.wikipedia.org"),
            (2010, 2026, "Mercedes AMG Petronas F1 Logo.svg", "2010–2026 Mercedes-AMG Petronas", "en.wikipedia.org"),
        ],
        "red-bull": [
            (2005, 2015, "Red Bull Racing - 2005 Logo.png", "2005–2015 Red Bull Racing", "en.wikipedia.org"),
            (2016, 2025, "Red Bull Racing logo.svg", "2016–2025 Oracle Red Bull Racing", "en.wikipedia.org"),
            (2026, 2026, "Red Bull Racing Logo 2026.svg", "2026 Red Bull Ford Era", "en.wikipedia.org"),
        ],
        "williams": [
            (1977, 2013, "Logo Williams F1.png", "1977–2013 Classic Williams Grand Prix", "en.wikipedia.org"),
            (2014, 2019, "20150130002217!Williams Martini Racing logo.png", "2014–2019 Williams Martini Racing", "en.wikipedia.org"),
            (2020, 2025, "Williams Racing 2020 logo.png", "2020–2025 Williams Racing", "en.wikipedia.org"),
            (2026, 2026, "Williams F1 logo 2026.png", "2026 Atlassian Williams F1", "en.wikipedia.org"),
        ],
        "haas": [
            (2016, 2018, "Haas F1 Team logo.png", "2016–2018 Haas F1 Team", "en.wikipedia.org"),
            (2019, 2019, "Logo Rich Energy Haas F1 Team.png", "2019 Rich Energy Haas F1", "en.wikipedia.org"),
            (2020, 2020, "Haas F1 Team logo 2019.svg", "2020 Haas F1 Team", "en.wikipedia.org"),
            (2021, 2022, "Uralkali Haas F1 Team Logo.svg", "2021–2022 Haas F1 Team", "en.wikipedia.org"),
            (2023, 2025, "MoneyGram Haas F1 Team Logo.svg", "2023–2025 MoneyGram Haas F1", "en.wikipedia.org"),
            (2026, 2026, "TGR Haas F1 Team Logo (2026).svg", "2026 TGR Haas F1 Team", "en.wikipedia.org"),
        ],
        "aston-martin": [
            (1959, 1960, "Aston Martin 1935.svg", "1959–1960 David Brown Aston Martin", "en.wikipedia.org"),
            (2021, 2023, "Aston Martin AMR logo.png", "2021–2023 Aston Martin Cognizant", "en.wikipedia.org"),
            (2024, 2026, "Aston Martin Aramco 2024 logo.png", "2024–2026 Aston Martin Aramco", "en.wikipedia.org"),
        ],
        "alpine": [
            (2021, 2021, "Alpine F1 Team Logo.svg", "2021 Alpine F1 Team", "en.wikipedia.org"),
            (2022, 2026, "BWT Alpine F1 Team Logo.png", "2022–2026 BWT Alpine F1 Team", "en.wikipedia.org"),
        ],
        "alfa-romeo": [
            (1950, 2022, "Alfa Romeo logo.png", "1950–2022 Alfa Romeo Racing", "en.wikipedia.org"),
            (2023, 2023, "AlfaRomeoF1Stake.svg", "2023 Alfa Romeo F1 Team Stake", "en.wikipedia.org"),
        ],
        "renault": [
            (1977, 2011, "Logo Renault F1.png", "1977–2011 Renault F1 Team", "en.wikipedia.org"),
            (2016, 2018, "Renault Sport F1 logo as of 2016.png", "2016–2018 Renault Sport F1", "en.wikipedia.org"),
            (2019, 2020, "Renault F1 Team logo 2019.png", "2019–2020 Renault F1 Team", "en.wikipedia.org"),
        ],
        "sauber": [
            (1993, 2018, "Sauber F1 Team logo.svg", "1993–2018 Sauber F1 Team", "en.wikipedia.org"),
            (2024, 2025, "2023 Stake F1 Team Kick Sauber logo.png", "2024–2025 Stake F1 Team Kick Sauber", "en.wikipedia.org"),
        ],
    }

    by_host = {}
    for lst in ERA_QUERIES.values():
        for _, _, fn, _, host in lst:
            by_host.setdefault(host, []).append(fn)
    era_resolved = {}
    for host, fns in by_host.items():
        era_resolved.update(resolve_file_urls(fns, wiki_host=host))
    for cid, lst in ERA_QUERIES.items():
        if cid not in logos:
            logos[cid] = {"main": "", "file": "", "eras": []}
        for y0, y1, fn, lbl, _ in lst:
            u = era_resolved.get(fn) or era_resolved.get(fn.replace("_", " "))
            if u:
                logos[cid]["eras"].append({"from": y0, "to": y1, "url": u, "label": lbl})
        if not logos[cid]["main"] and logos[cid]["eras"]:
            logos[cid]["main"] = logos[cid]["eras"][-1]["url"]

    with open("data/constructor_logos.json", "w", encoding="utf-8") as out:
        json.dump(logos, out, indent=2)
    print(f"Resolved real Wikipedia/Commons logos for {len(logos)} constructors!")
    for cid in ["ferrari", "mclaren", "mercedes", "red-bull", "williams", "aston-martin", "alpine", "haas", "racing-bulls", "audi", "cadillac", "lotus", "renault", "brawn"]:
        info = logos.get(cid, {})
        print(f"  {cid:14s}: main={'YES' if info.get('main') else 'NO '} | eras={len(info.get('eras', []))}")


if __name__ == "__main__":
    main()
