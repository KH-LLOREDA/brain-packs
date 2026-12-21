# syntax=docker/dockerfile:1.7

# CADCraft exige Rust 1.95 en el commit fijado. Se compilan tanto el MCP
# headless como la aplicación Web WASM; no se descarga un binario sin verificar.
FROM rust:1.95-bookworm AS cadcraft-build

ARG CADCRAFT_REPOSITORY=https://github.com/storytold/cadcraft.git
ARG CADCRAFT_COMMIT=9cbdae5bf011f1a44c1e1008073a60cda0fd1880
ENV CARGO_TERM_COLOR=never

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        git \
        ca-certificates \
        pkg-config \
        libxkbcommon-dev \
        libwayland-dev \
        libx11-dev \
        libxcb1-dev \
        libxcursor-dev \
        libxrandr-dev \
        libxi-dev \
        libfontconfig1-dev \
        libfreetype-dev \
        libgl1-mesa-dev \
    && rm -rf /var/lib/apt/lists/* \
    && rustup target add wasm32-unknown-unknown \
    && cargo install trunk --version 0.21.14 --locked

RUN git clone --filter=blob:none "${CADCRAFT_REPOSITORY}" /src \
    && cd /src \
    && git checkout --detach "${CADCRAFT_COMMIT}" \
    && test "$(git rev-parse HEAD)" = "${CADCRAFT_COMMIT}" \
    && test -z "$(git status --porcelain)" \
    && cargo build --release --locked -p cadcraft-cli \
    && cd /src/apps/cadcraft-web \
    && trunk build --release

FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOME=/tmp \
    PATH="/opt/venv/bin:${PATH}" \
    CADCRAFT_CLI=/usr/local/bin/cadcraft-cli \
    CADCRAFT_STATIC_DIR=/app/static \
    CADCRAFT_CONFIG_DIR=""

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tini \
        ca-certificates \
        libgcc-s1 \
        libfontconfig1 \
        libfreetype6 \
        fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/venv

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /app
COPY cadcraft_service /app/cadcraft_service
COPY --from=cadcraft-build /src/target/release/cadcraft-cli /usr/local/bin/cadcraft-cli
COPY --from=cadcraft-build /src/dist/web /app/static
COPY --from=cadcraft-build /src/LICENSE-MIT /src/LICENSE-APACHE /src/NOTICE /app/licenses/

RUN useradd --uid 10031 --user-group --no-create-home --home-dir /nonexistent \
        --shell /usr/sbin/nologin cadcraft \
    && chmod 755 /usr/local/bin/cadcraft-cli \
    && find /app/static -type d -exec chmod 755 {} + \
    && find /app/static -type f -exec chmod 644 {} +

USER cadcraft
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=3)"

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["uvicorn", "cadcraft_service.api:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1"]
