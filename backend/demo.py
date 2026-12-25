"""Comando `flask cargar-demo`: datos ficticios para probar y presentar el sistema."""
from datetime import date, timedelta

import click
from werkzeug.security import generate_password_hash

import db

USUARIOS = [("Ana Admin", "admin@demo.com", "administrador"), ("Omar Operador", "operador@demo.com", "operador"),
            ("Carla Consulta", "consulta@demo.com", "consulta")]
DONANTES = [("Supermercados La Cadena", "empresa", "809-555-0101", "donaciones@lacadena.example", True),
            ("María Pérez", "persona", "829-555-0142", "maria@example.com", True),
            ("Colmado Don Pepe", "tienda", "849-555-0175", None, False)]
ORGANIZACIONES = [("Hogar de Ancianos San José", "Sor Elena Ramírez", "809-555-0230", "hogar@example.org"),
                  ("Comedor Comunitario Esperanza", "Luis Almonte", "829-555-0288", "comedor@example.org"),
                  ("Escuela Nueva Vida", "Rosa Núñez", "849-555-0311", None)]
# producto, categoría, unidad, código, donación, días hasta vencer, cantidad recibida, ubicación, existencia mínima
LOTES = [("Arroz", "Granos", "kg", "L-0001", 0, -5, 200, "Estante A1", 50),
         ("Leche en polvo", "Lácteos", "kg", "L-0002", 1, 12, 80, "Estante B2", 30),
         ("Habichuelas rojas", "Granos", "lb", "L-0003", 0, 20, 150, "Estante A2", 40),
         ("Pan de molde", "Panadería", "unidad", "L-0004", 1, 3, 100, "Refrigerador", 40),
         ("Aceite vegetal", "Aceites", "L", "L-0005", 1, 45, 60, "Estante C1", 20),
         ("Pasta", "Granos", "unidad", "L-0006", 0, 120, 300, "Estante A3", 100),
         ("Avena", "Cereales", "kg", "L-0007", 1, 75, 70, "Estante B1", 30),
         ("Atún en lata", "Enlatados", "unidad", "L-0008", 0, 300, 500, "Estante C2", 100)]
# organización, hace cuántos días, [(lote, cantidad)]
ENTREGAS = [(0, 8, [(0, 160), (2, 60)]), (1, 4, [(1, 55), (3, 60), (5, 90)]), (2, 1, [(7, 20)])]


def insertar(tabla, **valores):
    """Inserta una fila y devuelve su id. Los nombres vienen de este archivo, nunca del usuario."""
    columnas, marcas = ", ".join(valores), ", ".join(["%s"] * len(valores))
    return db.uno(f"INSERT INTO {tabla} ({columnas}) VALUES ({marcas}) RETURNING id_{tabla} AS id",
                  list(valores.values()))["id"]


def cargar(clave):
    hoy = date.today()
    roles = {r["nombre"]: r["id_rol"] for r in db.todos("SELECT * FROM rol")}
    usuarios = [insertar("usuario", nombre=n, correo=c, password_hash=generate_password_hash(clave), id_rol=roles[r])
                for n, c, r in USUARIOS]
    operador = usuarios[1]
    donantes = [insertar("donante", nombre=n, tipo=t, telefono=tel, correo=c, activo=a)
                for n, t, tel, c, a in DONANTES]
    organizaciones = [insertar("organizacion", nombre=n, contacto=c, telefono=t, correo=e)
                      for n, c, t, e in ORGANIZACIONES]
    donaciones = [insertar("donacion", id_donante=donantes[i], id_usuario=operador,
                           fecha_recepcion=hoy - timedelta(days=dias), observaciones=obs)
                  for i, dias, obs in ((0, 40, "Donación mensual"), (1, 10, None))]
    lotes = []
    for nombre, categoria, unidad, codigo, donacion, vence, cuanto, ubicacion, minimo in LOTES:
        producto = insertar("producto", nombre=nombre, categoria=categoria, unidad_medida=unidad,
                            stock_minimo=minimo)
        lotes.append(insertar("lote", id_donacion=donaciones[donacion], id_producto=producto, codigo_lote=codigo,
                              fecha_vencimiento=hoy + timedelta(days=vence), cantidad_inicial=cuanto,
                              cantidad_disponible=cuanto, ubicacion=ubicacion))

    def descontar(lote, cuanto):
        db.ejecutar("UPDATE lote SET cantidad_disponible = cantidad_disponible - %s WHERE id_lote = %s", (cuanto, lote))

    for organizacion, dias, detalle in ENTREGAS:
        entrega = insertar("entrega", id_organizacion=organizaciones[organizacion], id_usuario=operador,
                           fecha_entrega=hoy - timedelta(days=dias))
        for i, cuanto in detalle:
            insertar("entrega_detalle", id_entrega=entrega, id_lote=lotes[i], cantidad=cuanto)
            descontar(lotes[i], cuanto)
    insertar("ajuste", id_lote=lotes[3], id_usuario=usuarios[0], motivo="merma", cantidad=5,
             descripcion="Empaques dañados")
    descontar(lotes[3], 5)
    db.confirmar()


def registrar(app):
    @app.cli.command("cargar-demo")
    @click.option("--clave", default="demo123", help="Contraseña de los usuarios de demostración.")
    def cargar_demo(clave):
        """Carga datos ficticios. Solo funciona si la base está vacía."""
        ocupadas = [t for t in ("usuario", "producto", "donante", "organizacion")
                    if db.uno(f"SELECT 1 FROM {t} LIMIT 1")]
        if ocupadas:
            raise click.ClickException("La base ya tiene datos (" + ", ".join(ocupadas) + "). No se cambió nada.")
        cargar(clave)
        click.echo("Listo. Usuarios: " + ", ".join(u[1] for u in USUARIOS))
