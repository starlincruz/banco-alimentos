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


def borrar(base):
    with conectar("postgres") as con:
        con.execute(f'DROP DATABASE IF EXISTS "{base}" WITH (FORCE)')


@pytest.fixture(scope="session")
def plantilla():
    """Base con el esquema y los datos de demostración; cada prueba parte de una copia."""
    base = BASE_TEST + "_plantilla"
    with conectar("postgres") as con:
        con.execute(f'CREATE DATABASE "{base}"')
    try:
        with conectar(base) as con:
            con.execute((RAIZ / "db" / "esquema.sql").read_text(encoding="utf-8"))
        with crear_app({"DB_NAME": base}).app_context():
            cargar("demo123")
        yield base
    finally:
        borrar(base)


@pytest.fixture
def app(plantilla):
    with conectar("postgres") as con:
        con.execute(f'CREATE DATABASE "{BASE_TEST}" TEMPLATE "{plantilla}"')
    yield crear_app({"TESTING": True, "DB_NAME": BASE_TEST})
    borrar(BASE_TEST)


@pytest.fixture
def entrar(app):
    def _entrar(quien):
        cliente = app.test_client()
        r = cliente.post("/api/login", json={"correo": f"{quien}@demo.com", "clave": "demo123"})
        assert r.status_code == 200
        return cliente
    return _entrar
