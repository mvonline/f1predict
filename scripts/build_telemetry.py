#!/usr/bin/env python3
"""Build docs/telemetry/index.html from web/index.html so Live Telemetry Radar lives at /telemetry/
while the new F1 Super-Platform Hub lives at / (docs/index.html).
"""
import os


def main():
    os.makedirs("docs/telemetry", exist_ok=True)
    html = open("web/index.html", encoding="utf-8").read()

    # Adjust relative asset & nav paths for /telemetry/ subdirectory
    replacements = [
        ('<link rel="canonical" href="https://f1predict.vafa.one/">', '<link rel="canonical" href="https://f1predict.vafa.one/telemetry/">'),
        ('<meta property="og:url" content="https://f1predict.vafa.one/">', '<meta property="og:url" content="https://f1predict.vafa.one/telemetry/">'),
        ('<link rel="stylesheet" href="./site-theme.css">', '<link rel="stylesheet" href="/site-theme.css">'),
        ('<script defer src="./table-tools.js"></script>', '<script defer src="/table-tools.js"></script>'),
        ('<script defer src="./global-search.js"></script>', '<script defer src="/global-search.js"></script>'),
        ('<a class="brand" href="./">', '<a class="brand" href="/">'),
        ('<a class="nav-link active" href="./">', '<a class="nav-link active" href="/telemetry/">'),
        ('href="./games/"', 'href="/games/"'),
        ('href="./compare/"', 'href="/compare/"'),
        ('href="./records/"', 'href="/records/"'),
        ('href="./calendar/"', 'href="/calendar/"'),
        ('href="./races/"', 'href="/races/"'),
        ('href="./drivers/"', 'href="/drivers/"'),
        ('href="./constructors/"', 'href="/constructors/"'),
        ('href="./circuits/"', 'href="/circuits/"'),
        ('fetch(`./demos/', 'fetch(`../demos/'),
        ('fetch("./demos/', 'fetch("../demos/'),
    ]
    for old, new in replacements:
        html = html.replace(old, new)

    with open("docs/telemetry/index.html", "w", encoding="utf-8") as out:
        out.write(html)
    print("Generated docs/telemetry/index.html from web/index.html.")


if __name__ == "__main__":
    main()
