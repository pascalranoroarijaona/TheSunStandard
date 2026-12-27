#!/usr/bin/env python3
"""
spacetime_router.py
Routeur Linux multi-interfaces pilotant la géométrie causale (tc netem).
- Mode 'exp1' : applique les latences radiales symétriques sur chaque coquille s.
- Mode 'exp2' : expose une API HTTP (:9200/set_delay) pour faire varier en direct
  le délai Terre-Mars Δt_link sans couper les sockets TCP Bitcoin P2P.
"""

import json
import os
import subprocess
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


def run_cmd(cmd: list[str], check: bool = True) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if check and res.returncode != 0:
        raise RuntimeError(f"Commande échouée {' '.join(cmd)}: {res.stderr}")
    return res.stdout.strip()


def discover_subnet_interfaces() -> dict[str, str]:
    """Associe chaque préfixe '172.X.Y.' au nom réel de l'interface Linux (eth0, eth1...)."""
    out = run_cmd(["ip", "-o", "-4", "addr", "show"])
    mapping = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 4:
            iface = parts[1]
            cidr = parts[3]  # ex: 172.29.1.2/24
            ip = cidr.split("/")[0]
            prefix = ".".join(ip.split(".")[:3]) + "."
            mapping[prefix] = iface
    return mapping


def apply_netem_exempt_admin(iface: str, delay_ms: float, jitter_ms: float = 0.0, admin_port: int = 9200):
    """
    Applique le délai interplanétaire tc netem sur tout le trafic de `iface`,
    SAUF le port HTTP de contrôle `admin_port` (9200) qui reste à 0 ms de latence.
    """
    subprocess.run(["tc", "qdisc", "del", "dev", iface, "root"], check=False)
    if delay_ms <= 0.05:
        return

    # Par défaut (priomap tout à 1 -> bande 1:2), tous les paquets subissent netem
    subprocess.run([
        "tc", "qdisc", "add", "dev", iface, "root", "handle", "1:", "prio",
        "bands", "3", "priomap",
        "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1", "1",
    ], check=True)

    netem_cmd = [
        "tc", "qdisc", "add", "dev", iface, "parent", "1:2", "handle", "20:",
        "netem", "delay", f"{delay_ms:.2f}ms",
    ]
    if jitter_ms > 0.05:
        netem_cmd.append(f"{jitter_ms:.2f}ms")
    netem_cmd.extend(["limit", "60000"])
    subprocess.run(netem_cmd, check=True)

    # Exemption 0 ms (bande 1:1) pour les requêtes/réponses HTTP sur :9200
    for direction in ("sport", "dport"):
        subprocess.run([
            "tc", "filter", "add", "dev", iface, "protocol", "ip",
            "parent", "1:0", "prio", "1", "u32",
            "match", "ip", direction, str(admin_port), "0xffff",
            "flowid", "1:1",
        ], check=True)


STATE = {
    "mode": os.environ.get("ROUTER_MODE", "exp1"),
    "current_delay_ms": 0.0,
    "current_jitter_ms": 0.0,
    "interfaces": {},
}


class RouterAPI(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _send_json(self, code: int, payload: dict):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/status":
            self._send_json(200, STATE)
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path == "/set_delay":
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            one_way_ms = float(body.get("delay_ms", 100.0))
            jitter_ms = float(body.get("jitter_ms", 0.0))

            # En Exp 2, chaque paquet Terre -> Mars sort par l'interface Mars du routeur,
            # et chaque paquet Mars -> Terre sort par l'interface Terre du routeur.
            # Appliquer one_way_ms en egress sur chaque interface produit exactement
            # un délai causal aller simple Δt_link = one_way_ms dans chaque direction.
            applied = {}
            for prefix in ("172.30.1.", "172.30.2."):
                iface = STATE["interfaces"].get(prefix)
                if iface:
                    apply_netem_exempt_admin(iface, one_way_ms, jitter_ms)
                    applied[prefix] = iface

            STATE["current_delay_ms"] = one_way_ms
            STATE["current_jitter_ms"] = jitter_ms
            self._send_json(200, {"ok": True, "one_way_delay_ms": one_way_ms, "applied": applied})
            return

        self._send_json(404, {"error": "not found"})


def main():
    # Autoriser le routage inter-coquilles / inter-planétaire dans iptables
    run_cmd(["iptables", "-P", "FORWARD", "ACCEPT"], check=False)
    ifaces = discover_subnet_interfaces()
    STATE["interfaces"] = ifaces
    print(f"[spacetime-router] Interfaces détectées : {ifaces}")

    if STATE["mode"] == "exp1":
        # SHELL_CONFIG_JSON : {"172.29.1.": [5.0, 1.0], ...} (demi-latence côté routeur + demi côté nœud)
        cfg = json.loads(os.environ.get("SHELL_ROUTER_DELAYS_JSON", "{}"))
        for prefix, pair in cfg.items():
            iface = ifaces.get(prefix)
            if iface:
                d_ms, j_ms = float(pair[0]), float(pair[1])
                apply_netem_exempt_admin(iface, d_ms, j_ms)
                print(f"[spacetime-router] Coquille {prefix} ({iface}) -> egress {d_ms:.1f}ms ± {j_ms:.1f}ms")
    else:
        init_ms = float(os.environ.get("INITIAL_LINK_DELAY_MS", "10.0"))
        for prefix in ("172.30.1.", "172.30.2."):
            iface = ifaces.get(prefix)
            if iface:
                apply_netem_exempt_admin(iface, init_ms, 1.0)
        STATE["current_delay_ms"] = init_ms
        print(f"[spacetime-router] Horizon Rindler initialisé à Δt_link = {init_ms:.1f} ms")

    port = int(os.environ.get("ROUTER_API_PORT", "9200"))
    srv = HTTPServer(("0.0.0.0", port), RouterAPI)
    print(f"[spacetime-router] API active sur :{port}")
    srv.serve_forever()


if __name__ == "__main__":
    main()