# syntax=docker/dockerfile:1.7
FROM debian:trixie-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOME=/tmp \
    DOCSIGN_DATA_DIR=/data \
    DOCSIGN_SOFFICE=/usr/bin/soffice

# LibreOffice convierte Word/Excel/PowerPoint/ODF a PDF antes de firmar. Las
# fuentes Carlito/Caladea son métricamente compatibles con Calibri/Cambria.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-venv \
        ca-certificates \
        tini \
        libreoffice-writer-nogui \
        libreoffice-calc-nogui \
        libreoffice-impress-nogui \
        fonts-dejavu-core \
        fonts-liberation2 \
        fonts-crosextra-carlito \
        fonts-crosextra-caladea \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/venv

ENV PATH="/opt/venv/bin:${PATH}"

COPY requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /app
COPY docsign_service /app/docsign_service
COPY trust /app/trust
COPY intermediates /app/intermediates
COPY static /app/static
# AutoScript (Cliente @firma, GPL-2.0-or-later / EUPL-1.1) sin modificar, fijado
# por commit y huella. Ver static/NOTICE.md.
ADD --checksum=sha256:649ace348a9e4478436ed0fab32922b401e31f3ef6461949882a9bd95c8be5ec \
    https://raw.githubusercontent.com/ctt-gob-es/clienteafirma/f5abc5f919608df5188419f808cb615bcab0c6e9/afirma-ui-miniapplet-deploy/src/main/webapp/js/autoscript.js \
    /app/static/autoscript.js

RUN useradd --uid 10030 --user-group --no-create-home --home-dir /nonexistent \
        --shell /usr/sbin/nologin docsign \
    && chmod 644 /app/static/autoscript.js \
    && mkdir -p /data \
    && chown docsign:docsign /data \
    && chmod 700 /data

USER docsign
EXPOSE 3003
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD /opt/venv/bin/python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3003/health', timeout=3)"

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/opt/venv/bin/uvicorn", "docsign_service.api:app", "--host", "0.0.0.0", "--port", "3003", "--workers", "1"]
