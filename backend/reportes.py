"""Reportes por período."""
from flask import Blueprint, jsonify, request

import db
from auth import TODOS, requiere
from errores import ErrorApi
from validacion import fecha

bp = Blueprint("reportes", __name__)

CONSULTAS = {
    "donaciones": """
        SELECT d.fecha_recepcion AS fecha, o.nombre AS donante, p.nombre AS producto,
               l.cantidad_inicial AS cantidad, p.unidad_medida
        FROM donacion d JOIN donante o USING (id_donante) JOIN lote l USING (id_donacion)
             JOIN producto p USING (id_producto)
        WHERE (%(desde)s::date IS NULL OR d.fecha_recepcion >= %(desde)s::date)
          AND (%(hasta)s::date IS NULL OR d.fecha_recepcion <= %(hasta)s::date)
        ORDER BY d.fecha_recepcion, l.id_lote""",
    "entregas": """
        SELECT e.fecha_entrega AS fecha, o.nombre AS organizacion, l.codigo_lote,
               p.nombre AS producto, x.cantidad
        FROM entrega e JOIN organizacion o USING (id_organizacion) JOIN entrega_detalle x USING (id_entrega)
             JOIN lote l USING (id_lote) JOIN producto p USING (id_producto)
        WHERE (%(desde)s::date IS NULL OR e.fecha_entrega >= %(desde)s::date)
          AND (%(hasta)s::date IS NULL OR e.fecha_entrega <= %(hasta)s::date)
        ORDER BY e.fecha_entrega, x.id_entrega_detalle""",
    "vencimientos": """
        SELECT l.fecha_vencimiento AS fecha, l.codigo_lote, p.nombre AS producto,
               l.cantidad_disponible AS cantidad, p.unidad_medida
        FROM lote l JOIN producto p USING (id_producto)
        WHERE l.cantidad_disponible > 0
          AND (%(desde)s::date IS NULL OR l.fecha_vencimiento >= %(desde)s::date)
          AND (%(hasta)s::date IS NULL OR l.fecha_vencimiento <= %(hasta)s::date)
        ORDER BY l.fecha_vencimiento, l.id_lote""",
}


@bp.get("/reportes/<tipo>")
@requiere(TODOS)
def reporte(tipo):
    if tipo not in CONSULTAS:
        raise ErrorApi("Ese reporte no existe.", 404)
    periodo = {
        k: fecha(request.args[k], k.capitalize()) if request.args.get(k) else None for k in ("desde", "hasta")
    }
    return jsonify(db.todos(CONSULTAS[tipo], periodo))
