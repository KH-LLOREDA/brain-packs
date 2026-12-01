FROM debian:trixie-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    FREECAD_DATA_DIR=/data \
    FREECAD_CMD=/usr/bin/FreeCADCmd \
    FREECAD_WORKER_USERS=cad1,cad2

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        freecad \
        python3 \
        python3-venv \
        ca-certificates \
        tini \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/venv

ENV PATH="/opt/venv/bin:${PATH}"

COPY requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/python -m ensurepip \
    && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /app
COPY freecad_service /app/freecad_service
COPY freecad_worker.py /app/freecad_worker.py

# La API corre como root y nunca ejecuta código del usuario: cada operación
# FreeCAD corre con uno de los usuarios cadN (uno por operación simultánea), sin
# acceso a /data ni permiso de escritura en /app. Para más concurrencia, añade
# usuarios aquí y en FREECAD_WORKER_USERS.
RUN ln -s /usr/bin/freecadcmd /usr/bin/FreeCADCmd \
    && mkdir -p /data \
    && chmod 700 /data \
    && for i in 1 2 3 4; do \
        useradd --uid "1002$i" --user-group --no-create-home \
            --home-dir /nonexistent --shell /usr/sbin/nologin "cad$i"; \
    done

EXPOSE 3002
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD /opt/venv/bin/python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3002/health', timeout=3)"

# tini recoge los procesos huérfanos que el runner mata tras cada operación.
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/opt/venv/bin/uvicorn", "freecad_service.api:app", "--host", "0.0.0.0", "--port", "3002", "--workers", "1"]
