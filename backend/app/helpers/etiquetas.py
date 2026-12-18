"""Etiquetas en español para los valores crudos del catálogo.

Los productos guardan colores, materiales y género en inglés; las
plantillas los muestran traducidos con estos diccionarios. Viven en
`helpers` porque los usan varios blueprints (categoría y detalle).
"""

from __future__ import annotations

# Grupo del catálogo -> etiqueta visible (clave de Catalogo.categorias_home).
ETIQUETAS_GRUPOS: dict[str, str] = {
    "sneakers": "Sneakers",
    "boots": "Botas",
    "sandalias": "Sandalias",
    "formal": "Formal",
    "casuales": "Casuales",
}

ETIQUETAS: dict[str, dict[str, str]] = {
    "colores": {
        "black": "Negro", "white": "Blanco", "brown": "Marrón", "beige": "Beige",
        "grey": "Gris", "red": "Rojo", "pink": "Rosa", "green": "Verde",
        "blue": "Azul", "silver": "Plata", "yellow": "Amarillo", "purple": "Morado",
        "orange": "Naranja", "other": "Multicolor",
    },
    "materiales": {
        "leather": "Cuero", "suede": "Gamuza", "mesh": "Malla", "synthetic": "Sintético",
        "canvas": "Lona", "knit": "Punto", "textile": "Textil", "rubber": "Goma",
        "unknown": "No especificado",
    },
    "generos": {
        "men": "Hombre", "women": "Mujer", "unisex": "Unisex", "kids": "Niños",
    },
}

# Punto de color de la ficha: hex aproximado por cada color crudo.
COLORES_HEX: dict[str, str] = {
    "black": "#231a16", "white": "#f5f2ec", "brown": "#7a4c3a", "beige": "#e3d5bd",
    "grey": "#8a8a8a", "red": "#b03030", "pink": "#e0a8b4", "green": "#3f6b46",
    "blue": "#33549e", "silver": "#c0c0c0", "yellow": "#dcbf45", "purple": "#6a3a8a",
    "orange": "#d07030",
}
