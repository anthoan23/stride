"""Tests de humo de la vista de búsqueda (POST /buscar).

No tocan Qdrant ni cargan CLIP: el generador de vectores y el store
se sustituyen por dobles de prueba. Se valida el contrato de la
vista: el estado vacío, la consulta vacía (400), el render de los
resultados y el truncado de consultas largas.
"""

from __future__ import annotations

import pytest

from app import create_app
from app.blueprints import search as search_bp

PRODUCTO_FALSO = {
    "id": "137eae89-e88d-544f-9f47-ffeccb839fc4",
    "name": "Dr. Martens 2976 Chelsea Black Smooth",
    "brand": "Dr. Martens",
    "category": "boots",
    "color": "black",
    "material": "leather",
    "price_demo": 134.99,
    "image_url": "/media/products/137eae89-e88d-544f-9f47-ffeccb839fc4.webp",
    "score": 0.5,
    "badge": "Coincidencia alta",
}


@pytest.fixture()
def cliente():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture()
def buscar_falso(monkeypatch):
    """Sustituye CLIP y Qdrant por dobles: ni modelo ni red en tests."""
    monkeypatch.setattr(search_bp, "texto_a_vector", lambda texto: [0.0] * 512)
    monkeypatch.setattr(
        search_bp._store,
        "buscar_texto",
        lambda query, vector, limit=24: [dict(PRODUCTO_FALSO)],
    )


def test_buscar_vacio_renderiza_sugerencias(cliente):
    respuesta = cliente.get("/buscar")
    assert respuesta.status_code == 200
    html = respuesta.get_data(as_text=True)
    assert "¿Qué par buscas?" in html
    assert "botas chelsea negras" in html  # las sugerencias quedan


def test_consulta_vacia_rechazada(cliente):
    respuesta = cliente.post("/buscar", json={"query": "   "})
    assert respuesta.status_code == 400


def test_buscar_renderiza_resultados(cliente, buscar_falso):
    respuesta = cliente.post("/buscar", json={"query": "botas chelsea negras"})
    assert respuesta.status_code == 200
    html = respuesta.get_data(as_text=True)
    assert "botas chelsea negras" in html
    assert PRODUCTO_FALSO["name"] in html
    assert PRODUCTO_FALSO["badge"] in html
    assert PRODUCTO_FALSO["image_url"] in html


def test_consulta_larga_se_trunca(cliente, buscar_falso):
    respuesta = cliente.post("/buscar", json={"query": "a" * 500})
    assert respuesta.status_code == 200
    html = respuesta.get_data(as_text=True)
    assert "a" * 300 in html  # truncada a QUERY_MAX
    assert "a" * 301 not in html
