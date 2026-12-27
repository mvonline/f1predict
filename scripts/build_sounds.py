#!/usr/bin/env python3
"""Build the F1 Real Sound Archive & 30-Engine Acoustic Encyclopedia at docs/sounds/index.html.
100% REAL track-recorded Formula 1 audio clips (CC BY / CC BY-SA Wikimedia Commons)
including Fernando Alonso's Renault R29 V8, Renault F1 V8s, Ferrari/McLaren/Brawn/Red Bull V8s,
V10s, V12s, 1980s Turbos, Cosworth DFVs, 1950s Silver Arrows & 2021 V6 Hybrids,
plus the 30-Engine F1 Acoustic Encyclopedia.
"""
import html as H
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, THEME_HEAD, CF_BEACON, nav_bar

OUT_HTML = "docs/sounds/index.html"
REAL_SOUNDS_JSON = "data/real_f1_sounds.json"
EXTRA_SOUNDS_JSON = "data/extra_real_f1_sounds.json"

META = {
    "Ferrari F60 (2009).ogg": ("Ferrari F60", 2009, "V8", "2.4L Ferrari 056 V8 (18,000 RPM)", "Kimi Räikkönen · Felipe Massa", "ferrari", "Raw real-world recording of Ferrari's 2.4L naturally aspirated V8 screaming up the rev range."),
    "Brawn-Mercedes BGP 001 (2009).ogg": ("Brawn-Mercedes BGP 001", 2009, "V8", "2.4L Mercedes FO 108W V8", "Jenson Button (2009 WDC)", "brawn", "The fairytale 2009 World Champion car's razor-sharp Mercedes 2.4L V8 recorded live."),
    "Red Bull-Renault RB5 (2009).ogg": ("Red Bull-Renault RB5", 2009, "V8", "2.4L Renault RS27 V8", "Sebastian Vettel · Mark Webber", "red-bull", "Adrian Newey's first Red Bull race winner powered by the screaming Renault RS27 V8."),
    "McLaren-Mercedes MP4 23 (2008).ogg": ("McLaren-Mercedes MP4-23", 2008, "V8", "2.4L Mercedes FO 108V V8", "Lewis Hamilton (2008 WDC)", "mclaren", "Lewis Hamilton's 2008 World Championship-winning McLaren-Mercedes V8 recorded live."),
    "Williams-Cosworth FW32 (2010).ogg": ("Williams-Cosworth FW32", 2010, "V8", "2.4L Cosworth CA2010 V8", "Rubens Barrichello · Nico Hülkenberg", "williams", "High-revving Cosworth CA2010 2.4L V8 bark from the 2010 Formula 1 season."),
    "Williams-Renault FW18 (1996).ogg": ("Williams-Renault FW18", 1996, "V10", "3.0L Renault RS8 V10", "Damon Hill (1996 WDC) · Jacques Villeneuve", "williams", "Iconic 3.0L Renault V10 howl from the dominant 1996 World Championship Williams."),
    "Red Bull-Cosworth RB1 (2005).ogg": ("Red Bull-Cosworth RB1", 2005, "V10", "3.0L Cosworth TJ2005 V10", "David Coulthard · Christian Klien", "red-bull", "The final year of unrestricted 3.0L V10 screamers — Red Bull Racing's very first F1 car."),
    "Red-Bull-Cosworth-STR1-2006-David-Coulthard.ogg": ("Toro Rosso STR1 (V10)", 2006, "V10", "3.0L Cosworth TJ2005 V10", "David Coulthard (Demo)", "toro-rosso", "Authentic live V10 flyby and revving of the 2006 Cosworth-powered chassis."),
    "Alfa Romeo 182 (1982).ogg": ("Alfa Romeo 182", 1982, "V12", "3.0L Alfa Romeo 1260 V12", "Andrea de Cesaris · Bruno Giacomelli", "alfa-romeo", "Pure Italian 3.0L naturally aspirated V12 symphony from the 1982 Formula 1 season."),
    "Superleague Formula V12 Brands Hatch 2010.ogg": ("V12 Track Flyby — Brands Hatch", 2010, "V12", "4.2L Menard V12 (Trackside)", "Brands Hatch Circuit Flyby", "", "Real trackside recording of a screaming naturally aspirated V12 flying past at Brands Hatch."),
    "McLaren-Honda MP4 4 (1988) driven by Bruno Senna.ogg": ("McLaren-Honda MP4/4", 1988, "Turbo", "1.5L Honda RA168E V6 Turbo", "Ayrton Senna (1988 WDC) · Bruno Senna", "mclaren", "The most dominant F1 car of its era (15/16 wins) — real Honda 1.5L V6 Turbo sound driven by Bruno Senna."),
    "McLaren-Tag MP4 2C (1986).ogg": ("McLaren-TAG MP4/2C", 1986, "Turbo", "1.5L TAG-Porsche TTE PO1 V6 Turbo", "Alain Prost (1986 WDC)", "mclaren", "Alain Prost's 1986 championship-winning TAG-Porsche V6 Turbo recorded live."),
    "Beatrice Lola-Hart THL 1 (1985).ogg": ("Lola-Hart THL1", 1985, "Turbo", "1.5L Hart 415T Inline-4 Turbo", "Alan Jones", "lola", "Raw 1980s turbocharged Formula 1 boost & exhaust roar from the Hart 415T engine."),
    "Toleman-Hart TG183B (1983).ogg": ("Toleman-Hart TG183B", 1983, "Turbo", "1.5L Hart 415T Turbo", "Derek Warwick · Ayrton Senna (1984 debut)", "toleman", "Early-80s turbo whistle and visceral boost from the chassis Ayrton Senna debuted in."),
    "Benetton-Ford B192 (1992).ogg": ("Benetton-Ford B192", 1992, "V8-3.5", "3.5L Ford HB V8", "Michael Schumacher (1st GP Win)", "benetton", "The car in which Michael Schumacher won his very first Grand Prix (Spa 1992)."),
    "Benetton-Ford B188 (1988).ogg": ("Benetton-Ford B188", 1988, "V8-3.5", "3.5L Ford Cosworth DFR V8", "Alessandro Nannini · Thierry Boutsen", "benetton", "Crisp naturally aspirated 3.5L Ford V8 from the final year of the turbo era."),
    "Lotus-Cosworth 79 (1978).ogg": ("Lotus-Cosworth 79", 1978, "DFV", "3.0L Ford Cosworth DFV V8", "Mario Andretti (1978 WDC)", "lotus", "The legendary 'Black Beauty' ground-effect champion powered by the iconic Cosworth DFV."),
    "Tyrrell-Cosworth P34 (1976).ogg": ("Tyrrell-Cosworth P34 (6-Wheeler)", 1976, "DFV", "3.0L Ford Cosworth DFV V8", "Jody Scheckter · Patrick Depailler", "tyrrell", "Formula 1's famous six-wheeled GP winner with raw 1970s Cosworth DFV sound."),
    "Williams-Cosworth FW05 (1976).ogg": ("Williams-Cosworth FW05", 1976, "DFV", "3.0L Ford Cosworth DFV V8", "Jacky Ickx", "williams", "Unfiltered 1976 mechanical Cosworth DFV V8 snarl."),
    "Lotus-Cosworth 72E (1973).ogg": ("Lotus-Cosworth 72E", 1973, "DFV", "3.0L Ford Cosworth DFV V8", "Emerson Fittipaldi · Ronnie Peterson", "lotus", "One of the greatest F1 designs ever — roaring Cosworth DFV recorded live."),
    "McLaren-Cosworth M23 (1973).ogg": ("McLaren-Cosworth M23", 1973, "DFV", "3.0L Ford Cosworth DFV V8", "Emerson Fittipaldi · James Hunt", "mclaren", "The championship-winning McLaren M23 powered by the 3.0L Cosworth DFV."),
    "Tyrrell-Cosworth 002 (1971).ogg": ("Tyrrell-Cosworth 002", 1971, "DFV", "3.0L Ford Cosworth DFV V8", "François Cevert · Jackie Stewart", "tyrrell", "Classic early-1970s Cosworth DFV exhaust note from Tyrrell's title era."),
    "Matra-Cosworth MS80 (1969).ogg": ("Matra-Cosworth MS80", 1969, "DFV", "3.0L Ford Cosworth DFV V8", "Jackie Stewart (1969 WDC)", "matra", "Jackie Stewart's 1969 World Championship-winning Matra MS80 recorded live."),
    "BRM P578 (1962).ogg": ("BRM P578", 1962, "Classic", "1.5L BRM P56 V8", "Graham Hill (1962 WDC)", "brm", "Graham Hill's 1962 World Champion BRM — crisp high-revving 1.5L British V8."),
    "Lotus-BRM 24 (1962).ogg": ("Lotus-BRM 24", 1962, "Classic", "1.5L BRM V8", "Jim Clark · Trevor Taylor", "lotus", "Early-1960s 1.5-litre V8 Grand Prix sound from Team Lotus."),
    "Lotus-Climax 12 (1958).ogg": ("Lotus-Climax 12", 1958, "Classic", "2.0L Coventry Climax FPF Inline-4", "Cliff Allison · Graham Hill", "lotus", "Lotus's very first Formula 1 car — authentic 1958 Coventry Climax engine note."),
    "Vanwall (1957).ogg": ("Vanwall VW5", 1957, "Classic", "2.5L Vanwall Inline-4", "Stirling Moss · Tony Brooks", "vanwall", "The historic British Vanwall that won the first-ever Constructors' Championship."),
    "Mercedes-Benz W196 (1954).ogg": ("Mercedes-Benz W196", 1954, "Classic", "2.5L Mercedes M196 Straight-8", "Juan Manuel Fangio (1954–55 WDC)", "mercedes", "Juan Manuel Fangio's legendary Silver Arrow — real 2.5L desmodromic Straight-8 roar."),
    "F1-start-echoing-in-the-grounds-of-Goodwood-House.ogg": ("F1 Launch & Echo — Goodwood", 2009, "Track", "Trackside F1 Standing Start", "Live Trackside Recording", "", "Real trackside recording of an F1 car launching hard and echoing across Goodwood grounds."),
}

EXTRA_META = {
    "alonso_renault_r29_2009.mp3": ("Renault R29 — Fernando Alonso (Garage Rev)", 2009, "V8", "2.4L Renault RS27 V8", "Fernando Alonso (2009 Turkish GP)", "renault", "Real garage warm-up & revving of Fernando Alonso's Renault R29 2.4L RS27 V8 at Istanbul Park!"),
    "renault_r29_piquet_2009.mp3": ("Renault R29 — Pit Lane Warm-Up", 2009, "V8", "2.4L Renault RS27 V8", "Nelson Piquet Jr. · Renault F1 Team", "renault", "Authentic brassy Renault RS27 2.4L V8 pit-lane fire-up and throttle blips at the 2009 Turkish GP."),
    "renault_f1_brno_2010.mp3": ("Renault F1 V8 — Brno Track Flyby", 2010, "V8", "2.4L Renault RS27 V8", "Renault F1 Demo (World Series by Renault)", "renault", "Screaming 2.4L Renault F1 V8 flying past trackside at Brno Circuit in 2010."),
    "aus_gp_2011_v8.mp3": ("2011 Australian GP — Full V8 Grid Flyby", 2011, "V8", "2.4L V8 Pack (Blown Diffuser Era)", "Albert Park Melbourne Trackside", "", "Real trackside recording of the 2011 2.4L V8 Formula 1 pack roaring through Albert Park."),
    "ferrari_v8_fisichella_2011.mp3": ("Ferrari F60/F10 V8 — Drift & Revs", 2011, "V8", "2.4L Ferrari 056 V8", "Giancarlo Fisichella · Scuderia Ferrari", "ferrari", "Piercing Ferrari 056 2.4L V8 drifting and banging off the 18,000 RPM limiter."),
    "mclaren_mp4_23_burnout_2008.mp3": ("McLaren-Mercedes MP4-23 V8 — Burnout", 2008, "V8", "2.4L Mercedes FO 108V V8", "Chris Goodwin · Goodwood Burnout", "mclaren", "Lewis Hamilton's 2008 title-winning McLaren-Mercedes V8 doing a screaming burnout."),
    "turkish_gp_2021_v6.mp3": ("2021 Turkish GP — V6 Turbo-Hybrid Trackside", 2021, "V6", "1.6L V6 Turbo-Hybrid Pack", "Istanbul Park (2021 Season)", "", "Real trackside recording of the 2021 1.6L V6 Turbo-Hybrid cars (Honda, Mercedes, Ferrari, Renault)."),
    "turkish_gp_2021_v6_2.mp3": ("2021 Turkish GP — V6 Hybrid Corner Exit", 2021, "V6", "1.6L V6 Turbo-Hybrid Pack", "Istanbul Park Trackside #2", "", "Deep V6 Turbo-Hybrid growl and turbo spool exiting a corner at the 2021 Turkish Grand Prix."),
}

# Complete 30-Engine Formula 1 Acoustic Encyclopedia (curated reference)
ENGINE_ENCYCLOPEDIA = [
    ("Ferrari 044/1 3.0L V12", "1995", "Ferrari 412 T2", "V12", "16,000+ RPM", "The last V12 to race in Formula 1. High-pitched, metallic, and theatrical, revving past 16,000 RPM with a distinct howling harmonic.", "Alfa Romeo 182"),
    ("Ferrari 053 3.0L V10", "2004", "Ferrari F2004", "V10", "19,000 RPM", "Widely considered the acoustic peak of the V10 era. A blistering, tearing scream approaching 19,000 RPM with razor-sharp upshifts.", "Williams-Renault FW18"),
    ("Mercedes-Benz FO 110J / 110K 3.0L V10", "2000–2001", "McLaren MP4/15 & MP4-16", "V10", "18,000+ RPM", "Distinctively sharper and more dissonant than the Ferrari V10, known for its aggressive downshifts and piercing high-RPM shriek.", "Red Bull-Cosworth RB1"),
    ("BMW P83 3.0L V10", "2003", "Williams FW25", "V10", "19,200 RPM", "One of the most powerful naturally aspirated V10s ever built. Deep, violent mid-range bark transitioning into a glass-shattering scream at 19,000+ RPM.", "Williams-Renault FW18"),
    ("Matra MS73 / MS81 3.0L V12", "1970s–1981", "Matra & Ligier", "V12", "12,500 RPM", "Raw, guttural, and echoing—famous for a tearing shriek that stood completely apart from the flatter Cosworth V8s of its era.", "Alfa Romeo 182"),
    ("Renault RS27 2.4L V8 (Blown Diffuser)", "2011", "Red Bull RB7", "V8", "18,000 RPM", "Known for the frantic, gargling off-throttle crackle generated by feeding hot exhaust gases through the rear diffuser for downforce, layered beneath an 18,000 RPM wail.", "Renault R29 — Fernando Alonso (Garage Rev)"),
    ("Renault RS26 / RS27 2.4L V8", "2006–2009", "Renault R26 & R29 (Alonso)", "V8", "19,000 RPM", "Distinctly brassier and harsher in tone than the Ferrari V8, with crisp downshift blips.", "Renault R29 — Fernando Alonso (Garage Rev)"),
    ("Ferrari 056 2.4L V8", "2006–2013", "Ferrari 248 F1 to F138", "V8", "18,000–19,000 RPM", "High-strung and piercing, hitting the 18,000–19,000 RPM limit with a clean, metallic buzzing wail.", "Ferrari F60"),
    ("Cosworth CA2006 2.4L V8", "2006", "Williams FW28", "V8", "20,000 RPM", "The first engine in F1 history to break the 20,000 RPM barrier in race trim; noticeably sharper and higher-pitched than rival V8s.", "Williams-Cosworth FW32"),
    ("Mercedes-Benz FO 108S / 108Z 2.4L V8", "2006–2013", "McLaren MP4-21 to MP4-28", "V8", "18,000–19,000 RPM", "Sharp, clean, and clinical, with distinctive rapid-fire downshifts and a biting mid-range rasp.", "McLaren-Mercedes MP4-23"),
    ("Ford-Cosworth DFV 3.0L V8", "1967–1983", "Lotus 49, Lotus 79, McLaren M23", "DFV", "10,800 RPM", "The defining sound of 1970s F1. Raspy, mechanical, and throaty, lacking the high-frequency wail of later V10s/V12s but carrying pure industrial grit.", "Lotus-Cosworth 79"),
    ("Honda RA121E 3.5L V12", "1991", "McLaren MP4/6", "V12", "15,000 RPM", "Smooth, dense, and operatic—less shrill than the later 3.0L Ferrari V12, with a deeper, heavier harmonic resonance under full load.", "V12 Track Flyby — Brands Hatch"),
    ("BMW M12/13 1.5L Inline-4 Turbo", "1986", "Benetton B186", "Turbo", "11,500 RPM", "Ferocious, whistling boost paired with a raw four-cylinder snarl and brutal wastegate flutter during 1,300+ hp qualifying trims.", "Lola-Hart THL1"),
    ("BRM H16 3.0L", "1966–1967", "BRM P83 & Lotus 43", "Classic", "10,500 RPM", "Mechanically unreliable and heavy, yet unmistakably aggressive—essentially two flat-8 engines stacked together, producing a deep, rumbling roar unlike anything else in F1 history.", "BRM P578"),
    ("Alfa Romeo 158 / 159 'Alfetta' 1.5L Supercharged S8", "1950–1951", "Alfa Romeo 158/159", "Classic", "9,300 RPM", "A frantic, buzzing mechanical howl backed by the unmistakable shriek of a Roots-type supercharger.", "Mercedes-Benz W196"),
    ("Maserati 250F 2.5L Straight-6", "1954–1957", "Maserati 250F", "Classic", "8,000 RPM", "Smooth, guttural, and resonant—the classic barking exhaust note of front-engined 1950s Grand Prix racing.", "Mercedes-Benz W196"),
    ("Ferrari 156 'Sharknose' 1.5L V6", "1961", "Ferrari 156 F1", "Classic", "9,500 RPM", "Crisp, buzzing, and eager, revving cleanly with a lighter, higher-pitched voice than the heavy inline engines of the prior decade.", "Lotus-Climax 12"),
    ("BRM P56 1.5L V8", "1962–1965", "BRM P57 / P578", "Classic", "11,000 RPM", "Aggressive and raspy, famously characterized by its high-revving metallic crackle at full song.", "BRM P578"),
    ("Honda RA168E 1.5L V6 Twin-Turbo", "1988", "McLaren MP4/4", "Turbo", "12,500 RPM", "Compact, dense, and whistling under boost, with a sharp, pulsing exhaust bark at upshifts.", "McLaren-Honda MP4/4"),
    ("Renault EF15 1.5L V6 Twin-Turbo", "1985–1986", "Lotus 97T / 98T", "Turbo", "12,000 RPM", "Heavy turbo whistle layered over a raw, raspy V6 growl and loud wastegate flutters on deceleration.", "McLaren-TAG MP4/2C"),
    ("Ferrari Tipo 043 3.5L V12", "1994", "Ferrari 412 T1", "V12", "15,800 RPM", "Slightly deeper and heavier than the 1995 3.0L V12, with a rich, thundering lower-register howl.", "Alfa Romeo 182"),
    ("Lamborghini 3512 3.5L V12", "1989–1993", "Lola, Lotus, Minardi, Ligier", "V12", "13,800 RPM", "One of the angriest, most brutal V12 sounds ever built—raw, tearing, and vibrating with mechanical violence.", "V12 Track Flyby — Brands Hatch"),
    ("Yamaha OX99 / OX10 3.5L V12 & V10", "1992–1994", "Jordan & Tyrrell", "V10", "14,000 RPM", "Shrill, thin, and piercing at top RPM, often sounding like a metallic siren from the grandstands.", "Williams-Renault FW18"),
    ("Judd GV10 / V10", "1991–1992", "Dallara & Brabham", "V10", "13,500 RPM", "Deeper and throatier than the Honda or Ferrari V12s, with a punchy mid-range bark.", "Red Bull-Cosworth RB1"),
    ("Ford-Cosworth Zetec-R 3.5L V8", "1994", "Benetton B194", "V8-3.5", "14,500 RPM", "Industrial and booming—lacked the silky harmonics of the V12s and V10s, replacing them with a gritty, punchy roar.", "Benetton-Ford B192"),
    ("BMW P80 / P82 3.0L V10", "2000–2002", "Williams FW22–FW24", "V10", "19,050 RPM", "The precursor to the P83; raw, booming, and violently loud with a sharp, metallic crack on upshifts.", "Williams-Renault FW18"),
    ("Honda RA000E / RA004E 3.0L V10", "2000–2004", "BAR 002–006", "V10", "19,000 RPM", "Tight, buzzing, and intensely high-pitched, reaching past 19,000 RPM with a notably clean, whistling scream.", "Red Bull-Cosworth RB1"),
    ("Toyota RVX-05 3.0L V10", "2005", "Toyota TF105", "V10", "19,000 RPM", "Often overlooked, yet one of the cleanest, purest high-RPM V10 wails of the final 3.0L season.", "Red Bull-Cosworth RB1"),
    ("Ferrari 066/7 / 066/10 1.6L V6 Turbo-Hybrid", "2022–2023", "Ferrari F1-75 & SF-23", "V6", "12,500 RPM", "Generally regarded as the most aggressive-sounding of the ground-effect turbo-hybrids, with a noticeable wastegate bark and lower-tone growl on throttle application.", "2021 Turkish GP — V6 Turbo-Hybrid Trackside"),
    ("Honda RA621H 1.6L V6 Turbo-Hybrid", "2021", "Red Bull RB16B", "V6", "12,500 RPM", "Famous for its signature gravelly, rattling off-throttle deceleration sound caused by aggressive engine mapping and exhaust cylinder deactivation.", "2021 Turkish GP — V6 Hybrid Corner Exit"),
]


def to_mp3_url(ogg_url):
    base = ogg_url.split("?")[0]
    marker = "/wikipedia/commons/"
    if marker not in base:
        return ""
    prefix, rest = base.split(marker, 1)
    fname = rest.rsplit("/", 1)[-1]
    return f"{prefix}{marker}transcoded/{rest}/{fname}.mp3"


def main():
    os.makedirs("docs/sounds", exist_ok=True)
    tracks = []

    # 1. Local extracted real MP3 clips (Alonso Renault R29 V8, Renault F1 V8s, V8 pack, V6s)
    if os.path.exists(EXTRA_SOUNDS_JSON):
        for item in json.load(open(EXTRA_SOUNDS_JSON, encoding="utf-8")):
            fn = item["fname"]
            if fn not in EXTRA_META:
                continue
            name, yr, era, engine, driver, team, desc = EXTRA_META[fn]
            tracks.append({
                "name": name,
                "year": yr,
                "era": era,
                "engine": engine,
                "driver": driver,
                "team": team,
                "desc": desc,
                "ogg": "",
                "mp3": item["mp3"],
                "source": item["source"],
                "license": item["license"],
                "kb": item["kb"],
                "featured": "alonso" in fn or "renault" in fn,
            })

    # 2. Wikimedia Commons real F1 audio recordings
    if os.path.exists(REAL_SOUNDS_JSON):
        for item in json.load(open(REAL_SOUNDS_JSON, encoding="utf-8")):
            t = item["title"]
            if t not in META:
                continue
            name, yr, era, engine, driver, team, desc = META[t]
            ogg_clean = item["url"].split("?")[0]
            tracks.append({
                "name": name,
                "year": yr,
                "era": era,
                "engine": engine,
                "driver": driver,
                "team": team,
                "desc": desc,
                "ogg": ogg_clean,
                "mp3": to_mp3_url(ogg_clean),
                "source": item["desc_url"],
                "license": item["license"],
                "kb": round(item["size"] / 1024),
                "featured": "renault" in name.lower(),
            })

    # Sort: Alonso Renault R29 V8 first, then V8s (Renault/Ferrari/McLaren/Brawn), V10, V12, Turbo, V6, DFV, Classic
    era_order = {"V8": 0, "V10": 1, "V12": 2, "Turbo": 3, "V6": 4, "V8-3.5": 5, "DFV": 6, "Classic": 7, "Track": 8}
    tracks.sort(key=lambda x: (0 if "Alonso" in x["name"] else (1 if "Renault" in x["name"] and x["era"] == "V8" else 2), era_order.get(x["era"], 9), -x["year"], x["name"]))

    v8_cnt = sum(1 for t in tracks if t["era"] == "V8")
    ren_cnt = sum(1 for t in tracks if "renault" in (t["name"] + " " + t["engine"] + " " + t["driver"]).lower() or "alonso" in t["driver"].lower())

    title = f"F1 Real Engine Sound Archive ({len(tracks)} Recordings + 30-Engine Encyclopedia) · F1 Battle Radar"
    desc = (
        f"Listen to {len(tracks)} 100% real, track-recorded Formula 1 engine audio clips — including "
        f"Fernando Alonso's Renault R29 RS27 V8, {v8_cnt} screaming 2.4L V8s, V10s, V12s, 1980s Turbos & "
        "Cosworth DFVs — plus the complete 30-Engine Formula 1 Acoustic Encyclopedia."
    )
    canonical = f"{BASE_URL}/sounds/"
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": title,
        "url": canonical,
        "description": desc,
    })

    tracks_json = json.dumps(tracks, ensure_ascii=False)
    enc_rows = []
    for ename, era_yr, cars, era_cat, rpm, edesc, match_name in ENGINE_ENCYCLOPEDIA:
        yt_q = urllib.parse.quote_plus(f"{ename} {cars} F1 engine sound")
        enc_rows.append({
            "name": ename, "yr": era_yr, "cars": cars, "cat": era_cat,
            "rpm": rpm, "desc": edesc, "match": match_name,
            "yt": f"https://www.youtube.com/results?search_query={yt_q}",
        })
    enc_json = json.dumps(enc_rows, ensure_ascii=False)

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{H.escape(title)}</title>
  <meta name="description" content="{H.escape(desc)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{H.escape(title)}">
  <meta property="og:description" content="{H.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <script type="application/ld+json">{jsonld}</script>
  {THEME_HEAD}
  <style>
    .snd-hero{{background:radial-gradient(circle at 85% 15%,rgba(225,6,0,.22),transparent 46%),radial-gradient(circle at 12% 85%,rgba(0,210,190,.16),transparent 46%),var(--surface);border:1px solid var(--border);border-radius:14px;padding:24px;margin-bottom:20px}}
    .snd-hero h1{{margin:0 0 8px;font-size:30px;letter-spacing:-.4px}}
    .snd-hero p{{margin:0;color:var(--text-soft);font-size:14.5px;max-width:880px}}
    .player-deck{{background:linear-gradient(180deg,var(--surface),var(--input-bg));border:1px solid var(--border-hi);border-radius:14px;padding:18px 20px;margin-bottom:20px;box-shadow:0 16px 38px rgba(0,0,0,.48)}}
    .deck-top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:12px}}
    .deck-title{{font-size:20px;font-weight:900;color:#fff}}
    .deck-meta{{font-size:13px;color:var(--muted);margin-top:3px}}
    .deck-badge{{background:rgba(0,210,190,.14);border:1px solid rgba(0,210,190,.45);color:var(--cyan);font-family:ui-monospace,monospace;font-size:11px;font-weight:800;padding:4px 10px;border-radius:99px}}
    .spec-canvas{{width:100%;height:106px;background:var(--input-bg);border:1px solid var(--border);border-radius:10px;display:block;margin-bottom:12px}}
    .deck-controls{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .pbtn{{background:var(--surface-hi);border:1px solid var(--border-hi);color:var(--text);padding:9px 15px;border-radius:9px;font-weight:800;font-size:13.5px;cursor:pointer;transition:all .15s}}
    .pbtn:hover{{border-color:var(--cyan);color:#fff}}
    .pbtn.pri{{background:linear-gradient(135deg,var(--f1-red),#b30000);border-color:var(--f1-red);color:#fff}}
    .deck-audio{{flex:1;min-width:240px;height:38px;filter:invert(.92) hue-rotate(180deg)}}
    .deck-links{{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;font-size:12px;color:var(--muted)}}
    .deck-links a{{color:var(--cyan);text-decoration:none;font-weight:700}}
    .deck-links a:hover{{text-decoration:underline}}
    .filter-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:16px}}
    .pills{{display:flex;flex-wrap:wrap;gap:6px}}
    .pill{{background:var(--surface);border:1px solid var(--border);color:var(--text-soft);padding:6px 12px;border-radius:99px;font-size:12.5px;font-weight:800;cursor:pointer}}
    .pill:hover,.pill.on{{border-color:var(--f1-red);background:rgba(225,6,0,.18);color:#fff}}
    .pill.gold.on,.pill.gold:hover{{border-color:var(--yellow);background:rgba(255,214,0,.16);color:#fff}}
    .f-search{{background:var(--input-bg);border:1px solid var(--border-hi);color:#fff;padding:8px 12px;border-radius:8px;font-size:13px;min-width:230px;outline:none}}
    .f-search:focus{{border-color:var(--cyan)}}
    .snd-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}}
    .scard{{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:15px;display:flex;flex-direction:column;gap:8px;transition:all .16s;cursor:pointer}}
    .scard:hover{{border-color:var(--cyan);transform:translateY(-2px)}}
    .scard.playing{{border-color:var(--f1-red);box-shadow:0 0 0 1px rgba(225,6,0,.45),0 10px 26px rgba(225,6,0,.16)}}
    .scard-top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}}
    .scard-name{{font-weight:900;font-size:15.5px;color:#fff}}
    .scard-yr{{font-family:ui-monospace,monospace;font-size:11px;font-weight:900;padding:3px 8px;border-radius:99px;background:var(--input-bg);border:1px solid var(--border-hi);color:var(--yellow);white-space:nowrap}}
    .scard-tags{{display:flex;flex-wrap:wrap;gap:5px;font-family:ui-monospace,monospace;font-size:11px;color:var(--muted)}}
    .scard-tags span{{background:var(--input-bg);padding:2px 7px;border-radius:5px;border:1px solid var(--border)}}
    .scard-desc{{font-size:12.5px;color:var(--text-soft);line-height:1.45;margin:0}}
    .scard-foot{{margin-top:auto;display:flex;gap:7px;align-items:center;flex-wrap:wrap;padding-top:6px}}
    .scard-foot button,.scard-foot a{{font-size:12px;font-weight:800;padding:6px 11px;border-radius:7px;border:1px solid var(--border-hi);background:var(--surface);color:var(--text);cursor:pointer;text-decoration:none}}
    .scard-foot button.play-btn{{background:rgba(225,6,0,.16);border-color:rgba(225,6,0,.5);color:#fff}}
    .scard-foot button:hover,.scard-foot a:hover{{border-color:var(--cyan);color:#fff}}
    .enc-head{{margin:34px 0 14px;padding-top:20px;border-top:1px solid var(--border);display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:10px}}
    .enc-head h2{{margin:0;font-size:23px}}
    .enc-head p{{margin:4px 0 0;color:var(--muted);font-size:13.5px}}
  </style>
</head>
<body>
{nav_bar("sounds")}
<main class="wrap">
  <section class="snd-hero">
    <h1>🔊 F1 Real Engine Sound Archive ({len(tracks)} Recordings + 30-Engine Encyclopedia)</h1>
    <p>100% <strong>real, track-recorded Formula 1 audio</strong> — zero synthesized effects. Featuring <strong>Fernando Alonso's Renault R29 RS27 V8</strong>, {v8_cnt} screaming 2.4L V8 recordings, V10s, V12s, 1980s Turbos, Cosworth DFVs, 1950s Silver Arrows, and 2021 V6 Hybrids — plus the complete <strong>30-Engine Acoustic Encyclopedia</strong> below.</p>
  </section>

  <!-- Now-Playing Deck -->
  <section class="player-deck" id="deck">
    <div class="deck-top">
      <div>
        <div class="deck-title" id="d-title">Select any real F1 recording below to play</div>
        <div class="deck-meta" id="d-meta">Click a card to stream authentic recorded F1 engine audio</div>
      </div>
      <span class="deck-badge" id="d-badge">🎙️ REAL RECORDING</span>
    </div>

    <canvas id="spec-canvas" class="spec-canvas" width="900" height="106"></canvas>

    <div class="deck-controls">
      <button type="button" class="pbtn" id="btn-prev">⏮ Prev</button>
      <button type="button" class="pbtn pri" id="btn-play">▶ Play</button>
      <button type="button" class="pbtn" id="btn-next">Next ⏭</button>
      <audio id="f1-audio" class="deck-audio" controls preload="none" crossorigin="anonymous"></audio>
    </div>

    <div class="deck-links" id="d-links"></div>
  </section>

  <div class="filter-bar">
    <div class="pills" id="era-pills">
      <button type="button" class="pill on" data-era="all">All ({len(tracks)})</button>
      <button type="button" class="pill gold" data-era="renault">💛 Renault &amp; Alonso ({ren_cnt})</button>
      <button type="button" class="pill" data-era="V8">⚡ 2.4L V8 ({v8_cnt})</button>
      <button type="button" class="pill" data-era="V10">🔥 V10</button>
      <button type="button" class="pill" data-era="V12">🎶 V12</button>
      <button type="button" class="pill" data-era="Turbo">💨 1980s Turbo</button>
      <button type="button" class="pill" data-era="V6">🔋 V6 Hybrid</button>
      <button type="button" class="pill" data-era="DFV">🔧 Cosworth DFV</button>
      <button type="button" class="pill" data-era="Classic">🕰️ 1950s–60s</button>
    </div>
    <input type="search" id="f-search" class="f-search" placeholder="🔍 Search Alonso, Renault, V8, Ferrari, V10...">
  </div>

  <div class="snd-grid" id="snd-grid"></div>

  <!-- 30-Engine Acoustic Encyclopedia -->
  <div class="enc-head" id="encyclopedia">
    <div>
      <h2>📖 The 30 Most Iconic Formula 1 Engines — Acoustic Encyclopedia (1950–2023)</h2>
      <p>Every legendary F1 power unit's exact acoustic signature, redline &amp; character — click <b>▶ Hear Similar Real Clip</b> to play from our archive or <b>🎬 Real Trackside Video</b>.</p>
    </div>
  </div>
  <div class="snd-grid" id="enc-grid"></div>
</main>

<footer style="margin:32px auto 0;max-width:1280px;padding:16px 20px 28px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px">
  <span>F1 Battle Radar · Real F1 Audio Archive (CC BY / CC BY-SA via Wikimedia Commons) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me" style="color:var(--cyan)">📸 @f1zerotoengineer</a></span>
  <span><a href="{BASE_URL}/" style="color:var(--cyan)">Home</a> · <a href="{BASE_URL}/constructors/" style="color:var(--cyan)">Constructors</a> · <a href="{BASE_URL}/circuits/" style="color:var(--cyan)">3D Circuits</a> · <a href="{BASE_URL}/query/" style="color:var(--cyan)">SQL Lab</a></span>
</footer>
{CF_BEACON}

<script>
(function(){{
  const TRACKS = {tracks_json};
  const ENCYCLOPEDIA = {enc_json};
  let curIdx = 0;
  let curEra = "all";

  const audio = document.getElementById("f1-audio");
  const grid = document.getElementById("snd-grid");
  const encGrid = document.getElementById("enc-grid");
  const playBtn = document.getElementById("btn-play");
  const canvas = document.getElementById("spec-canvas");
  const ctx = canvas.getContext("2d");

  let ac = null, analyser = null, srcNode = null;
  function initVisualizer() {{
    if (ac) {{ if (ac.state === "suspended") ac.resume(); return; }}
    try {{
      const Ctx = window.AudioContext || window.webkitAudioContext;
      ac = new Ctx();
      analyser = ac.createAnalyser();
      analyser.fftSize = 256;
      srcNode = ac.createMediaElementSource(audio);
      srcNode.connect(analyser);
      analyser.connect(ac.destination);
    }} catch (e) {{
      analyser = null;
    }}
  }}

  function loadTrack(idx, autoplay) {{
    curIdx = (idx + TRACKS.length) % TRACKS.length;
    const t = TRACKS[curIdx];
    document.getElementById("d-title").textContent = `${{t.name}} (${{t.year}})`;
    document.getElementById("d-meta").textContent = `${{t.engine}} · ${{t.driver}}`;
    document.getElementById("d-badge").textContent = `🎙️ REAL ${{t.era.toUpperCase()}} · ${{t.kb}} KB`;

    const links = [];
    if (t.team) links.push(`<a href="/constructors/${{t.team}}/">🏭 Team Wiki</a>`);
    if (t.year >= 1950 && t.year <= 2026) links.push(`<a href="/races/season/${{t.year}}/">🏁 ${{t.year}} Season</a>`);
    links.push(`<a href="${{t.source}}" target="_blank" rel="noopener">📜 Source (${{t.license}}) ↗</a>`);
    document.getElementById("d-links").innerHTML = links.join(" · ");

    const srcs = [`<source src="${{t.mp3}}" type="audio/mpeg">`];
    if (t.ogg) srcs.push(`<source src="${{t.ogg}}" type="audio/ogg">`);
    audio.innerHTML = srcs.join("");
    audio.load();

    document.querySelectorAll(".scard[data-idx]").forEach(c => c.classList.toggle("playing", Number(c.dataset.idx) === curIdx));
    if (autoplay) {{
      initVisualizer();
      audio.play().catch(() => {{}});
    }}
  }}

  audio.addEventListener("play", () => {{ initVisualizer(); playBtn.textContent = "⏸ Pause"; }});
  audio.addEventListener("pause", () => {{ playBtn.textContent = "▶ Play"; }});
  audio.addEventListener("ended", () => {{ playBtn.textContent = "▶ Play"; }});

  playBtn.onclick = () => {{
    if (!audio.currentSrc && !audio.querySelector("source")) {{ loadTrack(0, true); return; }}
    if (audio.paused) {{ initVisualizer(); audio.play().catch(() => {{}}); }}
    else audio.pause();
  }};
  document.getElementById("btn-prev").onclick = () => loadTrack(curIdx - 1, true);
  document.getElementById("btn-next").onclick = () => loadTrack(curIdx + 1, true);

  function renderGrid() {{
    const q = document.getElementById("f-search").value.trim().toLowerCase();
    grid.innerHTML = "";
    TRACKS.forEach((t, idx) => {{
      const hay = `${{t.name}} ${{t.year}} ${{t.engine}} ${{t.driver}} ${{t.desc}}`.toLowerCase();
      if (curEra === "renault") {{
        if (!hay.includes("renault") && !hay.includes("alonso")) return;
      }} else if (curEra !== "all" && t.era !== curEra) {{
        return;
      }}
      if (q && !hay.includes(q)) return;
      const d = document.createElement("article");
      d.className = "scard" + (idx === curIdx ? " playing" : "");
      d.dataset.idx = idx;
      d.innerHTML = `
        <div class="scard-top">
          <div class="scard-name">${{t.name}}</div>
          <span class="scard-yr">${{t.year}}</span>
        </div>
        <div class="scard-tags">
          <span>⚙️ ${{t.engine}}</span>
          <span>👤 ${{t.driver}}</span>
        </div>
        <p class="scard-desc">${{t.desc}}</p>
        <div class="scard-foot">
          <button type="button" class="play-btn">▶ Play Real Audio</button>
          ${{t.team ? `<a href="/constructors/${{t.team}}/" onclick="event.stopPropagation()">Team →</a>` : ""}}
          <a href="${{t.source}}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${{t.license}} ↗</a>
        </div>`;
      d.onclick = () => {{
        loadTrack(idx, true);
        document.getElementById("deck").scrollIntoView({{ behavior: "smooth", block: "nearest" }});
      }};
      grid.appendChild(d);
    }});
  }}

  function renderEncyclopedia() {{
    encGrid.innerHTML = "";
    ENCYCLOPEDIA.forEach((e) => {{
      const matchIdx = TRACKS.findIndex(t => t.name === e.match);
      const d = document.createElement("article");
      d.className = "scard";
      d.innerHTML = `
        <div class="scard-top">
          <div class="scard-name">${{e.name}}</div>
          <span class="scard-yr">${{e.yr}}</span>
        </div>
        <div class="scard-tags">
          <span>🏎️ ${{e.cars}}</span>
          <span>🔴 ${{e.rpm}}</span>
        </div>
        <p class="scard-desc">${{e.desc}}</p>
        <div class="scard-foot">
          ${{matchIdx !== -1 ? `<button type="button" class="play-btn enc-play">▶ Play Archive Clip</button>` : ""}}
          <a href="${{e.yt}}" target="_blank" rel="noopener">🎬 Real Trackside Video ↗</a>
        </div>`;
      const pb = d.querySelector(".enc-play");
      if (pb) {{
        pb.onclick = (ev) => {{
          ev.stopPropagation();
          loadTrack(matchIdx, true);
          document.getElementById("deck").scrollIntoView({{ behavior: "smooth", block: "center" }});
        }};
      }}
      encGrid.appendChild(d);
    }});
  }}

  document.querySelectorAll("#era-pills .pill").forEach(p => {{
    p.onclick = () => {{
      document.querySelectorAll("#era-pills .pill").forEach(x => x.classList.remove("on"));
      p.classList.add("on");
      curEra = p.dataset.era;
      renderGrid();
    }};
  }});
  document.getElementById("f-search").addEventListener("input", renderGrid);

  function drawSpec() {{
    requestAnimationFrame(drawSpec);
    const W = canvas.width, H = canvas.height;
    ctx.fillStyle = "#090a11";
    ctx.fillRect(0, 0, W, H);
    if (analyser && !audio.paused) {{
      const bins = new Uint8Array(analyser.frequencyBinCount);
      analyser.getByteFrequencyData(bins);
      const n = 72, bw = W / n;
      for (let i = 0; i < n; i++) {{
        const v = bins[i] / 255;
        const bh = Math.max(2, v * (H - 12));
        ctx.fillStyle = `hsl(${{175 - v * 175}}, 90%, 54%)`;
        ctx.fillRect(i * bw + 1, H - bh, bw - 2, bh);
      }}
    }} else {{
      ctx.fillStyle = "#1b1d30";
      ctx.fillRect(0, H / 2 - 1, W, 2);
    }}
  }}

  renderGrid();
  renderEncyclopedia();
  loadTrack(0, false);
  drawSpec();
}})();
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Generated {OUT_HTML} with {len(tracks)} REAL F1 audio recordings ({v8_cnt} V8s, {ren_cnt} Renault/Alonso) + {len(enc_rows)} Engine Encyclopedia entries!")


if __name__ == "__main__":
    main()
