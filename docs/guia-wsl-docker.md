# Guía 1: Entorno local con WSL, Docker y VS Code

Esta es la guía que debe seguir **cada integrante** para trabajar en el proyecto desde su computadora.

Al terminar tendrás:

- Ubuntu corriendo dentro de Windows (WSL).
- VS Code conectado a ese Ubuntu.
- Tu propia copia del repositorio y tu propia base de datos PostgreSQL en Docker, con todas las tablas del proyecto.
- Git conectado a tu cuenta de GitHub para subir tus cambios en una rama.

Tu base de datos es **solo tuya**: puedes llenarla de datos de prueba o borrarla sin afectar a nadie. Lo que compartimos es el **código** en GitHub.

> **Tiempo estimado:** 45–60 minutos (la mayor parte son descargas).
>
> **Requisitos:** Windows 10 (versión 2004 o superior) o Windows 11, 8 GB de RAM o más, y una cuenta de GitHub.

---

## Índice

1. [Antes de empezar: pide acceso al repositorio](#1-antes-de-empezar-pide-acceso-al-repositorio)
2. [Instalar WSL (Ubuntu dentro de Windows)](#2-instalar-wsl-ubuntu-dentro-de-windows)
3. [Instalar VS Code y conectarlo a WSL](#3-instalar-vs-code-y-conectarlo-a-wsl)
4. [Instalar Docker Desktop](#4-instalar-docker-desktop)
5. [Instalar Git y conectarlo a tu cuenta de GitHub](#5-instalar-git-y-conectarlo-a-tu-cuenta-de-github)
6. [Clonar el proyecto](#6-clonar-el-proyecto)
7. [Crear tu archivo `.env`](#7-crear-tu-archivo-env)
8. [Levantar la base de datos](#8-levantar-la-base-de-datos)
9. [Cómo trabajar: ramas y pull requests](#9-cómo-trabajar-ramas-y-pull-requests)
10. [Uso diario (resumen)](#10-uso-diario-resumen)
11. [Problemas comunes](#11-problemas-comunes)

---

## 1. Antes de empezar: pide acceso al repositorio

1. Crea tu cuenta en [github.com](https://github.com) si no la tienes.
2. Envía tu **nombre de usuario de GitHub** a la coordinadora del repositorio.
3. Te llegará una invitación por correo (o en [github.com/notifications](https://github.com/notifications)). **Acéptala.**

Sin este paso podrás descargar el proyecto, pero GitHub no te dejará subir tus cambios.

---

## 2. Instalar WSL (Ubuntu dentro de Windows)

WSL permite tener un Ubuntu real dentro de Windows, sin máquina virtual aparte.

1. Abre el menú Inicio, escribe **PowerShell**, haz clic derecho y elige **Ejecutar como administrador**.
2. Escribe:
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
3. **Reinicia Windows** cuando termine.
4. Al volver, se abrirá una ventana de Ubuntu (si no, búscala en el menú Inicio como **Ubuntu**). Te pedirá:
   - **Usuario:** en minúsculas y sin espacios (ej.: `maria`).
   - **Contraseña:** al escribirla **no se ve nada en pantalla**, es normal. Escríbela y pulsa Enter.

   > ⚠️ **Anota tu usuario y contraseña.** La contraseña te la pedirá cada vez que uses `sudo`.

5. Actualiza Ubuntu:
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

**Comprobación:** en PowerShell, `wsl --version` debe mostrar la versión de WSL, y `wsl -l -v` debe mostrar Ubuntu con `VERSION 2`.

<details>
<summary><b>Opcional: limitar la memoria que usa WSL</b> (recomendado si tu equipo tiene 8 GB)</summary>

Por defecto WSL puede tomar hasta la mitad de tu RAM. Para limitarlo, en PowerShell escribe `notepad $HOME\.wslconfig`, acepta crear el archivo y pega:

```ini
[wsl2]
memory=3GB
processors=2
swap=1GB
```

Guarda y, en PowerShell, ejecuta `wsl --shutdown` para que tome el cambio.
</details>

---

## 3. Instalar VS Code y conectarlo a WSL

### 3.1 Instalar VS Code en Windows

1. Descárgalo de [code.visualstudio.com](https://code.visualstudio.com/) e instálalo.
2. En la pantalla **Seleccionar tareas adicionales**, marca:
   - ✅ **Agregar a PATH** (importante: permite abrirlo desde Ubuntu con `code .`)
   - ✅ Agregar la acción "Abrir con Code" al menú contextual (opcional, cómodo)
3. Abre VS Code desde el menú Inicio → **Visual Studio Code**.

### 3.2 Instalar la extensión WSL

1. En VS Code, pulsa `Ctrl+Shift+X` (panel de **Extensiones**).
2. Busca **WSL** (de Microsoft) e instálala.

### 3.3 Abrir VS Code "dentro" de Ubuntu

Hay dos formas; usa la que prefieras:

- **Desde Ubuntu:** en la terminal de Ubuntu escribe `code .`
  La primera vez instalará un pequeño servidor; espera a que termine.
- **Desde VS Code:** pulsa `F1`, escribe **WSL: Connect to WSL** y pulsa Enter.

**Comprobación:** abajo a la izquierda de VS Code debe aparecer **`WSL: Ubuntu-24.04`**.
Cuando ves eso, la terminal de VS Code (menú **Terminal → New Terminal**, o `Ctrl+ñ`) es una terminal de Ubuntu: todos los comandos de esta guía los puedes pegar ahí.

> En la terminal de VS Code puedes pegar con `Ctrl+Shift+V` o clic derecho.

---

## 4. Instalar Docker Desktop

Docker nos da PostgreSQL ya configurado, sin instalarlo a mano.

1. Descarga **Docker Desktop** de [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/) e instálalo. Deja marcada la opción **Use WSL 2 instead of Hyper-V**.
2. Abre Docker Desktop y espera a que diga **Engine running** (abajo a la izquierda).
3. Ve a **Settings (⚙) → Resources → WSL Integration**, activa el interruptor de **Ubuntu-24.04** y pulsa **Apply & restart**.
4. En la terminal de Ubuntu, da permiso a tu usuario para usar Docker:
   ```bash
   sudo usermod -aG docker $USER
   ```
5. Reinicia WSL para que tome el permiso. En **PowerShell**:
   ```powershell
   wsl --shutdown
   ```
   Vuelve a abrir VS Code conectado a WSL (paso 3.3).

**Comprobación:** en la terminal de Ubuntu,
```bash
docker run --rm hello-world
```
debe mostrar `Hello from Docker!`.

> Docker Desktop debe estar **abierto** cada vez que quieras usar la base de datos.

---

## 5. Instalar Git y conectarlo a tu cuenta de GitHub

1. Instala Git, la herramienta de GitHub (`gh`) y el cliente de PostgreSQL:
   ```bash
   sudo apt install -y git gh postgresql-client
   ```
2. Dile a Git quién eres (usa el **mismo correo** de tu cuenta de GitHub):
   ```bash
   git config --global user.name "Tu Nombre Apellido"
   git config --global user.email "tu_correo@ejemplo.com"
   git config --global init.defaultBranch main
   ```
3. Inicia sesión en GitHub:
   ```bash
   gh auth login
   ```
   Responde así (muévete con las flechas y Enter):
   - *Where do you use GitHub?* → **GitHub.com**
   - *Preferred protocol for Git operations?* → **HTTPS**
   - *Authenticate Git with your GitHub credentials?* → **Yes**
   - *How would you like to authenticate?* → **Login with a web browser**

   Copia el código de 8 caracteres que aparece, pulsa Enter, pégalo en la página que se abre y autoriza.
   Si el navegador no se abre solo, entra manualmente a [github.com/login/device](https://github.com/login/device).

**Comprobación:** `gh auth status` debe decir `Logged in to github.com account TU_USUARIO`.

> GitHub **ya no acepta tu contraseña** para `git push`. Si en algún momento Git te pide usuario y contraseña, es porque este paso no se completó: repítelo.

---

## 6. Clonar el proyecto

Clona **dentro de Ubuntu** (carpeta `~`), **no** en `C:\` ni en `/mnt/c/...`: dentro de Linux todo corre mucho más rápido y sin problemas de permisos.

```bash
mkdir -p ~/proyectos && cd ~/proyectos
git clone https://github.com/starlincruz/banco-alimentos.git
cd banco-alimentos
code .
```

Se abrirá una ventana de VS Code con el proyecto. A partir de aquí, trabaja desde la terminal de esa ventana.

---

## 7. Crear tu archivo `.env`

El archivo `.env` guarda la contraseña de **tu** base de datos local. **Nunca se sube a GitHub** (está en `.gitignore`).

```bash
cp .env.example .env
nano .env
```

Cambia `cambiar_esta_clave` por una contraseña tuya. En `nano`: guarda con `Ctrl+O` → Enter, y sal con `Ctrl+X`.
(También puedes abrir `.env` en VS Code desde el panel de archivos y editarlo ahí.)

---

## 8. Levantar la base de datos

```bash
docker compose up -d
```

La primera vez descarga la imagen de PostgreSQL 16 (unos minutos). Luego crea las tablas automáticamente a partir de `db/esquema.sql`.

**Comprobación:**
```bash
docker compose ps
psql -h localhost -p 5433 -U admin -d bancoalimentos -c "\dt"
```
Te pedirá la contraseña que pusiste en `.env`. Debes ver **11 tablas**: `ajuste`, `bitacora`, `donacion`, `donante`, `entrega`, `entrega_detalle`, `lote`, `organizacion`, `producto`, `rol` y `usuario`.

> **Puerto 5433:** la base del proyecto usa el **5433** (no el 5432 habitual) para no chocar con otro PostgreSQL que tengas instalado.

### Para no escribir la contraseña cada vez (opcional)

```bash
echo "localhost:5433:bancoalimentos:admin:TU_CLAVE" > ~/.pgpass && chmod 600 ~/.pgpass
```

### Si `db/esquema.sql` cambia

El esquema solo se ejecuta cuando el volumen de datos es nuevo. Después de un `git pull` que traiga cambios en `db/esquema.sql`, recrea tu base:

```bash
docker compose down -v      # ⚠️ borra TU base local y sus datos de prueba
docker compose up -d
```

---

## 9. Cómo trabajar: ramas y pull requests

**Regla principal: nadie sube cambios directo a `main`.**
`main` es la versión estable que se presenta. Cada integrante trabaja en **su propia rama**, la sube a GitHub y abre un **pull request** (PR). La coordinadora lo revisa y, si todo está bien, lo une (*merge*) a `main`.

```
main  ──●───────────────●───────────●──   (solo la coordinadora hace merge)
         \             /           /
          ●──●──●─────┘           /       feature/donaciones-registro  (Integrante A)
           \                     /
            ●──●────────────────┘         fix/validacion-lote          (Integrante B)
```

### 9.1 Crear tu rama

Siempre parte de un `main` actualizado:

```bash
git switch main
git pull
git switch -c feature/donaciones-registro
```

**Nombres de rama** (en minúsculas, con guiones):

| Prefijo | Para qué | Ejemplo |
|---|---|---|
| `feature/` | Funcionalidad nueva | `feature/entregas-fefo` |
| `fix/` | Corregir un error | `fix/vencimiento-negativo` |
| `docs/` | Documentación | `docs/manual-usuario` |
| `test/` | Pruebas | `test/lotes` |

### 9.2 Guardar tus cambios (commit)

```bash
git status                     # qué archivos cambiaste
git add ruta/del/archivo       # agrega los archivos que quieres guardar
git commit -m "feat: registrar donación con fecha de vencimiento"
```

**Mensajes de commit:** empieza con el tipo, en minúscula, y describe **qué** hace el cambio.

| Tipo | Cuándo |
|---|---|
| `feat:` | Funcionalidad nueva |
| `fix:` | Corrección de un error |
| `docs:` | Documentación |
| `test:` | Pruebas |
| `refactor:` | Reorganizar código sin cambiar lo que hace |

> 🚫 **Nunca** hagas `git add .env`. Si `git status` muestra `.env`, algo está mal: avisa antes de hacer commit.
> Evita `git add .` a ciegas; revisa primero con `git status`.

### 9.3 Subir tu rama

La primera vez:
```bash
git push -u origin feature/donaciones-registro
```
Las siguientes veces, solo `git push`.

### 9.4 Abrir el pull request

Desde la terminal:
```bash
gh pr create --base main --fill
```
O desde la web: entra al repositorio en GitHub, aparecerá un aviso amarillo **Compare & pull request**; púlsalo.

En la descripción del PR explica:
- **Qué** cambiaste y **por qué**.
- **Cómo probarlo** (pasos concretos).
- Si cambiaste `db/esquema.sql`, dilo claramente: el resto del equipo tendrá que recrear su base.

Si la revisión pide cambios, haz los ajustes **en la misma rama**, `git commit` y `git push`: el PR se actualiza solo.

### 9.5 Después del merge

Cuando tu PR se una a `main`:
```bash
git switch main
git pull
git branch -d feature/donaciones-registro
```
Y para la siguiente tarea, crea una rama nueva (vuelve al paso 9.1).

### 9.6 Si `main` avanzó mientras trabajabas

Trae los cambios de `main` a tu rama antes de abrir (o actualizar) tu PR:
```bash
git switch main && git pull
git switch feature/donaciones-registro
git merge main
```
Si aparece un **conflicto**, VS Code marcará los archivos en el panel de **Control de código fuente** (`Ctrl+Shift+G`) con botones para elegir qué versión conservar. Resuélvelos, luego `git add` y `git commit`. Si no estás seguro, pide ayuda antes de forzar nada.

---

## 10. Uso diario (resumen)

```bash
# 1. Abre Docker Desktop en Windows y espera "Engine running".
# 2. Abre el proyecto:
cd ~/proyectos/banco-alimentos && code .

# 3. Actualiza y crea/continúa tu rama:
git switch main && git pull
git switch -c feature/mi-tarea        # o: git switch feature/mi-tarea

# 4. Base de datos:
docker compose up -d
psql -h localhost -p 5433 -U admin -d bancoalimentos

# 5. Al terminar:
git add <archivos> && git commit -m "feat: ..." && git push
```

---

## 11. Problemas comunes

| Síntoma | Causa | Solución |
|---|---|---|
| `docker: command not found` en Ubuntu | Falta la integración de Docker Desktop con WSL | Paso 4.3: *Settings → Resources → WSL Integration*, activa Ubuntu, *Apply & restart*. Cierra y abre la terminal. |
| `permission denied while trying to connect to the docker API` | Tu usuario no está en el grupo `docker` | `sudo usermod -aG docker $USER` y luego `wsl --shutdown` en PowerShell. |
| `Cannot connect to the Docker daemon` | Docker Desktop está cerrado | Ábrelo y espera *Engine running*. |
| Git pide usuario y contraseña / `Password authentication is not supported` | Git no está conectado a tu cuenta | Repite `gh auth login` (paso 5.3). |
| `Permission to starlincruz/banco-alimentos.git denied` al hacer `push` | No aceptaste la invitación de colaborador | Revisa tu correo o [github.com/notifications](https://github.com/notifications). |
| `psql: ... password authentication failed for user "admin"` | La contraseña no coincide con la de tu `.env` | Revisa `.env`. Si la cambiaste **después** de crear la base, recréala: `docker compose down -v && docker compose up -d`. |
| `\dt` dice *Did not find any relations* | El esquema no se ejecutó | Revisa que exista el **archivo** `db/esquema.sql`. Luego `docker compose down -v && docker compose up -d`. |
| `db/esquema.sql` aparece como **carpeta** | Se levantó Docker antes de tener el archivo | `docker compose down -v`, `rm -rf db/esquema.sql`, `git checkout db/esquema.sql`, y vuelve a levantar. |
| `port is already allocated` al levantar | Otro programa usa el puerto 5433 | Detén ese programa, o avisa a la coordinadora. **No** cambies el puerto en `docker-compose.yml` dentro de tu PR. |
| Pegué varios comandos y uno falló con *password authentication failed* | Al pedir contraseña, la **siguiente línea pegada** se usó como contraseña | Pega los comandos que piden contraseña **de uno en uno**. |
| Un comando se queda "pensando" sin terminar | Esperando una conexión que no llega | Pulsa `Ctrl+C`. Con `psql`, antepón `PGCONNECT_TIMEOUT=5` para que se rinda a los 5 s. |
| `git push` rechazado: *Updates were rejected* | Alguien subió cambios a tu misma rama | `git pull` en tu rama y vuelve a `git push`. |

---

¿Algo no funciona y no está en la tabla? Copia el **comando** y el **error completo** y compártelos en el grupo.
