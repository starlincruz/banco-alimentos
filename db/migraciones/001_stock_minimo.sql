-- RF-05: existencia mínima por producto y vista de existencias bajas.
-- Actualiza una base ya creada sin borrar datos. Se puede ejecutar más de una vez.
BEGIN;

ALTER TABLE producto ADD COLUMN IF NOT EXISTS
  stock_minimo NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (stock_minimo >= 0);

CREATE OR REPLACE VIEW v_existencias_bajas AS
SELECT p.id_producto, p.nombre AS producto, p.unidad_medida, p.stock_minimo,
       COALESCE(SUM(l.cantidad_disponible), 0) AS disponible
FROM producto p
LEFT JOIN lote l ON l.id_producto = p.id_producto
  AND l.fecha_vencimiento >= CURRENT_DATE
GROUP BY p.id_producto
HAVING COALESCE(SUM(l.cantidad_disponible), 0) < p.stock_minimo
ORDER BY p.nombre;

COMMIT;
