"""Prueba de carga (RNF-03): 50 usuarios a la vez y el 95 % de las respuestas en menos de 3 segundos.

Úsala sobre una base con datos de demostración:
    docker compose run --rm --no-deps pruebas python tests/carga.py
Solo hace consultas; no modifica datos.
"""
import json
import random
import sys
import threading
import time
import urllib.request
from collections import defaultdict

URL = "http://web"
USUARIOS, SEGUNDOS, LIMITE = 50, 30, 3.0
RUTAS = ["lotes", "productos", "donantes", "organizaciones", "donaciones", "entregas", "ajustes",
         "reportes/donaciones", "reportes/entregas", "reportes/vencimientos"]
tiempos, errores = defaultdict(list), []


def pedir(nombre, ruta, datos=None, cookie=None):
    peticion = urllib.request.Request(f"{URL}/api/{ruta}", data=json.dumps(datos).encode() if datos else None)
    peticion.add_header("Content-Type", "application/json")
    if cookie:
        peticion.add_header("Cookie", cookie)
    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(peticion, timeout=30) as r:
            r.read()
            return r.headers.get("Set-Cookie", "").split(";")[0]
    except Exception as e:  # cualquier fallo cuenta como error de la prueba
        errores.append(f"{nombre}: {e}")
    finally:
        tiempos[nombre].append(time.perf_counter() - inicio)


def usuario(salida):
    salida.wait()
    cookie = pedir("login", "login", {"correo": "operador@demo.com", "clave": "demo123"})
    fin = time.monotonic() + SEGUNDOS
    while time.monotonic() < fin:
        ruta = random.choice(RUTAS)
        pedir(ruta, ruta, cookie=cookie)
        time.sleep(random.uniform(0.2, 1))  # pausa de una persona navegando rápido


def p95(valores):
    return sorted(valores)[int(len(valores) * 0.95)]


salida = threading.Barrier(USUARIOS)
hilos = [threading.Thread(target=usuario, args=(salida,)) for _ in range(USUARIOS)]
[h.start() for h in hilos]
[h.join() for h in hilos]

for nombre, valores in sorted(tiempos.items()):
    print(f"{nombre:24} {len(valores):6} peticiones   p95 {p95(valores):.3f} s   máx {max(valores):.3f} s")
todos = [t for v in tiempos.values() for t in v]
print(f"\nTOTAL: {len(todos)} peticiones con {USUARIOS} usuarios, p95 {p95(todos):.3f} s, {len(errores)} errores")
if errores:
    print("\n".join(sorted(set(errores))[:5]))
cumple = p95(todos) < LIMITE and not errores
print("CUMPLE" if cumple else "NO CUMPLE")
sys.exit(not cumple)
