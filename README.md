# Stride · Scaffold de marcas

Web mínima con Flask, Docker y PostgreSQL: el **frontend pide las marcas** y el **backend las lee de la base de datos**.

Es el punto de partida limpio del proyecto. La idea de producto (buscador visual de calzado) vive en [`docs/PRODUCTO.md`](docs/PRODUCTO.md).

## Cómo correr

Requiere Docker:

```bash
make up      # construye y levanta web + db en http://localhost:8000
make down    # apaga
make logs    # sigue los logs del servicio
```

La base de datos se crea sola en el primer arranque (`backend/db/init.sql`): tabla `marca` con 5 registros. Las credenciales viven en `.env` (ignorado por git).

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
├── pyproject.toml        # dependencias (flask, gunicorn, psycopg…) + ruff
├── uv.lock               # lock de desarrollo; `make requirements` exporta requirements.txt
├── requirements.txt      # versiones exactas que instala la imagen Docker
├── wsgi.py               # entrada de gunicorn
├── db/init.sql           # tabla marca + 5 registros (primer arranque del volumen)
└── app/
    ├── __init__.py       # create_app(): fábrica que registra blueprints
    ├── blueprints/
    │   └── marcas.py       # capa HTTP: GET / y GET /api/marcas
    ├── services/
    │   ├── marcas.py       # lógica de consulta: class Marcas → todas()
    │   └── conexion.py     # credenciales del .env + conectar()/desconectar()
    ├── templates/index.html
    └── static/css/estilo.css
```

## Separación de capas

| Capa | Archivo | Responsabilidad |
|---|---|---|
| **Blueprint** | `app/blueprints/marcas.py` | Solo HTTP: llama al servicio y traduce el resultado (o el error) a respuesta. No conoce SQL. |
| **Servicio** | `app/services/marcas.py` | `class Marcas` con `todas()`: ejecuta la consulta usando `Conexion`. Sin Flask. |
| **Conexión** | `app/services/conexion.py` | `class Conexion`: credenciales del `.env` como atributos + `conectar()` / `desconectar()`. |

## API

| Método | Ruta | Respuesta |
|---|---|---|
| `GET` | `/` | Página con el botón "Mostrar marcas" |
| `GET` | `/api/marcas` | `200 {"marcas": [{"id": 1, "nombre": "Nike"}, …]}` |
| `GET` | `/api/marcas` (BD con problemas) | `503 {"error": "No se pudo consultar la base de datos.", "detalle": "…"}` |
