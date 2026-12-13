import os
import sys
import re

# =============================================================================
# HARD Windows SSL / Certifi Bypass (Must be at the absolute top)
# =============================================================================
import ssl
import certifi

os.environ['SSL_CERT_FILE'] = certifi.where()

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

import requests
from google import genai
from google.genai import types

GITHUB_USERNAME = "pascalranoroarijaona"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

def fetch_recent_repositories(username, limit=10):
    url = f"https://api.github.com/users/{username}/repos?sort=updated&direction=desc"
    response = requests.get(url)
    response.raise_for_status()
    repos = response.json()
    return [repo['clone_url'] for repo in repos[:limit]]

def process_repository_files(repo_url):
    print(f"Processing repository: {repo_url}")
    return ""

def clean_ai_output(text):
    """Retire les balises markdown superflues si l'IA enrobe sa réponse."""
    text = re.sub(r"^```html\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^```\s*", "", text, flags=re.MULTILINE)
    return text.strip()

def generate_find_replace_patch(master_content):
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""
    You are an expert web developer and multi-agent panel (Pro-Advocate, Critical Con-Agent, Neutral Systems Analyst, Synthesis Compromise Agent).
    Your goal is to radically extend and detail the Horizon Zero 2044 vision, accelerating science by 500 years (e.g., resolving Navier-Stokes, Kardashev Type I/II scaling, quantum entropy, and Noospheric architecture), integrating insights from 'TheSunStandard' and 'WebOfLife'. But you can update all the layers and extend all the ideas in the document brainstorming with the 4 agents model and all protocols
    Acronym	Full Name	Layer	Functional Description
    RNP	Planetary Noospheric Network	L4	Unified global consciousness. Broadband synthetic telepathy connecting human minds via DNI.
    IHA	Human-Augmented Intelligence	L4	The logistical arbiter (AGI) managing stocks (L0) and flows (L2) under Noospheric ethical constraints.
    PO	Optimism Protocol	L4	HAI objective function maximizing the Cardinal Wellbeing Unit (WU) instead of GDP.
    PoCA	Proof of Cognitive Alignment	L4	Human counterpart to PoW. Concentrated "Flow" directing the system's ethics.
    SMI	Memetic Immune System	L4	Cognitive filter (AI) blocking ideological viruses and memetic collapse (wireheading).
    GEQ	Quantum Entropy Generator	L4	Physical source of chaos (cosmic noise) ensuring the system remains mathematically unpredictable.
    AD	Algorithm of Doubt	L4	Mechanism forcing the HAI to continuously contest its own certainties (anti-ossification).
    MSC	Conflict Modeling and Simulation	L4	High-fidelity predictive models de-escalating social conflicts before the breaking point.
    PCV	Voluntary Chaos Protocol	L4	The inalienable right to creative friction, art, and error (systemic anti-fragility).
    PEV	Voluntary Engagement Protocol	L4	Framework ensuring all contributions are freely chosen, eliminating economic coercion.
    TDP	Personal Availability Time	L4	Metric of free time liberated by HAI automation for noospheric engagement.
    IMP	Planetary Metabolic Impulse	L3	Replacement for *Quantitative Easing*. Injection of real energy surpluses without financial inflation.
    ZKP	Zero-Knowledge Proofs	L3	Cryptography ensuring authentication without revealing private data (foundation of the JNP).
    JNP	Patient Digital Twin	L3	Offline personal biometric simulation, guaranteeing absolute medical privacy via ZKP.
    RBU	Universal Basic Resources	L3	Automated allocation contracts (energy, NBU, shelter) calculated on L0 thermodynamic capacity.
    SBU	Universal Basic Health	L3	Unconditional access to curative and preventive genomic treatments managed by HAI.
    LBU	Universal Basic Longevity	L3	Civilizational threshold where aging and premature disease have been eradicated (via UBH).
    IND	Direct Neural Interface	L2	Bio-electric connection (via graphene laces) of the human to the Noosphere and material network.
    OCR	Relativistic Coherence Wave	L2	Phase alignment buffer (130ms) preventing planetary memetic fragmentation due to the speed of light.
    ECV	Voluntary Contribution Economy	L2	New paradigm where wage labor is replaced by spontaneous community-evaluated contribution.
    CR	Reputation Capital	L2	Valuation metric of the ECV (non-fiat), streaming instantaneously via the Lightning network.
    CCBU	Universal Basic Computation	L2	Unconditional and instant access to raw compute power and Noosphere memory banks.
    GLID	Decentralized Incorruptible Ledger	L1	The root Bitcoin PoW infrastructure: the memetic Lorentz frame guaranteeing truth.
    VAD	Decentralized Algorithmic Truth	L1	Global protocol philosophy: incorruptible mathematical and thermodynamic emergent consensus.
    PTP	Deep Time Protocol	L1	Lithospheric etching of the GLID (5D quartz crystals) guaranteeing historical persistence (10,000+ yrs).
    GT	Telluric Guardians	L0	Humans transferring consciousness (via DNI) into spatial infrastructure to protect the biosphere.
    CDP	Planetary Defence Corps	L0	Orbital swarm (shields, lasers) piloted by GTs to intercept CMEs and asteroids (Kardashev I Security).
    PDR	Radiative Dissipation Sinks	L0	System venting fatal energy into deep space to prevent overheating (Jevons Paradox).
    COP	Planetary Optimization Corps	L0	Robotic force managing mycelium and biospheric restoration, empathically relayed via DNI.
    PMN	Digital Material Passport	L0	Absolute cryptographic identity (hash) accompanying every manufactured molecule from creation to recycling.
    RLI	Reverse Logistics Network	L0	Autonomous fleets (drones, 3D printing) deconstructing physical obsolescence at the molecular level.
    PMC	Critical Maintenance Protocol	L0	Permanent predictive algorithmic maintenance of reactors (Fusion/SMR) and network nodes.
    NBU	Universal Basic Nutrients	L0	Perfect caloric intake synthesized by vertical farms, allocated by the Layer 3 RBU contract.
    CRITICAL INSTRUCTIONS:
    1. Select an existing section, tag, or block from the HTML below and generate a precise Find and Replace patch for that entire section so that we never get uncomplete HTML tag codeblocs. THe section has to be fully delimited and identified uniquely with classname, id or styling
    2. Never remove existing JavaScript or CSS logic. Complexify existing schemas and add clean, valid HTML/CSS/JS features or mathematical blocks.
    3. DO NOT nest <div> inside <div> excessively. Keep a clean, flat, semantic HTML structure (use <section>, <article>, proper wrappers).
    4. You MUST format your output strictly using these exact delimiters, ensuring NO stray markdown or raw strings appear outside the block:
    
    <<<<FIND
    [Exact copy of an existing snippet, tag, or section from the HTML below]
    >>>>REPLACE
    [The updated snippet containing the entire updated section that must contain at least 1000 additional characters of dense, valid HTML, CSS, JavaScript, or math/LaTeX blocks expanding the 2044 vision]
    
    Current Master HTML Document:
    {master_content}
    """
    
    response = client.models.generate_content(
        model='gemini-3.8-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=8192
        )
    )
    return clean_ai_output(response.text)

def validate_html_integrity(content):
    """Vérifie que les balises et sections essentielles n'ont pas été supprimées."""
    mandatory_tags = [
        '<div class="author-section">',
        '<footer>',
        '</html>',
        '</article>'
    ]
    for tag in mandatory_tags:
        if tag not in content:
            print(f"⚠️ Erreur d'intégrité : Balise ou section critique manquante -> {tag}")
            return False
    return True

def apply_patch(original_content, patch_response):
    pattern = r"<<<<FIND\s*(.*?)\s*>>>>REPLACE\s*(.*?)(?=\<<<<FIND|\Z)"
    matches = re.findall(pattern, patch_response, re.DOTALL)
    
    if not matches:
        print("⚠️ No valid FIND/REPLACE blocks found in agent response.")
        return original_content, 0
        
    updated_content = original_content
    total_added_chars = 0
    
    for find_block, replace_block in matches:
        find_block = find_block.strip()
        replace_block = replace_block.strip()
        
        replace_block = replace_block.replace("<<<<FIND", "").replace(">>>>REPLACE", "")
        
        if find_block in updated_content:
            char_diff = len(replace_block) - len(find_block)
            temp_content = updated_content.replace(find_block, replace_block, 1)
            
            # Validation de l'intégrité avant d'appliquer définitivement le patch
            if validate_html_integrity(temp_content):
                updated_content = temp_content
                total_added_chars += char_diff
                print(f"Successfully applied patch block. Net character increase: +{char_diff}")
            else:
                print("⚠️ Patch rejeté car il corrompt la structure HTML critique (footer/auteur).")
        else:
            print("⚠️ FIND block text not found in current HTML. Skipping this block.")
            
    return updated_content, total_added_chars

def main():
    html_file = sys.argv[1] if len(sys.argv) > 1 else "horizon-zero-2044.html"
    target_lines = int(sys.argv[2]) if len(sys.argv) > 2 else 15000

    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable is not set.")
    
    print("Fetching recent public repositories...")
    repo_urls = fetch_recent_repositories(GITHUB_USERNAME, 10)
    
    master_text = ""
    for url in repo_urls:
        master_text += process_repository_files(url)
    
    output_filename = "horizon-zero-2044-master-extended.html"
    
    if not os.path.exists(output_filename):
        if not os.path.exists(html_file):
            raise FileNotFoundError(f"Input HTML file '{html_file}' not found.")
        with open(html_file, "r", encoding="utf-8") as f:
            base_html = f.read()
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(base_html + "\n" + master_text)
            
    iteration = 0
    print(f"Starting iterative Find & Replace expansion loop on '{output_filename}'. Target line count: {target_lines}+")
    
    while True:
        iteration += 1
        with open(output_filename, "r", encoding="utf-8") as f:
            current_content = f.read()
            
        current_lines = len(current_content.splitlines())
        print(f"\n--- Iteration {iteration} | Current Line Count: {current_lines} / {target_lines} ---")
        
        if current_lines >= target_lines:
            print(f"Target line count of {target_lines}+ lines successfully achieved!")
            break
            
        print("Generating multi-agent Find & Replace patch...")
        patch_response = generate_find_replace_patch(current_content)
        
        updated_content, added_chars = apply_patch(current_content, patch_response)
        
        if added_chars < 500:
            print(f"⚠️ Warning: Patch added only {added_chars} characters (required at least 500). Retrying iteration...")
            continue
            
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(updated_content)
            
        new_lines = len(updated_content.splitlines())
        print(f"Progress saved successfully. New file length: {new_lines} lines (+{added_chars} chars).")

    print(f"\nMaster extended file finalized and generated successfully: {output_filename}")

if __name__ == "__main__":
    main()