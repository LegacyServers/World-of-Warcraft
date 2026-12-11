# syntax=docker/dockerfile:1.6
#
# tortoise-wow — Turtle WoW 1.18.1 client
# Started from docker/cmangos-classic/Dockerfile.
# Upstream CMake has no BUILD_GAME_SERVER, BUILD_LOGIN_SERVER,
# BUILD_EXTRACTORS, or BUILD_PLAYERBOTS, so CORE_KIND=tortoise.
# Catalog kind stays cmangos. Playerbots stay off.
# Installs realmd, mangosd, and mapextractor to: /servers/tortoise-wow/
#
# From the repo root (WoW/):
#   docker build --network=host \
#     -f docker/tortoise-wow/Dockerfile \
#     -t wow-tortoise-wow .
#
#   docker build -f docker/tortoise-wow/Dockerfile -t wow-tortoise-wow .
#
# Copy product to host:
#   docker create --name tortoise-wow-extract wow-tortoise-wow
#   docker cp tortoise-wow-extract:/servers/tortoise-wow ./servers/tortoise-wow
#   docker rm tortoise-wow-extract

ARG UBUNTU_VERSION=24.04

FROM ubuntu:${UBUNTU_VERSION} AS builder

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Etc/UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        ccache \
        clang \
        cmake \
        curl \
        g++-14 \
        gcc-14 \
        git \
        libboost-all-dev \
        libbz2-dev \
        libncurses-dev \
        libreadline-dev \
        libssl-dev \
        default-libmysqlclient-dev \
        libmysql++-dev \
        ninja-build \
        pkg-config \
        rsync \
        unzip \
        wget \
        zlib1g-dev \
        liblzma-dev \
        libicu-dev \
        libace-dev \
    && rm -rf /var/lib/apt/lists/* \
    && git config --global --add safe.directory '*'

ARG GIT_BASE=
ARG CORE_BRANCH=main
ARG BUILD_TYPE=Release
ARG JOBS=

ENV GIT_BASE=${GIT_BASE} \
    BUILD_TYPE=${BUILD_TYPE} \
    CORE_NAME=tortoise-wow \
    CORE_KIND=tortoise \
    CORE_BRANCH=${CORE_BRANCH} \
    SERVERS_ROOT=/servers \
    SRC_ROOT=/src \
    BUILD_ROOT=/build

COPY docker/common/build-core.sh /usr/local/bin/build-core.sh
COPY docker/common/repos.sh /usr/local/bin/repos.sh
RUN chmod +x /usr/local/bin/build-core.sh

WORKDIR /build

ARG SOURCE_REV=
ARG WOW_MODULES=
COPY docker/runtime/modules.conf /usr/local/share/wow/modules.conf
RUN --mount=type=cache,target=/root/.ccache \
    export JOBS="${JOBS:-$(nproc)}" && \
    echo "SOURCE_REV=${SOURCE_REV}" && /usr/local/bin/build-core.sh

FROM ubuntu:${UBUNTU_VERSION} AS servers

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Etc/UTC

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
        libboost-filesystem1.83.0 \
        libboost-iostreams1.83.0 \
        libboost-locale1.83.0 \
        libboost-program-options1.83.0 \
        libboost-regex1.83.0 \
        libboost-system1.83.0 \
        libboost-thread1.83.0 \
        libboost-atomic1.83.0 \
        libbz2-1.0 \
        libmysqlclient21 \
        libreadline8t64 \
        libncurses6 \
        libssl3 \
        libicu74 \
        zlib1g \
        libace-8.0.5 \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /servers

COPY --from=builder /servers/tortoise-wow /servers/tortoise-wow

RUN echo "=== tortoise-wow installed at /servers/tortoise-wow ===" && \
    du -sh /servers/tortoise-wow && \
    ls -la /servers/tortoise-wow/bin 2>/dev/null || ls -la /servers/tortoise-wow || true

WORKDIR /servers/tortoise-wow
CMD ["bash", "-lc", "echo 'Expansion: tortoise-wow'; echo 'Install path: /servers/tortoise-wow'; ls -la /servers/tortoise-wow/bin 2>/dev/null || ls -la /servers/tortoise-wow"]
