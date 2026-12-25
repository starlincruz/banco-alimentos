-- Consultas de ejemplo sobre la base con datos de demostración.
-- Ejecutar: docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/consultas.sql

\echo '1. Productos próximos a vencer o vencidos (RF-05)'
SELECT * FROM v_proximos_a_vencer;

\echo '2. Productos con existencias por debajo del mínimo (RF-05)'
SELECT * FROM v_existencias_bajas;

\echo '3. Orden de salida FEFO de los lotes que se pueden entregar (RF-04)'
SELECT p.nombre AS producto, l.codigo_lote, l.fecha_vencimiento, l.cantidad_disponible
FROM lote l JOIN producto p USING (id_producto)
WHERE l.cantidad_disponible > 0 AND l.fecha_vencimiento >= CURRENT_DATE
ORDER BY p.nombre, l.fecha_vencimiento, l.id_lote;

\echo '4. Trazabilidad: de qué donante salió lo que recibió cada organización (RF-07)'
SELECT e.fecha_entrega, o.nombre AS organizacion, p.nombre AS producto, x.cantidad,
       l.codigo_lote, d.nombre AS donante
FROM entrega_detalle x
JOIN entrega e USING (id_entrega)
JOIN organizacion o USING (id_organizacion)
JOIN lote l USING (id_lote)
JOIN producto p USING (id_producto)
JOIN donacion n USING (id_donacion)
JOIN donante d USING (id_donante)
ORDER BY e.fecha_entrega, x.id_entrega_detalle;

\echo '5. Cuadre: recibido - entregado - ajustado debe ser igual a lo disponible'
SELECT l.codigo_lote, l.cantidad_inicial AS recibido,
       COALESCE(x.total, 0) AS entregado, COALESCE(a.total, 0) AS ajustado, l.cantidad_disponible,
       l.cantidad_inicial - COALESCE(x.total, 0) - COALESCE(a.total, 0) = l.cantidad_disponible AS cuadra
FROM lote l
LEFT JOIN (SELECT id_lote, SUM(cantidad) AS total FROM entrega_detalle GROUP BY id_lote) x USING (id_lote)
LEFT JOIN (SELECT id_lote, SUM(cantidad) AS total FROM ajuste GROUP BY id_lote) a USING (id_lote)
ORDER BY l.codigo_lote;
