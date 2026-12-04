# ---------------------------------------------------------------
# Imagen del servicio frontend (Nginx alpine)
# Contexto de construcción: raíz del repositorio (ver compose.yaml),
# para poder copiar la configuración versionada en config/nginx/.
# ---------------------------------------------------------------
FROM nginx:alpine

# Configuración del sitio: sirve la interfaz y actúa como proxy inverso hacia
# el servicio "api" de la red de Docker Compose (http://api:5000)
COPY config/nginx/default.conf /etc/nginx/conf.d/default.conf

# Interfaz estática del catálogo
COPY frontend/src/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q --spider http://127.0.0.1/ || exit 1
