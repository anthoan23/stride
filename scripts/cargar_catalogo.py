"""Carga el catálogo cosechado de GOAT en PostgreSQL y genera el SQL.

Lee data/goat_catalogo.jsonl, mapea cada par a nuestro esquema
(marca, categoria jerárquica, genero, color, material, tipo de suela,
etiquetas, precio, search_text) e inserta con COPY/executemany.

Además genera data/llenar_bd.sql: el script SQL para llenar la BD desde
cero (esquema + semillas ya aplicados), guardado junto a las imágenes.
"""

import json
import re
import unicodedata
from pathlib import Path

import psycopg

CON = psycopg.connect(host="localhost", port=5432, user="stride",
                      password="stride", dbname="stride")
CATALOGO = Path("data/goat_catalogo.jsonl")
SQL_SALIDA = Path("data/llenar_bd.sql")

# ── Mapas de normalización ─────────────────────────────────────────────────

MARCA_MAP = {"Air Jordan": "Jordan", "adidas": "Adidas"}

GENERO_MAP = {"men": "hombre", "women": "mujer", "unisex": "unisex",
              "kids": "niños", "youth": "niños", "infant": "niños"}

COLOR_MAP = {
    "black": "negro", "white": "blanco", "blue": "azul", "red": "rojo",
    "green": "verde", "gray": "gris", "grey": "gris", "brown": "marrón",
    "beige": "beige", "tan": "caqui", "orange": "naranja", "yellow": "amarillo",
    "pink": "rosa", "purple": "morado", "navy": "azul marino",
    "burgundy": "burdeos", "maroon": "burdeos", "turquoise": "turquesa",
    "teal": "turquesa", "gold": "dorado", "silver": "plateado",
    "cream": "crema", "olive": "verde oliva", "khaki": "caqui",
    "multi": "multicolor", "multicolor": "multicolor",
}

MATERIAL_MAP = {
    "leather": "cuero", "synthetic": "cuero sintético", "suede": "ante (serraje)",
    "nubuck": "nobuck", "canvas": "lona", "mesh": "malla técnica",
    "textile": "textil/malla", "knit": "mezcla tejida", "rubber": "goma",
    "foam": "EVA", "eva": "EVA", "patent leather": "piel pulida",
    "canvas/textile": "lona",
}

SUELA_MAP = {
    "rubber": "goma lisa", "eva": "EVA ligera", "foam": "EVA ligera",
    "air": "EVA ligera", "boost": "EVA ligera", "react": "EVA ligera",
    "crepe": "crepe", "platform": "plataforma",
}

# silhouette/product_type → categoría del árbol (prioridad de arriba a abajo)
CATEGORIA_REGLAS = [
    (("basketball", "jordan"), "Básquet"),
    (("running", "runner", "marathon"), "Running"),
    (("soccer", "football", "cleat", "mercurial", "phantom", "furon"), "Fútbol"),
    (("baseball",), "Béisbol"),
    (("hiking", "trail", "outdoor", "trekking", "mountain"), "Senderismo"),
    (("skate", "skateboarding"), "Skate"),
    (("boot",), "Botas"),
    (("sandal", "slide", "flip"), "Sandalias"),
    (("dress", "formal", "oxford", "loafer", "derby", "blucher"), "Vestir"),
]
CATEGORIA_DEFECTO = "Casual"

ETIQUETA_REGLAS = [
    (("retro",), "retro"), (("classic", "icon", "heritage"), "clásico"),
    (("outdoor", "hiking", "trail", "trek"), "outdoor"),
    (("runner", "running", "performance"), "deportivo"),
    (("minimal",), "minimalista"), (("chunky", "dad"), "chunky"),
    (("elegant", "dress", "formal"), "elegante"),
    (("urban", "lifestyle", "street"), "urbano"),
]

HTML_TAGS = re.compile(r"<[^>]+>")


def a_texto(valor):
    """Normaliza campos que a veces llegan como lista a un texto simple."""
    if isinstance(valor, list):
        return " ".join(str(x) for x in valor[:1]) if valor else ""
    return valor or ""


def sql_str(texto):
    """Literal de cadena SQL con comillas simples y escape de las internas."""
    if texto is None:
        return "NULL"
    return "'" + str(texto).replace("'", "''") + "'"


def limpiar(texto: str, largo: int = 900) -> str:
    """Quita HTML, colapsa espacios y recorta."""
    if not texto:
        return ""
    texto = HTML_TAGS.sub(" ", texto)
    texto = texto.replace("&amp;", "&").replace("&#39;", "'")
    texto = " ".join(texto.split())
    return texto[:largo]


def a_busqueda(*partes) -> str:
    texto = " ".join(p for p in partes if p)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().split())


class Referencias:
    """Cache de ids de las tablas de referencia, creando lo que falte."""

    def __init__(self, con):
        self.con = con
        self.cache = {}
        self.nuevos = {"marca": [], "color": [], "material": [],
                       "tipo_suela": []}
        for tabla in ("marca", "categoria", "color", "material", "genero",
                      "altura_cana", "etiqueta", "tipo_suela"):
            self.cache[tabla] = {n: i for i, n in con.execute(
                f"SELECT id, nombre FROM {tabla}").fetchall()}

    def id_de(self, tabla: str, nombre: str, nuevo_hex: str = "#6B7280"):
        if nombre in self.cache[tabla]:
            return self.cache[tabla][nombre]
        if tabla == "color":
            self.con.execute("INSERT INTO color (nombre, hex) VALUES (%s,%s)"
                             " ON CONFLICT (nombre) DO NOTHING",
                             (nombre, nuevo_hex))
        else:
            self.con.execute(f"INSERT INTO {tabla} (nombre) VALUES (%s)"
                             f" ON CONFLICT (nombre) DO NOTHING", (nombre,))
        pid = self.con.execute(f"SELECT id FROM {tabla} WHERE nombre=%s",
                               (nombre,)).fetchone()[0]
        self.cache[tabla][nombre] = pid
        self.nuevos[tabla].append((nombre, nuevo_hex) if tabla == "color"
                                  else (nombre,))
        return pid


def main():
    reg = Referencias(CON)
    lineas = [json.loads(l) for l in CATALOGO.read_text(encoding="utf-8")
              .splitlines() if l.strip()]
    print(f"productos en el archivo: {len(lineas)}")

    productos = []          # (datos, [colores], [materiales], [etiquetas])
    sql_productos = []      # filas para llenar_bd.sql

    con = CON
    # Limpia el catálogo anterior (las 5 filas de prueba incluidas);
    # los puentes se borran por CASCADE.
    con.execute("DELETE FROM producto")
    con.execute("DELETE FROM producto_imagen")

    saltados = 0
    for fila in lineas:
        nombre = limpiar(fila.get("name") or "", 200)
        marca = MARCA_MAP.get(fila.get("brand"), fila.get("brand"))
        if not nombre or not marca:
            saltados += 1
            continue

        marca_id = reg.id_de("marca", marca)
        texto_categoria = " ".join(filter(None, [
            fila.get("silhouette"), fila.get("product_type"),
            fila.get("category"), nombre]))
        texto_categoria = texto_categoria.lower()
        categoria = next((cat for claves, cat in CATEGORIA_REGLAS
                          if any(c in texto_categoria for c in claves)),
                         CATEGORIA_DEFECTO)
        categoria_id = reg.cache["categoria"][categoria]

        genero = GENERO_MAP.get(a_texto(fila.get("gender")).lower(), "unisex")
        genero_id = reg.id_de("genero", genero)

        cana = "alta" if categoria == "Botas" else "baja"
        cana_id = reg.cache["altura_cana"][cana]

        material = MATERIAL_MAP.get(a_texto(fila.get("upper_material")).lower())
        materiales = []
        if material:
            material_id = reg.id_de("material", material)
            materiales.append((material_id, True))

        suela_bruta = a_texto(fila.get("midsole")).lower()
        suela = SUELA_MAP.get(suela_bruta, suela_bruta or None)
        suela_nombre = suela or "goma lisa"
        suela_id = reg.id_de("tipo_suela", suela_nombre)

        precio = (fila.get("retail_price_cents")
                  or fila.get("lowest_price_cents"))
        precio = round(precio / 100, 2) if precio else 59.99
        release_year = fila.get("release_year")
        try:
            release_year = int(float(release_year)) if release_year else None
        except (TypeError, ValueError):
            release_year = None

        colorway = limpiar(a_texto(fila.get("color")), 120)
        color_nombre = COLOR_MAP.get((colorway or "").lower().split("/")[0],
                                     (colorway or "").lower() or None)
        colores = []
        if color_nombre:
            colores.append((reg.id_de("color", color_nombre), True))

        descripcion = limpiar(fila.get("story") or fila.get("details") or "")
        texto_busqueda = a_busqueda(nombre, colorway, marca,
                                    fila.get("silhouette"), material, genero,
                                    categoria, fila.get("product_type"))

        # etiquetas por palabras clave en nombre/silhouette/keywords
        etiquetas = []
        nombres_etiquetas = []
        texto_etiquetas = (nombre + " " + (fila.get("silhouette") or "")
                           + " " + a_texto(fila.get("keywords"))).lower()
        for claves, etiqueta in ETIQUETA_REGLAS:
            if any(c in texto_etiquetas for c in claves):
                etiquetas.append((reg.cache["etiqueta"][etiqueta],))
                nombres_etiquetas.append(etiqueta)
        etiquetas = etiquetas[:2]
        nombres_etiquetas = nombres_etiquetas[:2]

        con.execute("""
            INSERT INTO producto (nombre, colorway, descripcion, marca_id,
                                  categoria_id, genero_id, altura_cana_id,
                                  suela_id, precio, release_year, search_text)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (marca_id, nombre) DO NOTHING
        """, (nombre, colorway or None, descripcion or None, marca_id,
              categoria_id, genero_id, cana_id, suela_id, precio,
              release_year, texto_busqueda))
        pid = con.execute(
            "SELECT id FROM producto WHERE marca_id=%s AND nombre=%s",
            (marca_id, nombre)).fetchone()
        if pid is None:  # colisión de nombre con otro existente
            saltados += 1
            continue
        pid = pid[0]

        for color_id, principal in colores:
            con.execute("INSERT INTO producto_color VALUES (%s,%s,%s)"
                        " ON CONFLICT DO NOTHING", (pid, color_id, principal))
        for material_id, principal in materiales:
            con.execute("INSERT INTO producto_material VALUES (%s,%s,%s)"
                        " ON CONFLICT DO NOTHING", (pid, material_id, principal))
        for (etiqueta_id,) in etiquetas:
            con.execute("INSERT INTO producto_etiqueta VALUES (%s,%s)"
                        " ON CONFLICT DO NOTHING", (pid, etiqueta_id))

        if fila.get("main_picture_url") or fila.get("grid_picture_url"):
            url_imagen = f"images/{fila['template_id']}.jpg"
            con.execute("INSERT INTO producto_imagen (producto_id, url, orden)"
                        " VALUES (%s,%s,0) ON CONFLICT DO NOTHING",
                        (pid, url_imagen))

        # fila equivalente para llenar_bd.sql
        sql_productos.append({
            "nombre": nombre, "colorway": colorway or None,
            "descripcion": descripcion or None,
            "marca": marca, "categoria": categoria, "genero": genero,
            "altura": cana, "suela": suela_nombre,
            "precio": precio, "search_text": texto_busqueda,
            "material": material, "color": color_nombre,
            "etiquetas": nombres_etiquetas,
            "imagen": (f"images/{fila['template_id']}.jpg"
                       if (fila.get("main_picture_url")
                           or fila.get("grid_picture_url")) else None),
        })

    con.commit()

    total = con.execute("SELECT count(*) FROM producto").fetchone()[0]
    print(f"cargados en la BD: {total} (saltados {saltados})")

    for tabla in ("marca", "color", "material", "tipo_suela"):
        if reg.nuevos[tabla]:
            print(f"{tabla} nuevas:", [x[0] for x in reg.nuevos[tabla]][:12])

    generar_sql(sql_productos, reg)


def generar_sql(productos, reg):
    """Escribe data/llenar_bd.sql: el script para llenar la BD desde cero."""
    filas = ["-- llenar_bd.sql — catálogo GOAT (local, no va al repo)",
             "-- Requiere: 01_schema.sql + 02_seed.sql ya aplicados.",
             "", "BEGIN;", "",
             "-- Referencias nuevas",
             "INSERT INTO marca (nombre) VALUES",
             ",\n".join(f"  ({sql_str(m)})" for m in sorted(
                 {p['marca'] for p in productos}))
             + " ON CONFLICT (nombre) DO NOTHING;", ""]
    # SQL simple: los catálogos nuevos (color/material/suela) ya los creó el
    # cargador en la BD; aquí solo marcamos su inserción idempotente.
    for tabla in ("color", "material", "tipo_suela"):
        if reg.nuevos[tabla]:
            filas.append(f"INSERT INTO {tabla} (nombre"
                         + (", hex)" if tabla == "color" else ")")
                         + " VALUES")
            valores = []
            for item in reg.nuevos[tabla]:
                v = f"  ({sql_str(item[0])}"
                v += f", {sql_str(item[1])})" if tabla == "color" else ")"
                valores.append(v)
            filas.append(",\n".join(valores) + " ON CONFLICT DO NOTHING;\n")
    filas += ["-- Catálogo (borra los pares de prueba previos)",
              "DELETE FROM producto;", ""]
    for i, p in enumerate(productos):
        filas.append(
            "INSERT INTO producto (nombre, colorway, descripcion, marca_id,"
            " categoria_id, genero_id, altura_cana_id, suela_id, precio,"
            " search_text) SELECT"
            f" {sql_str(p['nombre'])}, {sql_str(p['colorway'])},"
            f" {sql_str(p['descripcion'])},"
            f" (SELECT id FROM marca WHERE nombre={sql_str(p['marca'])}),"
            f" (SELECT id FROM categoria WHERE nombre={sql_str(p['categoria'])}),"
            f" (SELECT id FROM genero WHERE nombre={sql_str(p['genero'])}),"
            f" (SELECT id FROM altura_cana WHERE nombre={sql_str(p['altura'])}),"
            f" (SELECT id FROM tipo_suela WHERE nombre={sql_str(p['suela'])}),"
            f" {p['precio']}, {sql_str(p['search_text'])}"
            " WHERE NOT EXISTS (SELECT 1 FROM producto WHERE nombre="
            f" {sql_str(p['nombre'])});")
        if p["color"]:
            filas.append(
                "INSERT INTO producto_color SELECT p.id,"
                " (SELECT id FROM color WHERE nombre="
                f" {sql_str(p['color'])}), true FROM producto p"
                " WHERE p.nombre=" + sql_str(p["nombre"])
                + " AND NOT EXISTS (SELECT 1 FROM producto_color pc"
                  " WHERE pc.producto_id=p.id);")
        if p["material"]:
            filas.append(
                "INSERT INTO producto_material SELECT p.id,"
                " (SELECT id FROM material WHERE nombre="
                f" {sql_str(p['material'])}), true FROM producto p"
                " WHERE p.nombre=" + sql_str(p["nombre"])
                + " AND NOT EXISTS (SELECT 1 FROM producto_material pm"
                  " WHERE pm.producto_id=p.id);")
        for etiqueta in p["etiquetas"]:
            filas.append(
                "INSERT INTO producto_etiqueta SELECT p.id,"
                f" (SELECT id FROM etiqueta WHERE nombre={sql_str(etiqueta)})"
                " FROM producto p WHERE p.nombre="
                + sql_str(p["nombre"])
                + " AND NOT EXISTS (SELECT 1 FROM producto_etiqueta pe"
                  " WHERE pe.producto_id=p.id);")
        if p["imagen"]:
            filas.append(
                "INSERT INTO producto_imagen (producto_id, url, orden)"
                " SELECT p.id, " + sql_str(p["imagen"]) + ", 0"
                " FROM producto p WHERE p.nombre="
                + sql_str(p["nombre"])
                + " AND NOT EXISTS (SELECT 1 FROM producto_imagen pi"
                  " WHERE pi.producto_id=p.id);")
    filas.append("COMMIT;")
    SQL_SALIDA.write_text("\n".join(filas), encoding="utf-8")
    print(f"SQL generado: {SQL_SALIDA} ({SQL_SALIDA.stat().st_size/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
