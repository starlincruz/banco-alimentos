from datetime import date, timedelta

import pytest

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


def test_entrega_descuenta_y_rechaza_exceso_y_vencidos(entrar):
    c = entrar("operador")
    pasta, vencido, atun = lote(c, "L-0006"), lote(c, "L-0001"), lote(c, "L-0008")

    def entregar(*detalle):
        return c.post("/api/entregas", json={
            "id_organizacion": 1, "fecha_entrega": str(HOY),
            "detalle": [{"id_lote": l["id_lote"], "cantidad": n} for l, n in detalle]})

    assert entregar((pasta, 10)).status_code == 201
    assert lote(c, "L-0006")["cantidad_disponible"] == pasta["cantidad_disponible"] - 10
    r = entregar((pasta, 5), (atun, 99999))
    assert r.status_code == 409 and "solo tiene" in r.json["error"]
    assert lote(c, "L-0006")["cantidad_disponible"] == pasta["cantidad_disponible"] - 10
    assert entregar((vencido, 1)).status_code == 409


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
