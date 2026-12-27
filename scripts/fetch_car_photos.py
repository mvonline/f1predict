#!/usr/bin/env python3
"""Fetch real Formula 1 car photos for all 1,153 F1DB chassis (1950-2026) via the
English Wikipedia batch pageimages API (with smart title aliases for modern teams)
and cache verified thumbnail URLs into data/chassis_photos.json.
"""
import json
import os
import time
import urllib.parse
import urllib.request

UA = "f1predict-wiki/1.0 (https://f1predict.vafa.one)"
F1DB = "data/f1db"


def api_get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def candidate_titles(ch: dict) -> list:
    cid = ch["constructorId"]
    name = ch["name"]
    full = ch["fullName"]
    cands = [full]
    if cid == "red-bull":
        cands.append(f"Red Bull Racing {name}")
    elif cid == "mercedes":
        short = name[3:] if name.startswith("F1 ") else name
        cands.append(f"Mercedes F1 {short}")
        cands.append(f"Mercedes-AMG F1 {short}")
        cands.append(f"Mercedes-AMG F1 {short} EQ Performance")
        cands.append(f"Mercedes-AMG F1 {short} E Performance")
        cands.append(f"Mercedes AMG F1 {short}")
        cands.append(f"Mercedes-AMG {short}")
        cands.append(f"Mercedes {short}")
        if "EQ Power+" in full:
            cands.append(full.replace("Mercedes ", "Mercedes AMG "))
            cands.append(full.replace("Mercedes ", "Mercedes-AMG "))
    elif cid == "mclaren":
        cands.append(f"McLaren {name}")
    elif cid == "ferrari":
        cands.append(f"Ferrari {name}")
    elif cid == "aston-martin":
        cands.append(f"Aston Martin {name}")
    elif cid == "alpine":
        cands.append(f"Alpine {name}")
    elif cid == "haas":
        cands.append(f"Haas {name}")
    elif cid == "racing-bulls":
        cands.append(f"RB {name}")
        cands.append(f"Racing Bulls {name}")
    elif cid == "alphatauri":
        cands.append(f"AlphaTauri {name}")
    elif cid == "toro-rosso":
        cands.append(f"Toro Rosso {name}")
    elif cid == "alfa-romeo":
        cands.append(f"Alfa Romeo {name}")
        cands.append(f"Alfa Romeo Racing {name}")
    elif cid == "sauber":
        cands.append(f"Sauber {name}")
        cands.append(f"Kick Sauber {name}")
    elif cid == "force-india":
        cands.append(f"Force India {name}")
    elif cid == "racing-point":
        cands.append(f"Racing Point {name}")
    elif cid == "bmw-sauber":
        cands.append(f"BMW Sauber {name}")
    elif cid == "williams":
        cands.append(f"Williams {name}")
    elif cid == "lotus":
        cands.append(f"Lotus {name}")
    elif cid == "brawn":
        cands.append(f"Brawn {name}")
    elif cid == "lotus-racing":
        cands.append(f"{full} (Formula One car)")
    elif cid == "minardi":
        cands.append(f"{full}B")
    # B-spec / C-spec fallback (e.g. Force India VJM08B -> Force India VJM08)
    if len(full) > 3 and full[-1] in ("B", "C") and full[-2].isdigit():
        cands.append(full[:-1])
    return list(dict.fromkeys(cands))


def batch_query(titles: list) -> dict:
    """Query en.wikipedia pageimages in batches of 45 titles. Returns {queried_title: thumb_url}."""
    out = {}
    unique = list(dict.fromkeys(titles))
    for i in range(0, len(unique), 45):
        batch = "|".join(unique[i:i+45])
        url = (
            "https://en.wikipedia.org/w/api.php?action=query&format=json&redirects=1"
            "&prop=pageimages&piprop=thumbnail&pithumbsize=440&titles=" + urllib.parse.quote(batch)
        )
        try:
            data = api_get(url)
        except Exception as e:
            print("  batch err:", e)
            time.sleep(1.0)
            continue
        q = data.get("query") or {}
        norm = {n["to"]: n["from"] for n in q.get("normalized", [])}
        redir = {}
        for r in q.get("redirects", []):
            redir.setdefault(r["to"], []).append(r["from"])
        for p in (q.get("pages") or {}).values():
            thumb = (p.get("thumbnail") or {}).get("source")
            if not thumb:
                continue
            # Filter out generic flags/icons/logos if any snuck in
            low = thumb.lower()
            if any(bad in low for bad in ("flag_of_", "commons-logo", "question_book", "ambox")):
                continue
            t = p.get("title", "")
            out[t] = thumb
            if t in norm:
                out[norm[t]] = thumb
            for src in redir.get(t, []):
                out[src] = thumb
                if src in norm:
                    out[norm[src]] = thumb
        time.sleep(0.12)
    return out


def main():
    os.makedirs("data", exist_ok=True)
    chassis = json.load(open(f"{F1DB}/f1db-chassis.json", encoding="utf-8"))
    photos = json.load(open("data/chassis_photos.json", encoding="utf-8")) if os.path.exists("data/chassis_photos.json") else {}

    missing = [c for c in chassis if c["id"] not in photos]
    if not missing:
        print(f"All {len(chassis)} chassis already cached in data/chassis_photos.json!")
        return

    # Pass 1: primary fullName for missing chassis
    primary_titles = [c["fullName"] for c in missing]
    print(f"Pass 1: querying {len(primary_titles)} primary chassis titles...")
    hits = batch_query(primary_titles)

    # Pass 2: alias titles for any chassis still not matched
    alias_titles = []
    for c in missing:
        if c["fullName"] not in hits:
            for alt in candidate_titles(c)[1:]:
                alias_titles.append(alt)
    if alias_titles:
        print(f"Pass 2: querying {len(alias_titles)} alias titles for remaining chassis...")
        hits.update(batch_query(alias_titles))

    for c in missing:
        for cand in candidate_titles(c):
            if cand in hits:
                photos[c["id"]] = hits[cand]
                break

    with open("data/chassis_photos.json", "w", encoding="utf-8") as out:
        json.dump(photos, out, indent=2)
    print(f"Saved data/chassis_photos.json: {len(photos)}/{len(chassis)} real F1 car photos resolved!")


if __name__ == "__main__":
    main()
