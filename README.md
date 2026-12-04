# Catálogo de Documentos de Consulta — Solución DevOps (Tarea S6)

[![CI Pipeline](https://github.com/jsalloc1-design/s6-proyecto-devops/actions/workflows/ci-pipeline.yml/badge.svg)](https://github.com/jsalloc1-design/s6-proyecto-devops/actions/workflows/ci-pipeline.yml)

**Asignatura:** DevOps (IACC) · **Estudiante:** Joel Sallo Carrasco · **Set A**

## Problema

Una unidad administrativa mantiene documentos de consulta en carpetas compartidas y
correos. Cada persona trabaja con una versión distinta y no hay forma uniforme de
comprobar que el servicio funciona tras cada cambio.

## Solución

Aplicación web local de dos servicios, definida como Infraestructura como Código:

```
Navegador ──► frontend (Nginx :8080→80) ──► api (Flask :5000, solo red interna)
                   └──── red Docker Compose: s6_red_catalogo ────┘
```

| Servicio | Tecnología | Responsabilidad |
|---|---|---|
| `frontend` | `nginx:alpine` | Interfaz del catálogo (documentos, categorías, estado del servicio) en http://localhost:8080 y proxy inverso hacia `http://api:5000` |
| `api` | Python 3.12 + Flask + Gunicorn | Datos simulados en `/api/documentos`, `/api/categorias`, `/api/documentos/<codigo>` y `/health` (puerto interno 5000, **no publicado**) |

## Estructura

```
s6-proyecto-devops/
├── frontend/            # Servicio de interfaz
│   ├── src/             # index.html, app.js, styles.css
│   └── Dockerfile
├── api/                 # Servicio API
│   ├── src/             # app.py, datos.py (datos simulados)
│   ├── tests/           # test_api.py (pytest) y smoke_test.sh (integración)
│   ├── requirements.txt
│   └── Dockerfile
├── config/nginx/        # default.conf (proxy hacia el servicio "api")
├── .github/workflows/   # ci-pipeline.yml
├── compose.yaml         # Definición declarativa comentada
├── .env.example         # Variables con valores ficticios
├── .gitignore           # Excluye .env real
├── README.md
└── evidencias/          # Capturas y registros del funcionamiento local
```

## Requisitos

- Git
- Docker Desktop con Docker Compose v2.24 o superior
- Navegador web
- (Opcional) Python 3.12 para correr las pruebas unitarias fuera de Docker

## Instalación y configuración

```bash
git clone https://github.com/jsalloc1-design/s6-proyecto-devops.git
cd s6-proyecto-devops
cp .env.example .env        # PowerShell: Copy-Item .env.example .env
```

Variables disponibles (`.env`):

| Variable | Uso | Valor por defecto |
|---|---|---|
| `APP_ENV` | Entorno informado por `/health` | `desarrollo` |
| `APP_VERSION` | Versión informada por `/health` | `1.0.0` |
| `CATALOGO_UNIDAD` | Nombre de la unidad en la interfaz | `Unidad Administrativa` |
| `FRONTEND_PORT` | Puerto del anfitrión para el frontend | `8080` |
| `IMAGE_TAG` | Etiqueta de las imágenes | `local` |
| `API_SECRET_KEY` | Ejemplo de valor sensible (solo en `.env`) | valor ficticio |

## Ejecución

```bash
docker compose config --quiet      # 1. validar la configuración
docker compose up -d --build       # 2. construir y levantar
docker compose ps                  # 3. ambos servicios deben quedar "healthy"
```

Abrir **http://localhost:8080**. El indicador "Servicio operativo" y la tabla del
catálogo se cargan desde la API a través de Nginx.

## Pruebas y verificación

```bash
# Pruebas de integración (a través del frontend)
curl http://localhost:8080/health
curl http://localhost:8080/api/documentos
curl "http://localhost:8080/api/documentos?categoria=Formularios"
curl -I http://localhost:8080/api/documentos     # cabecera X-Servido-Por: api:5000
curl http://localhost:5000/health                # debe FALLAR: la API no está expuesta

# Comunicación interna por nombre de servicio (desde el contenedor frontend)
docker compose exec frontend wget -qO- http://api:5000/health

# Script de humo completo (Git Bash / Linux / macOS)
sh api/tests/smoke_test.sh

# Pruebas unitarias de la API
pip install -r api/requirements-dev.txt
pytest api/tests -v
```

Estado de los healthchecks:

```bash
docker inspect --format "{{.Name}} {{.State.Health.Status}}" s6-catalogo-api s6-catalogo-frontend
```

## Logs y detención

```bash
docker compose logs api
docker compose logs frontend
docker compose down          # detención ordenada (conserva el volumen de logs)
docker compose down -v       # además elimina el volumen s6_api_logs
```

## Integración continua (GitHub Actions)

`.github/workflows/ci-pipeline.yml` se ejecuta en `push` y `pull_request` hacia `main`:

1. **validar-config**: `docker compose config`, verifica que la API no publique puertos y que `.env` no esté versionado.
2. **build**: construye ambas imágenes y las guarda como artefacto.
3. **test**: `pytest` + levanta el entorno con `--wait` y ejecuta `smoke_test.sh` (`/health`, `/api/documentos`).
4. **escaneo-seguridad** (complementario, no bloqueante): Trivy sobre las imágenes `api` y `frontend`.
5. **deploy-simulado**: muestra el procedimiento de despliegue; no publica en servidores externos.

## Seguridad: manejo de credenciales

- Solo se versiona `.env.example`, con valores ficticios. El `.env` real está en `.gitignore` y en `.dockerignore`.
- El pipeline falla si `.env` llega a estar versionado.
- Ningún valor sensible está escrito en el código: se lee con `os.getenv`.
- La API no publica puertos; solo es alcanzable dentro de la red `s6_red_catalogo`.
- La API corre con un usuario sin privilegios y `no-new-privileges`.
- `GITHUB_TOKEN` con permisos mínimos (`contents: read`).

## Solución de problemas

| Síntoma | Causa probable | Corrección |
|---|---|---|
| `502 Bad Gateway` en `/api/` | Nginx apunta a `localhost:5000` | Usar `proxy_pass http://api:5000` |
| `port is already allocated` | 8080 ocupado | Cambiar `FRONTEND_PORT` en `.env` |
| `env_file ... not found` | Compose antiguo | Actualizar Docker Desktop o crear `.env` |
| Frontend no inicia | API aún no está `healthy` | Revisar `docker compose logs api` |

## Evidencias

La carpeta [`evidencias/`](evidencias/) contiene las capturas y salidas reales obtenidas en el equipo local y en GitHub Actions:

| Archivo | Contenido |
|---|---|
| `01_arquitectura.png` | Diagrama lógico de la arquitectura |
| `02b_log_validacion_compose.png` | Validación de `compose.yaml` en el pipeline |
| `03b_historial_commits.png` | Historial de commits del repositorio |
| `04a_resumen_fallido.png`, `04b_log_fallido.png` | Ejecución #1 fallida (502 por `localhost`) |
| `04c` a `04f` | Ejecución #2 exitosa: historial, resumen, pruebas de integración y deploy simulado |
| `05a_docker_desktop_ps.png` | Contenedores en ejecución y `healthy` |
| `05b_navegador_catalogo.png` | Interfaz en http://localhost:8080 con datos de la API |
| `05c_detencion.png` | Detención ordenada con `docker compose down` |
| `terminal/*.txt` | Salidas de `docker compose config`, `up`, `ps`, `curl`, logs y `down` |
