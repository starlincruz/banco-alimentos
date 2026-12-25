"""Punto de entrada: crea la aplicación Flask y registra sus módulos."""
import os
import secrets
from datetime import date, datetime
from decimal import Decimal

import psycopg
from flask import Flask, jsonify, render_template
from flask.json.provider import DefaultJSONProvider
from werkzeug.exceptions import HTTPException

import auth
import catalogos
import db
import demo
import movimientos
import reportes
from errores import ErrorApi


class JSONProvider(DefaultJSONProvider):
    """Fechas en formato ISO y cantidades como números, como las espera la interfaz."""

    @staticmethod
    def default(o):
        if isinstance(o, (date, datetime)):
            return o.isoformat()
        if isinstance(o, Decimal):
            return float(o)
        return DefaultJSONProvider.default(o)


def crear_app(config=None):
    app = Flask(__name__)
    app.json = JSONProvider(app)
    app.config.update(
        # Sin SECRET_KEY se genera una al arrancar: las sesiones se cierran al reiniciar.
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=1024 * 1024,
        DB_NAME=os.environ.get("POSTGRES_DB", "bancoalimentos"),
    )
    app.config.update(config or {})

    db.registrar(app)
    demo.registrar(app)
    for modulo in (auth, movimientos, reportes, catalogos):
        app.register_blueprint(modulo.bp, url_prefix="/api")

    registrar_errores(app)

    @app.get("/prueba")
    def prueba():
        """Página de prueba: demuestra la conexión con la base de datos."""
        return render_template(
            "prueba.html",
            servidor=db.uno("SELECT current_database() AS base, split_part(version(), ' ', 2) AS version"),
            productos=db.todos(
                """SELECT p.id_producto, p.nombre, p.categoria, p.unidad_medida,
                          COALESCE(SUM(l.cantidad_disponible), 0) AS disponible
                   FROM producto p LEFT JOIN lote l USING (id_producto)
                   GROUP BY p.id_producto ORDER BY p.nombre"""
            ),
        )

    return app


def registrar_errores(app):
    """Todos los errores salen como {"error": "mensaje en español"}."""

    def responder(mensaje, codigo):
        return jsonify(error=mensaje), codigo

    @app.errorhandler(ErrorApi)
    def error_api(e):
        return responder(e.mensaje, e.codigo)

    @app.errorhandler(psycopg.errors.UniqueViolation)
    def duplicado(e):
        return responder("Ya existe un registro con ese correo o código.", 409)

    @app.errorhandler(psycopg.errors.ForeignKeyViolation)
    def relacionado(e):
        return responder("No se puede completar: hay otros registros relacionados o el elegido ya no existe.", 409)

    @app.errorhandler(psycopg.errors.IntegrityError)
    @app.errorhandler(psycopg.DataError)
    def invalido(e):
        return responder("Hay datos que no son válidos. Revisa el formulario.", 400)

    @app.errorhandler(psycopg.OperationalError)
    def sin_base(e):
        app.logger.error("Error de base de datos: %s", e)
        return responder("No hay conexión con la base de datos.", 503)

    @app.errorhandler(HTTPException)
    def http(e):
        mensajes = {
            400: "La solicitud no es válida.",
            404: "No se encontró lo que buscas.",
            405: "Esa acción no está permitida.",
            415: "Los datos deben enviarse en formato JSON.",
        }
        return responder(mensajes.get(e.code, "No se pudo completar la acción."), e.code)
