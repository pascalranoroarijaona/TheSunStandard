#!/usr/bin/env bash
# docker-lab/run_experiments.sh
# Exécution déterministe de bout en bout + manifeste d'intégrité SHA-256 des artefacts.
set -euo pipefail

SEED="${CELESTIAL_SEED:-20261231}"
OUT_DIR="${OUT_DIR:-./artifacts_out}"
mkdir -p "${OUT_DIR}"

echo "[1/4] Build de l'image durcie celestial-twin-lab (SEED=${SEED})..."
docker compose build --pull

echo "[2/4] Exécution des bancs unitaires pytest dans un conteneur éphémère isolé..."
docker compose run --rm --no-deps lab-physics -m pytest -q /app/scripts/test_celestial_twin.py

echo "[3/4] Génération des métriques BMS/LQG/RMT et simulation L2 HTLC / Mora-Mora..."
CELESTIAL_SEED="${SEED}" docker compose --profile sim up --abort-on-container-exit --exit-code-from lab-l2-mesh

echo "[4/4] Extraction des artefacts JSON/CSV et signature SHA256SUMS.txt..."
CID=$(docker compose ps -aq lab-physics | head -n 1)
if [[ -n "${CID}" ]]; then
  docker cp "${CID}:/artifacts/." "${OUT_DIR}/"
fi

(
  cd "${OUT_DIR}"
  sha256sum ./*.json 2>/dev/null | tee SHA256SUMS.txt
)
echo "Terminé. Lancez 'docker compose --profile viz up' pour ouvrir http://127.0.0.1:8088/api/report.json"
