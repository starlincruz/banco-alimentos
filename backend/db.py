"""Conexión a PostgreSQL: una por petición, con una sola transacción."""
import os

import psycopg
from flask import current_app, g
from psycopg.rows import dict_row


def conexion():
    if "db" not in g:
        g.db = psycopg.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            port=os.environ.get("DB_PORT", "5433"),
            dbname=current_app.config["DB_NAME"],
            user=os.environ.get("POSTGRES_USER", "admin"),
            password=os.environ.get("POSTGRES_PASSWORD"),
            connect_timeout=5,
            options="-c timezone=America/Santo_Domingo",
            row_factory=dict_row,
        )
    return g.db


def ejecutar(sql, parametros=()):
    return conexion().execute(sql, parametros)


def todos(sql, parametros=()):
    return ejecutar(sql, parametros).fetchall()


def uno(sql, parametros=()):
    return ejecutar(sql, parametros).fetchone()


def confirmar():
    """Guarda los cambios. Si una petición falla antes, no se guarda nada."""
    conexion().commit()


def cerrar(_error=None):
    con = g.pop("db", None)
    if con is not None:
        con.close()  # lo que no se confirmó se descarta


def registrar(app):
    app.teardown_appcontext(cerrar)
