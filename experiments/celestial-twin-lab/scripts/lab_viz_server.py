#!/usr/bin/env python3
"""
docker-lab/scripts/lab_viz_server.py
Moteur unifié pour lab-physics, lab-l2-mesh et serveur HTTP/SSE lab-viz (127.0.0.1:8088).
Génère des artefacts JSON sans NaN/Inf, directement consommables par #docker-analogy-lab.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np


def compute_physics_artifact(seed: int) -> dict:
    rng = np.random.default_rng(seed)
    # 1. Spectre BMS exact l = 0..6
    bms = {f"l{l}": (l - 1) * l * (l + 1) * (l + 2) for l in range(7)}
    # 2. Modèle jouet de ponctuations LQG sur S² (32 étoiles de Fibonacci, spins demi-entiers)
    two_j = rng.integers(1, 5, size=32)  # 2j in {1,2,3,4} => j in {0.5, 1.0, 1.5, 2.0}
    j_vals = 0.5 * two_j
    area_quanta_sum = float(np.sum(np.sqrt(j_vals * (j_vals + 1.0))))
    # 3. Soustraction linéaire à coupure UV finie N=32
    modes = np.arange(2, 34, dtype=float)
    uv_ramp = 0.637 * modes
    s_base = 0.1183
    uv_max_residual = float(np.max(np.abs(((s_base + uv_ramp) - uv_ramp) - s_base)))
    return {
        "seed": seed,
        "bms_eigenvalues": bms,
        "lqg_puncture_toy": {
            "punctures_count": 32,
            "mean_spin_j": round(float(np.mean(j_vals)), 4),
            "dimensionless_area_sum": round(area_quanta_sum, 4),
        },
        "uv_cutoff_subtraction_residual": uv_max_residual,
    }


def _normalized_lap_stats(w: np.ndarray, th: np.ndarray) -> tuple[float, float]:
    w_s = 0.5 * (w + w.T)
    np.fill_diagonal(w_s, 0.0)
    th_a = 0.5 * (th - th.T)
    deg = np.sum(w_s, axis=1)
    isd = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1e-15)), 0.0)
    lap = np.diag((deg > 0).astype(float)) - (isd[:, None] * (w_s * np.exp(1j * th_a)) * isd[None, :])
    lap = 0.5 * (lap + lap.conj().T)
    ev, vecs = np.linalg.eigh(lap)
    n = len(ev)
    bulk = ev[int(0.2 * n) : int(0.8 * n)]
    sp = np.diff(bulk)
    sp = sp[sp > 1e-10]
    r_tilde = float(np.mean(np.minimum(sp[:-1], sp[1:]) / np.maximum(sp[:-1], sp[1:]))) if len(sp) >= 2 else 0.0
    ipr = float(np.mean(np.sum(np.abs(vecs) ** 4, axis=0)))
    return round(r_tilde, 4), round(ipr, 4)


def compute_l2_mesh_artifact(seed: int, n_nodes: int = 160) -> dict:
    rng = np.random.default_rng(seed + 17)
    # A. Étoile dépositaire pure (b1 = 0) sur Laplacien normalisé
    w_star = np.zeros((n_nodes, n_nodes))
    th_star = np.zeros((n_nodes, n_nodes))
    for i in range(1, n_nodes):
        w_star[0, i] = float(rng.lognormal(0.0, 0.25))
        th_star[0, i] = float(rng.uniform(-math.pi, math.pi))
    r_star, ipr_star = _normalized_lap_stats(w_star, th_star)

    # B. Maillage cyclique L2 (degré moyen ~6, b1 > 0) avec phases d'asymétrie de frais
    w_mesh = np.zeros((n_nodes, n_nodes))
    th_mesh = np.zeros((n_nodes, n_nodes))
    edges_count = 0
    for i in range(n_nodes):
        for step in (1, 2, 5):
            j = (i + step) % n_nodes
            if w_mesh[i, j] == 0:
                w_mesh[i, j] = float(rng.lognormal(0.0, 0.3))
                h = hashlib.sha256(f"{seed}:{i}->{j}".encode()).digest()
                th_mesh[i, j] = 2.0 * math.pi * (int.from_bytes(h[:4], "big") / float(2**32)) - math.pi
                edges_count += 1
    b1_mesh = edges_count - n_nodes + 1
    r_goe, ipr_goe = _normalized_lap_stats(w_mesh, np.zeros_like(th_mesh))
    r_gue, ipr_gue = _normalized_lap_stats(w_mesh, th_mesh)

    return {
        "nodes_n": n_nodes,
        "custodial_star": {"b1": 0, "r_tilde": r_star, "mean_ipr": ipr_star},
        "cyclic_mesh_goe": {"b1": b1_mesh, "r_tilde": r_goe, "mean_ipr": ipr_goe},
        "cyclic_mesh_gue": {"b1": b1_mesh, "r_tilde": r_gue, "mean_ipr": ipr_gue},
        "earth_mars_opposition_eta": round(54.6e6 / (299792.458 * 600.0), 4),
    }


def serve_dashboard(artifacts_dir: Path, port: int) -> None:
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/healthz":
                self._send_json(200, {"status": "ok"})
                return
            if self.path.startswith("/api/report.json"):
                p_file = artifacts_dir / "physics_metrics.json"
                l_file = artifacts_dir / "l2_mesh_metrics.json"
                phys = json.loads(p_file.read_text("utf-8")) if p_file.exists() else compute_physics_artifact(20261231)
                mesh = json.loads(l_file.read_text("utf-8")) if l_file.exists() else compute_l2_mesh_artifact(20261231)
                self._send_json(200, {
                    "schema": "sunstandard.docker-analogy-report.v1",
                    "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "physics": phys,
                    "l2_mesh": mesh,
                })
                return
            self._send_json(404, {"error": "not_found"})

        def log_message(self, fmt: str, *args) -> None:
            return

    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"[lab-viz] Listening on http://0.0.0.0:{port}/api/report.json")
    srv.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["physics", "l2_mesh", "serve"], required=True)
    ap.add_argument("--out", type=Path, default=Path("/tmp/out.json"))
    ap.add_argument("--artifacts-dir", type=Path, default=Path("/artifacts"))
    ap.add_argument("--port", type=int, default=8088)
    args = ap.parse_args()
    seed_val = int(os.environ.get("CELESTIAL_SEED", "20261231"))

    if args.mode == "physics":
        args.out.write_text(json.dumps(compute_physics_artifact(seed_val), indent=2), encoding="utf-8")
    elif args.mode == "l2_mesh":
        args.out.write_text(json.dumps(compute_l2_mesh_artifact(seed_val), indent=2), encoding="utf-8")
    else:
        serve_dashboard(args.artifacts_dir, args.port)
