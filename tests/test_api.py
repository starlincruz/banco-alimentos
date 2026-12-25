from datetime import date, timedelta
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

import db

HOY = date.today()


def lote(cliente, codigo):
    return next(x for x in cliente.get("/api/lotes").json if x["codigo_lote"] == codigo)


def test_pagina_de_prueba_lista_productos(app):
    r = app.test_client().get("/prueba")
    assert r.status_code == 200
    assert "Conexión exitosa" in r.text and "Habichuelas rojas" in r.text


def test_login_rechaza_clave_incorrecta_y_logout_cierra(app, entrar):
    r = app.test_client().post("/api/login", json={"correo": "admin@demo.com", "clave": "otra"})
    assert r.status_code == 401
    c = entrar("admin")
    assert c.get("/api/sesion").json == {"nombre": "Ana Admin", "rol": "administrador"}
    c.post("/api/logout")
    assert c.get("/api/sesion").status_code == 401


def test_hash_anterior_se_actualiza_a_argon2(app, entrar):
    def guardado():
        return db.uno("SELECT password_hash FROM usuario WHERE correo = 'admin@demo.com'")["password_hash"]

    with app.app_context():
        assert guardado().startswith("$argon2id$")
        db.ejecutar("UPDATE usuario SET password_hash = %s WHERE correo = 'admin@demo.com'",
                    (generate_password_hash("demo123"),))
        db.confirmar()
    mala = app.test_client().post("/api/login", json={"correo": "admin@demo.com", "clave": "otra"})
    assert mala.status_code == 401
    entrar("admin")
    with app.app_context():
        assert guardado().startswith("$argon2id$")
    entrar("admin")


@pytest.mark.parametrize("ruta", ["lotes", "productos", "donantes", "usuarios", "donaciones", "reportes/entregas"])
def test_sin_sesion_no_hay_acceso(app, ruta):
    assert app.test_client().get(f"/api/{ruta}").status_code == 401


def test_permisos_por_rol(entrar):
    consulta, operador = entrar("consulta"), entrar("operador")
    assert consulta.get("/api/lotes").status_code == 200
    assert consulta.get("/api/donantes").status_code == 403
    assert consulta.post("/api/productos", json={"nombre": "X", "unidad_medida": "kg"}).status_code == 403
    assert consulta.delete("/api/productos/1").status_code == 403
    assert operador.get("/api/usuarios").status_code == 403


@pytest.mark.parametrize("recurso,pk,datos", [
    ("productos", "id_producto", {"nombre": "Maíz", "categoria": "Granos", "unidad_medida": "lb"}),
    ("donantes", "id_donante", {"nombre": "Nuevo", "tipo": "persona", "telefono": "", "correo": "", "activo": True}),
    ("organizaciones", "id_organizacion", {"nombre": "Nueva", "contacto": "Eva", "activo": True}),
    ("usuarios", "id_usuario", {"nombre": "Nuevo", "correo": "n@demo.com", "rol": "consulta",
                                "clave": "segura123", "activo": True}),
])
def test_crud_completo(entrar, recurso, pk, datos):
    c = entrar("admin")
    r = c.post(f"/api/{recurso}", json=datos)
    assert r.status_code == 201
    id_ = r.json[pk]
    assert c.put(f"/api/{recurso}/{id_}", json={**datos, "nombre": "Editado"}).status_code == 200
    fila = next(x for x in c.get(f"/api/{recurso}").json if x[pk] == id_)
    assert fila["nombre"] == "Editado" and "password_hash" not in fila
    assert c.delete(f"/api/{recurso}/{id_}").status_code == 200
    assert all(x[pk] != id_ for x in c.get(f"/api/{recurso}").json)
    assert c.delete(f"/api/{recurso}/{id_}").status_code == 404


def test_no_elimina_producto_con_lotes(entrar):
    c = entrar("operador")
    r = c.delete(f"/api/productos/{lote(c, 'L-0001')['id_producto']}")
    assert r.status_code == 409 and "relacionados" in r.json["error"]


def test_usuario_desactivado_pierde_acceso_y_admin_se_protege(entrar):
    admin, operador = entrar("admin"), entrar("operador")
    usuarios = {u["correo"]: u for u in admin.get("/api/usuarios").json}
    omar, ana = usuarios["operador@demo.com"], usuarios["admin@demo.com"]
    assert admin.put(f"/api/usuarios/{omar['id_usuario']}", json={**omar, "activo": False}).status_code == 200
    assert operador.get("/api/lotes").status_code == 401
    assert admin.put(f"/api/usuarios/{ana['id_usuario']}", json={**ana, "activo": False}).status_code == 409
    assert admin.delete(f"/api/usuarios/{ana['id_usuario']}").status_code == 409


def test_donacion_crea_lotes_y_no_deja_nada_si_falla(entrar):
    c = entrar("operador")
    linea = {"id_producto": 1, "codigo_lote": "N-1", "fecha_vencimiento": str(HOY + timedelta(days=60)),
             "cantidad": 12.5, "ubicacion": "A9"}
    datos = {"id_donante": 1, "fecha_recepcion": str(HOY), "observaciones": "", "lotes": [linea]}
    antes = len(c.get("/api/donaciones").json)
    malo = {**datos, "lotes": [linea, {**linea, "codigo_lote": "L-0001"}]}
    assert c.post("/api/donaciones", json=malo).status_code == 409
    assert len(c.get("/api/donaciones").json) == antes
    assert c.post("/api/donaciones", json=datos).status_code == 201
    assert lote(c, "N-1")["cantidad_disponible"] == 12.5


def donar(c, codigo, producto, vence, cuanto, recepcion=HOY):
    return c.post("/api/donaciones", json={
        "id_donante": 1, "fecha_recepcion": str(recepcion),
        "lotes": [{"id_producto": producto, "codigo_lote": codigo, "cantidad": cuanto,
                   "fecha_vencimiento": str(HOY + timedelta(days=vence))}]})


def entregar(c, *detalle, dia=HOY):
    return c.post("/api/entregas", json={"id_organizacion": 1, "fecha_entrega": str(dia), "detalle": [
        {"id_producto": producto, "cantidad": n} for producto, n in detalle]})


def test_entrega_reparte_por_fefo_entre_lotes(entrar):
    c = entrar("operador")
    pasta = lote(c, "L-0006")  # vence en 120 días, quedan 210
    assert donar(c, "TARDE", pasta["id_producto"], 200, 50).status_code == 201
    assert donar(c, "PRONTO", pasta["id_producto"], 10, 30).status_code == 201
    assert entregar(c, (pasta["id_producto"], 20), (pasta["id_producto"], 15.5)).status_code == 201
    assert lote(c, "PRONTO")["cantidad_disponible"] == 0
    assert lote(c, "L-0006")["cantidad_disponible"] == 204.5
    assert lote(c, "TARDE")["cantidad_disponible"] == 50
    assert [x["cantidad"] for x in c.get("/api/entregas").json[0]["detalle"]] == [30, 5.5]


def test_entrega_rechaza_exceso_y_vencidos_sin_descontar_nada(entrar):
    c = entrar("operador")
    pasta, atun, arroz = lote(c, "L-0006"), lote(c, "L-0008"), lote(c, "L-0001")
    r = entregar(c, (pasta["id_producto"], 5), (atun["id_producto"], 99999))
    assert r.status_code == 409 and "solo hay 480 unidades" in r.json["error"]
    assert lote(c, "L-0006")["cantidad_disponible"] == pasta["cantidad_disponible"]
    # El arroz está vencido: tampoco sale poniendo una fecha anterior a su vencimiento
    assert entregar(c, (arroz["id_producto"], 1)).status_code == 409
    assert entregar(c, (arroz["id_producto"], 1), dia=HOY - timedelta(days=8)).status_code == 409


def test_fechas_de_movimientos(entrar):
    c = entrar("operador")
    manana = HOY + timedelta(days=1)
    assert entregar(c, (8, 1), dia=manana).status_code == 400
    assert donar(c, "F-1", 8, 30, 5, recepcion=manana).status_code == 400
    assert donar(c, "F-2", 8, -1, 5).status_code == 400
    assert entregar(c, (8, 1), dia=HOY - timedelta(days=60)).status_code == 409  # antes de recibirlo


def test_existencias_bajas_segun_minimo(app, entrar):
    c = entrar("admin")
    productos = {p["nombre"]: p for p in c.get("/api/productos").json}
    assert productos["Arroz"]["disponible"] == 0  # los 40 kg que quedan están vencidos
    bajas = {n for n, p in productos.items() if p["disponible"] < p["stock_minimo"]}
    assert bajas == {"Arroz", "Leche en polvo", "Pan de molde"}
    with app.app_context():
        assert {x["producto"] for x in db.todos("SELECT producto FROM v_existencias_bajas")} == bajas
    leche = productos["Leche en polvo"]
    ruta = f"/api/productos/{leche['id_producto']}"
    assert c.put(ruta, json={**leche, "stock_minimo": -1}).status_code == 400
    assert c.put(ruta, json={**leche, "stock_minimo": 25}).status_code == 200


def test_migracion_se_puede_repetir(app):
    ruta = Path(__file__).resolve().parent.parent / "db" / "migraciones" / "001_stock_minimo.sql"
    with app.app_context():
        for _ in range(2):
            db.conexion().execute(ruta.read_text(encoding="utf-8"))
        assert len(db.todos("SELECT * FROM v_existencias_bajas")) == 3


def test_ajuste_descuenta(entrar):
    c = entrar("operador")
    vencido = lote(c, "L-0001")
    r = c.post("/api/ajustes", json={"id_lote": vencido["id_lote"], "motivo": "vencimiento", "cantidad": 40})
    assert r.status_code == 201
    assert lote(c, "L-0001")["cantidad_disponible"] == 0


@pytest.mark.parametrize("cantidad", [0, -1, "abc", None, float("nan"), 1.234, 10**12])
def test_cantidades_invalidas(entrar, cantidad):
    c = entrar("operador")
    r = c.post("/api/ajustes", json={"id_lote": 1, "motivo": "merma", "cantidad": cantidad})
    assert r.status_code in (400, 409)


def test_reportes_filtran_por_fecha(entrar):
    c = entrar("consulta")
    assert len(c.get("/api/reportes/donaciones").json) == 8
    assert len(c.get("/api/reportes/vencimientos").json) == 8
    assert len(c.get(f"/api/reportes/entregas?desde={HOY - timedelta(days=5)}&hasta=").json) == 4
    assert c.get("/api/reportes/entregas?desde=ayer").status_code == 400
