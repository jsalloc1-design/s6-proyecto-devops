#!/usr/bin/env sh
# Prueba de integración (humo) sobre el entorno levantado con Docker Compose.
# Todas las peticiones pasan por el FRONTEND (localhost:8080), por lo que una
# respuesta correcta demuestra la comunicación frontend (Nginx) -> api (Flask)
# a través de la red interna de Compose.
set -eu
BASE="${BASE_URL:-http://localhost:8080}"
falla() { echo "ERROR: $1"; exit 1; }

echo "1) Interfaz disponible en $BASE/"
curl -fsS "$BASE/" | grep -q "Catálogo de Documentos" || falla "la interfaz no responde"

echo "2) /health a través del proxy Nginx"
SALUD=$(curl -fsS "$BASE/health") || falla "/health no responde"
echo "   $SALUD"
echo "$SALUD" | grep -Eq '"status": ?"ok"' || falla "/health no informa status ok"

echo "3) /api/documentos (endpoint contextual del set)"
DOCS=$(curl -fsS "$BASE/api/documentos") || falla "/api/documentos no responde"
echo "$DOCS" | grep -q '"documentos"' || falla "respuesta sin catálogo"
echo "$DOCS" | grep -q 'DOC-001' || falla "falta documento DOC-001"

echo "4) Filtro por categoría"
curl -fsS "$BASE/api/documentos?categoria=Formularios" | grep -q 'Formularios' || falla "filtro por categoría"

echo "5) Cabecera que identifica al servicio interno"
curl -fsSI "$BASE/api/documentos" | grep -i "x-servido-por" || falla "sin cabecera X-Servido-Por"

echo "6) La API NO debe estar publicada en el anfitrión (puerto 5000)"
if curl -fsS --max-time 2 "http://localhost:5000/health" >/dev/null 2>&1; then
  falla "la API está expuesta directamente en localhost:5000"
fi
echo "   OK: localhost:5000 no responde (solo accesible en la red interna)"

echo "Todas las pruebas de integración pasaron."
