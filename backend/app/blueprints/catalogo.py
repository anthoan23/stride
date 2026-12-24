"""Blueprint del catálogo: capa HTTP de la web.

No contiene SQL ni lógica de negocio: valida la petición, llama al
servicio y pasa los datos a las plantillas.
"""

import re
from pathlib import Path

from flask import Blueprint, abort, current_app, render_template, request, send_from_directory

from app.services.catalogo import Catalogo

bp = Blueprint("catalogo", __name__)

_servicio = Catalogo()
PATRON_IMAGEN = re.compile(r"\d+\.jpg")


@bp.get("/")
def index():
    """Portada: curaduría desde la BD, descartando imágenes sin archivo local."""
    carpeta = Path(current_app.config["DATA_DIR"]) / "images"
    destacados = [
        p for p in _servicio.destacados(12) if p["imagen"] and (carpeta / p["imagen"]).is_file()
    ][:8]
    categorias = [
        {
            "nombre": c["nombre"],
            "pares": c["pares"],
            "imagen": next((f for f in c["ejemplos"] if (carpeta / f).is_file()), None),
        }
        for c in _servicio.categorias_portada(5)
    ]
    return render_template(
        "index.html",
        destacados=destacados,
        categorias=categorias,
        total_pares=_servicio.total(),
    )


@bp.get("/catalogo")
def catalogo():
    args = request.args
    pagina = args.get("pagina", 1, type=int)
    productos, total, paginas = _servicio.listar(
        marca=args.get("marca"),
        categoria=args.get("categoria"),
        genero=args.get("genero"),
        color=args.get("color"),
        precio_max=args.get("precio_max", type=float),
        orden=args.get("orden", "nombre"),
        pagina=pagina,
        etiqueta=args.get("etiqueta"),
    )
    marcas, categorias, _ = _servicio.facetas()
    return render_template(
        "catalogo.html",
        titulo=args.get("marca") or args.get("categoria") or "Toda la colección",
        colores=_servicio.colores(),
        productos=productos,
        total=total,
        paginas=paginas,
        pagina=pagina,
        marcas=marcas,
        categorias=categorias,
        filtros=args,
    )


@bp.get("/buscar")
def buscar():
    texto = request.args.get("q", "").strip()
    pagina = request.args.get("pagina", 1, type=int)
    productos, total, paginas = _servicio.listar(
        texto=texto,
        pagina=pagina,
        material=request.args.get("material"),
        precio_max=request.args.get("precio_max", type=float),
        orden=request.args.get("orden", "nombre"),
        marca=request.args.get("marca"),
        categoria=request.args.get("categoria"),
        genero=request.args.get("genero"),
        color=request.args.get("color"),
        etiqueta=request.args.get("etiqueta"),
    )
    marcas, categorias, _ = _servicio.facetas()
    return render_template(
        "buscar.html",
        productos=productos,
        total=total,
        paginas=paginas,
        pagina=pagina,
        texto=texto,
        filtros=request.args,
        marcas=marcas,
        categorias=categorias,
        colores=_servicio.colores(),
        materiales=_servicio.materiales(),
        generos=_servicio.generos(),
    )


@bp.get("/producto/<int:producto_id>")
def producto(producto_id: int):
    detalle = _servicio.detalle(producto_id)
    if detalle is None:
        abort(404)
    similares = _servicio.similares(detalle)
    return render_template("producto.html", p=detalle, similares=similares)


@bp.get("/quiz")
def quiz():
    return render_template("quiz.html")


@bp.get("/creditos")
def creditos():
    return render_template("creditos.html")


@bp.get("/guardados")
def guardados():
    return render_template("guardados.html")


@bp.get("/api/producto/<int:producto_id>")
def api_producto(producto_id: int):
    detalle = _servicio.detalle(producto_id)
    if detalle is None:
        return {"error": "Producto no encontrado"}, 404
    return detalle


@bp.get("/api/marcas")
def api_marcas():
    marcas, _, _ = _servicio.facetas()
    return {"marcas": [{"nombre": m, "pares": n} for m, n in marcas]}


@bp.get("/imagen/<nombre>")
def imagen(nombre: str):
    """Sirve una imagen local de data/images (solo nombres seguros)."""
    if not PATRON_IMAGEN.fullmatch(nombre):
        abort(404)
    carpeta = Path(current_app.config["DATA_DIR"]) / "images"
    return send_from_directory(carpeta, nombre, max_age=86400)
