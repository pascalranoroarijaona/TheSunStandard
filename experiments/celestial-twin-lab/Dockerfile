# docker-lab/Dockerfile
# Image Python minimale durcie, non-root (uid 10001), reproductible.
# Note : vérifier les tags digest SHA-256 de l'image de base selon votre registre local.

FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Création d'un groupe et utilisateur système non privilégié (uid/gid 10001)
RUN groupadd --gid 10001 celestial && \
    useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin celestial && \
    mkdir -p /app/scripts /artifacts && \
    chown -R 10001:10001 /app /artifacts

WORKDIR /app

# Versions de référence reproductibles (à ajuster/vérifier avec pip-compile --generate-hashes)
RUN pip install --no-cache-dir \
    "numpy==1.26.4" \
    "scipy==1.13.1" \
    "matplotlib==3.9.2" \
    "pytest==8.3.3"

COPY --chown=10001:10001 scripts/ /app/scripts/

USER 10001:10001

HEALTHCHECK --interval=30s --timeout=3s --retries=2 \
  CMD ["python3", "-c", "import numpy, scipy; print('ok')"]

ENTRYPOINT ["python3"]
