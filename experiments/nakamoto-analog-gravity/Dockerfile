FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive
ARG BITCOIN_VERSION=27.0

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    gcc \
    libc6-dev \
    libssl-dev \
    iproute2 \
    iptables \
    iputils-ping \
    procps \
    python3 \
    python3-numpy \
    python3-scipy \
    python3-matplotlib \
    python3-requests \
    && rm -rf /var/lib/apt/lists/*

# Installation multi-architecture (x86_64 ou aarch64) de Bitcoin Core officiel
RUN ARCH="$(uname -m)" && \
    if [ "$ARCH" = "x86_64" ]; then BTC_ARCH="x86_64-linux-gnu"; \
    elif [ "$ARCH" = "aarch64" ]; then BTC_ARCH="aarch64-linux-gnu"; \
    else echo "Architecture non supportée: $ARCH" && exit 1; fi && \
    curl -fsSL "https://bitcoincore.org/bin/bitcoin-core-${BITCOIN_VERSION}/bitcoin-${BITCOIN_VERSION}-${BTC_ARCH}.tar.gz" -o /tmp/bitcoin.tar.gz && \
    tar -xzf /tmp/bitcoin.tar.gz -C /usr/local --strip-components=1 && \
    rm -f /tmp/bitcoin.tar.gz

WORKDIR /opt/lab
COPY src/ /opt/lab/src/

# Compilation du module C SHA-256d haute performance (~10 MH/s par cœur)
RUN gcc -O3 -shared -fPIC -Wno-deprecated-declarations \
    /opt/lab/src/fast_pow.c -o /opt/lab/fast_pow.so -lcrypto

ENV PYTHONUNBUFFERED=1