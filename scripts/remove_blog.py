#!/usr/bin/env python3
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

    print("\n🎉 Processus de suppression terminé !")

if __name__ == "__main__":
    main()
