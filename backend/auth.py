"""Inicio de sesión y permisos por rol."""
from functools import wraps

from flask import Blueprint, g, jsonify, session

import db
from claves import conviene_actualizar, crear_hash, verificar
from errores import ErrorApi
from validacion import cuerpo, texto

bp = Blueprint("auth", __name__)

ADMIN = ("administrador",)
OPERACION = ("administrador", "operador")
TODOS = ("administrador", "operador", "consulta")

# Se compara contra este valor cuando el correo no existe, para no revelarlo por el tiempo de respuesta.
HASH_FALSO = crear_hash("sin-usuario")


def usuario_de_sesion():
    """Se consulta en cada petición: desactivar un usuario o cambiar su rol surte efecto al momento."""
    return db.uno(
        """SELECT u.id_usuario, u.nombre, r.nombre AS rol
           FROM usuario u JOIN rol r USING (id_rol)
           WHERE u.id_usuario = %s AND u.activo""",
        (session.get("id_usuario"),),
    )


def exigir(roles):
    usuario = usuario_de_sesion()
    if usuario is None:
        session.clear()
        raise ErrorApi("Tu sesión terminó. Inicia sesión de nuevo.", 401)
    if usuario["rol"] not in roles:
        raise ErrorApi("Tu rol no permite esta acción.", 403)
    g.usuario = usuario


def requiere(roles):
    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            exigir(roles)
            return vista(*args, **kwargs)
        return envoltura
    return decorador


def registrar_bitacora(accion, tabla):
    db.ejecutar(
        "INSERT INTO bitacora (id_usuario, accion, tabla_afectada) VALUES (%s, %s, %s)",
        (g.usuario["id_usuario"], accion, tabla),
    )


@bp.post("/login")
def login():
    datos = cuerpo()
    correo = (texto(datos, "correo", "Correo", obligatorio=True)).lower()
    clave = datos.get("clave")
    usuario = db.uno(
        """SELECT u.id_usuario, u.nombre, u.password_hash, u.activo, r.nombre AS rol
           FROM usuario u JOIN rol r USING (id_rol) WHERE lower(u.correo) = %s""",
        (correo,),
    )
    clave = clave if isinstance(clave, str) else ""
    correcta = verificar(usuario["password_hash"] if usuario else HASH_FALSO, clave)
    if not (usuario and correcta and usuario["activo"]):
        raise ErrorApi("El correo o la contraseña no son correctos.", 401)
    if conviene_actualizar(usuario["password_hash"]):
        db.ejecutar("UPDATE usuario SET password_hash = %s WHERE id_usuario = %s",
                    (crear_hash(clave), usuario["id_usuario"]))
        db.confirmar()
    session.clear()
    session["id_usuario"] = usuario["id_usuario"]
    return jsonify(nombre=usuario["nombre"], rol=usuario["rol"])


@bp.get("/sesion")
@requiere(TODOS)
def sesion():
    return jsonify(nombre=g.usuario["nombre"], rol=g.usuario["rol"])


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(ok=True)
