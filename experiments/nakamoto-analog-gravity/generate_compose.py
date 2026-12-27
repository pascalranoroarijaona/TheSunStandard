#!/usr/bin/env python3
"""
generate_compose.py
Génère docker-compose.exp1.yml (Coquilles de Tolman-Ehrenfest, de 15 à 200 nœuds)
et docker-compose.exp2.yml (Horizon de Rindler Terre-Mars).

Exemples :
  python3 generate_compose.py --exp1-nodes 15 --exp2-nodes 12 --tau0 10.0
  python3 generate_compose.py --exp1-nodes 200 --exp2-nodes 40 --tau0 10.0
"""

import argparse
import json
from pathlib import Path

# Coquilles de latence (aller simple total vers le cœur causal, mis à l'échelle de τ₀ = 10 s)
# Pour τ₀ = 10 s, 3000 ms correspond à η = τ_prop / τ₀ = 0.30 (soit 180 s Terre-Mars pour τ₀ = 600 s).
EXP1_SHELLS = [
    ("shell0_fiber",   1,   10.0,   2.0),   # 10 ms  (η = 0.001)
    ("shell1_tor",     2,  400.0,  35.0),   # 400 ms (η = 0.040)
    ("shell2_geosat",  3,  700.0,  45.0),   # 700 ms (η = 0.070)
    ("shell3_lunar",   4, 1300.0,  70.0),   # 1.3 s  (η = 0.130)
    ("shell4_mars_eq", 5, 3000.0, 120.0),   # 3.0 s  (η = 0.300, équivalent Mars 180 s à τ₀=600 s)
]


def build_exp1_compose(total_nodes: int, tau0: float) -> str:
    n_shells = len(EXP1_SHELLS)
    per_shell = max(2, total_nodes // n_shells)
    actual_total = per_shell * n_shells
    lam_per_node = 1.0 / (tau0 * actual_total)

    router_delays = {}
    node_ips = []
    nodes_by_shell = {s[0]: [] for s in EXP1_SHELLS}

    for s_name, s_idx, one_way_ms, jitter_ms in EXP1_SHELLS:
        # On répartit 50% du délai en egress nœud et 50% en egress routeur -> symétrie aller/retour
        router_delays[f"172.29.{s_idx}."] = [round(one_way_ms * 0.5, 2), round(jitter_ms * 0.5, 2)]
        for k in range(per_shell):
            ip = f"172.29.{s_idx}.{10 + k}"
            node_ips.append(ip)
            nodes_by_shell[s_name].append((f"n_{s_idx}_{k}", ip, s_idx, one_way_ms * 0.5, jitter_ms * 0.5))

    lines = [
        "services:",
        "  spacetime-router:",
        "    build: .",
        "    image: nakamoto-analog-gravity:latest",
        "    container_name: exp1_spacetime_router",
        "    command: [\"python3\", \"/opt/lab/src/spacetime_router.py\"]",
        "    cap_add:",
        "      - NET_ADMIN",
        "    sysctls:",
        "      - net.ipv4.ip_forward=1",
        "    environment:",
        "      ROUTER_MODE: \"exp1\"",
        f"      SHELL_ROUTER_DELAYS_JSON: '{json.dumps(router_delays)}'",
        "    ports:",
        "      - \"9200:9200\"",
        "    networks:",
    ]
    for s_name, s_idx, _, _ in EXP1_SHELLS:
        lines.append(f"      {s_name}:")
        lines.append(f"        ipv4_address: 172.29.{s_idx}.2")

    # Sélection de pairs inter-coquilles (maillage clairsemé réaliste degré ~4)
    for s_name, _, _, _ in EXP1_SHELLS:
        for idx_in_shell, (nid, ip, s_idx, half_d, half_j) in enumerate(nodes_by_shell[s_name]):
            # Connecter à 1 voisin intra-coquille + 2 nœuds de la coquille 0 + 1 coquille adjacente
            peers = set()
            same_list = nodes_by_shell[s_name]
            peers.add(same_list[(idx_in_shell + 1) % len(same_list)][1])
            core_list = nodes_by_shell[EXP1_SHELLS[0][0]]
            peers.add(core_list[idx_in_shell % len(core_list)][1])
            adj_shell = EXP1_SHELLS[max(0, s_idx - 2)][0]
            adj_list = nodes_by_shell[adj_shell]
            peers.add(adj_list[idx_in_shell % len(adj_list)][1])
            peers.discard(ip)

            host_port = 19100 + (s_idx - 1) * per_shell + idx_in_shell
            lines.extend([
                f"  {nid}:",
                "    image: nakamoto-analog-gravity:latest",
                f"    container_name: exp1_{nid}",
                "    depends_on:",
                "      - spacetime-router",
                "    command: [\"python3\", \"/opt/lab/src/signet_miner.py\"]",
                "    cap_add:",
                "      - NET_ADMIN",
                "    environment:",
                f"      NODE_ID: \"{nid}\"",
                f"      SHELL_ID: \"{s_name}\"",
                "      REGION_ID: \"ALL\"",
                "      SUBNET_SUPER: \"172.29.0.0/16\"",
                f"      ROUTER_GW_IP: \"172.29.{s_idx}.2\"",
                f"      LOCAL_DELAY_MS: \"{half_d:.2f}\"",
                f"      LOCAL_JITTER_MS: \"{half_j:.2f}\"",
                f"      MINING_LAMBDA: \"{lam_per_node:.8f}\"",
                f"      PEERS: \"{','.join(sorted(peers))}\"",
                "      ENABLE_TX_GEN: \"0\"",
                "    ports:",
                f"      - \"{host_port}:9100\"",
                "    networks:",
                f"      {s_name}:",
                f"        ipv4_address: {ip}",
            ])

    lines.append("\nnetworks:")
    for s_name, s_idx, _, _ in EXP1_SHELLS:
        lines.extend([
            f"  {s_name}:",
            "    driver: bridge",
            "    ipam:",
            "      config:",
            f"        - subnet: 172.29.{s_idx}.0/24",
            f"          gateway: 172.29.{s_idx}.1",
        ])
    return "\n".join(lines) + "\n"


def build_exp2_compose(total_nodes: int, tau0: float) -> str:
    per_cluster = max(3, total_nodes // 2)
    actual_total = per_cluster * 2
    lam_per_node = 1.0 / (tau0 * actual_total)

    earth_ips = [f"172.30.1.{10 + k}" for k in range(per_cluster)]
    mars_ips = [f"172.30.2.{10 + k}" for k in range(per_cluster)]

    lines = [
        "services:",
        "  rindler-gateway:",
        "    build: .",
        "    image: nakamoto-analog-gravity:latest",
        "    container_name: exp2_rindler_gateway",
        "    command: [\"python3\", \"/opt/lab/src/spacetime_router.py\"]",
        "    cap_add:",
        "      - NET_ADMIN",
        "    sysctls:",
        "      - net.ipv4.ip_forward=1",
        "    environment:",
        "      ROUTER_MODE: \"exp2\"",
        "      INITIAL_LINK_DELAY_MS: \"10.0\"",
        "    ports:",
        "      - \"9200:9200\"",
        "    networks:",
        "      net_earth:",
        "        ipv4_address: 172.30.1.2",
        "      net_mars:",
        "        ipv4_address: 172.30.2.2",
    ]

    clusters = [
        ("A", "net_earth", 1, earth_ips, mars_ips),
        ("B", "net_mars",  2, mars_ips,  earth_ips),
    ]

    port_idx = 0
    for region, net_name, c_idx, own_ips, other_ips in clusters:
        for k, ip in enumerate(own_ips):
            nid = f"planet_{region.lower()}_{k}"
            peers = set()
            peers.add(own_ips[(k + 1) % len(own_ips)])
            peers.add(own_ips[(k + 2) % len(own_ips)])
            # Goulot d'étranglement inter-horizon (les 2 premiers nœuds servent de passerelles P2P)
            if k < 2:
                peers.add(other_ips[k % len(other_ips)])
            peers.discard(ip)

            host_port = 29100 + port_idx
            port_idx += 1
            lines.extend([
                f"  {nid}:",
                "    image: nakamoto-analog-gravity:latest",
                f"    container_name: exp2_{nid}",
                "    depends_on:",
                "      - rindler-gateway",
                "    command: [\"python3\", \"/opt/lab/src/signet_miner.py\"]",
                "    cap_add:",
                "      - NET_ADMIN",
                "    environment:",
                f"      NODE_ID: \"{nid}\"",
                f"      SHELL_ID: \"{net_name}\"",
                f"      REGION_ID: \"{region}\"",
                "      SUBNET_SUPER: \"172.30.0.0/16\"",
                f"      ROUTER_GW_IP: \"172.30.{c_idx}.2\"",
                "      LOCAL_DELAY_MS: \"8.0\"",
                "      LOCAL_JITTER_MS: \"1.5\"",
                f"      MINING_LAMBDA: \"{lam_per_node:.8f}\"",
                f"      PEERS: \"{','.join(sorted(peers))}\"",
                "      ENABLE_TX_GEN: \"1\"",
                "    ports:",
                f"      - \"{host_port}:9100\"",
                "    networks:",
                f"      {net_name}:",
                f"        ipv4_address: {ip}",
            ])

    lines.extend([
        "\nnetworks:",
        "  net_earth:",
        "    driver: bridge",
        "    ipam:",
        "      config:",
        "        - subnet: 172.30.1.0/24",
        "          gateway: 172.30.1.1",
        "  net_mars:",
        "    driver: bridge",
        "    ipam:",
        "      config:",
        "        - subnet: 172.30.2.0/24",
        "          gateway: 172.30.2.1",
    ])
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp1-nodes", type=int, default=15, help="Nombre total de nœuds Exp 1 (ex: 15 à 200)")
    ap.add_argument("--exp2-nodes", type=int, default=12, help="Nombre total de nœuds Exp 2 (pair, ex: 12 à 60)")
    ap.add_argument("--tau0", type=float, default=10.0, help="Intervalle thermique cible τ₀ (secondes)")
    args = ap.parse_args()

    Path("docker-compose.exp1.yml").write_text(build_exp1_compose(args.exp1_nodes, args.tau0), encoding="utf-8")
    Path("docker-compose.exp2.yml").write_text(build_exp2_compose(args.exp2_nodes, args.tau0), encoding="utf-8")
    print(f"[OK] Généré docker-compose.exp1.yml ({args.exp1_nodes} nœuds) et docker-compose.exp2.yml ({args.exp2_nodes} nœuds) avec τ₀={args.tau0}s.")


if __name__ == "__main__":
    main()