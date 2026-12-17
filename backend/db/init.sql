-- Stride — schema del catálogo (tabla products).
-- Este archivo SÍ se versiona: es el ejemplo del diseño de la BD.
-- Los datos van en data/products.sql (local, no se sube) y se
-- ejecutan después por orden alfabético en docker-entrypoint-initdb.d
-- (01-schema -> 02-data).

CREATE TABLE products (
    id           uuid PRIMARY KEY,
    name         text NOT NULL,
    brand        text NOT NULL,
    category     text NOT NULL,
    color        text NOT NULL,
    material     text NOT NULL,
    gender       text NOT NULL,
    price_demo   numeric(10,2) NOT NULL,
    description  text NOT NULL,
    image_url    text NOT NULL,
    release_year integer,
    rank         integer NOT NULL DEFAULT 999999
);

CREATE INDEX idx_products_category ON products (category);
CREATE INDEX idx_products_color    ON products (color);
CREATE INDEX idx_products_brand    ON products (brand);
CREATE INDEX idx_products_material ON products (material);
CREATE INDEX idx_products_gender   ON products (gender);
CREATE INDEX idx_products_price    ON products (price_demo);
CREATE INDEX idx_products_rank     ON products (rank);

