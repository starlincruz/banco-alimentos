"""Hash de contraseñas con Argon2id. Una contraseña nunca se guarda ni se puede recuperar."""
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from werkzeug.security import check_password_hash

# Mínimo recomendado por OWASP para Argon2id: 19 MiB de memoria, 2 pasadas, 1 hilo.
_argon2 = PasswordHasher(time_cost=2, memory_cost=19 * 1024, parallelism=1)


def crear_hash(clave):
    return _argon2.hash(clave)


def verificar(guardado, clave):
    if guardado.startswith("scrypt:"):  # usuarios creados antes de adoptar Argon2
        return check_password_hash(guardado, clave)
    try:
        return _argon2.verify(guardado, clave)
    except (VerificationError, InvalidHashError):
        return False


def conviene_actualizar(guardado):
    return guardado.startswith("scrypt:") or _argon2.check_needs_rehash(guardado)
