import os
import re
import shutil
from pathlib import Path

# ==============================================================================
# CONFIGURATION
# ==============================================================================
# Passe à False quand tu es prêt à appliquer réellement les changements !
DRY_RUN = False

# Dossiers de destination par extension (relatifs à la racine du repo)
DEST_MAPPING = {
    # Images
    ".jpg": "assets/images",
    ".jpeg": "assets/images",
    ".png": "assets/images",
    ".gif": "assets/images",
    ".svg": "assets/images",
    ".webp": "assets/images",
    ".ico": "assets/images",
    # Styles & Scripts JS (au cas où)
    ".css": "assets/css",
    ".js": "assets/js",
    # Documents
    ".pdf": "docs",
    ".docx": "docs",
    ".doc": "docs",
    ".xlsx": "docs",
    ".txt": "docs",
    ".md": "docs",
    # Scripts Python
    ".py": "scripts",
    # Pages HTML secondaires (index.html reste à la racine)
    ".html": "pages",
    ".htm": "pages",
}

# Fichiers à laisser impérativement à la racine
KEEP_AT_ROOT = {
    "index.html",
    "readme.md",
    "license",
    "cname",
    ".gitignore",
    ".nojekyll",
    "reorganize_repo.py",
}

# Dossiers système à ignorer complètement
IGNORE_DIRS = {".git", ".github", "node_modules", "__pycache__", ".vscode", "venv", ".venv", "env", ".env", "virtualenv"}


# ==============================================================================
# FONCTIONS PRINCIPALES
# ==============================================================================

def print_tree(root: Path, title: str):
    """Affiche l'arborescence actuelle du dépôt."""
    print(f"\n{'='*60}\n{title}\n{'='*60}")
    for path in sorted(root.rglob("*")):
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        depth = len(path.relative_to(root).parts) - 1
        indent = "    " * depth
        prefix = "📁 " if path.is_dir() else "📄 "
        print(f"{indent}{prefix}{path.name}")


def plan_moves(root: Path) -> dict[Path, Path]:
    """Calcule la carte des déplacements {ancien_chemin_absolu: nouveau_chemin_absolu}."""
    move_map = {}

    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue

        rel_path = path.relative_to(root)

        # Ignorer les fichiers protégés à la racine
        if len(rel_path.parts) == 1 and path.name.lower() in KEEP_AT_ROOT:
            continue

        ext = path.suffix.lower()
        if ext in DEST_MAPPING:
            target_dir = root / DEST_MAPPING[ext]
            target_path = target_dir / path.name

            # Gestion des doublons de noms (ex: deux fichiers image.png dans des dossiers différents)
            counter = 1
            while target_path in move_map.values() or (target_path.exists() and target_path != path):
                target_path = target_dir / f"{path.stem}_{counter}{path.suffix}"
                counter += 1

            if path != target_path:
                move_map[path] = target_path

    return move_map


def update_references(root: Path, move_map: dict[Path, Path]):
    """Met à jour les liens relatifs dans les fichiers HTML et CSS."""
    print(f"\n{'='*60}\nANALYSE ET MISE À JOUR DES LIENS (HTML / CSS)\n{'='*60}")

    # Regex ciblant src="...", href="...", et url(...)
    attr_pattern = re.compile(r'((?:src|href)\s*=\s*["\'])([^"\']+)(["\'])', re.IGNORECASE)
    css_url_pattern = re.compile(r'(url\(\s*["\']?)([^"\'\)]+)(["\']?\s*\))', re.IGNORECASE)

    # On inspecte tous les fichiers HTML et CSS (qu'ils aient bougé ou non, comme index.html)
    target_files = [
        p for p in root.rglob("*")
        if p.is_file()
        and not any(part in IGNORE_DIRS for part in p.parts)
        and p.suffix.lower() in {".html", ".htm", ".css"}
    ]

    for old_file_path in target_files:
        new_file_path = move_map.get(old_file_path, old_file_path)

        try:
            content = old_file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = old_file_path.read_text(encoding="latin-1")

        changes_in_file = []

        def replace_link(match):
            prefix, raw_link, suffix = match.groups()

            # Ignorer les liens externes, ancres, mailto, data-URI ou chemins absolus racine
            if raw_link.startswith(("http://", "https://", "//", "#", "mailto:", "tel:", "data:", "javascript:")):
                return match.group(0)

            # Séparer le chemin des éventuels paramètres (?v=1) ou ancres (#section)
            link_clean = raw_link.split("#")[0].split("?")[0]
            tail = raw_link[len(link_clean):]

            if not link_clean:
                return match.group(0)

            # Résoudre le chemin cible tel qu'il existait AVANT réorganisation
            if link_clean.startswith("/"):
                old_target = (root / link_clean.lstrip("/")).resolve()
            else:
                old_target = (old_file_path.parent / link_clean).resolve()

            # Vérifier si la cible fait partie des fichiers déplacés
            if old_target in move_map:
                new_target = move_map[old_target]
                # Calculer le nouveau chemin relatif depuis le nouvel emplacement du fichier HTML/CSS
                new_rel_link = os.path.relpath(new_target, start=new_file_path.parent)
                # Forcer les slashs Unix (/) pour le web / GitHub Pages
                new_rel_link = new_rel_link.replace("\\", "/") + tail

                if new_rel_link != raw_link:
                    changes_in_file.append((raw_link, new_rel_link))
                    return f"{prefix}{new_rel_link}{suffix}"

            return match.group(0)

        new_content = attr_pattern.sub(replace_link, content)
        new_content = css_url_pattern.sub(replace_link, new_content)

        if changes_in_file:
            print(f"\n🔗 Dans {old_file_path.relative_to(root)} :")
            for old_l, new_l in changes_in_file:
                print(f"   {old_l}  ──▶  {new_l}")

            if not DRY_RUN:
                old_file_path.write_text(new_content, encoding="utf-8")


def execute_moves(root: Path, move_map: dict[Path, Path]):
    """Déplace physiquement les fichiers et supprime les dossiers devenus vides."""
    print(f"\n{'='*60}\nDÉPLACEMENT DES FICHIERS ({'SIMULATION' if DRY_RUN else 'EXÉCUTION'})\n{'='*60}")

    if not move_map:
        print("Aucun fichier à déplacer.")
        return

    for old_path, new_path in sorted(move_map.items()):
        print(f"📦 {old_path.relative_to(root)}  ──▶  {new_path.relative_to(root)}")
        if not DRY_RUN:
            new_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(old_path), str(new_path))

    # Nettoyage des anciens dossiers vides
    if not DRY_RUN:
        for dirpath, dirnames, filenames in os.walk(root, topdown=False):
            p = Path(dirpath)
            if p == root or any(part in IGNORE_DIRS for part in p.parts):
                continue
            if not any(p.iterdir()):
                p.rmdir()
                print(f"🧹 Dossier vide supprimé : {p.relative_to(root)}")


def main():
    root = Path(__file__).resolve().parent

    # 1. Afficher l'état initial
    print_tree(root, "1. STRUCTURE ACTUELLE DU DÉPÔT")

    # 2. Planifier les déplacements
    move_map = plan_moves(root)

    # 3. Mettre à jour les liens dans le contenu AVANT de déplacer (pour résoudre les anciens chemins)
    update_references(root, move_map)

    # 4. Déplacer les fichiers
    execute_moves(root, move_map)

    if DRY_RUN:
        print("\n⚠️  MODE SIMULATION ACTIVÉ : Aucun fichier n'a été modifié.")
        print("👉 Ouvre le script, passe 'DRY_RUN = False' et relance-le pour appliquer.")
    else:
        print_tree(root, "2. NOUVELLE STRUCTURE DU DÉPÔT")
        print("\n✅ Terminé ! Tu peux vérifier avec 'git status' puis 'git add . && git commit -m \"Reorganize repo\" && git push'.")


if __name__ == "__main__":
    main()