#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
update_pages_nav.py
Inspecte et met à jour l'élément <nav ...> en haut de chaque fichier HTML dans pages/ :
  1. Réduit la police et l'encombrement de la barre de navigation.
  2. Masque la barre quand l'utilisateur scrolle vers le bas (au-delà d'un seuil).
  3. La fait réapparaître au survol (hover sur la barre ou zone sensible en haut d'écran).

Usage :
  python update_pages_nav.py --pages-dir pages --dry-run
  python update_pages_nav.py --pages-dir pages
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

STYLE_ID = "sun-nav-autohide-style"
SCRIPT_ID = "sun-nav-autohide-script"

NAV_AUTOHIDE_CSS = f"""<style id="{STYLE_ID}">
  /* Compactage typographique & auto-hide au scroll vers le bas */
  nav[aria-label],
  nav.top-tetralogy-nav,
  nav.top-nav,
  nav.primary-navbar {{
    transition: transform 0.24s ease, opacity 0.22s ease !important;
    will-change: transform, opacity;
  }}
  nav.sun-nav-compact,
  nav.sun-nav-compact * {{
    box-sizing: border-box;
  }}
  nav.sun-nav-compact {{
    font-size: 0.78rem !important;
    padding: 0.48rem 1.15rem !important;
    min-height: 46px !important;
  }}
  nav.sun-nav-compact .logo {{
    font-size: 0.78rem !important;
    letter-spacing: 1.1px !important;
  }}
  nav.sun-nav-compact .nav-links,
  nav.sun-nav-compact ul {{
    gap: 0.35rem !important;
  }}
  nav.sun-nav-compact .nav-links a,
  nav.sun-nav-compact ul a {{
    font-size: 0.64rem !important;
    padding: 3px 6px !important;
    white-space: nowrap;
  }}
  nav.sun-nav-compact .nav-dl-btn,
  nav.sun-nav-compact #sun-bell-btn {{
    font-size: 0.66rem !important;
    padding: 3px 8px !important;
  }}
  nav.sun-nav-compact .lang-toggle button {{
    font-size: 0.68rem !important;
    padding: 3px 7px !important;
  }}
  body.sun-nav-hidden nav.sun-nav-compact:not(:hover):not(:focus-within) {{
    transform: translateY(-100%) !important;
    opacity: 0 !important;
    pointer-events: none !important;
  }}
  #sun-nav-hover-zone {{
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 22px;
    z-index: 129;
    background: transparent;
  }}
  @media (prefers-reduced-motion: reduce) {{
    nav[aria-label],
    nav.top-tetralogy-nav,
    nav.top-nav,
    nav.primary-navbar {{
      transition: none !important;
    }}
  }}
</style>"""

NAV_AUTOHIDE_JS = f"""<script id="{SCRIPT_ID}">
(function () {{
  const nav = document.querySelector("body > nav, article > nav, nav.top-tetralogy-nav, nav.top-nav, nav.primary-navbar, nav");
  if (!nav) return;

  const THRESHOLD = 80;
  let lastY = window.scrollY || window.pageYOffset || 0;
  let ticking = false;
  let hoverReveal = false;

  let zone = document.getElementById("sun-nav-hover-zone");
  if (!zone) {{
    zone = document.createElement("div");
    zone.id = "sun-nav-hover-zone";
    zone.setAttribute("aria-hidden", "true");
    document.body.insertBefore(zone, document.body.firstChild);
  }}

  function setHidden(hidden) {{
    document.body.classList.toggle("sun-nav-hidden", hidden && !hoverReveal);
  }}

  zone.addEventListener("mouseenter", function () {{
    hoverReveal = true;
    setHidden(false);
  }});
  zone.addEventListener("mouseleave", function () {{
    hoverReveal = false;
    const y = window.scrollY || window.pageYOffset || 0;
    if (y > THRESHOLD && !nav.matches(":hover")) setHidden(true);
  }});

  nav.addEventListener("mouseenter", function () {{
    hoverReveal = true;
    setHidden(false);
  }});
  nav.addEventListener("mouseleave", function () {{
    hoverReveal = false;
    const y = window.scrollY || window.pageYOffset || 0;
    if (y > THRESHOLD && y >= lastY - 4) setHidden(true);
  }});

  function onScroll() {{
    const y = window.scrollY || window.pageYOffset || 0;
    if (y <= THRESHOLD) {{
      setHidden(false);
    }} else if (y > lastY + 6 && !hoverReveal && !nav.matches(":hover")) {{
      setHidden(true);
    }} else if (y < lastY - 12) {{
      setHidden(false);
    }}
    lastY = y;
    ticking = false;
  }}

  window.addEventListener("scroll", function () {{
    if (!ticking) {{
      window.requestAnimationFrame(onScroll);
      ticking = true;
    }}
  }}, {{ passive: true }});
}})();
</script>"""

NAV_OPEN_RE = re.compile(r"(<nav\b)([^>]*>)", re.IGNORECASE)
NAV_BLOCK_RE = re.compile(r"<nav\b[^>]*>.*?</nav>", re.IGNORECASE | re.DOTALL)


def compact_nav_tag(nav_html: str) -> str:
    """Ajoute la classe sun-nav-compact et réduit un éventuel style inline de police."""
    m = NAV_OPEN_RE.search(nav_html)
    if not m:
        return nav_html

    prefix, rest = m.group(1), m.group(2)
    # Réduit d'éventuelles tailles de police inline dans <nav style="...">
    rest = re.sub(
        r"font-size\s*:\s*([0-9.]+)(rem|em|px)",
        lambda mm: f"font-size:{max(0.65, float(mm.group(1)) * 0.82):.2f}{mm.group(2)}",
        rest,
        flags=re.IGNORECASE,
    )

    class_match = re.search(r'\bclass\s*=\s*(["\'])(.*?)\1', rest, re.IGNORECASE)
    if class_match:
        quote, classes = class_match.group(1), class_match.group(2)
        if "sun-nav-compact" not in classes.split():
            new_classes = f"{classes.strip()} sun-nav-compact".strip()
            rest = (
                rest[: class_match.start()]
                + f"class={quote}{new_classes}{quote}"
                + rest[class_match.end() :]
            )
    else:
        rest = f' class="sun-nav-compact"{rest}'

    return nav_html[: m.start()] + prefix + rest + nav_html[m.end() :]


def inject_assets(html: str) -> str:
    """Injecte (ou remplace) le CSS et le JS auto-hide de façon idempotente."""
    html = re.sub(rf'<style\s+id="{re.escape(STYLE_ID)}"[^>]*>.*?</style>\s*', "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(rf'<script\s+id="{re.escape(SCRIPT_ID)}"[^>]*>.*?</script>\s*', "", html, flags=re.DOTALL | re.IGNORECASE)

    if "</head>" in html:
        html = re.sub(r"</head>", NAV_AUTOHIDE_CSS + "\n</head>", html, count=1, flags=re.IGNORECASE)
    else:
        html = NAV_AUTOHIDE_CSS + "\n" + html

    if "</body>" in html:
        html = re.sub(r"</body>", NAV_AUTOHIDE_JS + "\n</body>", html, count=1, flags=re.IGNORECASE)
    else:
        html = html + "\n" + NAV_AUTOHIDE_JS

    return html


def process_file(path: Path, dry_run: bool, no_backup: bool) -> str:
    raw = path.read_bytes()
    eol = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8").replace("\r\n", "\n")

    match = NAV_BLOCK_RE.search(text)
    if not match:
        return f"SKIP (no <nav>) : {path.name}"

    original_nav = match.group(0)
    compacted_nav = compact_nav_tag(original_nav)
    updated = text[: match.start()] + compacted_nav + text[match.end() :]
    updated = inject_assets(updated)

    if updated == text:
        return f"UNCHANGED      : {path.name}"

    if not dry_run:
        if not no_backup:
            bak = path.with_suffix(path.suffix + ".nav.bak")
            shutil.copy2(path, bak)
        out_text = updated.replace("\n", eol) if eol == "\r\n" else updated
        path.write_bytes(out_text.encode("utf-8"))

    tag_preview = compacted_nav.splitlines()[0][:96]
    return f"{'DRY-RUN' if dry_run else 'UPDATED'}        : {path.name} -> {tag_preview}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Compacte et masque au scroll le <nav> des pages HTML dans pages/.")
    parser.add_argument("--pages-dir", type=Path, default=Path("pages"), help="Dossier contenant les fichiers HTML")
    parser.add_argument("--dry-run", action="store_true", help="Affiche les changements sans modifier les fichiers")
    parser.add_argument("--no-backup", action="store_true", help="Ne crée pas de copie .nav.bak")
    args = parser.parse_args()

    if not args.pages_dir.is_dir():
        print(f"Dossier introuvable : {args.pages_dir}", file=sys.stderr)
        return 1

    html_files = sorted(
        list(args.pages_dir.glob("*.html")) + list(args.pages_dir.glob("*.htm"))
    )
    if not html_files:
        print(f"Aucun fichier HTML trouvé dans {args.pages_dir}")
        return 0

    updated_count = 0
    for f in html_files:
        status = process_file(f, dry_run=args.dry_run, no_backup=args.no_backup)
        print(status)
        if status.startswith(("UPDATED", "DRY-RUN")):
            updated_count += 1

    print(f"\nRésumé : {updated_count}/{len(html_files)} fichier(s) {'à mettre à jour' if args.dry_run else 'mis à jour'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())