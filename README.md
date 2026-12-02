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
- **Backend:** [por definir: Django o Flask]
- **Frontend:** [por definir]
- **Contenedores:** Docker y Docker Compose
- **Integración continua:** GitHub Actions

## Requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) con soporte para WSL 2 (Windows) o Docker Engine (Linux).
- Git.

## Instalación local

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

3. Levanta la base de datos:
   ```bash
   docker compose up -d
   ```

   El contenedor queda disponible en `localhost:5433`. El script `db/esquema.sql` se ejecuta solo la primera vez que se crea el volumen.

4. Verifica las tablas:
   ```bash
   psql -h localhost -p 5433 -U admin -d bancoalimentos -c "\dt"
   ```

## Base de datos en servidor GNU/Linux

El entorno de referencia para la asignatura es una máquina virtual Ubuntu Server en VirtualBox, con PostgreSQL y acceso remoto por SSH.

1. Instala PostgreSQL y SSH:
   ```bash
   sudo apt update
   sudo apt install -y postgresql openssh-server
   sudo systemctl enable --now postgresql ssh
   ```

2. Crea el usuario y la base:
   ```bash
   sudo -u postgres psql -c "CREATE USER admin WITH PASSWORD 'clave_segura';"
   sudo -u postgres createdb -O admin bancoalimentos
   sudo -u postgres psql -d bancoalimentos -f esquema.sql
   ```

3. Permite conexiones desde la red host-only en `postgresql.conf` (`listen_addresses = '*'`) y `pg_hba.conf`:
   ```
   host    bancoalimentos    admin    192.168.56.0/24    scram-sha-256
   ```

## Estructura del proyecto

```
banco-alimentos/
├── backend/            # API y lógica de negocio
├── frontend/           # Interfaz web responsive
├── db/
│   └── esquema.sql     # Script de creación de tablas
├── docs/               # Requerimientos, diagramas y manual de usuario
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

Proyecto desarrollado por el Grupo [X] de la asignatura Desarrollo de Software Libre, UAPA.

| Rol | Integrante |
|---|---|
| P1 Coordinador y repositorio | [] |
| P2 Análisis funcional | [] |
| P3 Análisis de calidad | [] |
| P4 Backend donaciones | [] |
| P5 Backend inventario | [] |
| P6 Backend entregas | [] |
| P7 Frontend | [] |
| P8 QA y documentación | [] |