"""Las pruebas usan una base aparte, con nombre único, que se crea y se borra sola."""
import os
import sys
import uuid
from pathlib import Path

import psycopg
import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ), str(RAIZ / "backend")]

from app import crear_app  # noqa: E402
from demo import cargar  # noqa: E402

BASE_TEST = os.environ.get("POSTGRES_DB", "bancoalimentos") + "_test_" + uuid.uuid4().hex[:8]


def conectar(base):
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "localhost"), port=os.environ.get("DB_PORT", "5433"), dbname=base,
        user=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"], autocommit=True)


@pytest.fixture
def app():
    with conectar("postgres") as con:
        con.execute(f'DROP DATABASE IF EXISTS "{BASE_TEST}" WITH (FORCE)')
        con.execute(f'CREATE DATABASE "{BASE_TEST}"')
    with conectar(BASE_TEST) as con:
        con.execute((RAIZ / "db" / "esquema.sql").read_text(encoding="utf-8"))
    app = crear_app({"TESTING": True, "DB_NAME": BASE_TEST})
    with app.app_context():
        cargar("demo123")
    yield app
    with conectar("postgres") as con:
        con.execute(f'DROP DATABASE IF EXISTS "{BASE_TEST}" WITH (FORCE)')


@pytest.fixture
def entrar(app):
    def _entrar(quien):
        cliente = app.test_client()
        r = cliente.post("/api/login", json={"correo": f"{quien}@demo.com", "clave": "demo123"})
        assert r.status_code == 200
        return cliente
    return _entrar
