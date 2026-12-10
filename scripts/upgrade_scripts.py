#!/usr/bin/env python3
"""
Met à jour tous les scripts de scripts/ pour la nouvelle arborescence :
- pages/ (anciens articles de blog + index_1.html pour l'index du blog)
- assets/images/ (toutes les images)
- assets/js/ (corpus-atlas.js, plot_nervosite.js)
- docs/ (PDFs et documents)
- scripts/ (tous les scripts Python)
"""

from pathlib import Path

def get_repo_root() -> Path:
    here = Path(__file__).resolve().parent
    return here.parent if here.name == "scripts" else here

REPO_ROOT = get_repo_root()
SCRIPTS_DIR = REPO_ROOT / "scripts"

# ==============================================================================
# 1. NOUVEAU scripts/add_blog.py
# ==============================================================================
NEW_ADD_BLOG = '''#!/usr/bin/env python3
"""
Script d'automatisation d'ajout de blogpost avec intelligence Gemini pour TheSunStandard.
Déplace les fichiers source vers leurs nouveaux sous-dossiers (pages/ et assets/images/).
Usage : python3 scripts/add_blog.py <fichier_html> <chemin_image>
Exemple : python3 scripts/add_blog.py weboflife.html weboflife.jpg
"""

import os
import sys
import ssl
import certifi

_orig_create_default_context = ssl.create_default_context

def _custom_create_default_context(purpose=ssl.Purpose.SERVER_AUTH, *, cafile=None, capath=None, cadata=None):
    if cafile is None:
        cafile = certifi.where()
    return _orig_create_default_context(purpose=purpose, cafile=cafile, capath=capath, cadata=cadata)

ssl.create_default_context = _custom_create_default_context

import json
import shutil
import re
from pathlib import Path
from datetime import datetime
from google import genai

def generate_metadata_with_gemini(html_content: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("⚠️ Erreur : Clé GEMINI_API_KEY manquante. Utilisation des métadonnées par défaut.")
        return {
            "title_en": "New Architecture Essay",
            "title_fr": "Nouvel Essai d'Architecture",
            "desc_fr": "Un article explorant l'ingénierie systémique et la thermodynamique.",
            "desc_en": "An article exploring systemic engineering and thermodynamics.",
            "tags_fr": "Thermodynamique & Architecture",
            "tags_en": "Thermodynamics & Architecture"
        }

    client = genai.Client(api_key=api_key)
    prompt = f"""
    Analyse ce contenu de blog HTML et génère un objet JSON strict (sans markdown autour, juste le JSON brut) contenant les clés suivantes :
    - "title_en": Titre accrocheur en anglais (max 10 mots)
    - "title_fr": Titre accrocheur en français (max 10 mots)
    - "desc_fr": Un résumé percutant en français pour la carte du blog (1-2 phrases)
    - "desc_en": Un résumé percutant en anglais pour la carte du blog (1-2 phrases)
    - "tags_fr": Tags de catégorie en français (ex: "Thermodynamique, Biosphère & Bitcoin")
    - "tags_en": Tags de catégorie en anglais (ex: "Thermodynamics, Biosphere & Bitcoin")

    Contenu HTML brut :
    {html_content[:4000]}
    """

    print("🧠 Analyse du blogpost par Gemini pour extraction des métadonnées...")
    try:
        response = client.models.generate_content(
            model='gemini-flash-lite-latest',
            contents=prompt,
        )
        text_response = response.text.strip()
        text_response = re.sub(r"^```json\\s*", "", text_response)
        text_response = re.sub(r"^```\\s*", "", text_response)
        text_response = re.sub(r"\\s*```$", "", text_response)
        return json.loads(text_response)
    except Exception as e:
        print(f"⚠️ Échec de l'appel Gemini ({e}), utilisation de valeurs de repli.")
        return {
            "title_en": "The Web of Life: Open Source Reality",
            "title_fr": "La Toile de la Vie : La Réalité Open Source",
            "desc_fr": "Où la thermodynamique rencontre la conscience planétaire et les blockchains fractales.",
            "desc_en": "Where thermodynamics meets planetary consciousness and fractal blockchains.",
            "tags_fr": "Thermodynamique & Systèmes",
            "tags_en": "Thermodynamics & Systems"
        }

def main():
    if len(sys.argv) < 3:
        print("❌ Utilisation incorrecte.")
        print("Exemple : python3 scripts/add_blog.py weboflife.html weboflife.jpg")
        sys.exit(1)

    html_arg = sys.argv[1]
    img_arg = sys.argv[2]

    repo_root = Path(__file__).resolve().parent.parent
    pages_dir = repo_root / "pages"
    img_dir = repo_root / "assets" / "images"
    pages_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    src_html = repo_root / html_arg if (repo_root / html_arg).exists() else Path(html_arg)
    if not src_html.exists():
        print(f"❌ Erreur : Fichier HTML source introuvable ({html_arg}).")
        sys.exit(1)

    src_img = repo_root / img_arg if (repo_root / img_arg).exists() else Path(img_arg)
    if not src_img.exists():
        print(f"❌ Erreur : Fichier image source introuvable ({img_arg}).")
        sys.exit(1)

    raw_html_content = src_html.read_text(encoding="utf-8")
    meta = generate_metadata_with_gemini(raw_html_content)

    # 1. Déplacement du fichier HTML vers pages/
    target_html_name = src_html.name
    target_html_path = pages_dir / target_html_name
    shutil.move(src_html, target_html_path)
    print(f"📄 Déplacé : {src_html.name} -> pages/{target_html_name}")

    # 2. Déplacement de l'image vers assets/images/
    target_img_name = src_img.name
    target_img_path = img_dir / target_img_name
    shutil.move(src_img, target_img_path)
    print(f"🖼️ Déplacé : {src_img.name} -> assets/images/{target_img_name}")

    now = datetime.now()
    date_en = now.strftime("%B %d, %Y") + f" · {meta['tags_en']}"
    date_fr = now.strftime("%d %B %Y") + f" · {meta['tags_fr']}"
    timeline_date = now.strftime("Blog Post - %B %dth, %Y — ") + meta['tags_en']

    # 3. Mise à jour de pages/index_1.html (ancien blog/index.html)
    blog_index_path = pages_dir / "index_1.html"
    if not blog_index_path.exists():
        print("❌ Erreur : pages/index_1.html est introuvable.")
        sys.exit(1)

    blog_index_content = blog_index_path.read_text(encoding="utf-8")
    match_first_href = re.search(r'<main class="blog-grid">\\s*<a href="([^"]+\\.html)"', blog_index_content)
    old_top_blog = match_first_href.group(1) if match_first_href else None
    print(f"🔍 Ancien article de tête identifié : {old_top_blog}")

    new_article_card = f"""    <!-- NOUVEAU POST : AUTOMATISÉ VIA GEMINI -->
    <a href="{target_html_name}" class="article-card" style="border-color: rgba(0, 225, 255, 0.35); box-shadow: 0 0 25px rgba(0, 225, 255, 0.08);">
        <span class="article-date" style="color: var(--human-cyan);">
            <span lang="en">{date_en}</span>
            <span lang="fr">{date_fr}</span>
        </span>
        
        <img src="../assets/images/{target_img_name}" alt="{meta['title_en']}" style="width: 50%; max-width: 900px; height: auto; border-radius: 8px; border: 1px solid rgba(0, 225, 255, 0.3); margin-bottom: 1.5rem;">
        
        <h2 lang="en">{meta['title_en']}</h2>
        <h2 lang="fr">{meta['title_fr']}</h2>
        
        <p lang="fr">{meta['desc_fr']}</p>
        <p lang="en">{meta['desc_en']}</p>

        <span class="read-more" style="color: var(--human-cyan);">
            <span lang="en">Read architecture essay →</span>
            <span lang="fr">Lire l'essai architectural →</span>
        </span>
    </a>
"""

    grid_marker = '<main class="blog-grid">'
    if grid_marker in blog_index_content:
        blog_index_content = blog_index_content.replace(grid_marker, f"{grid_marker}\\n{new_article_card}")
        blog_index_path.write_text(blog_index_content, encoding="utf-8")
        print("✅ pages/index_1.html mis à jour avec le nouveau post.")
    else:
        print("⚠️ Avertissement : Marqueur <main class='blog-grid'> introuvable dans pages/index_1.html.")

    # 4. Mise à jour du lien "Article Suivant" dans l'ancien dernier article
    if old_top_blog:
        old_blog_path = pages_dir / old_top_blog
        if old_blog_path.exists():
            old_blog_content = old_blog_path.read_text(encoding="utf-8")
            nav_marker = '<div class="article-navigation">'
            nav_card_injection = f"""    <div class="article-navigation">
        <a href="{target_html_name}" class="nav-card">
            <div class="nav-direction"><span lang="fr">Article Suivant →</span><span lang="en">Next Article →</span></div>
            <div class="nav-title"><span lang="fr">{meta['title_fr']}</span><span lang="en">{meta['title_en']}</span></div>
            <img src="../assets/images/{target_img_name}" alt="Article Image" style="width:100%; max-width:280px; border-radius:6px;">
        </a>
"""
            if nav_marker in old_blog_content:
                old_blog_content = old_blog_content.replace(nav_marker, nav_card_injection)
                old_blog_path.write_text(old_blog_content, encoding="utf-8")
                print(f"✅ Lien 'Article Suivant' ajouté dans pages/{old_top_blog}.")

    # 5. Mise à jour de la timeline dans index.html à la racine
    root_index_path = repo_root / "index.html"
    if root_index_path.exists():
        root_index_content = root_index_path.read_text(encoding="utf-8")
        timeline_item = f"""        <div class="timeline-item">
            <p class="timeline-date">{timeline_date}</p>
            <h4 class="timeline-title">
                <a href="pages/{target_html_name}" target="_blank">
                    <span lang="en">{meta['title_en']}</span>
                    <span lang="fr">{meta['title_fr']}</span>
                </a>
            </h4>
            <div>
                <img src="assets/images/{target_img_name}" alt="{meta['title_en']}" style="width: 50%; max-width: 900px; height: auto; border-radius: 8px; border: 1px solid rgba(0, 225, 255, 0.2);">
            </div>
            <p class="timeline-text">
                <span lang="fr">{meta['desc_fr']}</span>
                <span lang="en">{meta['desc_en']}</span>
            </p>
        </div>"""

        if '<div class="timeline">' in root_index_content:
            parts = root_index_content.split('<div class="timeline">')
            timeline_inner = parts[1]
            end_markers = ['</section>', '<footer>', '<div class="footer">', '<div class="container">']
            inserted = False
            for marker in end_markers:
                if marker in timeline_inner:
                    sub_parts = timeline_inner.split(marker)
                    sub_parts[0] = sub_parts[0] + "\\n" + timeline_item + "\\n"
                    parts[1] = marker.join(sub_parts)
                    inserted = True
                    break
            if not inserted:
                parts[1] = timeline_inner + "\\n" + timeline_item + "\\n"

            root_index_content = '<div class="timeline">'.join(parts)
            root_index_path.write_text(root_index_content, encoding="utf-8")
            print("✅ index.html (racine) mis à jour avec le nouvel élément.")
    print("\\n🎉 Processus d'ajout terminé avec succès !")

if __name__ == "__main__":
    main()
'''

# ==============================================================================
# 2. NOUVEAU scripts/remove_blog.py
# ==============================================================================
NEW_REMOVE_BLOG = '''#!/usr/bin/env python3
"""
Script d'automatisation de suppression de blogpost pour TheSunStandard.
Compatible avec la structure pages/ et assets/images/.
Usage : python3 scripts/remove_blog.py <fichier_html> <chemin_image>
Exemple : python3 scripts/remove_blog.py weboflife.html weboflife.jpg
"""

import sys
from pathlib import Path

def main():
    if len(sys.argv) < 3:
        print("❌ Utilisation incorrecte.")
        print("Exemple : python3 scripts/remove_blog.py weboflife.html weboflife.jpg")
        sys.exit(1)

    html_name = Path(sys.argv[1]).name
    img_name = Path(sys.argv[2]).name

    repo_root = Path(__file__).resolve().parent.parent
    pages_dir = repo_root / "pages"
    img_dir = repo_root / "assets" / "images"

    target_html_path = pages_dir / html_name
    target_img_path = img_dir / img_name

    # 1. Suppression physique des fichiers
    if target_html_path.exists():
        target_html_path.unlink()
        print(f"🗑️ Supprimé : pages/{html_name}")
    else:
        print(f"⚠️ Avertissement : Le fichier pages/{html_name} n'existe pas.")

    if target_img_path.exists():
        target_img_path.unlink()
        print(f"🗑️ Supprimé : assets/images/{img_name}")
    else:
        print(f"⚠️ Avertissement : Le fichier assets/images/{img_name} n'existe pas.")

    # 2. Nettoyage dans pages/index_1.html
    blog_index_path = pages_dir / "index_1.html"
    if blog_index_path.exists():
        blog_index_content = blog_index_path.read_text(encoding="utf-8")
        if '<a href="' in blog_index_content:
            parts = blog_index_content.split('<a href="')
            header = parts[0]
            cards = parts[1:]
            new_cards = []
            removed_card = False
            for card in cards:
                if card.startswith(f'{html_name}"'):
                    removed_card = True
                    print(f"✅ Carte article pour {html_name} retirée de pages/index_1.html.")
                else:
                    new_cards.append(card)
            if removed_card:
                blog_index_content = header + '<a href="'.join([''] + new_cards)
                blog_index_path.write_text(blog_index_content, encoding="utf-8")

    # 3. Nettoyage des liens "Article Suivant" dans pages/*.html
    for f in pages_dir.glob("*.html"):
        if f.name in {"index.html", "index_1.html"}:
            continue
        content = f.read_text(encoding="utf-8")
        if html_name in content and '<a href="' in content:
            parts = content.split('<a href="')
            header = parts[0]
            links = parts[1:]
            new_links = []
            cleaned = False
            for link in links:
                if link.startswith(f'{html_name}"'):
                    cleaned = True
                else:
                    new_links.append(link)
            if cleaned:
                content = header + '<a href="'.join([''] + new_links)
                f.write_text(content, encoding="utf-8")
                print(f"✅ Lien de navigation vers {html_name} retiré de pages/{f.name}.")

    # 4. Nettoyage dans index.html à la racine
    root_index_path = repo_root / "index.html"
    if root_index_path.exists():
        root_index_content = root_index_path.read_text(encoding="utf-8")
        if '<div class="timeline">' in root_index_content:
            parts = root_index_content.split('<div class="timeline-item">')
            header = parts[0]
            items = parts[1:]
            new_items = []
            removed_timeline = False
            for item in items:
                if f"pages/{html_name}" in item or f"blog/{html_name}" in item:
                    removed_timeline = True
                    print(f"✅ Élément de timeline correspondant à pages/{html_name} retiré.")
                else:
                    new_items.append(item)
            if removed_timeline:
                root_index_content = header + '<div class="timeline-item">'.join([''] + new_items)
                root_index_path.write_text(root_index_content, encoding="utf-8")
                print("✅ index.html (racine) nettoyé.")

    print("\\n🎉 Processus de suppression terminé !")

if __name__ == "__main__":
    main()
'''

# ==============================================================================
# 3. NOUVEAU scripts/add_js_to_articles.py
# ==============================================================================
NEW_ADD_JS = '''#!/usr/bin/env python3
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

SCRIPT_TAG = '<script defer src="../assets/js/corpus-atlas.js"></script>\\n</body>'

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
        canonical = f'</title>\\n    <link rel="canonical" href="{canonical_url}" />'
        html = html.replace("</title>", canonical, 1)
        updated = True

    if updated:
        fpath.write_text(html, encoding="utf-8")
        print(f"Updated: pages/{fname}")
    else:
        print(f"Already up to date: pages/{fname}")
'''

# ==============================================================================
# 4. PATCH DE scripts/harmonize_author.py
# ==============================================================================
def patch_harmonize_author():
    fpath = SCRIPTS_DIR / "harmonize_author.py"
    if not fpath.exists():
        print("⚠️ scripts/harmonize_author.py introuvable.")
        return

    text = fpath.read_text(encoding="utf-8")

    # Remplacer les chemins d'images dans le template HTML par ../assets/images/
    text = text.replace('src="img/', 'src="../assets/images/')
    text = text.replace("this.src='img/", "this.src='../assets/images/")

    # Mettre à jour get_author_html pour gérer la racine (assets/images/) vs pages/ (../assets/images/)
    old_get_author = '''def get_author_html(img_prefix=""):
    """Retourne le bloc HTML auteur avec le préfixe de chemin d'image adapté (ex: 'blog/' pour ../index.html)."""
    if not img_prefix:
        return UNIFIED_AUTHOR_HTML
    html = UNIFIED_AUTHOR_HTML.replace('src="img/', f'src="{img_prefix}img/')
    html = html.replace("this.src='img/", f"this.src='{img_prefix}img/")
    return html'''

    new_get_author = '''def get_author_html(is_root=False):
    """Retourne le bloc HTML auteur avec le chemin d'image adapté (assets/images/ à la racine, ../assets/images/ dans pages/)."""
    if not is_root:
        return UNIFIED_AUTHOR_HTML
    html = UNIFIED_AUTHOR_HTML.replace('src="../assets/images/', 'src="assets/images/')
    html = html.replace("this.src='../assets/images/", "this.src='assets/images/")
    return html'''

    text = text.replace(old_get_author, new_get_author)
    text = text.replace('def replace_author_block(html_text, img_prefix=""):', 'def replace_author_block(html_text, is_root=False):')
    text = text.replace('author_html = get_author_html(img_prefix)', 'author_html = get_author_html(is_root)')
    text = text.replace('def insert_if_missing(html_text, img_prefix=""):', 'def insert_if_missing(html_text, is_root=False):')

    old_main = '''def main():
    articles = [
        "../index.html",
        "focker-planck.html",
        "HailMary.html",
        "horizon-zero-2044.html",
        "HorizonZeroArchitecture.html",
        "horloge-cosmo-btc-cadran-mu.html",
        "index.html",
        "l-univers-participatif.html",
        "le-monde-est-complexe.html",
        "matrice-inversee.html",
        "nakamoto-riemann.html",
        "nautile-nakamoto.html",
        "ornoir_ornum.html",
        "starship_arche_thermodynamique_c_ur_vibrant.html",
        "weboflife.html",
        "wood-wide-web.html"
    ]

    for fname in articles:
        if not os.path.exists(fname):
            print(f"[IGNORÉ] Fichier introuvable : {fname}")
            continue

        with open(fname, "r", encoding="utf-8") as f:
            content = f.read()

        # Si le fichier est dans le dossier parent (../index.html), ajuster les chemins vers blog/img/
        # (sauf si le dossier racine possède son propre dossier ../img/)
        img_prefix = ""
        if fname.startswith("../") and not os.path.exists("../img"):
            img_prefix = "blog/"

        updated_content, replaced = replace_author_block(content, img_prefix=img_prefix)
        action = "Mis à jour"

        if not replaced:
            updated_content, replaced = insert_if_missing(content, img_prefix=img_prefix)
            action = "Inséré (était absent)"

        if replaced:
            if not os.path.exists(fname + ".bak"):
                shutil.copyfile(fname, fname + ".bak")
            with open(fname, "w", encoding="utf-8") as f:
                f.write(updated_content)
            print(f"[OK - {action}] {fname}")
        else:
            print(f"[ERREUR] Impossible de localiser l'emplacement dans {fname}")'''

    new_main = '''def main():
    from pathlib import Path
    repo_root = Path(__file__).resolve().parent.parent
    pages_dir = repo_root / "pages"

    targets = [(repo_root / "index.html", True)] + [
        (pages_dir / name, False) for name in [
            "age-du-dos-droit.html",
            "ancestral-wisdom.html",
            "fokker-planck.html",
            "HailMary.html",
            "horizon-zero-2044.html",
            "HorizonZeroArchitecture.html",
            "horloge-cosmo-btc-cadran-mu.html",
            "index_1.html",
            "l-univers-participatif.html",
            "le-monde-est-complexe.html",
            "matrice-inversee.html",
            "nakamoto-riemann.html",
            "nautile-nakamoto.html",
            "ornoir_ornum.html",
            "starship_arche_thermodynamique_c_ur_vibrant.html",
            "weboflife.html",
            "wood-wide-web.html"
        ]
    ]

    for fpath, is_root in targets:
        if not fpath.exists():
            print(f"[IGNORÉ] Fichier introuvable : {fpath}")
            continue

        content = fpath.read_text(encoding="utf-8")
        updated_content, replaced = replace_author_block(content, is_root=is_root)
        action = "Mis à jour"

        if not replaced:
            updated_content, replaced = insert_if_missing(content, is_root=is_root)
            action = "Inséré (était absent)"

        if replaced:
            fpath.write_text(updated_content, encoding="utf-8")
            print(f"[OK - {action}] {fpath.relative_to(repo_root)}")
        else:
            print(f"[ERREUR] Impossible de localiser l'emplacement dans {fpath.relative_to(repo_root)}")'''

    text = text.replace(old_main, new_main)
    fpath.write_text(text, encoding="utf-8")
    print("✅ scripts/harmonize_author.py mis à jour.")

# ==============================================================================
# 5. PATCH DE scripts/ots_nostr_sign_all.py
# ==============================================================================
def patch_ots_nostr():
    fpath = SCRIPTS_DIR / "ots_nostr_sign_all.py"
    if not fpath.exists():
        return
    text = fpath.read_text(encoding="utf-8")
    old_block = '''    pdf_files = [
        f for f in glob.glob("**/*.pdf", recursive=True)
        if not f.startswith(".git") and not f.startswith("venv") and not f.startswith(".venv")
    ]'''
    new_block = '''    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_root)
    pdf_files = [
        f for f in glob.glob("**/*.pdf", recursive=True)
        if not any(part in {".git", "venv", ".venv", "env", ".env"} for part in f.split(os.sep))
    ]'''
    if old_block in text:
        text = text.replace(old_block, new_block)
        fpath.write_text(text, encoding="utf-8")
        print("✅ scripts/ots_nostr_sign_all.py mis à jour.")

def main():
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    (SCRIPTS_DIR / "add_blog.py").write_text(NEW_ADD_BLOG, encoding="utf-8")
    print("✅ scripts/add_blog.py mis à jour.")
    (SCRIPTS_DIR / "remove_blog.py").write_text(NEW_REMOVE_BLOG, encoding="utf-8")
    print("✅ scripts/remove_blog.py mis à jour.")
    (SCRIPTS_DIR / "add_js_to_articles.py").write_text(NEW_ADD_JS, encoding="utf-8")
    print("✅ scripts/add_js_to_articles.py mis à jour.")
    patch_harmonize_author()
    patch_ots_nostr()
    print("\\n🎉 Tous les scripts dans scripts/ sont prêts pour la nouvelle arborescence !")

if __name__ == "__main__":
    main()