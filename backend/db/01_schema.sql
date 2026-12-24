-- Esquema del catálogo de calzado — SIN datos.
-- Docker lo ejecuta en el primer arranque del volumen (01_ por orden alfabético).

-- ── Entidades catálogo ─────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS marca (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

-- Jerárquica: Deportivo → Fútbol, Béisbol, Básquet…
CREATE TABLE IF NOT EXISTS categoria (
    id       SERIAL PRIMARY KEY,
    nombre   TEXT NOT NULL UNIQUE,
    padre_id INT REFERENCES categoria(id)
);

CREATE TABLE IF NOT EXISTS color (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE,
    hex    CHAR(7) NOT NULL
);

CREATE TABLE IF NOT EXISTS material (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tipo_suela (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS genero (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS altura_cana (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS etiqueta (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

-- ── Entidad central ────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS producto (
    id           BIGSERIAL PRIMARY KEY,
    nombre       TEXT NOT NULL,          -- nombre del modelo
    colorway     TEXT,                   -- nombre comercial del color
    descripcion  TEXT,                   -- descripción del par
    marca_id     INT NOT NULL REFERENCES marca(id),
    categoria_id INT NOT NULL REFERENCES categoria(id),
    genero_id    INT NOT NULL REFERENCES genero(id),
    altura_cana_id INT REFERENCES altura_cana(id),
    suela_id     INT NOT NULL REFERENCES tipo_suela(id),
    precio       NUMERIC(10,2) NOT NULL CHECK (precio >= 0),
    -- Nombre + colorway + marca + atributos normalizados: base del buscador.
    search_text  TEXT NOT NULL,
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (marca_id, nombre)
);

-- ── Relaciones N:M ─────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS producto_color (
    producto_id  BIGINT NOT NULL REFERENCES producto(id) ON DELETE CASCADE,
    color_id     INT    NOT NULL REFERENCES color(id),
    es_principal BOOLEAN NOT NULL DEFAULT false,
    PRIMARY KEY (producto_id, color_id)
);

CREATE TABLE IF NOT EXISTS producto_material (
    producto_id  BIGINT NOT NULL REFERENCES producto(id) ON DELETE CASCADE,
    material_id  INT    NOT NULL REFERENCES material(id),
    es_principal BOOLEAN NOT NULL DEFAULT false,
    PRIMARY KEY (producto_id, material_id)
);

CREATE TABLE IF NOT EXISTS producto_etiqueta (
    producto_id BIGINT NOT NULL REFERENCES producto(id) ON DELETE CASCADE,
    etiqueta_id INT    NOT NULL REFERENCES etiqueta(id),
    PRIMARY KEY (producto_id, etiqueta_id)
);

-- Imágenes por ángulo: 0 = frente (portada), 1..N = más vistas.
-- Con esto funciona la barra de giro tipo StockX.
CREATE TABLE IF NOT EXISTS producto_imagen (
    id          SERIAL PRIMARY KEY,
    producto_id BIGINT NOT NULL REFERENCES producto(id) ON DELETE CASCADE,
    url         TEXT NOT NULL,
    orden       SMALLINT NOT NULL DEFAULT 0,
    UNIQUE (producto_id, orden)
);

-- ── Índices ────────────────────────────────────────────────────────────────

CREATE INDEX IF NOT EXISTS idx_producto_marca     ON producto(marca_id);
CREATE INDEX IF NOT EXISTS idx_producto_categoria ON producto(categoria_id);
CREATE INDEX IF NOT EXISTS idx_producto_genero    ON producto(genero_id);
CREATE INDEX IF NOT EXISTS idx_producto_suela     ON producto(suela_id);
CREATE INDEX IF NOT EXISTS idx_producto_color     ON producto_color(color_id);
CREATE INDEX IF NOT EXISTS idx_producto_material  ON producto_material(material_id);
CREATE INDEX IF NOT EXISTS idx_producto_imagen    ON producto_imagen(producto_id);
CREATE INDEX IF NOT EXISTS idx_producto_busqueda
    ON producto USING gin (to_tsvector('spanish', search_text));
