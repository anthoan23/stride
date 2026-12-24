-- Catálogos semilla (idempotente: ON CONFLICT DO NOTHING).
-- Docker lo ejecuta después del esquema (02_ por orden alfabético).

-- Marcas (16)
INSERT INTO marca (nombre) VALUES
    ('Nike'), ('Adidas'), ('Jordan'), ('New Balance'), ('Puma'),
    ('ASICS'), ('Vans'), ('Converse'), ('Reebok'), ('Timberland'),
    ('Birkenstock'), ('Crocs'), ('Under Armour'), ('On'), ('Dr. Martens'),
    ('UGG')
ON CONFLICT (nombre) DO NOTHING;

-- Categorías jerárquicas (11)
INSERT INTO categoria (nombre) VALUES
    ('Deportivo'), ('Casual'), ('Vestir'), ('Botas'), ('Sandalias')
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO categoria (nombre, padre_id)
SELECT v.nombre, p.id
FROM (VALUES
    ('Fútbol'), ('Béisbol'), ('Básquet'), ('Running'), ('Senderismo'), ('Skate')
) AS v(nombre)
JOIN categoria p ON p.nombre = 'Deportivo'
ON CONFLICT (nombre) DO NOTHING;

-- Colores (22)
INSERT INTO color (nombre, hex) VALUES
    ('negro', '#111827'), ('blanco', '#FFFFFF'), ('gris', '#6B7280'),
    ('gris claro', '#D1D5DB'), ('rojo', '#DC2626'), ('azul marino', '#1E3A5F'),
    ('azul', '#2563EB'), ('celeste', '#7DD3FC'), ('verde', '#16A34A'),
    ('verde oliva', '#556B2F'), ('caqui', '#B8A47E'), ('beige', '#E8DCC4'),
    ('crema', '#FFF8E7'), ('marrón', '#7C4A2D'), ('chocolate', '#4E342E'),
    ('naranja', '#EA580C'), ('amarillo', '#FACC15'), ('rosa', '#F472B6'),
    ('morado', '#7E22CE'), ('burdeos', '#7F1D3A'), ('turquesa', '#14B8A6'),
    ('dorado', '#D4AF37')
ON CONFLICT (nombre) DO NOTHING;

-- Materiales (12)
INSERT INTO material (nombre) VALUES
    ('cuero'), ('cuero sintético'), ('ante (serraje)'), ('nobuck'),
    ('lona'), ('textil/malla'), ('malla técnica'), ('goma'), ('EVA'),
    ('PVC'), ('mezcla tejida'), ('piel pulida')
ON CONFLICT (nombre) DO NOTHING;

-- Tipos de suela (10)
INSERT INTO tipo_suela (nombre) VALUES
    ('goma lisa'), ('EVA ligera'), ('tacos de goma'), ('tacos mixtos'),
    ('clavos metálicos'), ('herringbone'), ('dentada (trail)'), ('crepe'),
    ('plataforma'), ('cuña')
ON CONFLICT (nombre) DO NOTHING;

-- Géneros (4)
INSERT INTO genero (nombre) VALUES
    ('hombre'), ('mujer'), ('unisex'), ('niños')
ON CONFLICT (nombre) DO NOTHING;

-- Alturas de caña (3)
INSERT INTO altura_cana (nombre) VALUES
    ('baja'), ('media'), ('alta')
ON CONFLICT (nombre) DO NOTHING;

-- Etiquetas de estilo (10)
INSERT INTO etiqueta (nombre) VALUES
    ('minimalista'), ('retro'), ('chunky'), ('elegante'), ('deportivo'),
    ('outdoor'), ('clásico'), ('urbano'), ('atemporal'), ('statement')
ON CONFLICT (nombre) DO NOTHING;
