"""Lotes y movimientos de inventario: donaciones (entradas), entregas y ajustes (salidas).

Los movimientos solo se crean: son el historial que explica las existencias.
"""
from flask import Blueprint, g, jsonify

import db
from auth import OPERACION, TODOS, registrar_bitacora, requiere
from errores import ErrorApi
from validacion import cantidad, cuerpo, fecha, identificador, lineas, opcion, texto

bp = Blueprint("movimientos", __name__)


def descontar(id_lote, cuanto):
    """Descuenta en una sola sentencia: dos salidas a la vez no pueden dejar el lote en negativo."""
    lote = db.uno(
        """UPDATE lote SET cantidad_disponible = cantidad_disponible - %s
           WHERE id_lote = %s AND cantidad_disponible >= %s
           RETURNING codigo_lote, fecha_vencimiento""",
        (cuanto, id_lote, cuanto),
    )
    if lote:
        return lote
    lote = db.uno(
        """SELECT l.codigo_lote, l.cantidad_disponible, p.unidad_medida
           FROM lote l JOIN producto p USING (id_producto) WHERE id_lote = %s""",
        (id_lote,),
    )
    if lote is None:
        raise ErrorApi("Ese lote ya no existe.", 404)
    raise ErrorApi(
        f"El lote {lote['codigo_lote']} solo tiene {lote['cantidad_disponible']} {lote['unidad_medida']} disponibles.", 409
    )


@bp.get("/lotes")
@requiere(TODOS)
def lotes():
    return jsonify(db.todos(
        """SELECT l.id_lote, l.id_producto, l.codigo_lote, p.nombre AS producto, p.unidad_medida,
                  l.fecha_vencimiento, l.cantidad_inicial, l.cantidad_disponible, l.ubicacion
           FROM lote l JOIN producto p USING (id_producto)
           ORDER BY l.fecha_vencimiento, l.id_lote"""
    ))


@bp.get("/donaciones")
@requiere(OPERACION)
def donaciones():
    return jsonify(db.todos(
        """SELECT d.id_donacion, d.id_donante, d.fecha_recepcion, d.observaciones, u.nombre AS registrado_por,
                  COALESCE(json_agg(json_build_object(
                      'id_producto', l.id_producto, 'codigo_lote', l.codigo_lote,
                      'fecha_vencimiento', l.fecha_vencimiento, 'cantidad', l.cantidad_inicial,
                      'ubicacion', l.ubicacion) ORDER BY l.id_lote) FILTER (WHERE l.id_lote IS NOT NULL), '[]') AS lotes
           FROM donacion d JOIN usuario u USING (id_usuario) LEFT JOIN lote l USING (id_donacion)
           GROUP BY d.id_donacion, u.nombre
           ORDER BY d.fecha_recepcion DESC, d.id_donacion DESC"""
    ))


@bp.post("/donaciones")
@requiere(OPERACION)
def crear_donacion():
    d = cuerpo()
    fila = db.uno(
        """INSERT INTO donacion (id_donante, id_usuario, fecha_recepcion, observaciones)
           VALUES (%s, %s, %s, %s) RETURNING id_donacion""",
        (identificador(d, "id_donante", "Donante"), g.usuario["id_usuario"],
         fecha(d.get("fecha_recepcion"), "Fecha de recepción"), texto(d, "observaciones", "Observaciones")),
    )
    for linea in lineas(d, "lotes", "Productos recibidos"):
        codigo = texto(linea, "codigo_lote", "Código de lote", 30, True)
        if db.uno("SELECT 1 FROM lote WHERE codigo_lote = %s", (codigo,)):
            raise ErrorApi(f"El código de lote {codigo} ya existe.", 409)
        cuanto = cantidad(linea)
        db.ejecutar(
            """INSERT INTO lote (id_donacion, id_producto, codigo_lote, fecha_vencimiento,
                                 cantidad_inicial, cantidad_disponible, ubicacion)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (fila["id_donacion"], identificador(linea, "id_producto", "Producto"), codigo,
             fecha(linea.get("fecha_vencimiento"), "Vencimiento"), cuanto, cuanto,
             texto(linea, "ubicacion", "Ubicación", 60)),
        )
    registrar_bitacora(f"Registró la donación {fila['id_donacion']}", "donacion")
    db.confirmar()
    return jsonify(fila), 201


@bp.get("/entregas")
@requiere(OPERACION)
def entregas():
    return jsonify(db.todos(
        """SELECT e.id_entrega, e.id_organizacion, e.fecha_entrega, u.nombre AS registrado_por,
                  COALESCE(json_agg(json_build_object('id_lote', x.id_lote, 'cantidad', x.cantidad)
                      ORDER BY x.id_entrega_detalle) FILTER (WHERE x.id_lote IS NOT NULL), '[]') AS detalle
           FROM entrega e JOIN usuario u USING (id_usuario) LEFT JOIN entrega_detalle x USING (id_entrega)
           GROUP BY e.id_entrega, u.nombre
           ORDER BY e.fecha_entrega DESC, e.id_entrega DESC"""
    ))


@bp.post("/entregas")
@requiere(OPERACION)
def crear_entrega():
    d = cuerpo()
    dia = fecha(d.get("fecha_entrega"), "Fecha de entrega")
    detalle = [(identificador(x, "id_lote", "Lote"), cantidad(x)) for x in lineas(d, "detalle", "Lotes a entregar")]
    fila = db.uno(
        """INSERT INTO entrega (id_organizacion, id_usuario, fecha_entrega)
           VALUES (%s, %s, %s) RETURNING id_entrega""",
        (identificador(d, "id_organizacion", "Organización"), g.usuario["id_usuario"], dia),
    )
    for id_lote, cuanto in sorted(detalle):  # siempre en el mismo orden, para evitar bloqueos cruzados
        lote = descontar(id_lote, cuanto)
        if lote["fecha_vencimiento"] < dia:
            raise ErrorApi(f"El lote {lote['codigo_lote']} está vencido y no se puede entregar.", 409)
        db.ejecutar(
            "INSERT INTO entrega_detalle (id_entrega, id_lote, cantidad) VALUES (%s, %s, %s)",
            (fila["id_entrega"], id_lote, cuanto),
        )
    registrar_bitacora(f"Registró la entrega {fila['id_entrega']}", "entrega")
    db.confirmar()
    return jsonify(fila), 201


@bp.get("/ajustes")
@requiere(OPERACION)
def ajustes():
    return jsonify(db.todos(
        """SELECT a.id_ajuste, a.id_lote, a.motivo, a.cantidad, a.descripcion, a.fecha, u.nombre AS registrado_por
           FROM ajuste a JOIN usuario u USING (id_usuario) ORDER BY a.fecha DESC, a.id_ajuste DESC"""
    ))


@bp.post("/ajustes")
@requiere(OPERACION)
def crear_ajuste():
    d = cuerpo()
    id_lote, cuanto = identificador(d, "id_lote", "Lote"), cantidad(d)
    motivo = opcion(d, "motivo", "Motivo", ("merma", "dano", "vencimiento"))
    descontar(id_lote, cuanto)
    fila = db.uno(
        """INSERT INTO ajuste (id_lote, id_usuario, motivo, cantidad, descripcion)
           VALUES (%s, %s, %s, %s, %s) RETURNING id_ajuste""",
        (id_lote, g.usuario["id_usuario"], motivo, cuanto, texto(d, "descripcion", "Descripción")),
    )
    registrar_bitacora(f"Registró el ajuste {fila['id_ajuste']}", "ajuste")
    db.confirmar()
    return jsonify(fila), 201
