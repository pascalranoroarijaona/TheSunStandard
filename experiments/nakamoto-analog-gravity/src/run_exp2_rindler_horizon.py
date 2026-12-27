#!/usr/bin/env python3
"""
run_exp2_rindler_horizon.py
Orchestre l'Expérience 2 (Horizon de Rindler analogue & transition carrollienne Terre-Mars) :
  1. Phase de warm-up (110 blocs rapides à τ_warm = 0.6 s) pour mûrir les coinbases
     et activer un flux continu de transactions UTXO sur Terre (A) et Mars (B).
  2. Balayage du délai du goulot Δt_link / τ₀ de 0.01 à 1.50 via rindler-gateway (:9200).
  3. À chaque palier, échantillonne à 4 Hz :
     - Le spectre de corrélation inter-horizons G_AB(ω) des hauteurs h_A(t), h_B(t).
     - L'information mutuelle de Shannon I(A:B) des ensembles UTXO/tx actifs.
     - La température de rayonnement des forks à la frontière T_Unruh vs le gradient
       de gravité de surface κ_surf = Δt_link / τ₀.
"""

import argparse
import csv
import json
import math
import os
import time
from pathlib import Path
import numpy as np
from scipy import signal
import requests
import matplotlib.pyplot as plt


DEFAULT_ETA_GRID = [0.01, 0.10, 0.25, 0.50, 0.75, 0.90, 1.00, 1.15, 1.35, 1.50]


def set_cluster_lambda(urls: list[str], tau0: float, reset_stats: bool = False):
    lam_i = 1.0 / (tau0 * len(urls))
    for u in urls:
        requests.post(
            f"{u}/control",
            json={"mining_lambda": lam_i, "mining_enabled": True, "reset_stats": reset_stats},
            timeout=5.0,
        )


def set_rindler_delay(router_url: str, delay_ms: float, timeout_s: float = 30.0, retries: int = 3):
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(
                f"{router_url}/set_delay",
                json={"delay_ms": delay_ms, "jitter_ms": 0.0},
                timeout=timeout_s,
            )
            r.raise_for_status()
            return r.json()
        except requests.exceptions.RequestException as exc:
            last_err = exc
            time.sleep(min(2.0 * attempt, 5.0))
    raise RuntimeError(f"Rindler gateway timeout at delay_ms={delay_ms}: {last_err}")


def binary_utxo_mutual_information(set_a: set[str], set_b: set[str], universe_pad: int = 300) -> float:
    """
    Calcule l'information mutuelle empirique I(A;B) (en bits) entre les vecteurs
    d'occupation UTXO/transactions des deux régions A (Terre) et B (Mars).
    """
    union_n = len(set_a | set_b)
    if union_n == 0:
        return 0.0
    n_tot = max(union_n + 20, universe_pad)
    n11 = len(set_a & set_b)
    n10 = len(set_a - set_b)
    n01 = len(set_b - set_a)
    n00 = max(1, n_tot - (n11 + n10 + n01))

    counts = np.array([[n00, n01], [n10, n11]], dtype=float) + 0.25  # lissage de Dirichlet
    pxy = counts / np.sum(counts)
    px = np.sum(pxy, axis=1, keepdims=True)
    py = np.sum(pxy, axis=0, keepdims=True)
    mi_bits = float(np.sum(pxy * np.log2(pxy / (px @ py))))
    return max(0.0, mi_bits)


def estimate_boundary_unruh_temp(divergence_series: np.ndarray, fork_samples: list[float]) -> float:
    """
    Extrait la température effective du rayonnement de forks à l'horizon :
    combine la queue exponentielle de Boltzmann P(|h_A - h_B| = k) ~ exp(-k / T_Unruh)
    et les fluctuations de Crooks aux nœuds frontières.
    """
    abs_div = np.abs(divergence_series)
    mean_exc = float(np.mean(abs_div))
    # Pour une loi géométrique de Bose-Einstein discrète sur k >= 0 : <k> = 1 / (exp(1/T) - 1)
    # => T_Bose = 1 / ln(1 + 1 / <k>)
    if mean_exc > 1e-3:
        t_bose = 1.0 / math.log(1.0 + 1.0 / mean_exc)
    else:
        t_bose = 0.08

    # Recoupement avec le ratio de réorganisation frontière si disponible
    arr = np.asarray(fork_samples, dtype=float)
    neg_n = float(np.sum(arr < -0.05))
    pos_n = float(np.sum(arr > 0.05))
    if (pos_n + neg_n) >= 4:
        ratio = (pos_n + 1.0) / (neg_n + 1.0)
        t_crooks = 2.0 / max(0.15, math.log(max(1.08, ratio)))
        return 0.65 * t_bose + 0.35 * t_crooks
    return t_bose


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=12, help="Nombre total de nœuds (Terre + Mars)")
    ap.add_argument("--base-port", type=int, default=29100)
    ap.add_argument("--router-url", type=str, default="http://127.0.0.1:9200")
    ap.add_argument("--tau0", type=float, default=10.0, help="Battement thermique τ₀ pendant le balayage (s)")
    ap.add_argument("--step-duration", type=float, default=90.0, help="Durée d'acquisition par palier de délai (s)")
    ap.add_argument("--warmup-blocks", type=int, default=110, help="Blocs initiaux pour activer les UTXOs (>100)")
    args = ap.parse_args()

    os.makedirs("results", exist_ok=True)
    urls = [f"http://127.0.0.1:{args.base_port + i}" for i in range(args.nodes)]
    half = args.nodes // 2
    earth_urls = urls[:half]
    mars_urls = urls[half:]

    # Attente de disponibilité
    for _ in range(60):
        try:
            if all(requests.get(f"{u}/tip", timeout=2.0).status_code == 200 for u in urls):
                break
        except Exception:
            pass
        time.sleep(1.5)

    # 1. Warm-up rapide (τ_warm = 0.6 s, délai 10 ms) pour dépasser la maturité coinbase de 100 blocs
    print(f"[Exp2] Warm-up rapide de {args.warmup_blocks} blocs pour activer les transactions UTXO...")
    set_rindler_delay(args.router_url, 10.0)
    set_cluster_lambda(urls, tau0=0.6, reset_stats=True)
    while True:
        tip_a = requests.get(f"{earth_urls[0]}/tip", timeout=3.0).json()
        if int(tip_a["height"]) >= args.warmup_blocks:
            break
        print(f"  -> Warm-up hauteur : {tip_a['height']}/{args.warmup_blocks}", end="\r")
        time.sleep(1.5)

    print(f"\n[Exp2] Verrouillage de l'horloge thermique à τ₀ = {args.tau0}s. Début du balayage de Rindler...")
    set_cluster_lambda(urls, tau0=args.tau0, reset_stats=True)
    time.sleep(4.0)

    results = []
    psd_curves = {}

    for eta in DEFAULT_ETA_GRID:
        delay_ms = eta * args.tau0 * 1000.0
        kappa_surf = eta  # Gradient adimensionnel κ_surf = Δt_link / (ℓ_link · τ₀) avec ℓ_link = 1
        set_rindler_delay(args.router_url, delay_ms)
        set_cluster_lambda(urls, tau0=args.tau0, reset_stats=True)

        # Relaxation transitoire avant mesure
        time.sleep(min(12.0, max(3.0, delay_ms / 1000.0)))

        h_a_series, h_b_series = [], []
        same_tip_flags = []
        mi_samples = []

        n_samples = max(40, int(args.step_duration / 0.25))
        print(f"  [Palier η = Δt/τ₀ = {eta:.2f} | Δt = {delay_ms:.0f} ms] Acquisition ({n_samples} échantillons)...")

        for step in range(n_samples):
            t0 = time.monotonic()
            try:
                ta = requests.get(f"{earth_urls[0]}/tip", timeout=2.5).json()
                tb = requests.get(f"{mars_urls[0]}/tip", timeout=2.5).json()
                h_a_series.append(float(ta["height"]))
                h_b_series.append(float(tb["height"]))
                same_tip_flags.append(1.0 if ta["best_hash"] == tb["best_hash"] else 0.0)

                if step % 4 == 0:
                    ua = set(ta.get("utxo_fingerprint", []))
                    ub = set(tb.get("utxo_fingerprint", []))
                    mi_samples.append(binary_utxo_mutual_information(ua, ub))
            except Exception:
                pass
            dt_rem = 0.25 - (time.monotonic() - t0)
            if dt_rem > 0:
                time.sleep(dt_rem)

        ha = np.asarray(h_a_series, dtype=float)
        hb = np.asarray(h_b_series, dtype=float)
        dh_a = np.diff(ha)
        dh_b = np.diff(hb)
        div_ab = ha - hb

        # Spectre de densité inter-horizons G_AB(ω) sur les incréments de hauteur
        if len(dh_a) >= 16:
            freqs, csd_ab = signal.csd(dh_a, dh_b, fs=4.0, nperseg=min(64, len(dh_a)))
            g_ab_mag = np.abs(csd_ab)
            low_freq_coh = float(np.mean(g_ab_mag[: max(2, len(g_ab_mag) // 5)]))
            psd_curves[f"{eta:.2f}"] = (freqs.tolist(), g_ab_mag.tolist())
        else:
            low_freq_coh = 0.0

        # Collecte des fluctuations de forks aux nœuds passerelles (indices 0 et 1 de chaque côté)
        boundary_forks = []
        for bu in (earth_urls[0], earth_urls[1], mars_urls[0], mars_urls[1]):
            try:
                boundary_forks.extend(requests.get(f"{bu}/tip", timeout=3.0).json().get("fork_work_samples", []))
            except Exception:
                pass

        t_unruh = estimate_boundary_unruh_temp(div_ab, boundary_forks)
        mi_mean = float(np.mean(mi_samples)) if mi_samples else 0.0
        sync_prob = float(np.mean(same_tip_flags)) if same_tip_flags else 0.0

        row = {
            "eta_delay_over_tau0": eta,
            "delay_ms": round(delay_ms, 1),
            "kappa_surface_gravity": round(kappa_surf, 4),
            "sync_tip_probability": round(sync_prob, 4),
            "mean_abs_height_divergence": round(float(np.mean(np.abs(div_ab))), 4),
            "G_AB_low_freq_power": round(low_freq_coh, 6),
            "UTXO_mutual_info_bits": round(mi_mean, 4),
            "T_Unruh_fork_radiation": round(t_unruh, 4),
        }
        results.append(row)
        print(
            f"     -> Sync={row['sync_tip_probability']:.2%} | "
            f"I(A:B)={row['UTXO_mutual_info_bits']:.3f} bits | "
            f"T_Unruh={row['T_Unruh_fork_radiation']:.3f}"
        )

    # Ajustement linéaire de la loi d'Unruh-Hawking T_Unruh ∝ κ_surf dans le régime sous-critique (η <= 1.0)
    sub = [r for r in results if r["eta_delay_over_tau0"] <= 1.05]
    k_arr = np.array([r["kappa_surface_gravity"] for r in sub])
    t_arr = np.array([r["T_Unruh_fork_radiation"] for r in sub])
    slope, intercept = np.polyfit(k_arr, t_arr, 1)
    r_corr = float(np.corrcoef(k_arr, t_arr)[0, 1]) if len(k_arr) > 2 else 1.0

    payload = {
        "tau0_s": args.tau0,
        "step_duration_s": args.step_duration,
        "unruh_linear_fit_subhorizon": {
            "slope_dT_dkappa": round(float(slope), 4),
            "intercept": round(float(intercept), 4),
            "pearson_r": round(r_corr, 4),
        },
        "sweep": results,
        "G_AB_spectra": psd_curves,
    }
    Path("results/exp2_rindler_horizon.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with open("results/exp2_rindler_horizon.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)

    # Figure 4 panneaux
    etas = [r["eta_delay_over_tau0"] for r in results]
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))

    axes[0, 0].plot(etas, [r["T_Unruh_fork_radiation"] for r in results], "o-", color="#ff007f", lw=2.3, label="Rayonnement de forks mesuré")
    axes[0, 0].plot(k_arr, slope * k_arr + intercept, "k--", lw=1.7, label=f"Loi d'Unruh linéaire (r={r_corr:.3f})")
    axes[0, 0].axvline(1.0, color="#ef4444", ls=":", lw=1.8, label=r"Horizon critique $\Delta t_{\mathrm{lien}}/\tau_0 = 1$")
    axes[0, 0].set_xlabel(r"Gravité de surface analogue $\kappa_{\mathrm{surf}} = \Delta t_{\mathrm{lien}}/\tau_0$")
    axes[0, 0].set_ylabel(r"Température effective des forks $T_{\mathrm{Unruh}}$")
    axes[0, 0].set_title("2A. Rayonnement d'Unruh–Hawking des forks à la frontière")
    axes[0, 0].grid(alpha=0.25)
    axes[0, 0].legend()

    axes[0, 1].plot(etas, [r["UTXO_mutual_info_bits"] for r in results], "s-", color="#00b4d8", lw=2.3)
    axes[0, 1].axvline(1.0, color="#ef4444", ls=":", lw=1.8, label="Coupure causale Terre–Mars")
    axes[0, 1].set_xlabel(r"Ratio causal $\Delta t_{\mathrm{lien}}/\tau_0$")
    axes[0, 1].set_ylabel(r"Information mutuelle UTXO $I(A:B)$ (bits)")
    axes[0, 1].set_title(r"2B. Transition carrollienne ($c_{\mathrm{eff}} \to 0$) de l'ensemble UTXO")
    axes[0, 1].grid(alpha=0.25)
    axes[0, 1].legend()

    for key in ("0.01", "0.50", "1.00", "1.50"):
        if key in psd_curves:
            f_hz, g_val = psd_curves[key]
            axes[1, 0].semilogy(f_hz, np.maximum(1e-8, g_val), lw=1.9, label=rf"$\Delta t/\tau_0 = {key}$")
    axes[1, 0].set_xlabel("Fréquence $\\omega / 2\\pi$ (Hz)")
    axes[1, 0].set_ylabel(r"Spectre inter-horizons $|G_{AB}(\omega)|$")
    axes[1, 0].set_title("2C. Effondrement des corrélations inter-horizons")
    axes[1, 0].grid(alpha=0.25)
    axes[1, 0].legend()

    axes[1, 1].plot(etas, [r["sync_tip_probability"] for r in results], "^-", color="#10b981", lw=2.2, label="Probabilité de tip identique")
    ax2 = axes[1, 1].twinx()
    ax2.plot(etas, [r["mean_abs_height_divergence"] for r in results], "v--", color="#f59e0b", lw=2.0, label=r"Divergence $\langle |h_A - h_B| \rangle$")
    axes[1, 1].axvline(1.0, color="#ef4444", ls=":", lw=1.8)
    axes[1, 1].set_xlabel(r"Ratio causal $\Delta t_{\mathrm{lien}}/\tau_0$")
    axes[1, 1].set_ylabel("Synchronisation P(tip_A = tip_B)", color="#10b981")
    ax2.set_ylabel(r"Écart moyen de hauteur $\langle |h_A - h_B| \rangle$", color="#f59e0b")
    axes[1, 1].set_title("2D. Bifurcation des cônes causaux Terre / Mars")
    axes[1, 1].grid(alpha=0.25)

    plt.tight_layout()
    plt.savefig("results/exp2_rindler_horizon.png", dpi=160)
    plt.close(fig)
    print("\n=== EXPÉRIENCE 2 TERMINÉE : results/exp2_rindler_horizon.{json,csv,png} ===")


if __name__ == "__main__":
    main()