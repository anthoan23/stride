# Stride · Scaffold de calculadora

Web mínima con Flask y Docker: el **frontend envía dos números** y el **backend los suma**.

Es el punto de partida limpio del proyecto. La idea de producto (buscador visual de calzado) vive en [`docs/PRODUCTO.md`](docs/PRODUCTO.md).

## Cómo correr

Requiere Docker:

```bash
make up      # construye y levanta en http://localhost:8000
make down    # apaga
make logs    # sigue los logs del servicio
```

Para lint/format en local se usa `uv`: `make lint` y `make fmt`.

## Recarga en caliente (desarrollo)

El compose monta el código desde el host y corre gunicorn con `--reload`: **cada cambio que guardes en `backend/` se aplica en el contenedor al instante**, sin reconstruir nada.

| Cambio | ¿Se aplica solo? |
|---|---|
| Código Python (`.py`) | ✅ gunicorn reinicia el worker (~1 s) |
| Plantillas (`index.html`) | ✅ `TEMPLATES_AUTO_RELOAD` |
| CSS / estáticos | ✅ se sirven desde el volumen |
| Dependencias (`requirements.txt`) | ⛔ requiere `make up` (reconstruye la imagen) |

Al cambiar dependencias: edita `pyproject.toml`, corre `make requirements` y luego `make up`.

## Estructura

```text
backend/
├── Dockerfile
├── pyproject.toml        # dependencias (flask, gunicorn) + ruff
├── uv.lock               # lock de desarrollo; `make requirements` exporta requirements.txt
├── requirements.txt      # versiones exactas que instala la imagen Docker
├── wsgi.py               # entrada de gunicorn
└── app/
    ├── __init__.py       # create_app(): fábrica que registra blueprints
    ├── blueprints/
    │   └── calculadora.py  # capa HTTP: GET / y POST /api/sumar
    ├── services/
    │   └── calculadora.py  # lógica pura: class Sumar → sumar(a, b)
    ├── templates/index.html
    └── static/css/estilo.css
```

## Separación de capas

| Capa | Archivo | Responsabilidad |
|---|---|---|
| **Blueprint** | `app/blueprints/calculadora.py` | Solo HTTP: valida el JSON, llama al servicio y responde. No sabe sumar. |
| **Servicio** | `app/services/calculadora.py` | `class Sumar`: los atributos `a` y `b` se asignan al crear la instancia y el método `sumar()` los usa. Lógica pura, sin Flask. |

## API

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| `GET` | `/` | — | Página de la calculadora |
| `POST` | `/api/sumar` | `{"a": 2, "b": 3}` | `200 {"resultado": 5}` |
| `POST` | `/api/sumar` | `{"a": "x"}` | `400 {"error": "…"}` |
