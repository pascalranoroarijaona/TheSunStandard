#!/usr/bin/env python3
"""
Batch-fix mobile header responsiveness and cross-page EN/FR language persistence
across blog.html and article HTML files.

Usage:
    python fix_site_headers_and_lang.py /path/to/pages --dry-run
    python fix_site_headers_and_lang.py /path/to/pages --backup
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

STYLE_MARKER_ID = "mobile-header-lang-fix"
SCRIPT_MARKER_ID = "sun-lang-persistence-fix"

MOBILE_HEADER_CSS = f"""<style id="{STYLE_MARKER_ID}">
  /* Responsive mobile header & compact EN/FR switcher */
  nav, nav.top-nav, nav.primary-navbar, nav.top-tetralogy-nav {{
    flex-wrap: wrap !important;
    min-height: 56px;
  }}
  nav .logo, nav.top-nav .logo, nav.primary-navbar .logo, nav.top-tetralogy-nav .logo {{
    min-width: 0;
    flex: 1 1 auto;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .nav-right-tools {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }}
  .lang-toggle {{
    display: inline-flex !important;
    align-items: center;
    gap: 4px;
    flex-shrink: 0;
  }}
  .lang-toggle button {{
    white-space: nowrap;
    flex-shrink: 0;
  }}

  @media (max-width: 900px) {{
    nav, nav.top-nav, nav.primary-navbar, nav.top-tetralogy-nav {{
      padding: 0.55rem 0.75rem !important;
      gap: 0.45rem !important;
    }}
    nav .nav-links, nav ul, nav .nav-center {{
      display: none !important;
    }}
    nav .logo, nav.top-nav .logo, nav.primary-navbar .logo, nav.top-tetralogy-nav .logo {{
      max-width: 52vw;
      font-size: clamp(0.66rem, 3.1vw, 0.8rem) !important;
      letter-spacing: 0.6px !important;
    }}
    .nav-dl-btn, #sun-bell-btn {{
      padding: 4px 7px !important;
      font-size: 0.68rem !important;
    }}
    .lang-toggle {{
      border-left: none !important;
      padding-left: 0 !important;
      gap: 3px !important;
    }}
    .lang-toggle button {{
      padding: 4px 6px !important;
      font-size: 0.68rem !important;
    }}
  }}

  @media (max-width: 400px) {{
    .nav-dl-btn {{
      display: none !important;
    }}
    nav .logo, nav.top-nav .logo, nav.primary-navbar .logo, nav.top-tetralogy-nav .logo {{
      max-width: 48vw;
    }}
  }}
</style>"""

LANG_PERSISTENCE_SCRIPT = f"""<script id="{SCRIPT_MARKER_ID}">
(function () {{
  const STORAGE_KEY = "sun-std-lang";
  const COOKIE_NAME = "sun_std_lang";

  function normalizeLang(val) {{
    return String(val || "").toLowerCase() === "en" ? "en" : "fr";
  }}

  function readCookieLang() {{
    const match = document.cookie.match(new RegExp("(?:^|; )" + COOKIE_NAME + "=([^;]+)"));
    return match ? decodeURIComponent(match[1]) : null;
  }}

  function writePersistedLang(lang) {{
    try {{ localStorage.setItem(STORAGE_KEY, lang); }} catch (_) {{}}
    try {{
      document.cookie = COOKIE_NAME + "=" + encodeURIComponent(lang) + ";path=/;max-age=31536000;SameSite=Lax";
    }} catch (_) {{}}
  }}

  function getSavedLang() {{
    try {{
      const ls = localStorage.getItem(STORAGE_KEY);
      if (ls === "en" || ls === "fr") return ls;
    }} catch (_) {{}}
    const ck = readCookieLang();
    if (ck === "en" || ck === "fr") return ck;
    const params = new URLSearchParams(window.location.search);
    const q = params.get("lg");
    if (q && (q.toLowerCase() === "en" || q.toLowerCase() === "fr")) {{
      return q.toLowerCase();
    }}
    return "fr";
  }}

  function applyLangClass(lang) {{
    const norm = normalizeLang(lang);
    document.documentElement.setAttribute("lang", norm);
    document.body.classList.remove("lang-fr", "lang-en");
    document.body.classList.add("lang-" + norm);

    const btnEn = document.getElementById("btn-en");
    const btnFr = document.getElementById("btn-fr");
    if (btnEn) btnEn.setAttribute("aria-current", norm === "en" ? "true" : "false");
    if (btnFr) btnFr.setAttribute("aria-current", norm === "fr" ? "true" : "false");
  }}

  function syncInternalLinks(lang) {{
    const lgParam = lang.toUpperCase();
    document.querySelectorAll("a[href]").forEach((a) => {{
      const href = a.getAttribute("href");
      if (!href || href.startsWith("#") || /^(mailto:|tel:|javascript:)/i.test(href)) return;
      try {{
        const url = new URL(href, window.location.href);
        if (url.origin !== window.location.origin) return;
        if (!url.pathname.endsWith(".html")) return;
        url.searchParams.set("lg", lgParam);
        const rel = url.pathname.split("/").pop() + url.search + url.hash;
        if (href.startsWith("./") || !href.includes("/")) {{
          a.setAttribute("href", rel);
        }}
      }} catch (_) {{}}
    }});
  }}

  const origSetLang = typeof window.setLang === "function" ? window.setLang : null;

  window.setLang = function (lang) {{
    const norm = normalizeLang(lang);
    writePersistedLang(norm);
    if (origSetLang) {{
      origSetLang(norm);
    }} else {{
      applyLangClass(norm);
      try {{
        const url = new URL(window.location.href);
        url.searchParams.set("lg", norm.toUpperCase());
        window.history.replaceState({{}}, "", url);
      }} catch (_) {{}}
      window.dispatchEvent(new Event("sun-lang-change"));
    }}
    syncInternalLinks(norm);
  }};

  function restoreLang() {{
    const params = new URLSearchParams(window.location.search);
    const urlLang = params.get("lg");
    let chosen = getSavedLang();

    // Respect explicit ?lg= only if localStorage/cookie has not yet been set
    let hasStored = false;
    try {{ hasStored = !!localStorage.getItem(STORAGE_KEY); }} catch (_) {{}}
    if (!hasStored && !readCookieLang() && urlLang && (urlLang.toLowerCase() === "en" || urlLang.toLowerCase() === "fr")) {{
      chosen = urlLang.toLowerCase();
    }}

    writePersistedLang(chosen);
    applyLangClass(chosen);
    syncInternalLinks(chosen);
  }}

  document.addEventListener("DOMContentLoaded", restoreLang);
  window.addEventListener("pageshow", restoreLang);

  // Also hook explicit EN/FR buttons in case inline handlers bypass window.setLang
  document.addEventListener("click", (e) => {{
    const btn = e.target.closest("#btn-en, #btn-fr, [data-lang-switch]");
    if (!btn) return;
    const target = btn.id === "btn-en" || btn.getAttribute("data-lang-switch") === "en" ? "en" : "fr";
    writePersistedLang(target);
    applyLangClass(target);
    syncInternalLinks(target);
  }});
}})();
</script>"""


def patch_html(html: str) -> tuple[str, bool]:
    updated = html

    # Replace existing injected blocks if re-running the script
    updated = re.sub(
        rf"<style\s+id=[\"']{re.escape(STYLE_MARKER_ID)}[\"']\s*>.*?</style>",
        "",
        updated,
        flags=re.DOTALL | re.IGNORECASE,
    )
    updated = re.sub(
        rf"<script\s+id=[\"']{re.escape(SCRIPT_MARKER_ID)}[\"']\s*>.*?</script>",
        "",
        updated,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if re.search(r"</head\s*>", updated, flags=re.IGNORECASE):
        updated = re.sub(
            r"</head\s*>",
            MOBILE_HEADER_CSS + "\n</head>",
            updated,
            count=1,
            flags=re.IGNORECASE,
        )
    elif re.search(r"<body\b[^>]*>", updated, flags=re.IGNORECASE):
        updated = re.sub(
            r"(<body\b[^>]*>)",
            r"\1\n" + MOBILE_HEADER_CSS,
            updated,
            count=1,
            flags=re.IGNORECASE,
        )

    if re.search(r"</body\s*>", updated, flags=re.IGNORECASE):
        updated = re.sub(
            r"</body\s*>",
            LANG_PERSISTENCE_SCRIPT + "\n</body>",
            updated,
            count=1,
            flags=re.IGNORECASE,
        )
    else:
        updated = updated + "\n" + LANG_PERSISTENCE_SCRIPT

    return updated, updated != html


def main() -> int:
    parser = argparse.ArgumentParser(description="Fix mobile headers and cross-page EN/FR persistence.")
    parser.add_argument("directory", type=Path, help="Directory containing HTML files (e.g., pages/)")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing files")
    parser.add_argument("--backup", action="store_true", help="Write a .bak copy before modifying each file")
    args = parser.parse_args()

    if not args.directory.is_dir():
        print(f"Error: not a directory: {args.directory}", file=sys.stderr)
        return 1

    html_files = sorted(args.directory.glob("*.html"))
    if not html_files:
        print(f"No .html files found in {args.directory}")
        return 0

    changed_count = 0
    for path in html_files:
        original = path.read_text(encoding="utf-8")
        patched, changed = patch_html(original)
        if changed:
            changed_count += 1
            if args.dry_run:
                print(f"[DRY-RUN] Would update {path.name}")
            else:
                if args.backup:
                    path.with_suffix(path.suffix + ".bak").write_text(original, encoding="utf-8")
                path.write_text(patched, encoding="utf-8")
                print(f"[UPDATED] {path.name}")
        else:
            print(f"[UNCHANGED] {path.name}")

    print(f"Done. {changed_count}/{len(html_files)} HTML files updated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())