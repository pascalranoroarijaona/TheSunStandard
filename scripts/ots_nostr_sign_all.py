import os
import sys
import glob
import json
import time
import shutil
import hashlib
import asyncio
import subprocess
from datetime import datetime, timezone
from coincurve import PrivateKey
import websockets

RELAYS = [
    "wss://relay.damus.io",
    "wss://nos.lol",
    "wss://relay.primal.net",
    "wss://purplerelay.com",
    "wss://relay.nostr.band"
]

MIME_TYPES = {
    ".pdf": ("application/pdf", "pdf"),
    ".html": ("text/html", "html"),
    ".htm": ("text/html", "html"),
    ".lean": ("text/plain", "lean4"),
}

REPO_NAME = os.getenv("GITHUB_REPOSITORY", "pascalranoroarijaona/TheSunStandard")
BRANCH = os.getenv("GITHUB_REF_NAME", "main")
RAW_BASE_URL = f"https://raw.githubusercontent.com/{REPO_NAME}/{BRANCH}"

# Set to True to preserve superseded .ots/.provenance.json versions in .trinity-archive/
ARCHIVE_PREVIOUS_VERSIONS = True
ARCHIVE_DIR = ".trinity-archive"

TARGET_EXTENSIONS = (".pdf", ".html", ".htm", ".lean")
IGNORED_DIRS = {
    ".git", ".github", "venv", ".venv", "env", ".env",
    "node_modules", "__pycache__", ARCHIVE_DIR
}
# Optional: exclude root landing/index or scratch files if desired
EXCLUDED_FILES = set()


def calculate_sha256(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_provenance_json(prov_path: str, expected_hash: str) -> bool:
    """Checks that .provenance.json exists, is valid JSON, and matches the file's SHA-256."""
    if not os.path.exists(prov_path):
        return False
    try:
        with open(prov_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not all(k in data for k in ("id", "pubkey", "sig", "tags")):
            return False
        for tag in data.get("tags", []):
            if len(tag) >= 2 and tag[0] == "x" and tag[1] == expected_hash:
                return True
    except Exception:
        return False
    return False


def verify_ots_matches_hash(ots_path: str, expected_hash: str) -> bool:
    """
    Uses `ots info` to verify that the binary .ots file actually anchors `expected_hash`.
    Catches edge cases where an HTML file was edited but the old .ots remained on disk.
    """
    if not os.path.exists(ots_path) or os.path.getsize(ots_path) == 0:
        return False
    res = subprocess.run(["ots", "info", ots_path], capture_output=True, text=True)
    if res.returncode != 0:
        return False
    # `ots info` prints: "File sha256 hash: <64-hex-chars>"
    return expected_hash.lower() in res.stdout.lower()


def archive_old_proofs(filepath: str):
    """Moves superseded .ots and .provenance.json to an archive folder with UTC timestamp."""
    if not ARCHIVE_PREVIOUS_VERSIONS:
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for suffix in (".ots", ".provenance.json"):
        src = f"{filepath}{suffix}"
        if os.path.exists(src):
            dest = os.path.join(ARCHIVE_DIR, f"{filepath}.{stamp}{suffix}")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.move(src, dest)
            print(f"[Archive] Saved previous proof -> {dest}")


def stamp_with_ots(filepath: str, retries: int = 3) -> bool:
    """Removes any stale .ots and creates a fresh OpenTimestamps proof with retries."""
    ots_path = f"{filepath}.ots"
    if os.path.exists(ots_path):
        os.remove(ots_path)

    for attempt in range(1, retries + 1):
        print(f"[OTS] Stamping (attempt {attempt}/{retries}): {filepath}")
        res = subprocess.run(["ots", "stamp", filepath], capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(ots_path):
            return True
        print(f"[OTS Warning] Attempt {attempt} failed for {filepath}: {res.stderr.strip()}")
        if attempt < retries:
            time.sleep(2 * attempt)

    print(f"[OTS Error] Exhausted retries stamping {filepath}")
    return False


BECH32_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"

def normalize_nostr_privkey(raw_key: str) -> str:
    """Nettoie les espaces/guillemets et convertit automatiquement une clé nsec1... en hex (64 chars)."""
    key = raw_key.strip().strip('"').strip("'").strip()
    if key.lower().startswith("nsec1"):
        pos = key.rfind("1")
        data = [BECH32_CHARSET.find(c) for c in key[pos + 1:].lower()]
        if -1 in data or len(data) < 6:
            raise ValueError("Format nsec1 invalide dans NOSTR_HEX_KEY.")
        # Conversion 5-bit -> 8-bit (en retirant les 6 caractères de checksum Bech32)
        acc, bits, out = 0, 0, bytearray()
        for value in data[:-6]:
            acc = (acc << 5) | value
            bits += 5
            while bits >= 8:
                bits -= 8
                out.append((acc >> bits) & 0xFF)
        key = bytes(out).hex()
    if len(key) != 64:
        raise ValueError(f"Clé privée Nostr invalide : longueur {len(key)} au lieu de 64 caractères hex.")
    return key


def create_nostr_event(privkey_hex: str, file_path: str, file_hash: str, version_num: int = 1) -> dict:
    clean_hex = normalize_nostr_privkey(privkey_hex)
    privkey = PrivateKey.from_hex(clean_hex)
    pubkey_hex = privkey.public_key.format(compressed=True)[1:].hex()

    filename = os.path.basename(file_path)
    ext = os.path.splitext(filename)[1].lower()
    mime_type, ext_tag = MIME_TYPES.get(ext, ("application/octet-stream", "document"))

    clean_rel_path = file_path.lstrip("./").replace("\\", "/")
    file_url = f"{RAW_BASE_URL}/{clean_rel_path}"
    ots_url = f"{file_url}.ots"
    created_at = int(time.time())

    tags = [
        ["x", file_hash],
        ["filename", filename],
        ["path", clean_rel_path],
        ["revision", str(version_num)],
        ["url", file_url],
        ["m", mime_type],
        ["ots", ots_url],
        ["title", filename],
        ["alt", f"Trinity OpenTimestamps proof and Nostr signature for {filename}"],
        ["t", "opentimestamps"],
        ["t", "Trinity"],
        ["t", ext_tag],
        ["t", "thesunstandard"],
        ["r", file_url]
    ]

    content = (
        f"📄 Trinity Proof of Provenance: {filename} (rev {version_num})\n\n"
        f"• SHA256: {file_hash}\n"
        f"• Direct File: {file_url}\n"
        f"• OpenTimestamps Proof: {ots_url}\n"
        f"• Repository: https://github.com/{REPO_NAME}"
    )

    canonical = [0, pubkey_hex, created_at, 1063, tags, content]
    serialized = json.dumps(canonical, separators=(",", ":"), ensure_ascii=False)
    event_id = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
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


def get_next_revision(prov_path: str) -> int:
    """Reads previous revision number if re-signing an edited file."""
    if not os.path.exists(prov_path):
        return 1
    try:
        with open(prov_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for tag in data.get("tags", []):
            if len(tag) >= 2 and tag[0] == "revision":
                return int(tag[1]) + 1
        return 2
    except Exception:
        return 2


async def send_to_relay(relay_url: str, event_json: str) -> bool:
    try:
        async with websockets.connect(relay_url, open_timeout=6) as ws:
            await ws.send(json.dumps(["EVENT", json.loads(event_json)]))
            resp = await asyncio.wait_for(ws.recv(), timeout=6)
            print(f"[{relay_url}] Response: {resp}")
            return True
    except Exception as e:
        print(f"[{relay_url}] Error: {e}")
        return False


async def broadcast_event(event: dict) -> int:
    payload = json.dumps(event)
    tasks = [send_to_relay(r, payload) for r in RELAYS]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return sum(1 for r in results if r is True)


def cleanup_orphaned_proofs(valid_files: set):
    """Warns about (or removes) .ots / .provenance.json files whose source file was deleted."""
    for suffix in (".ots", ".provenance.json"):
        for proof in glob.glob(f"**/*{suffix}", recursive=True):
            parts = proof.split(os.sep)
            if any(part in IGNORED_DIRS for part in parts):
                continue
            source_file = proof[:-len(suffix)]
            if source_file not in valid_files and not os.path.exists(source_file):
                print(f"[Orphan] Source missing for {proof} -> archiving")
                archive_old_proofs(source_file)


def main():
    privkey_hex = os.getenv("NOSTR_HEX_KEY")
    if not privkey_hex:
        print("Error: NOSTR_HEX_KEY environment variable is missing.")
        sys.exit(1)

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_root)

    target_files = sorted([
        f for f in glob.glob("**/*", recursive=True)
        if os.path.isfile(f)
        and f.lower().endswith(TARGET_EXTENSIONS)
        and os.path.basename(f) not in EXCLUDED_FILES
        and not any(part in IGNORED_DIRS for part in f.split(os.sep))
    ])

    cleanup_orphaned_proofs(set(target_files))

    if not target_files:
        print("No target files (.pdf, .html, .lean) found.")
        return

    print(f"Checking {len(target_files)} target file(s)...")
    attested_count = 0

    for filepath in target_files:
        file_hash = calculate_sha256(filepath)
        prov_path = f"{filepath}.provenance.json"
        ots_path = f"{filepath}.ots"

        prov_ok = verify_provenance_json(prov_path, file_hash)
        ots_ok = verify_ots_matches_hash(ots_path, file_hash)

        if prov_ok and ots_ok:
            continue  # Both proofs exist and match current SHA-256

        print(f"\n[Re-Attest] Change or missing proof detected for: {filepath}")
        print(f"            prov_ok={prov_ok}, ots_ok={ots_ok}, sha256={file_hash}")

        revision = get_next_revision(prov_path)

        # If either file exists with an outdated hash, archive both before regenerating
        if os.path.exists(prov_path) or os.path.exists(ots_path):
            archive_old_proofs(filepath)

        # Step 1: OTS Stamp (must succeed before writing .provenance.json so state stays atomic)
        if not stamp_with_ots(filepath):
            print(f"[Skip] Skipping Nostr certificate for {filepath} due to OTS failure; will retry next run.")
            continue

        # Step 2: Sign Nostr Event & Save .provenance.json
        event = create_nostr_event(privkey_hex, filepath, file_hash, version_num=revision)
        with open(prov_path, "w", encoding="utf-8") as f:
            json.dump(event, f, indent=2, ensure_ascii=False)

        # Step 3: Broadcast to Nostr relays
        relay_acks = asyncio.run(broadcast_event(event))
        print(f"[Nostr] Saved {prov_path} (rev {revision}) | Broadcast confirmed by {relay_acks}/{len(RELAYS)} relays.")
        attested_count += 1

    print(f"\nDone. Checked {len(target_files)} file(s), newly attested {attested_count} file(s).")


if __name__ == "__main__":
    main()