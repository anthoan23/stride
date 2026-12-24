"""Cosecha el catálogo de zapatillas de marca desde el índice Algolia de GOAT.

Produce data/goat_catalogo.jsonl con un registro por producto (duplicados
eliminados por product_template_id) respetando un cupo por marca para que
ninguna domine el catálogo.

La key pública de Algolia entrega máximo 50 hits/página × 20 páginas
(= 1.000 por consulta), así que troceamos cada marca por product_type y
gender para superar ese techo.
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ALGOLIA_URL = ("https://2fwotdvm2o-dsn.algolia.net/1/indexes/*/queries"
               "?x-algolia-application-id=2FWOTDVM2O"
               "&x-algolia-api-key=ac96de6fef0e02bb95d433d8d5c7038a")

# marca en GOAT → cupo de pares para el catálogo (~12.400 en total)
MARCAS = {
    "Nike": 2500, "adidas": 1800, "Air Jordan": 1300, "New Balance": 1100,
    "Puma": 900, "ASICS": 750, "Vans": 650, "Converse": 450, "Reebok": 450,
    "Timberland": 400, "Under Armour": 350, "Crocs": 300, "Dr. Martens": 300,
    "UGG": 300, "Birkenstock": 250, "On": 250, "Skechers": 300,
    "Saucony": 250, "Salomon": 200, "Fila": 200,
}

SALIDA = Path("data/goat_catalogo.jsonl")

TIPOS = ["sneakers", "cleats", "boots", "sandals", "slippers", "clogs",
         "dress shoes", "flats", "heels"]
GENEROS = [None, "men", "women", "unisex", "kids"]


def pedir(index_name: str, params: str, intentos: int = 3):
    """Consulta Algolia con reintentos y devuelve el resultado."""
    cuerpo = json.dumps({"requests": [{"indexName": index_name,
                                       "params": params}]}).encode()
    ultimo_error = None
    for _ in range(intentos):
        try:
            peticion = urllib.request.Request(
                ALGOLIA_URL, data=cuerpo,
                headers={"Content-Type": "application/json",
                         "User-Agent": "Mozilla/5.0"},
                method="POST")
            with urllib.request.urlopen(peticion, timeout=30) as respuesta:
                datos = json.loads(respuesta.read().decode())
            return datos["results"][0]
        except Exception as exc:
            ultimo_error = exc
            time.sleep(2)
    raise RuntimeError(f"Algolia falló: {ultimo_error}")


def explorar_categorias():
    """Mira los valores de product_category/product_type (información útil)."""
    r = pedir("product_variants_v2",
              'query=&distinct=true&facets=%5B"product_category","product_type"%5D'
              "&maxValuesPerFacet=30&hitsPerPage=1")
    print("product_category:", r.get("facets", {}).get("product_category"))


def cosechar_marca(marca: str, cupo: int, vistos: set, archivo) -> int:
    """Descarga hasta `cupo` pares de la marca, troceada por tipo y género."""
    guardados = 0
    for tipo in TIPOS:
        if guardados >= cupo:
            break
        for genero in GENEROS:
            if guardados >= cupo:
                break
            partes = ['product_category:"shoes"', f'brand_name:"{marca}"',
                      f'product_type:"{tipo}"']
            if genero:
                partes.append(f'gender:"{genero}"')
            filtro = urllib.parse.quote(" AND ".join(partes), safe="")
            for pagina in range(20):
                if guardados >= cupo:
                    break
                params = (f"query=&distinct=true&filters={filtro}"
                          f"&hitsPerPage=50&page={pagina}")
                hits = pedir("product_variants_v2", params).get("hits", [])
                if not hits:
                    break
                for h in hits:
                    clave = h.get("product_template_id") or h.get("objectID")
                    if clave is None or clave in vistos:
                        continue
                    vistos.add(clave)
                    if guardados >= cupo:
                        break
                    archivo.write(json.dumps({
                        "template_id": clave,
                        "name": h.get("name"),
                        "slug": h.get("slug"),
                        "brand": marca,
                        "color": h.get("color"),
                        "gender": h.get("gender"),
                        "category": h.get("product_category"),
                        "product_type": h.get("product_type"),
                        "silhouette": h.get("silhouette"),
                        "upper_material": h.get("upper_material"),
                        "midsole": h.get("midsole"),
                        "story": h.get("story_html"),
                        "details": h.get("details"),
                        "keywords": h.get("keywords"),
                        "sku": h.get("sku"),
                        "release_date": h.get("release_date"),
                        "release_year": h.get("release_year"),
                        "retail_price_cents": h.get("retail_price_cents"),
                        "lowest_price_cents": h.get("lowest_price_cents"),
                        "main_picture_url": h.get("main_picture_url"),
                        "grid_picture_url": h.get("grid_picture_url"),
                    }, ensure_ascii=False) + "\n")
                    guardados += 1
                time.sleep(0.15)
    return guardados


def main():
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    if SALIDA.exists():
        SALIDA.unlink()
    explorar_categorias()
    vistos: set = set()
    total = 0
    with SALIDA.open("w", encoding="utf-8") as archivo:
        for marca, cupo in MARCAS.items():
            n = cosechar_marca(marca, cupo, vistos, archivo)
            total += n
            print(f"{marca}: {n} pares (total {total})")
            time.sleep(0.5)
    print(f"COSECHA COMPLETA: {total} productos → {SALIDA}")


if __name__ == "__main__":
    main()
