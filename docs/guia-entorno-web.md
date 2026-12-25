# Guía 3: Entorno web local

Requisito: haber completado la [Guía 1](guia-wsl-docker.md) (Docker Desktop abierto y archivo `.env` creado).

## Cómo funciona

```
Navegador ──► Nginx (localhost:8080) ──► Flask (/api y /prueba) ──► PostgreSQL
                └─ entrega los archivos de frontend/
```

| Servicio | Qué hace | Carpeta |
|---|---|---|
| `web` | Servidor web Nginx | `nginx/`, `frontend/` |
| `backend` | API en Python con Flask | `backend/` |
| `db` | PostgreSQL 16 | `db/` |

## Ponerlo en marcha

```bash
docker compose up -d --build
docker compose exec backend flask cargar-demo   # solo la primera vez, con la base vacía
docker compose ps                               # deben aparecer web, backend y db
```

- Página de prueba: <http://localhost:8080/prueba>. Muestra la conexión y el listado de productos.
- Sistema: <http://localhost:8080>. Entra con `admin@demo.com` y `demo123`.

## Qué puede hacer cada rol

| Rol | Permisos |
|---|---|
| `administrador` | Todo, incluidos los usuarios |
| `operador` | Productos, donantes, organizaciones, donaciones, entregas y ajustes |
| `consulta` | Ver inventario y reportes |

Las donaciones, entregas y ajustes no se editan ni se eliminan: son el historial que explica las existencias. Para corregir una cantidad de más, registra un ajuste.

## Si ya tenías la base creada

El esquema solo se ejecuta en una base nueva. Para agregar la existencia mínima (`stock_minimo`) sin borrar tus datos:

```bash
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/migraciones/001_stock_minimo.sql
```

Luego indica el mínimo de cada producto en la pantalla **Productos**.

## Al programar

- Los cambios en `frontend/` se ven al recargar la página.
- Tras cambiar `backend/`: `docker compose up -d --build backend`.
- Ver errores del backend: `docker compose logs -f backend`.
- Ejecutar las pruebas: `docker compose run --rm --build pruebas`.

## Problemas comunes

| Síntoma | Solución |
|---|---|
| El correo o la contraseña no son correctos | Carga los datos de demostración con `flask cargar-demo`. |
| `502 Bad Gateway` | El backend está arrancando o falló: `docker compose logs backend`. |
| `port is already allocated` | Otro programa usa el puerto 8080: ciérralo. |
