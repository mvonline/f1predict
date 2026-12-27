#!/usr/bin/env python3
"""Post-Race Full Site Auto-Update Pipeline for F1 Battle Radar (f1predict.vafa.one).

Run after any Formula 1 Grand Prix finishes:
    python3 scripts/update_after_race.py                # fetch latest data & rebuild all pages
    python3 scripts/update_after_race.py --push         # fetch, rebuild, commit & push to origin/main
    python3 scripts/update_after_race.py --skip-fetch   # rebuild all pages using local data/f1db/

What this script updates automatically:
  1. Downloads latest official F1DB JSON release (race results, Q1/Q2/Q3 qualifying, sprint qualifying,
     fastest laps, drivers, constructors, chassis, engines, standings, circuits).
  2. Fetches any new F1 car photos for newly introduced chassis (incremental Wikipedia batch query).
  3. Refreshes Jolpica circuits & winners cache if missing or --refresh-circuits is passed.
  4. Rebuilds ALL pages & stats in dependency order:
       - Drivers Wiki (921+ drivers, career & race-by-race tables)
       - Constructors Wiki (187+ teams, logos, real car photos, drivers)
       - 3D Circuits Wiki (78 active & historic circuits, winners, records)
       - Grand Prix Pages (1,172+ GPs with Classification, Q1/Q2/Q3, SQ1/SQ2/SQ3, Fastest Laps, DNFs)
       - 2027 Calendar & .ics feed
       - 10 Interactive F1 Games dataset
       - Races Archive, Season Pages, GP Reports, sitemap.xml & robots.txt
  5. Syncs web/ frontend assets -> docs/ and optionally commits & pushes to GitHub Pages.
"""
import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F1DB_DIR = os.path.join(REPO_ROOT, "data", "f1db")
TAG_FILE = os.path.join(F1DB_DIR, ".release_tag")
UA = "f1predict-updater/1.0 (https://f1predict.vafa.one)"


def run_step(label: str, cmd: list[str]) -> None:
    print(f"\n==> {label}", flush=True)
    res = subprocess.run(cmd, cwd=REPO_ROOT)
    if res.returncode != 0:
        raise RuntimeError(f"Step failed ({res.returncode}): {' '.join(cmd)}")


def fetch_latest_f1db(force: bool = False) -> str:
    os.makedirs(F1DB_DIR, exist_ok=True)
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(
        "https://api.github.com/repos/f1db/f1db/releases/latest",
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        rel = json.loads(resp.read().decode("utf-8"))

    tag = rel.get("tag_name") or "unknown"
    prev_tag = open(TAG_FILE, encoding="utf-8").read().strip() if os.path.exists(TAG_FILE) else ""
    if not force and prev_tag == tag and os.path.exists(os.path.join(F1DB_DIR, "f1db-races.json")):
        print(f"F1DB already up to date ({tag}). Skipping download.")
        return tag

    asset_url = ""
    for a in rel.get("assets") or []:
        if a.get("name") == "f1db-json-splitted.zip":
            asset_url = a.get("browser_download_url") or ""
            break
    if not asset_url:
        raise RuntimeError(f"Could not find f1db-json-splitted.zip in release {tag}")

    print(f"Downloading F1DB {tag} from {asset_url} ...", flush=True)
    dl_req = urllib.request.Request(asset_url, headers={"User-Agent": UA})
    with urllib.request.urlopen(dl_req, timeout=120) as resp:
        blob = resp.read()

    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        zf.extractall(F1DB_DIR)

    with open(TAG_FILE, "w", encoding="utf-8") as f:
        f.write(tag + "\n")
    print(f"Extracted F1DB {tag} into {F1DB_DIR} ({len(blob) / (1024 * 1024):.1f} MB).")
    return tag


def sync_web_to_docs() -> None:
    for fname in ("site-theme.css", "table-tools.js", "global-search.js", "car-animation.js"):
        src = os.path.join(REPO_ROOT, "web", fname)
        dst = os.path.join(REPO_ROOT, "docs", fname)
        if os.path.exists(src):
            shutil.copy2(src, dst)
    print("Synced web/ shared assets -> docs/")


def git_commit_and_push(tag: str) -> None:
    # Stage only site outputs (never untracked root junk or data/)
    run_step("Stage updated site files", ["git", "add", "docs/", "web/"])
    diff = subprocess.run(
        ["git", "diff", "--cached", "--quiet"],
        cwd=REPO_ROOT,
    )
    if diff.returncode == 0:
        print("No site changes detected; nothing to commit.")
        return
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    msg = f"chore: post-race auto-update ({tag} · {stamp})"
    run_step("Commit updates", ["git", "commit", "-m", msg])
    run_step("Push to origin/main", ["git", "push", "origin", "main"])


def main() -> None:
    ap = argparse.ArgumentParser(description="Post-race F1 Battle Radar data fetch & full site rebuild")
    ap.add_argument("--skip-fetch", action="store_true", help="Skip downloading F1DB release & Wikipedia car photos")
    ap.add_argument("--force-download", action="store_true", help="Force re-download of latest F1DB release")
    ap.add_argument("--refresh-circuits", action="store_true", help="Also refresh data/circuits_raw.json from Jolpica")
    ap.add_argument("--reconcile-demos", action="store_true", help="Also reconcile telemetry demo bundles against F1DB")
    ap.add_argument("--push", action="store_true", help="Commit and push updated docs/ to origin/main")
    args = ap.parse_args()

    py = sys.executable
    tag = "local"

    if not args.skip_fetch:
        tag = fetch_latest_f1db(force=args.force_download)
        if args.refresh_circuits or not os.path.exists(os.path.join(REPO_ROOT, "data", "circuits_raw.json")):
            run_step("Refresh Jolpica circuits & winners cache", [py, "scripts/fetch_circuits_data.py"])
        run_step("Fetch real photos for any new F1 chassis", [py, "scripts/fetch_car_photos.py"])
    else:
        if os.path.exists(TAG_FILE):
            tag = open(TAG_FILE, encoding="utf-8").read().strip()

    if args.reconcile_demos:
        run_step("Reconcile telemetry demo JSONs against official F1DB results", [py, "scripts/reconcile_all_demos.py"])

    sync_web_to_docs()

    builders = [
        ("Build Live Telemetry Radar (/telemetry/)", "scripts/build_telemetry.py"),
        ("Build F1 Super-Platform Hub Homepage (/)", "scripts/build_home.py"),
        ("Build Drivers Wiki (921+ drivers)", "scripts/build_drivers.py"),
        ("Build Constructors Wiki (187+ teams, logos & car photos)", "scripts/build_constructors.py"),
        ("Build 3D Circuits Wiki (78 circuits)", "scripts/build_circuits.py"),
        ("Build GP Race Pages (Classification + Q1/Q2/Q3 + SQ1/SQ2/SQ3 + FL)", "scripts/build_gp_pages.py"),
        ("Build 2027 Calendar & .ics", "scripts/build_calendar.py"),
        ("Build 20 Interactive F1 Paddock Games", "scripts/build_games.py"),
        ("Build Head-to-Head Driver & Team Comparator", "scripts/build_compare.py"),
        ("Build Championship Standings Hub (1950-2026)", "scripts/build_standings.py"),
        ("Build All-Time Records & Championship Chart Race", "scripts/build_records.py"),
        ("Build F1 Engineering & Strategy Knowledge Hub", "scripts/build_glossary.py"),
        ("Build 2027 F1 Race Weekend Predictor", "scripts/build_predict.py"),
        ("Build F1 'What-If' Points Simulator", "scripts/build_simulator.py"),
        ("Build F1 Nations Atlas", "scripts/build_atlas.py"),
        ("Build Pit Wall Strategy Calculator", "scripts/build_strategy.py"),
        ("Build Six Degrees of F1 (Teammate Chain)", "scripts/build_chain.py"),
        ("Build F1 Speed Evolution (1950-2026)", "scripts/build_evolution.py"),
        ("Build F1 Tier List Maker", "scripts/build_tierlist.py"),
        ("Build Global Search Index (Ctrl+K)", "scripts/build_search_index.py"),
        ("Build Races Archive, Seasons, GP Reports & sitemap.xml", "scripts/build_seo.py"),
    ]
    for label, script in builders:
        run_step(label, [py, script])

    print(f"\nAll F1 Battle Radar pages rebuilt successfully (F1DB: {tag})!")
    if args.push:
        git_commit_and_push(tag)


if __name__ == "__main__":
    main()
