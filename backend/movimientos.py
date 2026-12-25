"""Lotes y movimientos de inventario: donaciones (entradas), entregas y ajustes (salidas).

Los movimientos solo se crean: son el historial que explica las existencias.
"""
from decimal import Decimal

from flask import Blueprint, g, jsonify

import db
from auth import OPERACION, TODOS, registrar_bitacora, requiere
from errores import ErrorApi
from validacion import cantidad, cuerpo, fecha, fecha_pasada, identificador, lineas, opcion, texto

bp = Blueprint("movimientos", __name__)


def medida(cuanto, unidad):
    """Cantidad sin ceros sobrantes y con su unidad: 480 unidades, 12.5 kg."""
    return f"{cuanto.normalize():f} {'unidades' if unidad == 'unidad' and cuanto != 1 else unidad}"


def descontar(id_lote, cuanto):
    """Descuenta en una sola sentencia: dos salidas a la vez no pueden dejar el lote en negativo."""
    lote = db.uno(
        """UPDATE lote SET cantidad_disponible = cantidad_disponible - %s
           WHERE id_lote = %s AND cantidad_disponible >= %s
           RETURNING id_lote""",
        (cuanto, id_lote, cuanto),
    )
    if lote:
        return
    lote = db.uno(
        """SELECT l.codigo_lote, l.cantidad_disponible, p.unidad_medida
           FROM lote l JOIN producto p USING (id_producto) WHERE id_lote = %s""",
        (id_lote,),
    )
    if lote is None:
        raise ErrorApi("Ese lote ya no existe.", 404)
    raise ErrorApi(
        f"El lote {lote['codigo_lote']} solo tiene "
        f"{medida(lote['cantidad_disponible'], lote['unidad_medida'])} disponibles.", 409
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
    recepcion = fecha_pasada(d.get("fecha_recepcion"), "Fecha de recepción")
    fila = db.uno(
        """INSERT INTO donacion (id_donante, id_usuario, fecha_recepcion, observaciones)
           VALUES (%s, %s, %s, %s) RETURNING id_donacion""",
        (identificador(d, "id_donante", "Donante"), g.usuario["id_usuario"],
         recepcion, texto(d, "observaciones", "Observaciones")),
    )
    for linea in lineas(d, "lotes", "Productos recibidos"):
        codigo = texto(linea, "codigo_lote", "Código de lote", 30, True)
        if db.uno("SELECT 1 FROM lote WHERE codigo_lote = %s", (codigo,)):
            raise ErrorApi(f"El código de lote {codigo} ya existe.", 409)
        cuanto = cantidad(linea)
        vence = fecha(linea.get("fecha_vencimiento"), "Vencimiento")
        if vence < recepcion:
            raise ErrorApi(f"El lote {codigo} ya estaba vencido al recibirlo.")
        db.ejecutar(
            """INSERT INTO lote (id_donacion, id_producto, codigo_lote, fecha_vencimiento,
                                 cantidad_inicial, cantidad_disponible, ubicacion)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (fila["id_donacion"], identificador(linea, "id_producto", "Producto"), codigo,
             vence, cuanto, cuanto,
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


def asignar_fefo(id_producto, cuanto, dia):
    """Reparte la cantidad entre los lotes del producto, empezando por el que vence primero.

    Solo usa lotes sin vencer y recibidos hasta el día de la entrega. Devuelve [(id_lote, cantidad)].
    FOR UPDATE hace que dos entregas simultáneas del mismo producto esperen su turno.
    """
    lotes = db.todos(
        """SELECT l.id_lote, l.cantidad_disponible
           FROM lote l JOIN donacion d USING (id_donacion)
           WHERE l.id_producto = %s AND l.cantidad_disponible > 0
             AND l.fecha_vencimiento >= CURRENT_DATE AND d.fecha_recepcion <= %s
           ORDER BY l.fecha_vencimiento, l.id_lote
           FOR UPDATE OF l""",
        (id_producto, dia),
    )
    disponible = sum((x["cantidad_disponible"] for x in lotes), Decimal(0))
    if disponible < cuanto:
        producto = db.uno("SELECT nombre, unidad_medida FROM producto WHERE id_producto = %s", (id_producto,))
        if producto is None:
            raise ErrorApi("Ese producto ya no existe.", 404)
        raise ErrorApi(
            f"De {producto['nombre']} solo hay {medida(disponible, producto['unidad_medida'])} "
            "sin vencer para esa fecha.", 409)
    reparto = []
    for x in lotes:
        if cuanto == 0:
            break
        parte = min(cuanto, x["cantidad_disponible"])
        reparto.append((x["id_lote"], parte))
        cuanto -= parte
    return reparto


@bp.post("/entregas")
@requiere(OPERACION)
def crear_entrega():
    d = cuerpo()
    dia = fecha_pasada(d.get("fecha_entrega"), "Fecha de entrega")
    pedido = {}
    for x in lineas(d, "detalle", "Productos a entregar"):
        producto = identificador(x, "id_producto", "Producto")
        pedido[producto] = pedido.get(producto, 0) + cantidad(x)
    fila = db.uno(
        """INSERT INTO entrega (id_organizacion, id_usuario, fecha_entrega)
           VALUES (%s, %s, %s) RETURNING id_entrega""",
        (identificador(d, "id_organizacion", "Organización"), g.usuario["id_usuario"], dia),
    )
    for producto, cuanto in sorted(pedido.items()):  # siempre en el mismo orden, para evitar bloqueos cruzados
        for id_lote, parte in asignar_fefo(producto, cuanto, dia):
            descontar(id_lote, parte)
            db.ejecutar(
                "INSERT INTO entrega_detalle (id_entrega, id_lote, cantidad) VALUES (%s, %s, %s)",
                (fila["id_entrega"], id_lote, parte),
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
