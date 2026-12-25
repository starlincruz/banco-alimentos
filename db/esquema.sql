CREATE TABLE rol (
  id_rol INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR(30) NOT NULL UNIQUE
    CHECK (nombre IN ('administrador', 'operador', 'consulta'))
);

CREATE TABLE usuario (
  id_usuario INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  correo VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  id_rol INT NOT NULL REFERENCES rol(id_rol),
  activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE donante (
  id_donante INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('empresa', 'persona', 'tienda')),
  telefono VARCHAR(20),
  correo VARCHAR(120),
  activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE producto (
  id_producto INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  categoria VARCHAR(60),
  unidad_medida VARCHAR(20) NOT NULL,
  stock_minimo NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (stock_minimo >= 0)
);

CREATE TABLE donacion (
  id_donacion INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_donante INT NOT NULL REFERENCES donante(id_donante),
  id_usuario INT NOT NULL REFERENCES usuario(id_usuario),
  fecha_recepcion DATE NOT NULL DEFAULT CURRENT_DATE,
  observaciones TEXT
);

CREATE TABLE lote (
  id_lote INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_donacion INT NOT NULL REFERENCES donacion(id_donacion),
  id_producto INT NOT NULL REFERENCES producto(id_producto),
  codigo_lote VARCHAR(30) NOT NULL UNIQUE,
  fecha_vencimiento DATE NOT NULL,
  cantidad_inicial NUMERIC(10,2) NOT NULL CHECK (cantidad_inicial > 0),
  cantidad_disponible NUMERIC(10,2) NOT NULL CHECK (cantidad_disponible >= 0),
  ubicacion VARCHAR(60),
  CHECK (cantidad_disponible <= cantidad_inicial)
);

CREATE TABLE organizacion (
  id_organizacion INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  contacto VARCHAR(120),
  telefono VARCHAR(20),
  correo VARCHAR(120),
  activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE entrega (
  id_entrega INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_organizacion INT NOT NULL REFERENCES organizacion(id_organizacion),
  id_usuario INT NOT NULL REFERENCES usuario(id_usuario),
  fecha_entrega DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE entrega_detalle (
  id_entrega_detalle INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_entrega INT NOT NULL REFERENCES entrega(id_entrega),
  id_lote INT NOT NULL REFERENCES lote(id_lote),
  cantidad NUMERIC(10,2) NOT NULL CHECK (cantidad > 0)
);

CREATE TABLE ajuste (
  id_ajuste INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_lote INT NOT NULL REFERENCES lote(id_lote),
  id_usuario INT NOT NULL REFERENCES usuario(id_usuario),
  motivo VARCHAR(15) NOT NULL CHECK (motivo IN ('merma', 'dano', 'vencimiento')),
  cantidad NUMERIC(10,2) NOT NULL CHECK (cantidad > 0),
  descripcion TEXT,
  fecha TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE bitacora (
  id_bitacora BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_usuario INT REFERENCES usuario(id_usuario),
  accion VARCHAR(255) NOT NULL,
  tabla_afectada VARCHAR(60),
  fecha TIMESTAMP NOT NULL DEFAULT now()
);

-- Índice para la salida FEFO (primero vence, primero sale)
CREATE INDEX idx_lote_fefo ON lote (id_producto, fecha_vencimiento)
  WHERE cantidad_disponible > 0;

-- Vista para alertas de productos próximos a vencer (RF-05)
CREATE VIEW v_proximos_a_vencer AS
SELECT l.id_lote, p.nombre AS producto, l.codigo_lote,
       l.fecha_vencimiento, l.cantidad_disponible
FROM lote l
JOIN producto p ON p.id_producto = l.id_producto
WHERE l.cantidad_disponible > 0
  AND l.fecha_vencimiento <= CURRENT_DATE + INTERVAL '30 days'
ORDER BY l.fecha_vencimiento;

-- Vista para alertas de existencias bajas (RF-05): solo cuenta lo que no ha vencido
CREATE VIEW v_existencias_bajas AS
SELECT p.id_producto, p.nombre AS producto, p.unidad_medida, p.stock_minimo,
       COALESCE(SUM(l.cantidad_disponible), 0) AS disponible
FROM producto p
LEFT JOIN lote l ON l.id_producto = p.id_producto
  AND l.fecha_vencimiento >= CURRENT_DATE
GROUP BY p.id_producto
HAVING COALESCE(SUM(l.cantidad_disponible), 0) < p.stock_minimo
ORDER BY p.nombre;

-- Datos iniciales de roles
INSERT INTO rol (nombre) VALUES ('administrador'), ('operador'), ('consulta');