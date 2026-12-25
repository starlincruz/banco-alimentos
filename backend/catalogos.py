"""CRUD de productos, donantes, organizaciones y usuarios."""
from flask import Blueprint, g, jsonify
from psycopg import sql
from werkzeug.security import generate_password_hash

import db
from auth import ADMIN, OPERACION, TODOS, exigir, registrar_bitacora, requiere
from errores import ErrorApi
from validacion import booleano, cantidad, cuerpo, opcion, texto

bp = Blueprint("catalogos", __name__)


def leer_producto(d, _nuevo):
    return {
        "nombre": texto(d, "nombre", "Nombre", 120, True),
        "categoria": texto(d, "categoria", "Categoría", 60),
        "unidad_medida": texto(d, "unidad_medida", "Unidad de medida", 20, True),
        "stock_minimo": cantidad({"stock_minimo": 0, **d}, "stock_minimo", permite_cero=True),
    }


def leer_donante(d, _nuevo):
    return {
        "nombre": texto(d, "nombre", "Nombre", 120, True),
        "tipo": opcion(d, "tipo", "Tipo", ("empresa", "persona", "tienda")),
        "telefono": texto(d, "telefono", "Teléfono", 20),
        "correo": texto(d, "correo", "Correo", 120),
        "activo": booleano(d, "activo"),
    }


def leer_organizacion(d, _nuevo):
    return {
        "nombre": texto(d, "nombre", "Nombre", 120, True),
        "contacto": texto(d, "contacto", "Persona de contacto", 120),
        "telefono": texto(d, "telefono", "Teléfono", 20),
        "correo": texto(d, "correo", "Correo", 120),
        "activo": booleano(d, "activo"),
    }


def leer_usuario(d, nuevo):
    rol = opcion(d, "rol", "Rol", TODOS)
    valores = {
        "nombre": texto(d, "nombre", "Nombre", 100, True),
        "correo": texto(d, "correo", "Correo", 120, True).lower(),
        "id_rol": db.uno("SELECT id_rol FROM rol WHERE nombre = %s", (rol,))["id_rol"],
        "activo": booleano(d, "activo"),
    }
    clave = d.get("clave")
    if nuevo or clave:
        if not isinstance(clave, str) or len(clave) < 8:
            raise ErrorApi("La contraseña debe tener al menos 8 caracteres.")
        valores["password_hash"] = generate_password_hash(clave)
    return valores


# recurso: tabla, clave primaria, consulta de la lista, lector del formulario, roles que leen y que modifican
RECURSOS = {
    "productos": ("producto", "id_producto",
                  """SELECT p.*, COALESCE(SUM(l.cantidad_disponible), 0) AS disponible
                     FROM producto p LEFT JOIN lote l
                       ON l.id_producto = p.id_producto AND l.fecha_vencimiento >= CURRENT_DATE
                     GROUP BY p.id_producto ORDER BY p.nombre""",
                  leer_producto, TODOS, OPERACION),
    "donantes": ("donante", "id_donante", "SELECT * FROM donante ORDER BY nombre",
                 leer_donante, OPERACION, OPERACION),
    "organizaciones": ("organizacion", "id_organizacion", "SELECT * FROM organizacion ORDER BY nombre",
                       leer_organizacion, OPERACION, OPERACION),
    "usuarios": ("usuario", "id_usuario",
                 """SELECT u.id_usuario, u.nombre, u.correo, r.nombre AS rol, u.activo
                    FROM usuario u JOIN rol r USING (id_rol) ORDER BY u.nombre""",
                 leer_usuario, ADMIN, ADMIN),
}


def buscar(recurso):
    if recurso not in RECURSOS:
        raise ErrorApi("No se encontró lo que buscas.", 404)
    return RECURSOS[recurso]


def proteger_cuenta_propia(tabla, id_, valores=None):
    """Evita que un administrador se quede sin acceso por error."""
    if tabla != "usuario" or id_ != g.usuario["id_usuario"]:
        return
    if valores is None:
        raise ErrorApi("No puedes eliminar tu propio usuario.", 409)
    rol = db.uno("SELECT nombre FROM rol WHERE id_rol = %s", (valores["id_rol"],))["nombre"]
    if not valores["activo"] or rol != g.usuario["rol"]:
        raise ErrorApi("No puedes desactivar tu propio usuario ni cambiar tu rol.", 409)


@bp.get("/roles")
@requiere(ADMIN)
def roles():
    return jsonify([r["nombre"] for r in db.todos("SELECT nombre FROM rol ORDER BY id_rol")])


@bp.get("/<recurso>")
def listar(recurso):
    _, _, consulta, _, leen, _ = buscar(recurso)
    exigir(leen)
    return jsonify(db.todos(consulta))


@bp.post("/<recurso>")
def crear(recurso):
    tabla, pk, _, leer, _, modifican = buscar(recurso)
    exigir(modifican)
    valores = leer(cuerpo(), True)
    fila = db.uno(
        sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING {}").format(
            sql.Identifier(tabla),
            sql.SQL(", ").join(map(sql.Identifier, valores)),
            sql.SQL(", ").join([sql.Placeholder()] * len(valores)),
            sql.Identifier(pk),
        ),
        list(valores.values()),
    )
    registrar_bitacora(f"Creó el registro {fila[pk]}", tabla)
    db.confirmar()
    return jsonify(fila), 201


@bp.put("/<recurso>/<int:id_>")
def editar(recurso, id_):
    tabla, pk, _, leer, _, modifican = buscar(recurso)
    exigir(modifican)
    valores = leer(cuerpo(), False)
    proteger_cuenta_propia(tabla, id_, valores)
    cambios = sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in valores)
    resultado = db.ejecutar(
        sql.SQL("UPDATE {} SET {} WHERE {} = %s").format(sql.Identifier(tabla), cambios, sql.Identifier(pk)),
        [*valores.values(), id_],
    )
    if resultado.rowcount == 0:
        raise ErrorApi("Ese registro ya no existe.", 404)
    registrar_bitacora(f"Editó el registro {id_}", tabla)
    db.confirmar()
    return jsonify(ok=True)


@bp.delete("/<recurso>/<int:id_>")
def eliminar(recurso, id_):
    tabla, pk, _, _, _, modifican = buscar(recurso)
    exigir(modifican)
    proteger_cuenta_propia(tabla, id_)
    resultado = db.ejecutar(
        sql.SQL("DELETE FROM {} WHERE {} = %s").format(sql.Identifier(tabla), sql.Identifier(pk)), (id_,)
    )
    if resultado.rowcount == 0:
        raise ErrorApi("Ese registro ya no existe.", 404)
    registrar_bitacora(f"Eliminó el registro {id_}", tabla)
    db.confirmar()
    return jsonify(ok=True)
