-- Esquema inicial del catálogo (demo local).
-- Docker lo ejecuta automáticamente en el primer arranque del volumen.

CREATE TABLE IF NOT EXISTS marca (
    id     SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL UNIQUE
);

INSERT INTO marca (nombre) VALUES
    ('Nike'),
    ('Adidas'),
    ('New Balance'),
    ('Puma'),
    ('Vans');
