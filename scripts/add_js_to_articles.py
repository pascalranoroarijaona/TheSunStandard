#!/usr/bin/env python3
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = REPO_ROOT / "pages"

TARGET_FILES = [
    "l-univers-participatif.html",
    "le-monde-est-complexe.html",
    "nautile-nakamoto.html",
    "matrice-inversee.html",
    "nakamoto-riemann.html",
    "ornoir_ornum.html",
    "weboflife.html",
    "wood-wide-web.html",
    "horloge-cosmo-btc-cadran-mu.html",
    "horizon-zero-2044.html",
]

SCRIPT_TAG = '<script defer src="../assets/js/corpus-atlas.js"></script>\n</body>'

for fname in TARGET_FILES:
    fpath = PAGES_DIR / fname
    if not fpath.exists():
        print(f"Skipped (not found): {fpath}")
        continue
    html = fpath.read_text(encoding="utf-8")

    updated = False
    if "corpus-atlas.js" not in html and "</body>" in html:
        html = html.replace("</body>", SCRIPT_TAG, 1)
        updated = True

    canonical_url = f"[https://www.thesunstandard.net/pages/](https://www.thesunstandard.net/pages/){fname}"
    if f'href="{canonical_url}"' not in html and "</title>" in html:
        canonical = f'</title>\n    <link rel="canonical" href="{canonical_url}" />'
        html = html.replace("</title>", canonical, 1)
        updated = True

    if updated:
        fpath.write_text(html, encoding="utf-8")
        print(f"Updated: pages/{fname}")
    else:
        print(f"Already up to date: pages/{fname}")
