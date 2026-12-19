"""Consultas de búsqueda vectorial sobre la colección de Qdrant.

La clase `QdrantStore` envuelve el cliente de Qdrant y construye la
búsqueda híbrida definida en docs/SEARCH.md §4.1: tramo denso (vector
CLIP de la consulta), tramo disperso (BM25 server-side sobre
`search_text`) y fusión de rankings con Reciprocal Rank Fusion.

Es Python puro (sin Flask) para poder probarla sin levantar la app.
También vive aquí el mapeo del payload de Qdrant a las claves que
consumen las plantillas (`name`, `image_url`...), porque es lógica
de datos y no de HTTP.
"""

from __future__ import annotations

import os
from pathlib import PurePosixPath

from qdrant_client import QdrantClient, models

# Etiqueta por posición relativa (docs/SEARCH.md §7): el score RRF no
# tiene escala absoluta, así que no se muestra como porcentaje.
_BADGES = ("Coincidencia alta", "Coincidencia media", "Coincidencia baja")


class QdrantStore:
    """Búsqueda híbrida sobre la colección `products` de Qdrant.

    Atributos:
        url: servidor de Qdrant (QDRANT_URL; en Docker, http://qdrant:6333).
        api_key: API key opcional para Qdrant Cloud (QDRANT_API_KEY).
        coleccion: nombre de la colección (QDRANT_COLLECTION).
        prefetch: candidatos que trae cada tramo antes de fusionar.
    """

    def __init__(self, cliente: QdrantClient | None = None) -> None:
        self.url = os.getenv("QDRANT_URL") or "http://localhost:6333"
        self.api_key = os.getenv("QDRANT_API_KEY") or None
        self.coleccion = os.getenv("QDRANT_COLLECTION") or "products"
        self.prefetch = 100
        self._cliente = cliente

    def cliente(self) -> QdrantClient:
        """Abre la conexión (si no estaba abierta) y la devuelve."""
        if self._cliente is None:
            self._cliente = QdrantClient(url=self.url, api_key=self.api_key)
        return self._cliente

    def buscar_texto(
        self,
        query: str,
        vector: list[float],
        limit: int = 24,
    ) -> list[dict]:
        """Consulta híbrida: denso CLIP + BM25, fusionada con RRF.

        Args:
            query: texto de la consulta (para el tramo BM25).
            vector: embedding CLIP de la consulta, L2-normalizado.
            limit: resultados a devolver tras la fusión.

        Returns:
            Productos listos para las plantillas, ordenados por
            relevancia: id, name, brand, category, color, material,
            price_demo, image_url, score y badge (por posición).

        Nota: Qdrant aplica su RRF interno con k=2 sobre ranks 0-based
        (0,5 / 0,333 / 0,25...). La constante k no es configurable en
        la API de `FusionQuery` de qdrant-client 1.15; si la evaluación
        de docs/SEARCH.md §8 pide k=60, se implementaría la fusión en
        el backend con los dos tramos separados.
        """
        respuesta = self.cliente().query_points(
            self.coleccion,
            prefetch=[
                models.Prefetch(query=vector, using="clip", limit=self.prefetch),
                models.Prefetch(
                    query=models.Document(text=query, model="Qdrant/bm25"),
                    using="bm25",
                    limit=self.prefetch,
                ),
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit,
            with_payload=True,
        )
        return [
            self._visible(punto.payload or {}, punto.score, posicion)
            for posicion, punto in enumerate(respuesta.points)
        ]

    @staticmethod
    def _visible(payload: dict, score: float, posicion: int) -> dict:
        """Adapta el payload de Qdrant a las claves de las plantillas.

        Qdrant guarda `title` e `image_path` (ruta relativa a `data/`);
        las vistas de Stride consumen `name` e `image_url` (servida
        desde /media/products, igual que el catálogo de Postgres). El
        badge sale de la posición: el score RRF no se expone tal cual.
        """
        image_path = str(payload.get("image_path") or "")
        badge = _BADGES[min(posicion // 8, len(_BADGES) - 1)]
        return {
            "id": str(payload.get("id") or ""),
            "name": str(payload.get("title") or ""),
            "brand": str(payload.get("brand") or ""),
            "category": str(payload.get("category") or ""),
            "color": str(payload.get("color") or ""),
            "material": str(payload.get("material") or ""),
            "price_demo": float(payload.get("price_demo") or 0.0),
            "image_url": f"/media/products/{PurePosixPath(image_path).name}",
            "score": score,
            "badge": badge,
        }
