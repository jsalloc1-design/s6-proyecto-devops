"""
API del Catálogo de Documentos de Consulta - Unidad Administrativa
Tarea Semana 6 - DevOps (IACC)

Entrega datos SIMULADOS (no reales) de un catálogo de documentos para que
todas las personas consulten la misma versión vigente, en lugar de copias
dispersas en carpetas compartidas o correos.

Endpoints:
  GET /health                      -> estado del servicio (usado por healthchecks y CI)
  GET /api/documentos              -> catálogo completo (filtros ?categoria= y ?q=)
  GET /api/documentos/<codigo>     -> detalle de un documento
  GET /api/categorias              -> categorías con cantidad de documentos
"""
import logging
import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

from datos import DOCUMENTOS

# --- Configuración por variables de entorno (sin valores sensibles en el código) ---
APP_ENV = os.getenv("APP_ENV", "desarrollo")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
UNIDAD = os.getenv("CATALOGO_UNIDAD", "Unidad Administrativa")
LOG_DIR = os.getenv("LOG_DIR", "/app/logs")

app = Flask(__name__)
app.json.ensure_ascii = False  # tildes legibles en las respuestas JSON
app.config["SECRET_KEY"] = os.getenv("API_SECRET_KEY", "cambiar-en-env")

INICIO = datetime.now(timezone.utc)

# Registro de consultas: consola (docker compose logs) + archivo en volumen persistente
logger = logging.getLogger("api-catalogo")
logger.setLevel(logging.INFO)
_formato = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
_consola = logging.StreamHandler()
_consola.setFormatter(_formato)
logger.addHandler(_consola)
try:
    os.makedirs(LOG_DIR, exist_ok=True)
    _archivo = logging.FileHandler(os.path.join(LOG_DIR, "consultas.log"))
    _archivo.setFormatter(_formato)
    logger.addHandler(_archivo)
except OSError:
    logger.warning("No se pudo abrir %s; se registra solo en consola", LOG_DIR)


@app.after_request
def registrar(respuesta):
    if request.path != "/health":  # se omite el healthcheck para no saturar el log
        logger.info("%s %s -> %s", request.method, request.full_path.rstrip("?"), respuesta.status_code)
    return respuesta


@app.get("/health")
def health():
    return jsonify(
        status="ok",
        servicio="api-catalogo",
        version=APP_VERSION,
        entorno=APP_ENV,
        unidad=UNIDAD,
        documentos_cargados=len(DOCUMENTOS),
        activo_desde=INICIO.isoformat(timespec="seconds"),
    )


@app.get("/api/documentos")
def listar_documentos():
    categoria = request.args.get("categoria", "").strip().lower()
    texto = request.args.get("q", "").strip().lower()
    resultado = DOCUMENTOS
    if categoria:
        resultado = [d for d in resultado if d["categoria"].lower() == categoria]
    if texto:
        resultado = [d for d in resultado if texto in d["titulo"].lower() or texto in d["codigo"].lower()]
    return jsonify(unidad=UNIDAD, total=len(resultado), documentos=resultado)


@app.get("/api/documentos/<codigo>")
def detalle_documento(codigo):
    for doc in DOCUMENTOS:
        if doc["codigo"].lower() == codigo.lower():
            return jsonify(doc)
    return jsonify(error="Documento no encontrado", codigo=codigo), 404


@app.get("/api/categorias")
def listar_categorias():
    conteo = {}
    for doc in DOCUMENTOS:
        conteo[doc["categoria"]] = conteo.get(doc["categoria"], 0) + 1
    categorias = [{"nombre": n, "cantidad": c} for n, c in sorted(conteo.items())]
    return jsonify(total=len(categorias), categorias=categorias)


@app.errorhandler(404)
def no_encontrado(_error):
    return jsonify(error="Recurso no encontrado"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("API_PORT", "5000")))
