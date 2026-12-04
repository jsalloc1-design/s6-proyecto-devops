# ---------------------------------------------------------------
# Imagen del servicio API (Python Flask + Gunicorn)
# ---------------------------------------------------------------
FROM python:3.12-slim

# Evita archivos .pyc y fuerza logs sin buffer (se ven al instante en docker compose logs)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    API_PORT=5000 \
    LOG_DIR=/app/logs

WORKDIR /app

# Dependencias primero: aprovecha la caché de capas si solo cambia el código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código fuente
COPY src/ ./src/

# Usuario sin privilegios (práctica DevSecOps: el proceso no corre como root)
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /app/logs && chown -R appuser:appuser /app
USER appuser

# Puerto INTERNO: no se publica al anfitrión, solo lo usa la red de Compose
EXPOSE 5000

# Healthcheck de la imagen (Compose define uno equivalente y explícito)
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=2).status == 200 else 1)"

WORKDIR /app/src
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${API_PORT} --workers 2 --access-logfile - app:app"]
