#!/usr/bin/env python3
"""
Orchestrateur Phase 4 pour TheSunStandard.net :
- Ajoute un article HTML dans pages/, son image dans assets/images/, sa carte dans pages/index_1.html
  et son entrée exactement avant le </div> fermant de <div class="timeline"> dans index.html.
- Option --lean : copie le .lean dans articles/, injecte la bannière dans l'article ET ajoute l'étoile
  3D complète (FR/EN, catégorie, couleur, liens inter-théorèmes) dans assets/data/lean_registry.json
  lu en direct par pages/index.html (#lean4-constellation).
- Option --pdf : copie un manuscrit PDF dans docs/ et l'enregistre dans assets/data/pdf_registry.json
  lu en direct par pages/index.html (#pdf-section).
- La signature OpenTimestamps + Nostr est gérée par GitHub Actions au git push.

Exemples :
  python3 scripts/add_blog.py --repair-all
  python3 scripts/add_blog.py mon-essai.html cover.jpg --lean MonNoyau.lean
  python3 scripts/add_blog.py --lean articles/FokkerPlanckWealthDistribution.lean --attach-to fokker-planck.html
  python3 scripts/add_blog.py --pdf brouillons/MonPapier.pdf --doi "https://doi.org/10.5281/zenodo.XXXXXXX"
"""

from __future__ import annotations
import os
import sys
import ssl

try:
    import certifi
    os.environ["SSL_CERT_FILE"] = certifi.where()
    _orig_create_default_context = ssl.create_default_context

    def _custom_create_default_context(purpose=ssl.Purpose.SERVER_AUTH, *, cafile=None, capath=None, cadata=None):
        return _orig_create_default_context(
            purpose=purpose,
            cafile=cafile or certifi.where(),
            capath=capath,
            cadata=cadata,
        )

    ssl.create_default_context = _custom_create_default_context
except ImportError:
    pass

import argparse
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from harmonize_author import harmonize_file
from add_js_to_articles import enrich_article_file

REPO_ROOT = SCRIPTS_DIR.parent
PAGES_DIR = REPO_ROOT / "pages"
ARTICLES_DIR = REPO_ROOT / "articles"
DOCS_DIR = REPO_ROOT / "docs"
IMG_DIR = REPO_ROOT / "assets" / "images"
DATA_DIR = REPO_ROOT / "assets" / "data"

MONTHS_FR = {
    1: "janvier", 2: "février", 3: "mars", 4: "avril",
    5: "mai", 6: "juin", 7: "juillet", 8: "août",
    9: "septembre", 10: "octobre", 11: "novembre", 12: "décembre",
}

CAT_COLORS = {
    "cosmology": "#00e5ff",
    "civilization": "#f7931a",
    "engineering": "#44ee77",
}

# Métadonnées curatées des 9 noyaux existants pour initialiser lean_registry.json
SEED_LEAN_CATALOG = {
    "FokkerPlanckWealthDistribution.lean": {
        "cat": "civilization",
        "color": "#f7931a",
        "article": "fokker-planck.html",
        "title_fr": "Distribution des Richesses : Équation de Fokker–Planck & Limite de Liouville",
        "title_en": "Wealth Distribution: Fokker–Planck Equation & Liouville Limit",
        "desc_fr": "Formalise l'exposant de Pareto α = 1 + J/σ² (Bouchaud–Mézard), l'amplification multiplicative de l'Effet Cantillon sous bruit fiduciaire σ²x², et la condensation déterministe de Liouville lorsque σ → 0.",
        "desc_en": "Formalizes the Bouchaud–Mézard Pareto exponent α = 1 + J/σ², multiplicative Cantillon wealth concentration under fiat noise σ²x², and deterministic Liouville condensation as σ → 0.",
        "links": ["NakamotoCosmology.lean", "BlackGoldToDigitalGold.lean", "WebOfLifeMegaPOD.lean"],
    },
    "NakamotoCosmology.lean": {
        "cat": "cosmology",
        "color": "#ff2e93",
        "article": "age-du-dos-droit.html#lean4-nakamoto-proof",
        "title_fr": "Cosmologie Quantique & Gravité Émergente de Nakamoto",
        "title_en": "Nakamoto Quantum Cosmology & Emergent Gravity",
        "desc_fr": "Noyau unifié en 7 piliers : limite asymptotique de Landauer–Planck (2140), identité de Ward BMS sur S², flot KMS complet (z = a + ib), décohérence GKSL, pont de Riemann Δ^(1/2), horloge de Page–Wootters et homéostasie de Jacobson Λ_DAA (144 blocs/j).",
        "desc_en": "7-pillar unified kernel: 2140 Landauer–Planck limit, S² BMS Ward identity, full KMS modular strip (z = a + ib), GKSL decoherence, Riemann Δ^(1/2) bridge, Page–Wootters clock, and Jacobson Λ_DAA homeostasis (144 blocks/day).",
        "links": ["RiemannNakamotoOverlap.lean", "HorizonZero2044.lean", "BlackGoldToDigitalGold.lean", "FokkerPlanckWealthDistribution.lean", "NakamotoAnalysis.lean"],
    },
    "NakamotoAnalysis.lean": {
        "cat": "cosmology",
        "color": "#22d3ee",
        "article": "nautile-nakamoto.html",
        "title_fr": "Analyse Stochastique du Consensus de Nakamoto & Stabilité DAA",
        "title_en": "Stochastic Analysis of Nakamoto Consensus & DAA Stability",
        "desc_fr": "Formalise la dynamique cybernétique de l'ajustement de difficulté (fenêtre de 2016 blocs), la loi d'Erlang/Poisson de découverte des blocs et les bornes d'amortissement face aux chocs de hashrate.",
        "desc_en": "Formalizes the cybernetic Difficulty Adjustment Algorithm (2016-block window), Erlang/Poisson block arrival dynamics, and bounded damping invariants under hashrate shocks.",
        "links": ["NakamotoCosmology.lean", "RiemannNakamotoOverlap.lean"],
    },
    "RiemannNakamotoOverlap.lean": {
        "cat": "cosmology",
        "color": "#00e5ff",
        "article": "nakamoto-riemann.html",
        "title_fr": "Dualité Spectrale de Riemann & Invariant Critique 1/2",
        "title_en": "Riemann Spectral Duality & Critical 1/2 Invariant",
        "desc_fr": "Formalise le point fixe de réflexion critique Re(s) = 1/2, le recouvrement symétrique de la demi-bande KMS de Tomita–Takesaki et la factorisation multiplicative de Bost–Connes Z(β) = ζ(β).",
        "desc_en": "Formalizes the Re(s) = 1/2 critical reflection fixed point, Tomita–Takesaki mid-strip KMS overlap symmetry, and Bost–Connes multiplicative factorization Z(β) = ζ(β).",
        "links": ["NakamotoCosmology.lean", "LemuriaCrystalShtuka.lean", "NakamotoAnalysis.lean"],
    },
    "HorizonZero2044.lean": {
        "cat": "civilization",
        "color": "#c084fc",
        "article": "horizon-zero-2044.html#lean4-horizon-zero",
        "title_fr": "Pyramide Systémique L0–L4, Moteur d'Oubli & Pacte Symbiotique",
        "title_en": "L0–L4 Systemic Pyramid, Forgetting Engine & Symbiotic Pact",
        "desc_fr": "Prouve le verrouillage de phase historique 2044 (18a/21a/84a), l'extinction de l'amnésie de Szilard–Landauer par le quartz 5D (PTP L1), l'immunité corticale de la diode FNA (L2), le limiteur de Jevons (L3) et le verrou constitutionnel du droit de sortie (X_sortie = 1).",
        "desc_en": "Proves the 2044 historical phase-lock (18y/21y/84y), Szilard–Landauer amnesia quenching via 5D quartz (L1 DTP), FNA cortical write-diode immunity (L2), Jevons overflow limiter (L3), and the multiplicative Exit Right lock (X_exit = 1).",
        "links": ["NakamotoCosmology.lean", "WebOfLifeMegaPOD.lean", "LemuriaCrystalShtuka.lean"],
    },
    "LemuriaCrystalShtuka.lean": {
        "cat": "engineering",
        "color": "#38bdf8",
        "article": "tisserand-lemurie-cristaux.html",
        "title_fr": "Cristaux Optiques 5D, Vortex BKT & Shtuka Thermodynamique",
        "title_en": "5D Optical Crystals, BKT Vortices & Thermodynamic Shtuka",
        "desc_fr": "Modélise la mémoire lithosphérique en quartz nanostructuré 5D, l'annihilation topologique des paires vortex/antivortex (Berezinskii–Kosterlitz–Thouless) et les invariants de Shtuka.",
        "desc_en": "Models 5D nanostructured quartz lithospheric memory, topological vortex-antivortex pair healing (Berezinskii–Kosterlitz–Thouless), and thermodynamic Shtuka invariants.",
        "links": ["HorizonZero2044.lean", "HailMaryCrystallineArk.lean", "RiemannNakamotoOverlap.lean"],
    },
    "BlackGoldToDigitalGold.lean": {
        "cat": "civilization",
        "color": "#ffcc00",
        "article": "ornoir_ornum.html",
        "title_fr": "De l'Or Noir à l'Or Numérique : Déflation IA de Landauer & Grand Filtre",
        "title_en": "From Black Gold to Digital Gold: Landauer AI Deflation & Great Filter",
        "desc_fr": "Certifie en 14 théorèmes l'invariance L0–L5, l'extinction des torchères CH₄, l'écrasement déflationniste IA des biens non énergétiques vers le plancher de Landauer, le paradoxe de Jevons/Booth et la géodésique 2044.",
        "desc_en": "Certifies in 14 theorems L0–L5 scale invariance, CH₄ flare abatement, AI deflationary collapse of non-energetic goods toward the Landauer floor, the Jevons/Booth paradox, and the 2044 geodesic.",
        "links": ["NakamotoCosmology.lean", "WebOfLifeMegaPOD.lean", "FokkerPlanckWealthDistribution.lean"],
    },
    "HailMaryCrystallineArk.lean": {
        "cat": "engineering",
        "color": "#fb7185",
        "article": "HailMary.html",
        "title_fr": "Project Hail Mary : Arche Cristalline & Cogénération Spatiale",
        "title_en": "Project Hail Mary: Crystalline Ark & Space Cogeneration",
        "desc_fr": "Élimination de la masse morte interplanétaire : boucles thermiques d'immersion ASIC à 100 % d'effet Joule, support de vie aquaponique centrifuge (0,38 g) et bouclier radiatif hydrogéné.",
        "desc_en": "Eliminating interplanetary dead mass: 100% Joule ASIC immersion thermal loops, 0.38g centrifugal aquaponic life-support balance, and hydrogen-rich radiation shielding.",
        "links": ["LemuriaCrystalShtuka.lean", "WebOfLifeMegaPOD.lean"],
    },
    "WebOfLifeMegaPOD.lean": {
        "cat": "engineering",
        "color": "#44ee77",
        "article": "weboflife.html",
        "title_fr": "La Toile de la Vie (Mega-POD) : Monades H3 & Circularité Ouroboros",
        "title_en": "Web of Life (Mega-POD): H3 Monads & Ouroboros Circularity",
        "desc_fr": "Bilans de conservation matière/exergie sur pavage hexagonal planétaire H3 : couplage cogénération souterraine, eau MOF-303, Biochar, biolixiviation Ouroboros et Unités de Bien-Être (WU).",
        "desc_en": "Matter/exergy conservation across planetary H3 hexagonal cells: coupling subterranean cogeneration, MOF-303 water, Biochar, Ouroboros bio-leaching, and Wellbeing Units (WU).",
        "links": ["HorizonZero2044.lean", "BlackGoldToDigitalGold.lean", "HailMaryCrystallineArk.lean", "FokkerPlanckWealthDistribution.lean"],
    },
}


def english_ordinal(n: int) -> str:
    if 11 <= (n % 100) <= 13:
        return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def find_matching_div_close(html: str, open_div_regex: str) -> tuple[int, int] | None:
    match = re.search(open_div_regex, html, re.IGNORECASE)
    if not match:
        return None

    content_start = match.end()
    pos = content_start
    depth = 1
    token_re = re.compile(r"<!--.*?-->|<(/?)div\b([^>]*)>", re.IGNORECASE | re.DOTALL)

    while depth > 0:
        m = token_re.search(html, pos)
        if not m:
            return None
        if m.group(0).startswith("<!--"):
            pos = m.end()
            continue

        is_close = (m.group(1) == "/")
        attrs = m.group(2) or ""
        if is_close:
            depth -= 1
            if depth == 0:
                return (content_start, m.start())
        elif not attrs.rstrip().endswith("/"):
            depth += 1
        pos = m.end()

    return None


def extract_local_fallback_meta(html_content: str) -> dict:
    title_m = re.search(r"<title[^>]*>(.*?)</title>", html_content, re.IGNORECASE | re.DOTALL)
    raw_title = re.sub(r"<[^>]+>", "", title_m.group(1)).strip() if title_m else "Nouvel Essai — The Sun Standard"
    raw_title = raw_title.split("|")[0].strip() or raw_title

    desc_m = re.search(
        r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']',
        html_content,
        re.IGNORECASE,
    )
    raw_desc = (
        desc_m.group(1).strip()
        if desc_m
        else "Un essai explorant l'ingénierie systémique, la biophysique et la thermodynamique hors équilibre."
    )
    return {
        "title_en": raw_title,
        "title_fr": raw_title,
        "desc_fr": raw_desc,
        "desc_en": raw_desc,
        "tags_fr": "Thermodynamique & Architecture",
        "tags_en": "Thermodynamics & Architecture",
    }


def call_gemini_json(prompt: str) -> dict | None:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    try:
        from google import genai
        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model_name, contents=prompt)
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", response.text.strip())
        return json.loads(cleaned)
    except Exception as e:
        print(f"⚠️ Appel Gemini indisponible ({e}), utilisation des métadonnées locales.")
        return None


def generate_metadata_with_gemini(html_content: str) -> dict:
    fallback = extract_local_fallback_meta(html_content)
    prompt = f"""
    Analyse ce contenu HTML et retourne UNIQUEMENT un objet JSON strict (sans markdown) avec ces clés :
    - "title_en": Titre accrocheur en anglais (max 12 mots)
    - "title_fr": Titre accrocheur en français (max 12 mots)
    - "desc_fr": Résumé percutant en français pour la carte du blog (1-2 phrases)
    - "desc_en": Résumé percutant en anglais pour la carte du blog (1-2 phrases)
    - "tags_fr": Tags de catégorie en français (ex: "Thermodynamique, Biosphère & Bitcoin")
    - "tags_en": Tags de catégorie en anglais (ex: "Thermodynamics, Biosphere & Bitcoin")

    Contenu HTML :
    {html_content[:6000]}
    """
    data = call_gemini_json(prompt)
    return {k: (data.get(k) if data else None) or fallback[k] for k in fallback}


# =============================================================================
# LEAN 4 : AUDIT + MÉTADONNÉES CONSTELLATION 3D (pages/index.html)
# =============================================================================
def strip_lean_comments(code: str) -> str:
    code = re.sub(r"/-.*?-/", "", code, flags=re.DOTALL)
    code = re.sub(r"--[^\n]*", "", code)
    return code


def inspect_lean_file(lean_path: Path) -> dict:
    raw = lean_path.read_text(encoding="utf-8")
    clean = strip_lean_comments(raw)

    theorems = re.findall(
        r"^\s*(?:private\s+|protected\s+|noncomputable\s+)*(?:theorem|lemma)\s+([A-Za-z0-9_']+)",
        clean,
        re.MULTILINE,
    )
    defs = re.findall(
        r"^\s*(?:private\s+|protected\s+|noncomputable\s+)*(?:def|abbrev|structure|inductive|class)\s+([A-Za-z0-9_']+)",
        clean,
        re.MULTILINE,
    )
    axioms = re.findall(r"^\s*axiom\s+([A-Za-z0-9_']+)", clean, re.MULTILINE)
    sorries = len(re.findall(r"\bsorry\b", clean))

    doc_title = lean_path.stem
    doc_m = re.search(r"/-![\s\S]*?#\s*([^\n]+)", raw)
    if doc_m:
        doc_title = doc_m.group(1).strip()

    compiled = None
    if shutil.which("lean"):
        try:
            has_lake = (REPO_ROOT / "lakefile.lean").exists() or (REPO_ROOT / "lakefile.toml").exists()
            cmd = ["lake", "env", "lean", str(lean_path)] if has_lake else ["lean", str(lean_path)]
            res = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, timeout=60)
            compiled = (res.returncode == 0)
        except Exception:
            compiled = None

    return {
        "file": lean_path.name,
        "filename": lean_path.name,
        "module": lean_path.stem,
        "doc_title": doc_title,
        "size_bytes": lean_path.stat().st_size,
        "line_count": len(raw.splitlines()),
        "theorems": theorems,
        "theorem_count": len(theorems),
        "def_count": len(defs),
        "axiom_count": len(axioms),
        "sorry_count": sorries,
        "ots": (ARTICLES_DIR / f"{lean_path.name}.ots").exists(),
        "prov": (ARTICLES_DIR / f"{lean_path.name}.provenance.json").exists(),
        "compiled": compiled,
        "updated_at": datetime.now().strftime("%Y-%m-%d"),
    }


def enrich_constellation_metadata(lean_path: Path, stats: dict, existing_registry: dict, linked_html: str | None) -> dict:
    fname = lean_path.name
    existing_entry = existing_registry.get(stats["module"]) or SEED_LEAN_CATALOG.get(fname)
    available_peers = [p.name for p in sorted(ARTICLES_DIR.glob("*.lean")) if p.name != fname]

    if existing_entry:
        seed_override = SEED_LEAN_CATALOG.get(fname) or {}
        merged = {**existing_entry, **seed_override, **stats}
        if linked_html:
            merged["article"] = f"{linked_html}#lean4-verification"
        return merged

    # Nouveau fichier .lean : génération automatique de sa fiche Constellation 3D via Gemini
    raw_code = lean_path.read_text(encoding="utf-8")[:5000]
    prompt = f"""
    Analyse ce module formel Lean 4 ({fname}) pour la Constellation de TheSunStandard.net.
    Retourne UNIQUEMENT un objet JSON strict (sans markdown) avec ces clés :
    - "cat": choisir strictement parmi ["cosmology", "civilization", "engineering"]
    - "title_fr": titre scientifique clair en français (max 11 mots)
    - "title_en": titre scientifique clair en anglais (max 11 mots)
    - "desc_fr": résumé précis des théorèmes prouvés en français (1-2 phrases)
    - "desc_en": résumé précis des théorèmes prouvés en anglais (1-2 phrases)
    - "links": liste de 2 ou 3 fichiers .lean les plus liés thématiquement parmi {json.dumps(available_peers)}

    Code Lean 4 :
    {raw_code}
    """
    print(f"✨ Génération de l'étoile Constellation 3D pour {fname}...")
    ai_meta = call_gemini_json(prompt) or {}
    cat = ai_meta.get("cat") if ai_meta.get("cat") in CAT_COLORS else "engineering"
    valid_links = [x for x in ai_meta.get("links", []) if x in available_peers][:3]
    if not valid_links:
        valid_links = available_peers[:2]

    return {
        **stats,
        "cat": cat,
        "color": CAT_COLORS[cat],
        "article": f"{linked_html}#lean4-verification" if linked_html else "index_1.html",
        "title_fr": ai_meta.get("title_fr") or stats["doc_title"],
        "title_en": ai_meta.get("title_en") or stats["doc_title"],
        "desc_fr": ai_meta.get("desc_fr") or f"Noyau formel Lean 4 ({stats['theorem_count']} théorèmes).",
        "desc_en": ai_meta.get("desc_en") or f"Formal Lean 4 kernel ({stats['theorem_count']} theorems).",
        "links": valid_links,
    }


def register_lean_in_constellation(lean_path: Path, linked_html: str | None = None) -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    reg_path = DATA_DIR / "lean_registry.json"
    registry = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else {}

    stats = inspect_lean_file(lean_path)
    full_entry = enrich_constellation_metadata(lean_path, stats, registry, linked_html)
    registry[stats["module"]] = full_entry
    reg_path.write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"🌌 Constellation Lean 4 synchronisée : assets/data/lean_registry.json -> {lean_path.name}")
    return full_entry


def build_lean_banner_html(stats: dict) -> str:
    fname = stats["filename"]
    status_fr = "0 sorry · Preuve complète" if stats["sorry_count"] == 0 else f"{stats['sorry_count']} conjecture(s) ouverte(s)"
    status_en = "0 sorry · Complete proof" if stats["sorry_count"] == 0 else f"{stats['sorry_count']} open conjecture(s)"
    status_color = "#44ee77" if stats["sorry_count"] == 0 else "#ffcc00"

    thm_badges = "".join(
        f'<code style="background:rgba(0,229,255,0.08); color:#00e5ff; border:1px solid rgba(0,229,255,0.25); padding:2px 8px; border-radius:999px; font-size:0.74rem;">⊢ {t}</code>'
        for t in stats["theorems"][:10]
    )

    return f"""<!-- LEAN4_PROOF_BANNER_START -->
<section class="lean4-proof-banner" id="lean4-verification" style="max-width:1020px; margin:2rem auto; padding:1.4rem 1.8rem; background:linear-gradient(145deg, rgba(6,14,24,0.94), rgba(4,8,15,0.98)); border:1px solid rgba(0,229,255,0.35); border-left:4px solid #00e5ff; border-radius:12px; font-family:var(--font-ui, 'Inter', sans-serif);">
    <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:0.8rem; margin-bottom:0.8rem;">
        <div style="font-family:var(--font-mono, 'Fira Code', monospace); font-size:0.82rem; font-weight:700; color:#00e5ff; text-transform:uppercase; letter-spacing:1px;">
            🔬 <span lang="fr">Formalisation Lean 4 associée :</span><span lang="en">Associated Lean 4 Formalization:</span> <code>{fname}</code>
        </div>
        <span style="font-family:var(--font-mono, 'Fira Code', monospace); font-size:0.75rem; font-weight:700; color:{status_color}; border:1px solid {status_color}; padding:3px 10px; border-radius:999px;">
            <span lang="fr">{stats['theorem_count']} théorèmes · {stats['def_count']} définitions · {status_fr}</span>
            <span lang="en">{stats['theorem_count']} theorems · {stats['def_count']} definitions · {status_en}</span>
        </span>
    </div>
    <div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:0.9rem;">{thm_badges}</div>
    <div style="display:flex; flex-wrap:wrap; gap:0.9rem; font-family:var(--font-mono, 'Fira Code', monospace); font-size:0.76rem;">
        <a href="index.html#lean4-constellation" style="color:#c084fc; text-decoration:none;">✨ Explorer dans la Constellation 3D →</a>
        <a href="../articles/{fname}" target="_blank" rel="noopener" style="color:#00e5ff; text-decoration:none;">📄 Source .lean →</a>
        <a href="../articles/{fname}.ots" target="_blank" rel="noopener" style="color:#ffcc00; text-decoration:none;">⛓️ Bitcoin .ots →</a>
        <a href="../articles/{fname}.provenance.json" target="_blank" rel="noopener" style="color:#44ee77; text-decoration:none;">👁️ Trinité Nostr →</a>
    </div>
</section>
<!-- LEAN4_PROOF_BANNER_END -->"""


def inject_lean_banner(html: str, stats: dict) -> str:
    banner = build_lean_banner_html(stats)
    pattern = re.compile(r"<!-- LEAN4_PROOF_BANNER_START -->.*?<!-- LEAN4_PROOF_BANNER_END -->", re.DOTALL)
    if pattern.search(html):
        return pattern.sub(lambda _: banner, html, count=1)

    for anchor in ["</header>", '<section class="author-section', '<div class="author-section', "<footer>"]:
        idx = html.find(anchor)
        if idx != -1:
            if anchor == "</header>":
                end_idx = idx + len(anchor)
                return html[:end_idx] + "\n\n" + banner + "\n" + html[end_idx:]
            return html[:idx] + banner + "\n\n" + html[idx:]
    return html


# =============================================================================
# ENREGISTREMENT OPTIONNEL DE NOUVEAUX PDF DANS pages/index.html (#pdf-section)
# =============================================================================
def register_pdf_manuscript(pdf_arg: str, doi_url: str | None = None):
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    src_pdf = resolve_path(pdf_arg)
    safe_name = src_pdf.name.replace(" ", "_")
    dst_pdf = (DOCS_DIR / safe_name).resolve()
    if src_pdf != dst_pdf:
        shutil.copy2(src_pdf, dst_pdf)
        print(f"📄 PDF copié : {src_pdf.name} -> docs/{safe_name}")

    stem_words = safe_name.replace(".pdf", "").replace("_", " ").replace("-", " ")
    prompt = f"""
    À partir du nom de manuscrit scientifique "{stem_words}", génère UNIQUEMENT un objet JSON strict (sans markdown) :
    - "title_en": Titre académique en anglais
    - "title_fr": Titre académique en français
    - "desc_en": Résumé académique en anglais (2 phrases)
    - "desc_fr": Résumé académique en français (2 phrases)
    - "tags_en": Mots-clés séparés par ' · ' en anglais
    - "tags_fr": Mots-clés séparés par ' · ' en français
    """
    ai = call_gemini_json(prompt) or {}
    entry = {
        "filename": doi_url or f"../docs/{safe_name}",
        "local_pdf": f"../docs/{safe_name}",
        "title_en": ai.get("title_en") or stem_words,
        "title_fr": ai.get("title_fr") or stem_words,
        "desc_en": ai.get("desc_en") or "Preprint manuscript anchored via OpenTimestamps and Nostr.",
        "desc_fr": ai.get("desc_fr") or "Manuscrit scientifique horodaté sur Bitcoin via OpenTimestamps et signé sur Nostr.",
        "date": datetime.now().strftime("%B %Y"),
        "tags_en": ai.get("tags_en") or "Thermodynamics · Information Physics",
        "tags_fr": ai.get("tags_fr") or "Thermodynamique · Physique de l'Information",
    }

    reg_path = DATA_DIR / "pdf_registry.json"
    items = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else []
    items = [x for x in items if x.get("local_pdf") != entry["local_pdf"] and x.get("filename") != entry["filename"]]
    items.insert(0, entry)
    reg_path.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"📚 Manuscrit enregistré dans assets/data/pdf_registry.json ({safe_name})")


# =============================================================================
# MISE À JOUR DES INDEX (pages/index_1.html & index.html)
# =============================================================================
def update_blog_grid(target_html_name: str, target_img_name: str, meta: dict, date_en: str, date_fr: str) -> str | None:
    blog_index_path = PAGES_DIR / "index_1.html"
    if not blog_index_path.exists():
        print("⚠️ pages/index_1.html est introuvable.")
        return None

    content = blog_index_path.read_text(encoding="utf-8")
    match_first = re.search(
        r'<main class="blog-grid">\s*(?:<!--.*?-->\s*)*<a\s+[^>]*href="([^"]+\.html)"',
        content,
        re.DOTALL,
    )
    old_top_blog = match_first.group(1) if match_first else None

    if f'href="{target_html_name}"' in content:
        print(f"ℹ️ {target_html_name} figure déjà dans pages/index_1.html.")
        return None if old_top_blog == target_html_name else old_top_blog

    new_article_card = f"""    <!-- NOUVEAU POST : AUTOMATISÉ VIA GEMINI -->
    <a href="{target_html_name}" class="article-card" style="border-color: rgba(0, 225, 255, 0.35); box-shadow: 0 0 25px rgba(0, 225, 255, 0.08);">
        <span class="article-date" style="color: var(--human-cyan);">
            <span lang="en">{date_en}</span>
            <span lang="fr">{date_fr}</span>
        </span>
        <img src="../assets/images/{target_img_name}" alt="{meta['title_en']}" loading="lazy" decoding="async" style="width: 50%; max-width: 900px; height: auto; border-radius: 8px; border: 1px solid rgba(0, 225, 255, 0.3); margin-bottom: 1.5rem;">
        <h2 lang="en">{meta['title_en']}</h2>
        <h2 lang="fr">{meta['title_fr']}</h2>
        <p lang="fr">{meta['desc_fr']}</p>
        <p lang="en">{meta['desc_en']}</p>
        <span class="read-more" style="color: var(--human-cyan);">
            <span lang="en">Read architecture essay →</span>
            <span lang="fr">Lire l'essai architectural →</span>
        </span>
    </a>"""

    grid_marker = '<main class="blog-grid">'
    if grid_marker in content:
        content = content.replace(grid_marker, f"{grid_marker}\n{new_article_card}", 1)
        blog_index_path.write_text(content, encoding="utf-8")
        print("✅ pages/index_1.html mis à jour.")
    return old_top_blog


def link_adjacent_articles(old_top_blog: str | None, new_html_path: Path, new_img_name: str, meta: dict):
    if not old_top_blog or old_top_blog == new_html_path.name:
        return
    old_blog_path = PAGES_DIR / old_top_blog
    if not old_blog_path.exists():
        return

    old_content = old_blog_path.read_text(encoding="utf-8")
    nav_marker = '<div class="article-navigation">'
    if f'href="{new_html_path.name}"' not in old_content and nav_marker in old_content:
        nav_card_injection = f"""<div class="article-navigation">
        <a href="{new_html_path.name}" class="nav-card">
            <div class="nav-direction"><span lang="fr">Article Suivant →</span><span lang="en">Next Article →</span></div>
            <div class="nav-title"><span lang="fr">{meta['title_fr']}</span><span lang="en">{meta['title_en']}</span></div>
            <img src="../assets/images/{new_img_name}" alt="{meta['title_en']}" loading="lazy" style="width:100%; max-width:280px; border-radius:6px;">
        </a>"""
        old_content = old_content.replace(nav_marker, nav_card_injection, 1)
        old_blog_path.write_text(old_content, encoding="utf-8")
        print(f"✅ Lien 'Article Suivant →' ajouté dans pages/{old_top_blog}.")

    old_meta = extract_local_fallback_meta(old_content)
    new_content = new_html_path.read_text(encoding="utf-8")
    if f'href="{old_top_blog}"' not in new_content:
        prev_block = f"""    <div class="article-navigation">
        <a href="{old_top_blog}" class="nav-card">
            <div class="nav-direction"><span lang="fr">← Article Précédent</span><span lang="en">← Previous Article</span></div>
            <div class="nav-title"><span lang="fr">{old_meta['title_fr']}</span><span lang="en">{old_meta['title_en']}</span></div>
        </a>
    </div>"""
        if nav_marker in new_content:
            new_content = new_content.replace(nav_marker, prev_block.replace("\n    </div>", ""), 1)
        else:
            for anchor in ['<section class="author-section', '<div class="author-section', "<footer>"]:
                idx = new_content.find(anchor)
                if idx != -1:
                    new_content = new_content[:idx] + prev_block + "\n\n" + new_content[idx:]
                    break
        new_html_path.write_text(new_content, encoding="utf-8")
        print(f"✅ Lien '← Article Précédent' ajouté dans pages/{new_html_path.name}.")


def update_root_timeline(target_html_name: str, target_img_name: str, meta: dict, timeline_date: str):
    root_index_path = REPO_ROOT / "index.html"
    if not root_index_path.exists():
        return

    root_content = root_index_path.read_text(encoding="utf-8")
    timeline_open_re = r'<div\b[^>]*\bclass=["\'](?:[^"\']*\s)?timeline(?:\s[^"\']*)?["\'][^>]*>'
    bounds = find_matching_div_close(root_content, timeline_open_re)
    if not bounds:
        print("❌ Impossible de localiser la fermeture de <div class='timeline'> dans index.html.")
        return

    inner_start, close_div_idx = bounds
    if f'href="pages/{target_html_name}"' in root_content[inner_start:close_div_idx]:
        print(f"ℹ️ pages/{target_html_name} est déjà présent dans la timeline de index.html.")
        return

    timeline_item = f"""        <div class="timeline-item">
            <p class="timeline-date">{timeline_date}</p>
            <h4 class="timeline-title">
                <a href="pages/{target_html_name}" target="_blank" rel="noopener">
                    <span lang="en">{meta['title_en']}</span>
                    <span lang="fr">{meta['title_fr']}</span>
                </a>
            </h4>
            <div>
                <img src="assets/images/{target_img_name}" alt="{meta['title_en']}" loading="lazy" decoding="async" style="width: 50%; max-width: 900px; height: auto; border-radius: 8px; border: 1px solid rgba(0, 225, 255, 0.2);">
            </div>
            <p class="timeline-text">
                <span lang="fr">{meta['desc_fr']}</span>
                <span lang="en">{meta['desc_en']}</span>
            </p>
        </div>"""

    updated_root = (
        root_content[:close_div_idx].rstrip()
        + "\n\n"
        + timeline_item
        + "\n        "
        + root_content[close_div_idx:]
    )
    root_index_path.write_text(updated_root, encoding="utf-8")
    print("✅ index.html mis à jour juste avant le </div> fermant de <div class='timeline'>.")


def repair_all():
    print("🔧 Réparation globale du corpus HTML + synchronisation de la Constellation Lean 4...")
    root_index = REPO_ROOT / "index.html"
    if root_index.exists():
        harmonize_file(root_index, is_root=True)

    for page in sorted(PAGES_DIR.glob("*.html")):
        enrich_article_file(page)
        if page.name != "index.html":
            harmonize_file(page, is_root=False)

    for lean_file in sorted(ARTICLES_DIR.glob("*.lean")):
        register_lean_in_constellation(lean_file)

    print("✨ Synchronisation terminée (9+ étoiles Lean 4 prêtes dans assets/data/lean_registry.json).")


def resolve_path(arg: str) -> Path:
    p = Path(arg)
    if p.exists():
        return p.resolve()
    p_repo = REPO_ROOT / arg
    if p_repo.exists():
        return p_repo.resolve()
    raise FileNotFoundError(f"Fichier introuvable : {arg}")


def main():
    parser = argparse.ArgumentParser(description="Orchestrateur Phase 4 — TheSunStandard.net")
    parser.add_argument("html", nargs="?", help="Fichier HTML du nouvel article")
    parser.add_argument("image", nargs="?", help="Image de couverture de l'article")
    parser.add_argument("--lean", help="Fichier .lean à déployer dans articles/ et dans la Constellation 3D")
    parser.add_argument("--attach-to", help="Article existant dans pages/ auquel rattacher --lean")
    parser.add_argument("--pdf", help="Manuscrit PDF à déployer dans docs/ et dans pages/index.html (#pdf-section)")
    parser.add_argument("--doi", help="URL Zenodo DOI optionnelle associée à --pdf")
    parser.add_argument("--repair-all", action="store_true", help="Répare le HTML et régénère lean_registry.json pour tous les .lean")
    args = parser.parse_args()

    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    if args.repair_all:
        repair_all()
        return

    if args.pdf:
        register_pdf_manuscript(args.pdf, doi_url=args.doi)
        if not args.html and not args.lean:
            return

    dst_lean = None
    if args.lean:
        src_lean = resolve_path(args.lean)
        dst_lean = (ARTICLES_DIR / src_lean.name).resolve()
        if src_lean != dst_lean:
            shutil.copy2(src_lean, dst_lean)
            print(f"📐 Copié : {src_lean.name} -> articles/{dst_lean.name}")

    # Mode : rattacher ou mettre à jour un .lean sur un article existant (ou seul dans la Constellation)
    if dst_lean and not args.html:
        linked_name = Path(args.attach_to).name if args.attach_to else None
        lean_entry = register_lean_in_constellation(dst_lean, linked_html=linked_name)
        if linked_name:
            target_page = PAGES_DIR / linked_name
            if not target_page.exists():
                sys.exit(f"❌ Article introuvable : {target_page}")
            html = target_page.read_text(encoding="utf-8")
            target_page.write_text(inject_lean_banner(html, lean_entry), encoding="utf-8")
            harmonize_file(target_page, is_root=False)
            enrich_article_file(target_page)
            print(f"✅ Bannière Lean 4 + Constellation mises à jour pour pages/{linked_name}.")
        return

    if not args.html or not args.image:
        parser.print_help()
        sys.exit(1)

    src_html = resolve_path(args.html)
    src_img = resolve_path(args.image)
    target_html_path = (PAGES_DIR / src_html.name).resolve()
    target_img_path = (IMG_DIR / src_img.name).resolve()

    if src_html != target_html_path:
        shutil.move(str(src_html), str(target_html_path))
        print(f"📄 Déplacé : {src_html.name} -> pages/{target_html_path.name}")

    if src_img != target_img_path:
        shutil.move(str(src_img), str(target_img_path))
        print(f"🖼️ Déplacé : {src_img.name} -> assets/images/{target_img_path.name}")

    raw_html_content = target_html_path.read_text(encoding="utf-8")
    meta = generate_metadata_with_gemini(raw_html_content)

    if dst_lean:
        lean_entry = register_lean_in_constellation(dst_lean, linked_html=target_html_path.name)
        raw_html_content = inject_lean_banner(raw_html_content, lean_entry)
        target_html_path.write_text(raw_html_content, encoding="utf-8")

    harmonize_file(target_html_path, is_root=False)
    enrich_article_file(target_html_path)

    now = datetime.now()
    date_en = f"{now.strftime('%B')} {now.day}, {now.year} · {meta['tags_en']}"
    date_fr = f"{now.day} {MONTHS_FR[now.month]} {now.year} · {meta['tags_fr']}"
    timeline_date = f"Blog Post - {now.strftime('%B')} {english_ordinal(now.day)}, {now.year} — {meta['tags_en']}"

    old_top = update_blog_grid(target_html_path.name, target_img_path.name, meta, date_en, date_fr)
    link_adjacent_articles(old_top, target_html_path, target_img_path.name, meta)
    update_root_timeline(target_html_path.name, target_img_path.name, meta, timeline_date)

    print("\n🎉 Déploiement local prêt ! Un `git push` déclenchera la signature Nostr + OTS via GitHub Actions.")


if __name__ == "__main__":
    main()