#!/usr/bin/env python3
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = REPO_ROOT / "pages"
SITE_ORIGIN = "https://www.thesunstandard.net"

INDEX_PAGES = {"index.html", "index_1.html"}
SCRIPT_TAG = '    <script defer src="../assets/js/corpus-atlas.js"></script>\n</body>'


def enrich_article_file(fpath: Path) -> bool:
    if not fpath.exists():
        return False

    fname = fpath.name
    html = fpath.read_text(encoding="utf-8")
    orig = html

    # 1. Suppression du CDN compromis polyfill.io s'il est présent
    html = re.sub(r"\s*<script[^>]*polyfill\.io[^>]*>\s*</script>", "", html, flags=re.IGNORECASE)

    # 2. Réparation et dédoublonnage de <link rel="canonical"> (corrige les URLs Markdown corrompues)
    canonical_url = f"{SITE_ORIGIN}/pages/{fname}"
    clean_canonical = f'\n    <link rel="canonical" href="{canonical_url}" />'
    canonical_re = re.compile(r'\s*<link\s+rel=["\']canonical["\'][^>]*>', re.IGNORECASE)

    if canonical_re.search(html):
        html_without_canon = canonical_re.sub("", html)
        if "</title>" in html_without_canon:
            html = html_without_canon.replace("</title>", f"</title>{clean_canonical}", 1)
    elif "</title>" in html:
        html = html.replace("</title>", f"</title>{clean_canonical}", 1)

    # 3. Injection de corpus-atlas.js sur tous les articles (hors index)
    if fname not in INDEX_PAGES and "corpus-atlas.js" not in html and "</body>" in html:
        html = html.replace("</body>", SCRIPT_TAG, 1)

    if html != orig:
        fpath.write_text(html, encoding="utf-8")
        print(f"[OK - JS/Canonical] pages/{fname}")
        return True
    return False


def main():
    for fpath in sorted(PAGES_DIR.glob("*.html")):
        enrich_article_file(fpath)


if __name__ == "__main__":
    main()