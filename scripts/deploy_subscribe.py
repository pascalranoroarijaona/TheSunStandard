import sys
from pathlib import Path

SCRIPT_NAME = "subscribe-bell.js"
TEST_FILE = Path("pages/ancestral-wisdom.html")

def get_script_tag(path: Path) -> str:
    # Gère automatiquement le chemin relatif selon la profondeur du fichier
    depth = len(path.parts) - 1
    prefix = "../" * depth
    return f'<script defer src="{prefix}assets/js/{SCRIPT_NAME}"></script>'

def inject(path: Path) -> bool:
    if not path.exists():
        print(f"⚠️  Introuvable : {path}")
        return False

    text = path.read_text(encoding="utf-8")
    if SCRIPT_NAME in text:
        print(f"⏭️  Déjà présent : {path}")
        return False
    if "</body>" not in text:
        print(f"⚠️  Balise </body> absente : {path}")
        return False

    tag = get_script_tag(path)
    path.write_text(text.replace("</body>", f"{tag}\n</body>", 1), encoding="utf-8")
    print(f"✅ Injecté : {path}  ({tag})")
    return True

def rollback(path: Path) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if SCRIPT_NAME not in text:
        return False
    tag = get_script_tag(path)
    new_text = text.replace(f"{tag}\n</body>", "</body>").replace(tag, "")
    path.write_text(new_text, encoding="utf-8")
    print(f"↩️  Retiré : {path}")
    return True

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "--phase1"

    if mode == "--phase1":
        print("🚀 PHASE 1 : Test sur un seul article")
        inject(TEST_FILE)

    elif mode == "--phase2":
        print("🚀 PHASE 2 : Déploiement sur tout le repo")
        count = 0
        for p in sorted(Path(".").rglob("*.html")):
            # Ignore les dossiers cachés / build / node_modules
            if any(part.startswith(".") or part == "node_modules" for part in p.parts):
                continue
            if inject(p):
                count += 1
        print(f"\nTerminé : {count} fichier(s) mis à jour.")

    elif mode == "--rollback":
        print("↩️  ROLLBACK : Suppression de subscribe-bell.js partout")
        for p in sorted(Path(".").rglob("*.html")):
            if any(part.startswith(".") or part == "node_modules" for part in p.parts):
                continue
            rollback(p)

    else:
        print("Usage : python deploy_subscribe.py [--phase1 | --phase2 | --rollback]")