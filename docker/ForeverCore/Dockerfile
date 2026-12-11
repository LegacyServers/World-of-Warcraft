# syntax=docker/dockerfile:1.6
#
# ForeverCore — WoW Forever client
# TrinityCore-Classic image and libraries. Branch forever.
# Builds the server binaries and map extraction tools.
# Installs to: /servers/ForeverCore/
#
# From the repo root (WoW/):
#   docker build --network=host \
#     -f docker/ForeverCore/Dockerfile \
#     -t wow-forevercore .
#
#   docker build -f docker/ForeverCore/Dockerfile -t wow-forevercore .
#
# Copy product to host:
#   docker create --name ForeverCore-extract wow-forevercore
#   docker cp ForeverCore-extract:/servers/ForeverCore ./servers/ForeverCore
#   docker rm ForeverCore-extract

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
    && rm -rf /var/lib/apt/lists/* \
    && git config --global --add safe.directory '*'

ARG GIT_BASE=
ARG CORE_BRANCH=forever
ARG BUILD_TYPE=Release
ARG JOBS=

ENV GIT_BASE=${GIT_BASE} \
    BUILD_TYPE=${BUILD_TYPE} \
    CORE_NAME=ForeverCore \
    CORE_KIND=trinity \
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
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /servers

COPY --from=builder /servers/ForeverCore /servers/ForeverCore

RUN echo "=== ForeverCore installed at /servers/ForeverCore ===" && \
    du -sh /servers/ForeverCore && \
    ls -la /servers/ForeverCore/bin 2>/dev/null || ls -la /servers/ForeverCore || true

WORKDIR /servers/ForeverCore
CMD ["bash", "-lc", "echo 'Expansion: ForeverCore'; echo 'Install path: /servers/ForeverCore'; ls -la /servers/ForeverCore/bin 2>/dev/null || ls -la /servers/ForeverCore"]
