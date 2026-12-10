import os
import sys
import glob
import json
import time
import hashlib
import asyncio
import subprocess
from coincurve import PrivateKey
import websockets

# Default Nostr relays
RELAYS = [
    "wss://relay.damus.io",
    "wss://nos.lol",
    "wss://relay.primal.net",
    "wss://purplerelay.com",
    "wss://relay.nostr.band"
]

REPO_NAME = os.getenv("GITHUB_REPOSITORY", "pascalranoroarijaona/TheSunStandard")
BRANCH = os.getenv("GITHUB_REF_NAME", "main")
RAW_BASE_URL = f"https://raw.githubusercontent.com/{REPO_NAME}/{BRANCH}"

def calculate_sha256(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def stamp_with_ots(filepath: str) -> bool:
    ots_path = f"{filepath}.ots"
    # Stamp if .ots is missing or older than the PDF
    if not os.path.exists(ots_path) or os.path.getmtime(filepath) > os.path.getmtime(ots_path):
        print(f"[OTS] Stamping: {filepath}")
        res = subprocess.run(["ots", "stamp", filepath], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[OTS Error] Failed to stamp {filepath}: {res.stderr}")
            return False
        return True
    return False

def create_nostr_event(privkey_hex: str, pdf_path: str, file_hash: str) -> dict:
    privkey = PrivateKey.from_hex(privkey_hex)
    pubkey_hex = privkey.public_key.format(compressed=True)[1:].hex()

    filename = os.path.basename(pdf_path)
    file_url = f"{RAW_BASE_URL}/{pdf_path.lstrip('./')}"
    ots_url = f"{file_url}.ots"
    created_at = int(time.time())

    # NIP-94 File Metadata & Attestation Note
    tags = [
        ["x", file_hash],
        ["url", file_url],
        ["m", "application/pdf"],
        ["ots", ots_url],
        ["title", filename],
        ["alt", f"OpenTimestamps proof and cryptographic signature for {filename}"],
        ["t", "opentimestamps"],
        ["t", "pdf"],
        ["t", "thesunstandard"],
        ["r", file_url]
    ]

    content = (
        f"📄 Immutable Document Attestation: {filename}\n\n"
        f"• SHA256: {file_hash}\n"
        f"• Direct PDF: {file_url}\n"
        f"• OpenTimestamps Proof: {ots_url}\n"
        f"• Repository: https://github.com/{REPO_NAME}"
    )

    # NIP-01 Canonical Event Serialization for Signing (Kind 1063: File Metadata)
    canonical = [0, pubkey_hex, created_at, 1063, tags, content]
    serialized = json.dumps(canonical, separators=(",", ":"), ensure_ascii=False)
    event_id = hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    # BIP-340 Schnorr signature
    sig = privkey.sign_schnorr(bytes.fromhex(event_id)).hex()

    return {
        "id": event_id,
        "pubkey": pubkey_hex,
        "created_at": created_at,
        "kind": 1063,
        "tags": tags,
        "content": content,
        "sig": sig
    }

async def send_to_relay(relay_url: str, event_json: str):
    try:
        async with websockets.connect(relay_url, timeout=6) as ws:
            await ws.send(json.dumps(["EVENT", json.loads(event_json)]))
            resp = await asyncio.wait_for(ws.recv(), timeout=6)
            print(f"[{relay_url}] Response: {resp}")
    except Exception as e:
        print(f"[{relay_url}] Error: {e}")

async def broadcast_event(event: dict):
    payload = json.dumps(event)
    tasks = [send_to_relay(r, payload) for r in RELAYS]
    await asyncio.gather(*tasks, return_exceptions=True)

def main():
    privkey_hex = os.getenv("NOSTR_HEX_KEY")
    if not privkey_hex:
        print("Error: NOSTR_HEX_KEY environment variable is missing.")
        sys.exit(1)

    # Find all PDFs in repository recursively, excluding virtualenvs or hidden folders
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_root)
    pdf_files = [
        f for f in glob.glob("**/*.pdf", recursive=True)
        if not any(part in {".git", "venv", ".venv", "env", ".env"} for part in f.split(os.sep))
    ]

    if not pdf_files:
        print("No PDF files found.")
        return

    print(f"Found {len(pdf_files)} PDF(s) to process.")
    stamped_count = 0

    for pdf in pdf_files:
        file_hash = calculate_sha256(pdf)
        newly_stamped = stamp_with_ots(pdf)
        if newly_stamped:
            stamped_count += 1

        print(f"[Nostr] Signing and broadcasting: {pdf} ({file_hash})")
        event = create_nostr_event(privkey_hex, pdf, file_hash)
        asyncio.run(broadcast_event(event))

    print(f"Done. Processed {len(pdf_files)} file(s), {stamped_count} newly stamped.")

if __name__ == "__main__":
    main()