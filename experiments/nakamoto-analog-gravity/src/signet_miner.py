#!/usr/bin/env python3
"""
signet_miner.py (v2 - Cluster 40 nœuds & Capture BlockDAG)
Contrôleur d'un nœud Bitcoin Core Signet (-signetchallenge=51) :
1. Configure la route IP vers spacetime-router + la latence locale tc netem.
2. Lance bitcoind en Signet personnalisé OP_TRUE sans autorité centrale.
3. Mine de vrais blocs SHA-256d (via fast_pow.so) selon un taux de Poisson λ_i,
   en enregistrant les parents causaux vus localement (cône causal BlockDAG).
4. Maintient un cache canonique incrémental (zéro RPC bloquant dans GET /metrics)
   et dédoublonne les événements de bifurcation pour l'estimateur de Crooks.
"""

from collections import deque
import ctypes
import hashlib
import json
import math
import os
import random
import struct
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import requests

# ── Chargement du solveur C SHA-256d ─────────────────────────────────────────
POW_LIB = ctypes.CDLL("/opt/lab/fast_pow.so")
POW_LIB.grind_header.argtypes = [
    ctypes.c_char_p,
    ctypes.c_char_p,
    ctypes.c_uint32,
    ctypes.c_uint32,
    ctypes.POINTER(ctypes.c_uint32),
    ctypes.c_char_p,
]
POW_LIB.grind_header.restype = ctypes.c_int

# ── Configuration par variables d'environnement ──────────────────────────────
NODE_ID = os.environ.get("NODE_ID", "node_0")
SHELL_ID = os.environ.get("SHELL_ID", "shell_0")
REGION_ID = os.environ.get("REGION_ID", "A")
SUBNET_SUPER = os.environ.get("SUBNET_SUPER", "172.29.0.0/16")
ROUTER_GW_IP = os.environ.get("ROUTER_GW_IP", "")
LOCAL_DELAY_MS = float(os.environ.get("LOCAL_DELAY_MS", "5.0"))
LOCAL_JITTER_MS = float(os.environ.get("LOCAL_JITTER_MS", "1.0"))
PEERS = [p.strip() for p in os.environ.get("PEERS", "").split(",") if p.strip()]
INITIAL_LAMBDA = float(os.environ.get("MINING_LAMBDA", "0.01"))
ENABLE_TX_GEN = os.environ.get("ENABLE_TX_GEN", "1") == "1"

RPC_USER = "nakamoto"
RPC_PASS = "thermaltime"
RPC_PORT = 38332
P2P_PORT = 38333
RPC_URL = f"http://127.0.0.1:{RPC_PORT}"


def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def compact_size(n: int) -> bytes:
    if n < 0xFD:
        return struct.pack("<B", n)
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def encode_bip34_height(height: int) -> bytes:
    if height == 0:
        return b"\x00"
    if 1 <= height <= 16:
        return bytes([0x50 + height])
    raw = bytearray()
    v = height
    while v > 0:
        raw.append(v & 0xFF)
        v >>= 8
    if raw[-1] & 0x80:
        raw.append(0x00)
    return bytes([len(raw)]) + bytes(raw)


def bits_to_target_be(bits_hex: str) -> bytes:
    bits = int(bits_hex, 16)
    exp = bits >> 24
    mant = bits & 0x7FFFFF
    target_int = mant * (1 << (8 * (exp - 3)))
    return target_int.to_bytes(32, byteorder="big")


def merkle_root(hashes_le: list[bytes]) -> bytes:
    if not hashes_le:
        return b"\x00" * 32
    layer = list(hashes_le)
    while len(layer) > 1:
        if len(layer) % 2 == 1:
            layer.append(layer[-1])
        layer = [sha256d(layer[i] + layer[i + 1]) for i in range(0, len(layer), 2)]
    return layer[0]


def realized_block_work(block_hash_be_hex: str, bits_hex: str) -> float:
    h_int = max(1, int(block_hash_be_hex, 16))
    t_int = max(1, int.from_bytes(bits_to_target_be(bits_hex), "big"))
    surplus = max(0.0, math.log(t_int / h_int))
    return 1.0 + surplus


_TLS = threading.local()


def rpc_call(method: str, params=None, wallet: str | None = None, timeout: float = 12.0):
    sess = getattr(_TLS, "session", None)
    if sess is None:
        sess = requests.Session()
        sess.auth = (RPC_USER, RPC_PASS)
        _TLS.session = sess
    url = f"{RPC_URL}/wallet/{wallet}" if wallet else RPC_URL
    payload = {"jsonrpc": "1.0", "id": "lab", "method": method, "params": params or []}
    r = sess.post(url, json=payload, timeout=timeout)
    data = r.json()
    if data.get("error") is not None:
        raise RuntimeError(f"RPC {method} error: {data['error']}")
    return data["result"]


# ── État télémétrique local protégé par verrou ───────────────────────────────
LOCK = threading.Lock()
RECENT_FRONTIER_TIPS: deque[str] = deque(maxlen=8)
CANONICAL_BY_HEIGHT: dict[int, str] = {}

TELEMETRY = {
    "node_id": NODE_ID,
    "shell_id": SHELL_ID,
    "region_id": REGION_ID,
    "mining_enabled": True,
    "mining_lambda": INITIAL_LAMBDA,
    "stats_reset_height": 0,
    "stats_reset_ts_ns": 0,
    "height": 0,
    "best_hash": "",
    "mined_blocks": [],
    "fork_work_samples": [],
    "fork_events": [],
    "reorg_events": [],
    "utxo_fingerprint": [],
    "block_work_cache": {},
    "dag_blocks": {},
    "canonical_confirmed_sample": [],
}


def setup_network():
    if ROUTER_GW_IP:
        subprocess.run(
            ["ip", "route", "replace", SUBNET_SUPER, "via", ROUTER_GW_IP],
            check=False,
        )
    subprocess.run(["tc", "qdisc", "del", "dev", "eth0", "root"], check=False)
    if LOCAL_DELAY_MS > 0.05:
        cmd = [
            "tc", "qdisc", "add", "dev", "eth0", "root", "netem",
            "delay", f"{LOCAL_DELAY_MS:.2f}ms",
        ]
        if LOCAL_JITTER_MS > 0.05:
            cmd.append(f"{LOCAL_JITTER_MS:.2f}ms")
        cmd.extend(["limit", "60000"])
        subprocess.run(cmd, check=True)


def start_bitcoind():
    os.makedirs("/root/.bitcoin", exist_ok=True)
    cmd = [
        "bitcoind",
        "-signet",
        "-signetchallenge=51",
        "-daemon",
        "-server=1",
        "-txindex=1",
        "-listen=1",
        f"-port={P2P_PORT}",
        f"-rpcport={RPC_PORT}",
        "-rpcallowip=0.0.0.0/0",
        "-rpcbind=0.0.0.0",
        f"-rpcuser={RPC_USER}",
        f"-rpcpassword={RPC_PASS}",
        "-dnsseed=0",
        "-discover=0",
        "-upnp=0",
        "-natpmp=0",
        "-maxtipage=315360000",
        "-fallbackfee=0.0001",
        "-dbcache=32",
        "-maxmempool=10",
        "-par=1",
    ]
    subprocess.run(cmd, check=True)
    for _ in range(90):
        try:
            rpc_call("getblockchaininfo")
            break
        except Exception:
            time.sleep(0.5)

    try:
        rpc_call("createwallet", ["lab"])
    except Exception:
        try:
            rpc_call("loadwallet", ["lab"])
        except Exception:
            pass

    for peer in PEERS:
        try:
            rpc_call("addnode", [f"{peer}:{P2P_PORT}", "add"])
        except Exception:
            pass


def get_block_work_cached(bhash: str) -> float:
    with LOCK:
        if bhash in TELEMETRY["block_work_cache"]:
            return TELEMETRY["block_work_cache"][bhash]
    try:
        hdr = rpc_call("getblockheader", [bhash, True])
        w = realized_block_work(bhash, hdr["bits"])
        with LOCK:
            TELEMETRY["block_work_cache"][bhash] = w
        return w
    except Exception:
        return 2.0


def register_header_chain_in_dag(tip_hash: str, max_walk: int = 6):
    curr = tip_hash
    for _ in range(max_walk):
        if not curr:
            break
        with LOCK:
            if curr in TELEMETRY["dag_blocks"]:
                break
        try:
            hdr = rpc_call("getblockheader", [curr, True])
        except Exception:
            break
        h_val = int(hdr.get("height", 0))
        if h_val <= 0:
            break
        prev_h = hdr.get("previousblockhash", "")
        bits_hex = hdr.get("bits", "1e0377ae")
        w = realized_block_work(curr, bits_hex)
        rec = {
            "hash": curr,
            "prev_hash": prev_h,
            "causal_parents": [prev_h] if prev_h else [],
            "height": h_val,
            "curtime": int(hdr.get("time", time.time())),
            "ts_ns": int(hdr.get("time", time.time())) * 1_000_000_000,
            "work": w,
            "bits": bits_hex,
            "shell_id": "observed",
            "region_id": "observed",
            "node_id": "observed",
        }
        with LOCK:
            TELEMETRY["block_work_cache"][curr] = w
            if curr not in TELEMETRY["dag_blocks"]:
                TELEMETRY["dag_blocks"][curr] = rec
        curr = prev_h


def branch_work_above_ancestor(tip_hash: str, depth: int) -> float:
    total = 0.0
    curr = tip_hash
    for _ in range(max(1, min(depth, 16))):
        total += get_block_work_cached(curr)
        try:
            hdr = rpc_call("getblockheader", [curr, True])
            curr = hdr.get("previousblockhash", "")
            if not curr:
                break
        except Exception:
            break
    return total


def mine_one_signet_block(payout_spk: bytes) -> dict | None:
    gbt = rpc_call("getblocktemplate", [{"rules": ["segwit", "signet"]}])
    height = int(gbt["height"])
    prev_hash_hex = gbt["previousblockhash"]
    prev_le = bytes.fromhex(prev_hash_hex)[::-1]
    bits_hex = gbt["bits"]
    target_be = bits_to_target_be(bits_hex)

    with LOCK:
        frontier_snapshot = list(RECENT_FRONTIER_TIPS)

    tag_bytes = f"/NAK:{SHELL_ID}:{REGION_ID}:{NODE_ID}/".encode("ascii")[:48]
    extranonce = struct.pack("<Q", random.getrandbits(64))
    script_sig = (
        encode_bip34_height(height)
        + bytes([len(tag_bytes)]) + tag_bytes
        + bytes([len(extranonce)]) + extranonce
    )

    txs = gbt.get("transactions", [])
    wtxids_le = [b"\x00" * 32] + [bytes.fromhex(t["hash"])[::-1] for t in txs]
    w_root = merkle_root(wtxids_le)
    witness_reserved = b"\x00" * 32
    w_commit = sha256d(w_root + witness_reserved)

    default_commit = gbt.get("default_witness_commitment")
    if default_commit:
        commit_spk = bytes.fromhex(default_commit)
    else:
        signet_push = b"\x05\xec\xc7\xda\xa2\x00"
        commit_spk = b"\x6a\x24\xaa\x21\xa9\xed" + w_commit + signet_push

    vout0 = struct.pack("<q", int(gbt["coinbasevalue"])) + compact_size(len(payout_spk)) + payout_spk
    vout1 = struct.pack("<q", 0) + compact_size(len(commit_spk)) + commit_spk

    cb_prefix = (
        struct.pack("<I", 2)
        + b"\x01"
        + (b"\x00" * 32)
        + struct.pack("<I", 0xFFFFFFFF)
        + compact_size(len(script_sig))
        + script_sig
        + struct.pack("<I", 0xFFFFFFFF)
        + b"\x02"
        + vout0
        + vout1
    )
    cb_locktime = struct.pack("<I", 0)
    cb_no_witness = cb_prefix + cb_locktime
    cb_with_witness = (
        struct.pack("<I", 2)
        + b"\x00\x01"
        + cb_prefix[4:]
        + b"\x01\x20" + witness_reserved
        + cb_locktime
    )

    cb_txid_le = sha256d(cb_no_witness)
    all_txids_le = [cb_txid_le] + [bytes.fromhex(t["txid"])[::-1] for t in txs]
    m_root_le = merkle_root(all_txids_le)

    curtime = max(int(gbt.get("mintime", gbt["curtime"])), int(time.time()))
    bits_u32 = int(bits_hex, 16)
    header_buf = ctypes.create_string_buffer(
        struct.pack("<i", int(gbt["version"]))
        + prev_le
        + m_root_le
        + struct.pack("<III", curtime, bits_u32, 0),
        80,
    )
    out_nonce = ctypes.c_uint32(0)
    out_hash_be = ctypes.create_string_buffer(32)

    start_nonce = random.randrange(0, 0x7FFFFFFF)
    found = POW_LIB.grind_header(
        header_buf, target_be, start_nonce, 25_000_000, ctypes.byref(out_nonce), out_hash_be
    )
    if not found:
        return None

    raw_block = (
        header_buf.raw
        + compact_size(1 + len(txs))
        + cb_with_witness
        + b"".join(bytes.fromhex(t["data"]) for t in txs)
    )
    res = rpc_call("submitblock", [raw_block.hex()])
    if res is not None:
        print(f"[{NODE_ID}] submitblock rejected at h={height}: {res}", flush=True)
        return None

    bhash_hex = out_hash_be.raw.hex()
    ts_ns = time.time_ns()
    w = realized_block_work(bhash_hex, bits_hex)
    causal_parents = [prev_hash_hex]
    for fh in frontier_snapshot:
        if fh and fh != bhash_hex and fh not in causal_parents:
            causal_parents.append(fh)

    rec = {
        "hash": bhash_hex,
        "prev_hash": prev_hash_hex,
        "causal_parents": causal_parents,
        "height": height,
        "curtime": int(curtime),
        "ts_ns": ts_ns,
        "work": w,
        "bits": bits_hex,
        "shell_id": SHELL_ID,
        "region_id": REGION_ID,
        "node_id": NODE_ID,
    }
    with LOCK:
        TELEMETRY["block_work_cache"][bhash_hex] = w
        TELEMETRY["mined_blocks"].append(rec)
        TELEMETRY["dag_blocks"][bhash_hex] = rec
        if bhash_hex not in RECENT_FRONTIER_TIPS:
            RECENT_FRONTIER_TIPS.append(bhash_hex)
    return rec


def mining_loop(payout_spk: bytes):
    while True:
        with LOCK:
            enabled = TELEMETRY["mining_enabled"]
            lam = TELEMETRY["mining_lambda"]
        if not enabled or lam <= 1e-9:
            time.sleep(0.25)
            continue
        wait_s = random.expovariate(lam)
        end_t = time.monotonic() + min(wait_s, 30.0)
        while time.monotonic() < end_t:
            time.sleep(min(0.1, max(0.005, end_t - time.monotonic())))
            with LOCK:
                if not TELEMETRY["mining_enabled"] or abs(TELEMETRY["mining_lambda"] - lam) > 1e-7:
                    break
        else:
            try:
                mine_one_signet_block(payout_spk)
            except Exception as e:
                print(f"[{NODE_ID}] mining error: {e!r}", flush=True)
                time.sleep(0.5)


def refresh_canonical_cache(curr_height: int, invalidate_from: int | None = None):
    if invalidate_from is not None:
        for k in [h for h in list(CANONICAL_BY_HEIGHT.keys()) if h >= invalidate_from]:
            CANONICAL_BY_HEIGHT.pop(k, None)

    missing = [h for h in range(1, curr_height + 1) if h not in CANONICAL_BY_HEIGHT]
    for h in missing[:120]:
        try:
            CANONICAL_BY_HEIGHT[h] = rpc_call("getblockhash", [h])
        except Exception:
            break

    confirmed_limit = max(0, curr_height - 6)
    confirmed_list = [
        CANONICAL_BY_HEIGHT[h]
        for h in range(1, confirmed_limit + 1)
        if h in CANONICAL_BY_HEIGHT
    ]
    with LOCK:
        TELEMETRY["canonical_confirmed_sample"] = confirmed_list


def observer_and_tx_loop(self_addr: str):
    prev_tip = None
    seen_event_keys: set[str] = set()
    last_tx_ts = 0.0
    last_utxo_ts = 0.0

    while True:
        try:
            for peer in PEERS:
                if random.random() < 0.02:
                    try:
                        rpc_call("addnode", [f"{peer}:{P2P_PORT}", "add"])
                    except Exception:
                        pass

            info = rpc_call("getblockchaininfo")
            curr_tip = info["bestblockhash"]
            curr_height = int(info["blocks"])
            invalidate_from = None

            if curr_height > 0:
                with LOCK:
                    if curr_tip not in RECENT_FRONTIER_TIPS:
                        RECENT_FRONTIER_TIPS.append(curr_tip)
                register_header_chain_in_dag(curr_tip, max_walk=4)

            if prev_tip and curr_tip != prev_tip:
                hdr_new = rpc_call("getblockheader", [curr_tip, True])
                if hdr_new.get("previousblockhash") != prev_tip:
                    tips = rpc_call("getchaintips")
                    lost_depth = 1
                    for t_entry in tips:
                        if t_entry["hash"] == prev_tip:
                            lost_depth = max(1, int(t_entry.get("branchlen", 1)))
                            break
                    invalidate_from = max(1, curr_height - lost_depth - 4)
                    ev_key = f"neg:{prev_tip}"
                    if ev_key not in seen_event_keys:
                        seen_event_keys.add(ev_key)
                        w_lost = branch_work_above_ancestor(prev_tip, lost_depth)
                        ts_now = time.time_ns()
                        with LOCK:
                            TELEMETRY["fork_work_samples"].append(-w_lost)
                            TELEMETRY["fork_events"].append({
                                "event_key": ev_key,
                                "sign": -1,
                                "delta_w": -w_lost,
                                "branch_tip": prev_tip,
                                "depth": lost_depth,
                                "height": curr_height,
                                "ts_ns": ts_now,
                            })
                            TELEMETRY["reorg_events"].append({
                                "ts_ns": ts_now,
                                "old_tip": prev_tip,
                                "new_tip": curr_tip,
                                "depth_lost": lost_depth,
                                "delta_w": -w_lost,
                            })

            tips = rpc_call("getchaintips")
            for t_entry in tips:
                st = t_entry.get("status", "")
                thash = t_entry["hash"]
                t_height = int(t_entry.get("height", 0))
                if t_height > 0 and st in ("active", "valid-fork", "valid-headers"):
                    with LOCK:
                        if thash not in RECENT_FRONTIER_TIPS:
                            RECENT_FRONTIER_TIPS.append(thash)
                    if st in ("valid-fork", "valid-headers"):
                        register_header_chain_in_dag(thash, max_walk=4)

                if st in ("valid-fork", "valid-headers", "headers-only"):
                    ev_key = f"pos:{thash}"
                    if ev_key not in seen_event_keys and f"neg:{thash}" not in seen_event_keys:
                        seen_event_keys.add(ev_key)
                        blen = max(1, int(t_entry.get("branchlen", 1)))
                        w_survived = branch_work_above_ancestor(curr_tip, blen)
                        with LOCK:
                            TELEMETRY["fork_work_samples"].append(+w_survived)
                            TELEMETRY["fork_events"].append({
                                "event_key": ev_key,
                                "sign": +1,
                                "delta_w": +w_survived,
                                "branch_tip": thash,
                                "depth": blen,
                                "height": curr_height,
                                "ts_ns": time.time_ns(),
                            })

            refresh_canonical_cache(curr_height, invalidate_from=invalidate_from)

            prev_tip = curr_tip
            with LOCK:
                TELEMETRY["height"] = curr_height
                TELEMETRY["best_hash"] = curr_tip

            now = time.monotonic()
            if ENABLE_TX_GEN and curr_height > 102 and (now - last_tx_ts) > 2.5:
                last_tx_ts = now
                try:
                    bal = float(rpc_call("getbalance", [], wallet="lab"))
                    if bal > 0.05:
                        rpc_call(
                            "sendtoaddress",
                            [self_addr, round(random.uniform(0.001, 0.02), 6)],
                            wallet="lab",
                        )
                except Exception:
                    pass

            if (now - last_utxo_ts) > 1.2:
                last_utxo_ts = now
                utxo_ids = set()
                try:
                    utxos = rpc_call("listunspent", [1, 9999999], wallet="lab")
                    for u in utxos[-120:]:
                        utxo_ids.add(f"{u['txid']}:{u['vout']}")
                    walk_h = curr_tip
                    for _ in range(min(8, curr_height)):
                        blk = rpc_call("getblock", [walk_h, 1])
                        for txid in blk.get("tx", [])[1:25]:
                            utxo_ids.add(txid)
                        walk_h = blk.get("previousblockhash", "")
                        if not walk_h:
                            break
                except Exception:
                    pass
                with LOCK:
                    TELEMETRY["utxo_fingerprint"] = sorted(utxo_ids)[-250:]

        except Exception:
            pass
        time.sleep(0.25)


class MetricsHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _reply(self, code: int, data: dict):
        raw = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/metrics":
            with LOCK:
                snap = {
                    "node_id": TELEMETRY["node_id"],
                    "shell_id": TELEMETRY["shell_id"],
                    "region_id": TELEMETRY["region_id"],
                    "mining_enabled": TELEMETRY["mining_enabled"],
                    "mining_lambda": TELEMETRY["mining_lambda"],
                    "stats_reset_height": TELEMETRY["stats_reset_height"],
                    "stats_reset_ts_ns": TELEMETRY["stats_reset_ts_ns"],
                    "height": TELEMETRY["height"],
                    "best_hash": TELEMETRY["best_hash"],
                    "mined_blocks": list(TELEMETRY["mined_blocks"]),
                    "fork_work_samples": list(TELEMETRY["fork_work_samples"]),
                    "fork_events": list(TELEMETRY["fork_events"]),
                    "reorg_events": list(TELEMETRY["reorg_events"]),
                    "utxo_fingerprint": list(TELEMETRY["utxo_fingerprint"]),
                    "dag_blocks": list(TELEMETRY["dag_blocks"].values()),
                    "canonical_confirmed_sample": list(TELEMETRY["canonical_confirmed_sample"]),
                }
            self._reply(200, snap)
        elif self.path == "/tip":
            with LOCK:
                self._reply(200, {
                    "node_id": NODE_ID,
                    "region_id": REGION_ID,
                    "shell_id": SHELL_ID,
                    "height": TELEMETRY["height"],
                    "best_hash": TELEMETRY["best_hash"],
                    "utxo_fingerprint": list(TELEMETRY["utxo_fingerprint"]),
                    "reorg_count": len(TELEMETRY["reorg_events"]),
                    "fork_work_samples": TELEMETRY["fork_work_samples"][-400:],
                })
        else:
            self._reply(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        if self.path == "/control":
            with LOCK:
                if "mining_lambda" in body:
                    TELEMETRY["mining_lambda"] = float(body["mining_lambda"])
                if "mining_enabled" in body:
                    TELEMETRY["mining_enabled"] = bool(body["mining_enabled"])
                if body.get("reset_stats"):
                    TELEMETRY["stats_reset_height"] = TELEMETRY["height"]
                    TELEMETRY["stats_reset_ts_ns"] = time.time_ns()
                    TELEMETRY["mined_blocks"] = []
                    TELEMETRY["fork_work_samples"] = []
                    TELEMETRY["fork_events"] = []
                    TELEMETRY["reorg_events"] = []
                    TELEMETRY["dag_blocks"] = {}
                cur_lam = TELEMETRY["mining_lambda"]
                rst_h = TELEMETRY["stats_reset_height"]
            self._reply(200, {"ok": True, "mining_lambda": cur_lam, "stats_reset_height": rst_h})
        else:
            self._reply(404, {"error": "not found"})


def main():
    setup_network()
    start_bitcoind()

    addr = rpc_call("getnewaddress", ["miner", "bech32"], wallet="lab")
    addr_info = rpc_call("getaddressinfo", [addr], wallet="lab")
    payout_spk = bytes.fromhex(addr_info["scriptPubKey"])

    print(
        f"[{NODE_ID}] Signet v2 actif (coquille={SHELL_ID}, région={REGION_ID}, λ={INITIAL_LAMBDA:.5f} blk/s)",
        flush=True,
    )

    threading.Thread(target=mining_loop, args=(payout_spk,), daemon=True).start()
    threading.Thread(target=observer_and_tx_loop, args=(addr,), daemon=True).start()

    srv = ThreadingHTTPServer(("0.0.0.0", 9100), MetricsHandler)
    srv.serve_forever()


if __name__ == "__main__":
    main()