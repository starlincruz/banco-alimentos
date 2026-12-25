<img src="frontend/logo.svg" alt="Logo de Banco de Alimentos del Norte" width="96">

# Banco de Alimentos: Plataforma de Inventario

Sistema web libre para registrar donaciones, controlar el inventario por lote y vencimiento, y gestionar las entregas a organizaciones beneficiarias.

Proyecto final de la asignatura **Desarrollo de Software Libre**, Universidad Abierta Para Adultos (UAPA). Caso ficticio: *Banco de Alimentos del Norte*.

## Funcionalidades

- Registro de donantes y donaciones con fecha de vencimiento por producto.
- Control de existencias por lote, con salida por FEFO (primero en vencer, primero en salir).
- Alertas de productos próximos a vencer y de existencias bajas.
- Registro de organizaciones beneficiarias y entregas.
- Ajustes de inventario por merma, daño o vencimiento.
- Reportes por período, exportables a CSV.
- Administración de usuarios con roles: administrador, operador de bodega y consulta.

## Tecnologías

- **Base de datos:** PostgreSQL 16
- **Backend:** Python con Flask
- **Frontend:** HTML, JavaScript y Bootstrap 5
- **Servidor web:** Nginx
- **Contenedores:** Docker y Docker Compose
- **Integración continua:** GitHub Actions

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) con soporte para WSL 2 (Windows) o Docker Engine (Linux).
- Git.

## Instalación local

> ¿Primera vez con WSL, Docker o Git? Sigue la [Guía 1: WSL, Docker y VS Code](docs/guia-wsl-docker.md), que incluye la instalación de todo desde cero.

1. Clona el repositorio:
   ```bash
   git clone https://github.com/starlincruz/banco-alimentos.git
   cd banco-alimentos
   ```

2. Crea el archivo `.env` a partir de la plantilla y cambia la contraseña. Este archivo no se sube a GitHub:
   ```bash
   cp .env.example .env
   nano .env
   ```

3. Levanta el sistema (base de datos, backend y servidor web):
   ```bash
   docker compose up -d --build
   ```

   La base de datos queda disponible en `localhost:5433`. El script `db/esquema.sql` se ejecuta solo la primera vez que se crea el volumen.

4. Verifica las tablas:
   ```bash
   psql -h localhost -p 5433 -U admin -d bancoalimentos -c "\dt"
   ```

5. Carga los datos de demostración (solo funciona si la base está vacía):
   ```bash
   docker compose exec backend flask cargar-demo
   ```

6. Abre el navegador:
   - Sistema: <http://localhost:8080>
   - Página de prueba de la conexión: <http://localhost:8080/prueba>

   Usuarios: `admin@demo.com`, `operador@demo.com` y `consulta@demo.com`, con la contraseña `demo123`. Son solo para el entorno local.

Más detalles: [Guía 3: Entorno web local](docs/guia-entorno-web.md).

## Pruebas

```bash
docker compose run --rm --build pruebas
```

Usan una base temporal: no tocan tus datos. También se ejecutan solas en cada pull request (GitHub Actions).

Qué debe hacer el sistema: [Requerimientos](docs/requerimientos.md). Resultados: [Pruebas de aceptación](docs/pruebas-aceptacion.md).

## Respaldos

El servicio `respaldo` guarda una copia diaria de la base en `respaldos/` y conserva las 14 más recientes. Cómo crear una al momento o restaurarla: [Guía 3](docs/guia-entorno-web.md#respaldos).

## Base de datos

![Diagrama entidad-relación](docs/diagrama-er.svg)

- [db/esquema.sql](db/esquema.sql): crea las tablas, el índice FEFO y las vistas de alertas.
- [db/consultas.sql](db/consultas.sql): consultas de ejemplo sobre los datos de demostración.
- [db/migraciones/](db/migraciones/): actualizan una base ya creada sin borrar sus datos.

Ejecutar las consultas de ejemplo:
```bash
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < db/consultas.sql
```

## Base de datos en servidor GNU/Linux

El entorno de presentación es una máquina virtual Ubuntu en **Hyper-V**, con PostgreSQL y acceso remoto por SSH, administrada desde VS Code.

- PostgreSQL escucha en la red (`listen_addresses = '*'`) y `pg_hba.conf` permite al usuario `admin` desde la red del *Default Switch* (`172.16.0.0/12`).
- El firewall (`ufw`) solo abre SSH y el puerto 5432 para esa red.
- Desde el equipo anfitrión, la base se usa en `localhost:5434` mediante un túnel SSH.

Paso a paso completo: [Guía 2: VM en Hyper-V con VS Code](docs/guia-vm-hyperv.md).

## Estructura del proyecto

```
banco-alimentos/
├── backend/            # API y lógica de negocio (Flask)
├── frontend/           # Interfaz web responsive
├── nginx/              # Configuración del servidor web
├── db/
│   ├── esquema.sql     # Script de creación de tablas
│   ├── consultas.sql   # Consultas de ejemplo
│   └── migraciones/    # Cambios para bases ya creadas
├── docs/               # Guías de instalación, requerimientos, diagramas y manual
├── scripts/            # Respaldo y restauración de la base
├── tests/              # Pruebas automatizadas
├── docker-compose.yml
├── .env.example        # Plantilla de variables (copiar a .env)
├── .env                # Contraseñas locales (no se sube al repositorio)
├── CONTRIBUTING.md
└── LICENSE
```

## Contribuir

Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de empezar.

- No subas cambios directos a `main`. Trabaja en una rama, por ejemplo `feature/donaciones-registro`.
- Abre un *pull request* y espera al menos una revisión de otro integrante.
- Usa mensajes de commit claros, por ejemplo: `feat: registrar donación con fecha de vencimiento`.

## Licencia

Este proyecto se distribuye bajo la licencia [GNU GPLv3](https://www.gnu.org/licenses/gpl-3.0.html). Consulta el archivo [LICENSE](LICENSE).

## Equipo

Proyecto desarrollado por el Grupo [8] de la asignatura Desarrollo de Proyectos con Software Libre, UAPA.

**Integrantes:** Scarly Cruz, Gilbert Ramirez, Josué Valdez, Enmanuel Monegro, Cristian Simon, Germayoni Medrano, Kenny Sabino y Esthel Lahoz.

| Área | Responsable |
|---|---|
| Coordinación, repositorio y análisis | Scarly Cruz |
| Base de datos, integración del backend y documentación | Scarly Cruz |
| Frontend | Gilbert Ramirez |
| Módulo inicial de inventario y pruebas de aceptación | Josué Valdez |
