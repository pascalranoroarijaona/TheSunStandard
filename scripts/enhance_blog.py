#!/usr/bin/env python3
import os
import sys
import re
import ssl

try:
    import certifi
    os.environ["SSL_CERT_FILE"] = certifi.where()
    _orig_create_default_context = ssl.create_default_context

    def _custom_create_default_context(purpose=ssl.Purpose.SERVER_AUTH, *, cafile=None, capath=None, cadata=None):
        if cafile is None:
            cafile = certifi.where()
        context = _orig_create_default_context(purpose=purpose, cafile=cafile, capath=capath, cadata=cadata)
        try:
            context.load_verify_locations(cafile=certifi.where())
        except Exception:
            pass
        return context

    ssl.create_default_context = _custom_create_default_context
except ImportError:
    pass

from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
MAX_CONSECUTIVE_FAILURES = 5


def clean_ai_output(text: str) -> str:
    text = re.sub(r"^```html\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^```\s*", "", text, flags=re.MULTILINE)
    return text.strip()


def generate_find_replace_patch(master_content: str) -> str:
    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = f"""
    You are an expert web developer and multi-agent panel (Pro-Advocate, Critical Con-Agent, Neutral Systems Analyst, Synthesis Compromise Agent).
    Your goal is to extend and detail the Horizon Zero 2044 vision, integrating biophysical insights from 'TheSunStandard' and 'WebOfLife'.

    Acronym\tFull Name\tLayer\tFunctional Description
    RNP\tPlanetary Noospheric Network\tL4\tUnified global coordination layer.
    IHA\tHuman-Augmented Intelligence\tL4\tLogistical arbiter managing stocks (L0) and flows (L2) under ethical constraints.
    PO\tOptimism Protocol\tL4\tObjective function optimizing Cardinal Wellbeing Units (WU) instead of GDP.
    PoCA\tProof of Cognitive Alignment\tL4\tHuman counterpart to PoW directing system ethics.
    SMI\tMemetic Immune System\tL4\tCognitive filter mitigating memetic collapse.
    GEQ\tQuantum Entropy Generator\tL4\tPhysical source of randomness preserving unpredictability.
    AD\tAlgorithm of Doubt\tL4\tMechanism contesting internal certainties (anti-ossification).
    IMP\tPlanetary Metabolic Impulse\tL3\tAllocation of real energy surpluses without fiat dilution.
    ZKP\tZero-Knowledge Proofs\tL3\tCryptographic authentication preserving personal privacy.
    RBU\tUniversal Basic Resources\tL3\tAllocation contracts scaled to L0 thermodynamic capacity.
    ECV\tVoluntary Contribution Economy\tL2\tSpontaneous community-evaluated contribution model.
    GLID\tDecentralized Incorruptible Ledger\tL1\tRoot Bitcoin PoW timechain infrastructure.
    PTP\tDeep Time Protocol\tL1\t5D quartz archival persistence.
    PDR\tRadiative Dissipation Sinks\tL0\tThermal dissipation management.
    PMN\tDigital Material Passport\tL0\tCryptographic lifecycle tracking for circular materials.

    CRITICAL INSTRUCTIONS:
    1. Select an existing section, tag, or block from the HTML below and generate a precise Find and Replace patch for that entire section so that HTML tags remain balanced.
    2. Preserve existing JavaScript, CSS, author card, and footer blocks.
    3. Keep a clean semantic HTML structure (<section>, <article>).
    4. Format your output strictly using these exact delimiters, with no extra text outside:

    <<<<FIND
    [Exact copy of an existing snippet from the HTML below]
    >>>>REPLACE
    [The updated snippet containing at least 1000 additional characters of valid HTML, CSS, JS, or LaTeX]

    Current Master HTML Document:
    {master_content}
    """

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.7, max_output_tokens=8192),
    )
    return clean_ai_output(response.text)


def validate_html_integrity(content: str) -> bool:
    """Accepte aussi bien <section class='author-section...'> (harmonize_author.py) que <div class='author-section'>."""
    has_author = ('class="author-section' in content) or ("class='author-section" in content)
    if not has_author:
        print("⚠️ Erreur d'intégrité : Section auteur manquante (class='author-section').")
        return False

    for tag in ["<footer>", "</html>"]:
        if tag not in content:
            print(f"⚠️ Erreur d'intégrité : Balise critique manquante -> {tag}")
            return False
    return True


def apply_patch(original_content: str, patch_response: str) -> tuple[str, int]:
    pattern = r"<<<<FIND\s*(.*?)\s*>>>>REPLACE\s*(.*?)(?=<<<<FIND|\Z)"
    matches = re.findall(pattern, patch_response, re.DOTALL)
    if not matches:
        print("⚠️ Aucun bloc FIND/REPLACE valide détecté.")
        return original_content, 0

    updated_content = original_content
    total_added_chars = 0

    for find_block, replace_block in matches:
        find_block = find_block.strip()
        replace_block = replace_block.strip().replace("<<<<FIND", "").replace(">>>>REPLACE", "")

        if find_block in updated_content:
            char_diff = len(replace_block) - len(find_block)
            temp_content = updated_content.replace(find_block, replace_block, 1)
            if validate_html_integrity(temp_content):
                updated_content = temp_content
                total_added_chars += char_diff
                print(f"✅ Patch appliqué (+{char_diff} caractères).")
            else:
                print("⚠️ Patch rejeté (intégrité HTML compromise).")
        else:
            print("⚠️ Bloc FIND introuvable dans le HTML actuel.")

    return updated_content, total_added_chars


def main():
    html_file = sys.argv[1] if len(sys.argv) > 1 else "pages/horizon-zero-2044.html"
    target_lines = int(sys.argv[2]) if len(sys.argv) > 2 else 15000

    if not GEMINI_API_KEY:
        raise ValueError("La variable d'environnement GEMINI_API_KEY n'est pas définie.")

    output_filename = "horizon-zero-2044-master-extended.html"
    if not os.path.exists(output_filename):
        if not os.path.exists(html_file):
            raise FileNotFoundError(f"Fichier source '{html_file}' introuvable.")
        with open(html_file, "r", encoding="utf-8") as src, open(output_filename, "w", encoding="utf-8") as dst:
            dst.write(src.read())

    iteration = 0
    consecutive_failures = 0
    print(f"🚀 Extension itérative sur '{output_filename}' (cible : {target_lines} lignes, modèle : {GEMINI_MODEL})")

    while True:
        iteration += 1
        with open(output_filename, "r", encoding="utf-8") as f:
            current_content = f.read()

        current_lines = len(current_content.splitlines())
        print(f"\n--- Itération {iteration} | Lignes : {current_lines} / {target_lines} ---")
        if current_lines >= target_lines:
            print(f"🎉 Cible atteinte ({current_lines} lignes) !")
            break

        patch_response = generate_find_replace_patch(current_content)
        updated_content, added_chars = apply_patch(current_content, patch_response)

        if added_chars < 500:
            consecutive_failures += 1
            print(f"⚠️ Gain insuffisant ({added_chars} car.) — échec {consecutive_failures}/{MAX_CONSECUTIVE_FAILURES}.")
            if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                print("🛑 Arrêt de sécurité après trop d'itérations sans progression.")
                break
            continue

        consecutive_failures = 0
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(updated_content)


if __name__ == "__main__":
    main()