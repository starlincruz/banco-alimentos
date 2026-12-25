"""Lectura y validación de los datos que llegan en JSON."""
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import request

from errores import ErrorApi


def cuerpo():
    datos = request.get_json()
    if not isinstance(datos, dict):
        raise ErrorApi("La solicitud no es válida.")
    return datos


def texto(datos, campo, etiqueta, maximo=None, obligatorio=False):
    valor = datos.get(campo)
    if valor is not None and not isinstance(valor, str):
        raise ErrorApi(f"{etiqueta}: el valor no es válido.")
    valor = (valor or "").strip()
    if obligatorio and not valor:
        raise ErrorApi(f"{etiqueta}: este campo es obligatorio.")
    if maximo and len(valor) > maximo:
        raise ErrorApi(f"{etiqueta}: máximo {maximo} caracteres.")
    return valor or None


def opcion(datos, campo, etiqueta, opciones):
    valor = datos.get(campo)
    if valor not in opciones:
        raise ErrorApi(f"{etiqueta}: elige una opción válida.")
    return valor


def booleano(datos, campo, defecto=True):
    valor = datos.get(campo, defecto)
    if not isinstance(valor, bool):
        raise ErrorApi("El estado no es válido.")
    return valor


def identificador(datos, campo, etiqueta):
    valor = datos.get(campo)
    if type(valor) is not int or valor <= 0:
        raise ErrorApi(f"{etiqueta}: elige una opción válida.")
    return valor


def fecha(valor, etiqueta):
    try:
        return date.fromisoformat(valor)
    except (TypeError, ValueError):
        raise ErrorApi(f"{etiqueta}: la fecha no es válida.") from None


def fecha_pasada(valor, etiqueta):
    """Fecha de algo que ya ocurrió: hoy o antes."""
    dia = fecha(valor, etiqueta)
    if dia > date.today():
        raise ErrorApi(f"{etiqueta}: no puede ser una fecha futura.")
    return dia


def cantidad(datos, campo="cantidad", permite_cero=False):
    try:
        valor = Decimal(str(datos.get(campo)))
    except InvalidOperation:
        raise ErrorApi("La cantidad debe ser un número.") from None
    if not valor.is_finite() or valor < 0 or (valor == 0 and not permite_cero):
        raise ErrorApi("La cantidad no puede ser negativa." if permite_cero else "La cantidad debe ser mayor que cero.")
    if valor != round(valor, 2):
        raise ErrorApi("La cantidad admite como máximo dos decimales.")
    return valor


def lineas(datos, campo, etiqueta):
    valor = datos.get(campo)
    if not isinstance(valor, list) or not valor or not all(isinstance(x, dict) for x in valor):
        raise ErrorApi(f"{etiqueta}: agrega al menos una línea.")
    return valor
