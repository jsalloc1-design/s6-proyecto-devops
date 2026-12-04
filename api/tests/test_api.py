"""Pruebas básicas del servicio API (pytest + cliente de pruebas de Flask)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
os.environ.setdefault("LOG_DIR", "/tmp/s6-logs-test")

import pytest  # noqa: E402

from app import app  # noqa: E402


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health_responde_ok(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["status"] == "ok"
    assert datos["servicio"] == "api-catalogo"
    assert datos["documentos_cargados"] > 0


def test_documentos_entrega_catalogo(cliente):
    r = cliente.get("/api/documentos")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["total"] == len(datos["documentos"]) >= 1
    campos = {"codigo", "titulo", "categoria", "version", "vigente"}
    assert all(campos <= set(d) for d in datos["documentos"])


def test_documentos_filtra_por_categoria(cliente):
    r = cliente.get("/api/documentos?categoria=Formularios")
    datos = r.get_json()
    assert datos["total"] >= 1
    assert all(d["categoria"] == "Formularios" for d in datos["documentos"])


def test_documentos_busqueda_por_texto(cliente):
    datos = cliente.get("/api/documentos?q=vacaciones").get_json()
    assert datos["total"] == 1
    assert datos["documentos"][0]["codigo"] == "DOC-003"


def test_detalle_documento_y_404(cliente):
    assert cliente.get("/api/documentos/DOC-001").status_code == 200
    r = cliente.get("/api/documentos/DOC-999")
    assert r.status_code == 404
    assert "error" in r.get_json()


def test_categorias_con_conteo(cliente):
    datos = cliente.get("/api/categorias").get_json()
    total = sum(c["cantidad"] for c in datos["categorias"])
    assert total == cliente.get("/api/documentos").get_json()["total"]
