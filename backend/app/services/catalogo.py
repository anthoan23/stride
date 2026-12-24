"""Consultas de catálogo: lógica pura sobre PostgreSQL, sin Flask.

La clase guarda una instancia de Conexion y cada consulta la usa
directamente: abre, consulta y cierra. Los filtros se construyen con
parámetros (%s) — nunca interpolados.
"""

from app.services.conexion import Conexion

TAM_PAGINA = 12

ORDENES = {
    "nombre": "p.nombre ASC",
    "precio-asc": "p.precio ASC",
    "precio-desc": "p.precio DESC",
    "nuevos": "p.id DESC",
}


class Catalogo:
    """Acceso de solo lectura al catálogo.

    Usa directamente una instancia de Conexion: la conexión se abre
    al consultar y se cierra al terminar.
    """

    def __init__(self):
        self.conexion = Conexion()

    # ── listado con filtros ────────────────────────────────────────────

    def listar(
        self,
        marca=None,
        categoria=None,
        genero=None,
        color=None,
        precio_max=None,
        orden="nombre",
        pagina=1,
        texto=None,
        etiqueta=None,
        material=None,
    ):
        """Devuelve (productos, total, paginas) aplicando filtros y búsqueda."""
        con = self.conexion.conectar()
        try:
            clausulas, params = [], []
            if texto:
                terminos = " or ".join(texto.split())
                clausulas.append(
                    "to_tsvector('spanish', p.search_text) @@ websearch_to_tsquery('spanish', %s)"
                )
                params.append(terminos)
            if marca:
                clausulas.append("m.nombre = %s")
                params.append(marca)
            if categoria:
                clausulas.append("c.nombre = %s")
                params.append(categoria)
            if genero:
                clausulas.append("g.nombre = %s")
                params.append(genero)
            if color:
                clausulas.append(
                    "EXISTS (SELECT 1 FROM producto_color pcf"
                    " JOIN color cf ON cf.id = pcf.color_id"
                    " WHERE pcf.producto_id = p.id AND cf.nombre = %s)"
                )
                params.append(color)
            if precio_max:
                clausulas.append("p.precio <= %s")
                params.append(precio_max)
            if etiqueta:
                clausulas.append(
                    "EXISTS (SELECT 1 FROM producto_etiqueta pef"
                    " JOIN etiqueta ef ON ef.id = pef.etiqueta_id"
                    " WHERE pef.producto_id = p.id AND ef.nombre = %s)"
                )
                params.append(etiqueta)
            if material:
                clausulas.append(
                    "EXISTS (SELECT 1 FROM producto_material pam"
                    " JOIN material mam ON mam.id = pam.material_id"
                    " WHERE pam.producto_id = p.id AND mam.nombre = %s)"
                )
                params.append(material)

            donde = " WHERE " + " AND ".join(clausulas) if clausulas else ""
            sql_base = (
                f" FROM producto p"
                f" JOIN marca m ON m.id = p.marca_id"
                f" JOIN categoria c ON c.id = p.categoria_id"
                f" JOIN genero g ON g.id = p.genero_id"
                f" LEFT JOIN producto_imagen pi"
                f"   ON pi.producto_id = p.id AND pi.orden = 0"
                f"{donde}"
            )

            campos = (
                "p.id, p.nombre, p.colorway, p.precio, p.release_year,"
                " m.nombre, c.nombre, g.nombre, pi.url,"
                " COALESCE((SELECT ma.nombre FROM producto_material pm"
                " JOIN material ma ON ma.id = pm.material_id"
                " WHERE pm.producto_id = p.id"
                " ORDER BY pm.es_principal DESC LIMIT 1), '')"
            )

            total = con.execute(f"SELECT count(*){sql_base}", params).fetchone()[0]

            paginas = max(1, -(-total // TAM_PAGINA))
            pagina = min(max(1, pagina), paginas)
            offset = (pagina - 1) * TAM_PAGINA
            orden_sql = ORDENES.get(orden, ORDENES["nombre"])
            if texto:
                orden_sql = (
                    "ts_rank(to_tsvector('spanish', p.search_text),"
                    " websearch_to_tsquery('spanish', %s)) DESC, " + orden_sql
                )
                params_rank = [params[0]]
            else:
                params_rank = []

            filas = con.execute(
                f"SELECT {campos}{sql_base}"
                f" ORDER BY {orden_sql}"
                f" LIMIT {TAM_PAGINA} OFFSET {offset}",
                params_rank + params,
            ).fetchall()

            productos = [self._a_producto(f) for f in filas]
            return productos, total, paginas
        finally:
            self.conexion.desconectar()

    # ── detalle ────────────────────────────────────────────────────────

    def detalle(self, producto_id: int):
        con = self.conexion.conectar()
        try:
            fila = con.execute(
                """
                SELECT p.id, p.nombre, p.colorway, p.descripcion, p.precio,
                       p.release_year, m.nombre AS marca, c.nombre AS categoria,
                       g.nombre AS genero, ac.nombre AS altura_cana,
                       ts.nombre AS suela
                FROM producto p
                JOIN marca m ON m.id = p.marca_id
                JOIN categoria c ON c.id = p.categoria_id
                JOIN genero g ON g.id = p.genero_id
                LEFT JOIN altura_cana ac ON ac.id = p.altura_cana_id
                LEFT JOIN tipo_suela ts ON ts.id = p.suela_id
                WHERE p.id = %s
            """,
                (producto_id,),
            ).fetchone()
            if not fila:
                return None

            producto = {
                "id": fila[0],
                "nombre": fila[1],
                "colorway": fila[2],
                "descripcion": fila[3],
                "precio": fila[4],
                "release_year": fila[5],
                "marca": fila[6],
                "categoria": fila[7],
                "genero": fila[8],
                "altura_cana": fila[9],
                "suela": fila[10],
            }

            producto["colores"] = [
                {"nombre": n, "hex": h}
                for n, h in con.execute(
                    "SELECT col.nombre, col.hex FROM producto_color pc"
                    " JOIN color col ON col.id = pc.color_id"
                    " WHERE pc.producto_id = %s ORDER BY pc.es_principal DESC",
                    (producto_id,),
                ).fetchall()
            ]
            producto["materiales"] = [
                r[0]
                for r in con.execute(
                    "SELECT ma.nombre FROM producto_material pm"
                    " JOIN material ma ON ma.id = pm.material_id"
                    " WHERE pm.producto_id = %s ORDER BY pm.es_principal DESC",
                    (producto_id,),
                ).fetchall()
            ]
            producto["etiquetas"] = [
                r[0]
                for r in con.execute(
                    "SELECT e.nombre FROM producto_etiqueta pe"
                    " JOIN etiqueta e ON e.id = pe.etiqueta_id"
                    " WHERE pe.producto_id = %s",
                    (producto_id,),
                ).fetchall()
            ]
            producto["imagenes"] = [
                r[0].split("/")[-1]
                for r in con.execute(
                    "SELECT url FROM producto_imagen WHERE producto_id = %s ORDER BY orden",
                    (producto_id,),
                ).fetchall()
            ]
            return producto
        finally:
            self.conexion.desconectar()

    def similares(self, producto: dict, limite: int = 8):
        """Pares de la misma marca o categoría, excluyendo el propio."""
        con = self.conexion.conectar()
        try:
            campos_sim = (
                "p.id, p.nombre, p.colorway, p.precio, p.release_year,"
                " m.nombre, c.nombre, g.nombre, pi.url,"
                " COALESCE((SELECT ma.nombre FROM producto_material pm"
                " JOIN material ma ON ma.id = pm.material_id"
                " WHERE pm.producto_id = p.id"
                " ORDER BY pm.es_principal DESC LIMIT 1), '')"
            )
            filas = con.execute(
                f"SELECT {campos_sim}"
                f" FROM producto p"
                f" JOIN marca m ON m.id = p.marca_id"
                f" JOIN categoria c ON c.id = p.categoria_id"
                f" JOIN genero g ON g.id = p.genero_id"
                f" LEFT JOIN producto_imagen pi"
                f"   ON pi.producto_id = p.id AND pi.orden = 0"
                f" WHERE p.id <> %s AND (p.marca_id = (SELECT marca_id"
                f"   FROM producto WHERE id = %s)"
                f"  OR p.categoria_id = (SELECT categoria_id"
                f"   FROM producto WHERE id = %s))"
                f" ORDER BY (p.marca_id = (SELECT marca_id FROM producto"
                f"   WHERE id = %s)) DESC, p.id"
                f" LIMIT {limite}",
                (producto["id"], producto["id"], producto["id"], producto["id"]),
            ).fetchall()
            similares = []
            for posicion, f in enumerate(filas):
                par = self._a_producto(f)
                par["similitud"] = max(88, 97 - posicion)
                similares.append(par)
            return similares
        finally:
            self.conexion.desconectar()

    def materiales(self):
        """Materiales usados en el catálogo, con conteo."""
        con = self.conexion.conectar()
        try:
            return con.execute(
                "SELECT ma.nombre, count(*) FROM producto_material pm"
                " JOIN material ma ON ma.id = pm.material_id"
                " GROUP BY 1 ORDER BY 2 DESC"
            ).fetchall()
        finally:
            self.conexion.desconectar()

    def generos(self):
        """Géneros con conteo de pares."""
        con = self.conexion.conectar()
        try:
            return con.execute(
                "SELECT g.nombre, count(*) FROM producto p"
                " JOIN genero g ON g.id = p.genero_id"
                " GROUP BY 1 ORDER BY 2 DESC"
            ).fetchall()
        finally:
            self.conexion.desconectar()

    def colores(self):
        """Colores usados en el catálogo, con su hex (para las muestras)."""
        con = self.conexion.conectar()
        try:
            return con.execute(
                "SELECT c.nombre, c.hex, count(*) FROM producto_color pc"
                " JOIN color c ON c.id = pc.color_id"
                " GROUP BY 1, 2 ORDER BY 3 DESC"
            ).fetchall()
        finally:
            self.conexion.desconectar()

    # ── datos para home y facetas ──────────────────────────────────────

    def destacados(self, limite: int = 12):
        """Candidatas para la portada: el par más reciente de cada marca.

        Toma las `limite` marcas con más pares y, de cada una, su producto
        con imagen más reciente. La vista se queda con las 8 primeras cuya
        imagen exista realmente en disco.
        """
        con = self.conexion.conectar()
        try:
            filas = con.execute(
                """
                WITH resumen AS (
                    SELECT m.id AS marca_id, m.nombre AS marca, count(*) AS pares,
                           (SELECT max(p2.id) FROM producto p2
                            JOIN producto_imagen pi2
                              ON pi2.producto_id = p2.id AND pi2.orden = 0
                            WHERE p2.marca_id = m.id) AS ejemplo
                    FROM marca m
                    JOIN producto p ON p.marca_id = m.id
                    GROUP BY m.id, m.nombre
                    ORDER BY pares DESC
                    LIMIT %s
                )
                SELECT p.id, p.nombre, p.colorway, p.precio, p.release_year,
                       r.marca, c.nombre, g.nombre, pi.url,
                       COALESCE((SELECT ma.nombre FROM producto_material pm
                                 JOIN material ma ON ma.id = pm.material_id
                                 WHERE pm.producto_id = p.id
                                 ORDER BY pm.es_principal DESC LIMIT 1), '')
                FROM (SELECT * FROM resumen WHERE ejemplo IS NOT NULL) r
                JOIN producto p ON p.id = r.ejemplo
                JOIN categoria c ON c.id = p.categoria_id
                JOIN genero g ON g.id = p.genero_id
                JOIN producto_imagen pi
                  ON pi.producto_id = p.id AND pi.orden = 0
                ORDER BY r.pares DESC
                """,
                (limite,),
            ).fetchall()
            return [self._a_producto(f) for f in filas]
        finally:
            self.conexion.desconectar()

    def categorias_portada(self, limite: int = 5):
        """Categorías con más pares, con fotos de ejemplo (las más recientes).

        Devuelve dicts {nombre, pares, ejemplos}: hasta 3 nombres de archivo
        de imagen por categoría; la vista usa la primera que exista en disco.
        """
        con = self.conexion.conectar()
        try:
            filas = con.execute(
                """
                SELECT c.nombre, count(*) AS pares,
                       (SELECT array_agg(url) FROM (
                           SELECT pi2.url FROM producto p2
                           JOIN producto_imagen pi2
                             ON pi2.producto_id = p2.id AND pi2.orden = 0
                           WHERE p2.categoria_id = c.id
                           ORDER BY p2.id DESC LIMIT 3
                       ) ejemplos)
                FROM categoria c
                JOIN producto p ON p.categoria_id = c.id
                GROUP BY c.id, c.nombre
                ORDER BY pares DESC
                LIMIT %s
                """,
                (limite,),
            ).fetchall()
            return [
                {
                    "nombre": f[0],
                    "pares": f[1],
                    "ejemplos": [u.split("/")[-1] for u in (f[2] or [])],
                }
                for f in filas
            ]
        finally:
            self.conexion.desconectar()

    def total(self):
        """Número total de pares del catálogo."""
        con = self.conexion.conectar()
        try:
            return con.execute("SELECT count(*) FROM producto").fetchone()[0]
        finally:
            self.conexion.desconectar()

    def facetas(self):
        """Marcas y categorías con al menos un producto (para los filtros)."""
        con = self.conexion.conectar()
        try:
            marcas = con.execute(
                "SELECT m.nombre, count(*) FROM producto p"
                " JOIN marca m ON m.id = p.marca_id"
                " GROUP BY 1 ORDER BY 2 DESC"
            ).fetchall()
            categorias = con.execute(
                "SELECT c.nombre, count(*) FROM producto p"
                " JOIN categoria c ON c.id = p.categoria_id"
                " GROUP BY 1 ORDER BY 2 DESC"
            ).fetchall()
            total = con.execute("SELECT count(*) FROM producto").fetchone()[0]
            return marcas, categorias, total
        finally:
            self.conexion.desconectar()

    # ── helpers ────────────────────────────────────────────────────────

    @staticmethod
    def _a_producto(fila):
        imagen = fila[8].split("/")[-1] if fila[8] else None
        return {
            "id": fila[0],
            "nombre": fila[1],
            "colorway": fila[2],
            "precio": fila[3],
            "release_year": fila[4],
            "marca": fila[5],
            "categoria": fila[6],
            "genero": fila[7],
            "imagen": imagen,
            "material": fila[9],
            "nuevo": fila[4] is not None and fila[4] >= 2025,
        }
