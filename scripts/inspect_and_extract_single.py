#!/usr/bin/env python3
"""
inspect_and_extract_single.py
Opère directement sur le grand fichier unique pages/jumeau-numerique-celeste.html :
  1. Audite l'intégrité du DOM (collisions d'ID, doublons de sections, parité FR/EN, MathJax).
  2. Option --dedup-part04 : supprime automatiquement la seconde copie accidentelle de la Part 04.
  3. Extrait tous les fichiers embarqués vers :
       - articles/CelestialDigitalTwin.lean
       - tests/test_celestial_twin.py
       - scripts/build_and_qa_celestial.py (si Part 05 présente)
       - docker-lab/{docker-compose.yml, Dockerfile, run_experiments.sh, Makefile}
       - docker-lab/scripts/{lab_viz_server.py, test_celestial_twin.py}

Usage :
  python inspect_and_extract_single.py --html pages/jumeau-numerique-celeste.html --dedup-part04
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import stat
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


class SingleFileDOMAuditor(HTMLParser):
    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"
    }
    RAW_TEXT_TAGS = {"script", "style", "pre", "code", "textarea"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.lang_counts: Counter[str] = Counter()
        self.imgs_missing_alt: list[str] = []
        self.meta_images: list[str] = []
        self.math_blocks: list[str] = []
        self.doctype_count: int = 0

        self._stack: list[str] = []
        self._math_depth: int = 0
        self._math_buf: list[str] = []

    def handle_decl(self, decl: str) -> None:
        if decl.lower().startswith("doctype"):
            self.doctype_count += 1

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        amap = {k.lower(): (v or "") for k, v in attrs}

        if amap.get("id", "").strip():
            self.ids.append(amap["id"].strip())

        if t != "html" and amap.get("lang", "").strip().lower() in ("fr", "en"):
            self.lang_counts[amap["lang"].strip().lower()] += 1

        if t == "img" and not amap.get("alt", "").strip():
            self.imgs_missing_alt.append(amap.get("src", "<unknown>"))

        if t == "meta":
            prop = amap.get("property", "") or amap.get("name", "")
            if prop in ("og:image", "twitter:image") and amap.get("content"):
                self.meta_images.append(amap["content"])

        classes = set(amap.get("class", "").split())
        if "math-block" in classes:
            self._math_depth = 1
            self._math_buf = []
        elif self._math_depth > 0 and t not in self.VOID_TAGS:
            self._math_depth += 1

        if t not in self.VOID_TAGS:
            self._stack.append(t)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if self._math_depth > 0 and t not in self.VOID_TAGS:
            self._math_depth -= 1
            if self._math_depth == 0:
                self.math_blocks.append("".join(self._math_buf).strip())
                self._math_buf = []
        if self._stack and self._stack[-1] == t:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        if self._math_depth > 0:
            self._math_buf.append(data)


def deduplicate_part04_if_needed(src: str) -> tuple[str, bool]:
    """Supprime un bloc PART 04 collé deux fois consécutivement entre deux marqueurs PART_05_INSERTION_POINT."""
    marker = "<!-- PART_05_INSERTION_POINT"
    positions = [m.start() for m in re.finditer(re.escape(marker), src)]
    if len(positions) >= 2:
        first_end_line = src.find("\n", positions[0])
        second_end_line = src.find("\n", positions[1])
        if first_end_line != -1 and second_end_line != -1:
            between = src[first_end_line:second_end_line]
            if "celestial-part04-stylesheet" in between and "celestial-part05-stylesheet" not in between:
                cleaned = src[: first_end_line + 1] + src[second_end_line + 1 :]
                return cleaned, True
    return src, False


def detect_parts_presence(src: str) -> dict[str, bool]:
    return {
        "part_01_socle": 'id="celestial-part01-engine"' in src,
        "part_02_holographie_lqg": 'id="celestial-part02-engine"' in src,
        "part_03_lightning_audit": 'id="celestial-part03-engine"' in src,
        "part_04_mars_lean4_pytest": 'id="celestial-part04-engine"' in src,
        "part_05_webgl_build_qa": 'id="celestial-part05-engine"' in src,
        "part_06_docker_closing": 'id="celestial-part06-engine"' in src,
    }


def extract_pre_by_id(src: str, elem_id: str) -> str | None:
    pattern = rf'<pre[^>]*id="{re.escape(elem_id)}"[^>]*>(.*?)</pre>'
    m = re.search(pattern, src, flags=re.DOTALL | re.IGNORECASE)
    return (html.unescape(m.group(1)).strip() + "\n") if m else None


def extract_panel_pre(src: str, panel_id: str) -> str | None:
    pattern = rf'<div[^>]*id="{re.escape(panel_id)}"[^>]*>\s*<pre[^>]*>(.*?)</pre>'
    m = re.search(pattern, src, flags=re.DOTALL | re.IGNORECASE)
    return (html.unescape(m.group(1)).strip() + "\n") if m else None


def extract_js_template_literal(src: str, const_name: str) -> str | None:
    pattern = rf"const\s+{re.escape(const_name)}\s*=\s*`(.*?)`;"
    m = re.search(pattern, src, flags=re.DOTALL)
    return (m.group(1).strip() + "\n") if m else None


def split_runner_and_makefile(raw_runner: str) -> tuple[str, str]:
    if "# Makefile compagnon" not in raw_runner:
        return raw_runner, ""
    idx = raw_runner.index("# ----")
    sh_part = raw_runner[:idx].rstrip() + "\n"
    mk_lines: list[str] = []
    for line in raw_runner[idx:].splitlines():
        if line.startswith("# .PHONY") or (mk_lines and line.startswith("# ")):
            uncommented = line[2:]
            if uncommented.startswith("    ") or uncommented.startswith("\t"):
                uncommented = "\t" + uncommented.lstrip()
            mk_lines.append(uncommented)
    return sh_part, "\n".join(mk_lines).strip() + "\n"


def write_lf(path: Path, content: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.replace("\r\n", "\n").encode("utf-8"))
    if executable:
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"  [EXTRAIT] {path} ({len(content.splitlines())} lignes)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit & extraction depuis jumeau-numerique-celeste.html unique")
    ap.add_argument("--html", type=Path, default=Path("pages/jumeau-numerique-celeste.html"))
    ap.add_argument("--out-root", type=Path, default=Path("."))
    ap.add_argument("--dedup-part04", action="store_true", help="Purge la copie en double de Part 04 si détectée")
    args = ap.parse_args()

    if not args.html.is_file():
        print(f"Erreur : fichier introuvable -> {args.html}", file=sys.stderr)
        return 1

    src = args.html.read_text(encoding="utf-8")

    if args.dedup_part04:
        src, removed = deduplicate_part04_if_needed(src)
        if removed:
            args.html.write_bytes(src.replace("\r\n", "\n").encode("utf-8"))
            print(f"[FIX] Copie redondante de la Part 04 purgée dans {args.html}")

    # 1. Audit du grand fichier
    auditor = SingleFileDOMAuditor()
    auditor.feed(src)
    id_counts = Counter(auditor.ids)
    dups = {k: v for k, v in id_counts.items() if v > 1}
    parts_map = detect_parts_presence(src)
    missing_parts = [k for k, present in parts_map.items() if not present]
    empty_math = [i for i, b in enumerate(auditor.math_blocks, 1) if "$$" not in b and "\\[" not in b]

    fr_n, en_n = auditor.lang_counts["fr"], auditor.lang_counts["en"]
    diff_pct = (abs(fr_n - en_n) / max(1, max(fr_n, en_n))) * 100.0

    report = {
        "file": str(args.html),
        "line_count": len(src.splitlines()),
        "sha256": hashlib.sha256(src.encode("utf-8")).hexdigest(),
        "doctype_count": auditor.doctype_count,
        "parts_present": parts_map,
        "missing_parts": missing_parts,
        "unique_ids": len(id_counts),
        "duplicate_ids": dups,
        "about_count": id_counts.get("about", 0),
        "lang_parity": {"fr": fr_n, "en": en_n, "diff_pct": round(diff_pct, 2)},
        "math_blocks_total": len(auditor.math_blocks),
        "empty_math_blocks": empty_math,
        "imgs_missing_alt": auditor.imgs_missing_alt,
    }

    print("=== 1. RAPPORT D'AUDIT DU GRAND FICHIER HTML ===")
    print(json.dumps(report, indent=2, ensure_ascii=False))

    # 2. Extraction des fichiers embarqués depuis le fichier unique
    print("\n=== 2. EXTRACTION DES SCRIPTS, TESTS, LEAN 4 & DOCKER-LAB ===")
    root = args.out_root

    lean_src = extract_js_template_literal(src, "RAW_CELESTIAL_LEAN4")
    if lean_src:
        write_lf(root / "articles" / "CelestialDigitalTwin.lean", lean_src)

    pytest_src = extract_pre_by_id(src, "code-pytest-celestial")
    if pytest_src:
        write_lf(root / "tests" / "test_celestial_twin.py", pytest_src)
        write_lf(root / "docker-lab" / "scripts" / "test_celestial_twin.py", pytest_src)

    build_qa_src = extract_pre_by_id(src, "code-build-qa-py")
    if build_qa_src:
        write_lf(root / "scripts" / "build_and_qa_celestial.py", build_qa_src, executable=True)
    else:
        print("  [INFO] Part 05 absente : scripts/build_and_qa_celestial.py non trouvé dans ce fichier.")

    compose_src = extract_panel_pre(src, "dkr-panel-compose")
    dockerfile_src = extract_panel_pre(src, "dkr-panel-dockerfile")
    runner_raw = extract_panel_pre(src, "dkr-panel-runner")
    viz_src = extract_panel_pre(src, "dkr-panel-vizserver")

    if compose_src and dockerfile_src and runner_raw and viz_src:
        run_sh, makefile = split_runner_and_makefile(runner_raw)
        write_lf(root / "docker-lab" / "docker-compose.yml", compose_src)
        write_lf(root / "docker-lab" / "Dockerfile", dockerfile_src)
        write_lf(root / "docker-lab" / "run_experiments.sh", run_sh, executable=True)
        if makefile.strip():
            write_lf(root / "docker-lab" / "Makefile", makefile)
        write_lf(root / "docker-lab" / "scripts" / "lab_viz_server.py", viz_src, executable=True)

    report_path = root / "build" / "qa_single_file_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nRapport enregistré sous : {report_path}")

    if dups or missing_parts or empty_math or auditor.doctype_count != 1:
        print("\n[ATTENTION] Des anomalies structurelles subsistent (voir missing_parts / duplicate_ids ci-dessus).")
        return 2
    print("\n[SUCCÈS] Grand fichier HTML intègre et artefacts extraits.")
    return 0


if __name__ == "__main__":
    sys.exit(main())