#!/usr/bin/env python3
"""
run_overnight.py
Orchestrateur séquentiel 40 nœuds avec sélection d'expériences :
- Tout lancer : python run_overnight.py --nodes 40 --tau0 10.0
- Relancer UNIQUEMENT l'Expérience 2 : python run_overnight.py --nodes 40 --tau0 10.0 --only-exp2
- Lancer un sous-ensemble : python run_overnight.py --nodes 40 --only 1,2
"""

import argparse
import ctypes
from datetime import datetime
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import requests

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_AWAYMODE_REQUIRED = 0x00000040


def set_windows_awake(enable: bool):
    if os.name != "nt":
        return
    try:
        if enable:
            ctypes.windll.kernel32.SetThreadExecutionState(
                ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_AWAYMODE_REQUIRED
            )
        else:
            ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
    except Exception:
        pass


class Logger:
    def __init__(self, log_path: Path):
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def info(self, msg: str):
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{stamp}] {msg}"
        print(line, flush=True)
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def run_cmd(cmd: list[str], log: Logger, check: bool = True):
    log.info(f"CMD> {' '.join(cmd)}")
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    assert proc.stdout is not None
    for raw_line in proc.stdout:
        line = raw_line.rstrip()
        if line:
            print(f"    {line}", flush=True)
            with open(log.log_path, "a", encoding="utf-8") as f:
                f.write(f"    {line}\n")
    rc = proc.wait()
    if check and rc != 0:
        raise RuntimeError(f"Échec commande (code {rc}) : {' '.join(cmd)}")
    return rc


def archive_selected_results(selected: set[int], log: Logger):
    res_dir = Path("results")
    if not res_dir.exists():
        return
    prefixes = tuple(f"exp{k}_" for k in sorted(selected))
    targets = [
        p for p in res_dir.iterdir()
        if p.is_file() and p.name.startswith(prefixes) and p.suffix in (".json", ".csv", ".png")
    ]
    if not targets:
        return
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    arch = res_dir / f"archive_{stamp}"
    arch.mkdir(parents=True, exist_ok=True)
    for p in targets:
        shutil.copy2(p, arch / p.name)
    log.info(f"Fichiers existants pour Exp {sorted(selected)} archivés dans {arch}")


def prewait_http_ports(base_port: int, n_nodes: int, log: Logger, timeout_s: float = 420.0):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        ok = 0
        for i in range(n_nodes):
            try:
                r = requests.get(f"http://127.0.0.1:{base_port + i}/tip", timeout=5.0)
                if r.status_code == 200:
                    ok += 1
            except Exception:
                pass
        log.info(f"Disponibilité HTTP cluster ({base_port}..{base_port + n_nodes - 1}) : {ok}/{n_nodes}")
        if ok >= n_nodes:
            return
        time.sleep(5.0)
    log.info("Avertissement : poursuite avec les nœuds actuellement actifs.")


def parse_selected_experiments(only_str: str, only_exp2: bool) -> set[int]:
    if only_exp2:
        return {2}
    cleaned = only_str.strip().lower()
    if not cleaned or cleaned == "all":
        return {1, 2, 3, 4}
    out = set()
    for part in cleaned.split(","):
        tok = part.strip().replace("exp", "")
        if tok in {"1", "2", "3", "4"}:
            out.add(int(tok))
    if not out:
        raise ValueError(f"Filtre --only invalide : {only_str!r} (attendu ex. '2' ou '1,2,3,4')")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=40)
    ap.add_argument("--tau0", type=float, default=10.0)
    ap.add_argument("--exp1-blocks", type=int, default=900)
    ap.add_argument("--exp2-step-s", type=int, default=120)
    ap.add_argument("--exp3-baseline", type=int, default=200)
    ap.add_argument("--exp3-pulse", type=int, default=220)
    ap.add_argument("--exp3-relax", type=int, default=160)
    ap.add_argument("--only", type=str, default="all", help="Ex: '2', 'exp2', ou '1,2'")
    ap.add_argument("--only-exp2", action="store_true", help="Raccourci pour ne lancer que l'Expérience 2")
    args = ap.parse_args()

    selected = parse_selected_experiments(args.only, args.only_exp2)
    py = sys.executable
    log = Logger(Path("results/overnight.log"))
    log.info(f"=== DÉMARRAGE SUITE NAKAMOTO ({args.nodes} NŒUDS) · EXPÉRIENCES SÉLECTIONNÉES : {sorted(selected)} ===")
    set_windows_awake(True)

    try:
        archive_selected_results(selected, log)

        if selected & {1, 2, 3}:
            if selected & {1, 3}:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp1.yml", "down", "-v"], log, check=False)
            if 2 in selected:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp2.yml", "down", "-v"], log, check=False)

            run_cmd([
                py, "generate_compose.py",
                "--exp1-nodes", str(args.nodes),
                "--exp2-nodes", str(args.nodes),
                "--tau0", str(args.tau0),
            ], log)
            build_file = "docker-compose.exp2.yml" if selected == {2} else "docker-compose.exp1.yml"
            run_cmd(["docker", "compose", "-f", build_file, "build"], log)

        # ── ÉTAPE 1 ──────────────────────────────────────────────────────────
        if 1 in selected:
            log.info("--- [Exp 1] Tolman–Ehrenfest ---")
            try:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp1.yml", "up", "-d"], log)
                prewait_http_ports(19100, args.nodes, log)
                run_cmd([
                    py, "src/run_exp1_tolman_ehrenfest.py",
                    "--nodes", str(args.nodes),
                    "--base-port", "19100",
                    "--target-blocks", str(args.exp1_blocks),
                    "--tau0", str(args.tau0),
                ], log)
            except Exception as e:
                log.info(f"[ERREUR EXP 1] {e!r}")
            finally:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp1.yml", "down", "-v"], log, check=False)

        # ── ÉTAPE 2 ──────────────────────────────────────────────────────────
        if 2 in selected:
            log.info("--- [Exp 2] Horizon de Rindler Terre–Mars ---")
            try:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp2.yml", "up", "-d"], log)
                prewait_http_ports(29100, args.nodes, log)
                run_cmd([
                    py, "src/run_exp2_rindler_horizon.py",
                    "--nodes", str(args.nodes),
                    "--tau0", str(args.tau0),
                    "--step-duration", str(args.exp2_step_s),
                ], log)
            except Exception as e:
                log.info(f"[ERREUR EXP 2] {e!r}")
            finally:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp2.yml", "down", "-v"], log, check=False)

        # ── ÉTAPE 3 ──────────────────────────────────────────────────────────
        if 3 in selected:
            log.info("--- [Exp 3] BlockDAG & Jacobson ---")
            try:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp1.yml", "up", "-d"], log)
                prewait_http_ports(19100, args.nodes, log)
                run_cmd([
                    py, "src/run_exp3_jacobson_dag.py",
                    "--nodes", str(args.nodes),
                    "--base-port", "19100",
                    "--baseline-blocks", str(args.exp3_baseline),
                    "--pulse-blocks", str(args.exp3_pulse),
                    "--relax-blocks", str(args.exp3_relax),
                    "--tau0", str(args.tau0),
                ], log)
            except Exception as e:
                log.info(f"[ERREUR EXP 3] {e!r}")
            finally:
                run_cmd(["docker", "compose", "-f", "docker-compose.exp1.yml", "down", "-v"], log, check=False)

        # ── ÉTAPE 4 ──────────────────────────────────────────────────────────
        if 4 in selected:
            log.info("--- [Exp 4] Modèle Jouet Quantique 9 qubits ---")
            try:
                run_cmd([py, "src/run_exp4_quantum_fork.py", "--verifiers", "6", "--gamma-steps", "25"], log)
            except Exception as e:
                log.info(f"[ERREUR EXP 4] {e!r}")

        log.info(f"=== EXÉCUTION TERMINÉE ({sorted(selected)}) : RÉSULTATS DANS results/ ===")
    finally:
        set_windows_awake(False)


if __name__ == "__main__":
    main()