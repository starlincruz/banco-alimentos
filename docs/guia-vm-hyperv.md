# Guía 2: Servidor PostgreSQL en una VM de Hyper-V, administrado desde VS Code

Esta guía monta el **servidor GNU/Linux** que pide la asignatura: una máquina virtual con Ubuntu, PostgreSQL y acceso remoto por SSH. Todo se administra desde **VS Code en Windows**, sin usar la consola incómoda de Hyper-V más que al principio.

> **¿Quién debe seguirla?** El servidor de referencia del equipo lo mantiene la coordinadora. Esta guía es para quien quiera montar su propia VM para practicar o tener una copia del entorno de presentación.
> Para **programar** en el proyecto no hace falta: basta con la [Guía 1: WSL y Docker](guia-wsl-docker.md).

Al terminar tendrás:

- Una VM con Ubuntu (sin interfaz gráfica), PostgreSQL y SSH.
- La base `bancoalimentos` con las 11 tablas del proyecto.
- VS Code conectado a la VM por SSH, con su terminal y sus archivos.
- La base de la VM accesible desde tu equipo en `localhost:5434`.

> **Tiempo estimado:** 60–90 minutos.
>
> **Requisitos:**
> - Windows 10/11 **Pro, Education o Enterprise** (Windows **Home no trae Hyper-V**; en ese caso usa VirtualBox).
> - 8 GB de RAM o más y unos 30 GB libres en disco.
> - Haber completado los pasos 3 y 5 de la Guía 1 si quieres probar la conexión desde WSL (sección 9).

---

## Índice

1. [Activar Hyper-V](#1-activar-hyper-v)
2. [Instalar y abrir VS Code en Windows](#2-instalar-y-abrir-vs-code-en-windows)
3. [Descargar Ubuntu](#3-descargar-ubuntu)
4. [Crear la máquina virtual](#4-crear-la-máquina-virtual)
5. [Instalar Ubuntu en la VM](#5-instalar-ubuntu-en-la-vm)
6. [Primeros comandos en la consola de la VM](#6-primeros-comandos-en-la-consola-de-la-vm)
7. [Conectar VS Code a la VM por SSH](#7-conectar-vs-code-a-la-vm-por-ssh)
8. [Instalar y configurar PostgreSQL](#8-instalar-y-configurar-postgresql)
9. [Verificar desde tu equipo](#9-verificar-desde-tu-equipo)
10. [Uso diario](#10-uso-diario)
11. [Problemas comunes](#11-problemas-comunes)

---

## 1. Activar Hyper-V

1. Abre el menú Inicio, escribe **Activar o desactivar las características de Windows** y ábrelo.
2. Marca **Hyper-V** (con todas sus subopciones) y pulsa **Aceptar**.
3. **Reinicia** Windows.

O bien, en **PowerShell como administrador**:
```powershell
Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All
```

Después del reinicio busca **Administrador de Hyper-V** en el menú Inicio.

> Si al abrirlo dice que **no tienes permiso**, haz clic derecho → **Ejecutar como administrador**, o agrega tu usuario de Windows al grupo **Administradores de Hyper-V** (*Administración de equipos → Usuarios y grupos locales → Grupos*) y cierra sesión.

---

## 2. Instalar y abrir VS Code en Windows

Si ya lo instalaste con la Guía 1, salta al paso 2.3.

### 2.1 Instalar

1. Descárgalo de [code.visualstudio.com](https://code.visualstudio.com/) e instálalo.
2. En **Seleccionar tareas adicionales**, marca ✅ **Agregar a PATH**.

### 2.2 Abrirlo

- Menú Inicio → **Visual Studio Code**, o
- Pulsa `Win+R`, escribe `code` y Enter.

Partes de la ventana que usaremos:

| Parte | Cómo abrirla | Para qué |
|---|---|---|
| Paleta de comandos | `F1` o `Ctrl+Shift+P` | Ejecutar cualquier acción escribiendo su nombre |
| Terminal | Menú **Terminal → New Terminal** (o `Ctrl+ñ`) | Escribir comandos |
| Extensiones | `Ctrl+Shift+X` | Instalar complementos |
| Indicador remoto | Esquina **inferior izquierda** (icono `><`) | Ver a qué máquina estás conectado |

### 2.3 Instalar la extensión Remote - SSH

`Ctrl+Shift+X` → busca **Remote - SSH** (de Microsoft) → **Install**.

---

## 3. Descargar Ubuntu

Descarga la ISO de **Ubuntu Server 24.04 LTS** desde [ubuntu.com/download/server](https://ubuntu.com/download/server).

- **Server** (recomendado): no trae interfaz gráfica, consume mucho menos y es lo que se usa en servidores reales.
- **Desktop** también sirve; en el paso 5.3 te explico cómo dejarlo arrancando solo en modo texto.
- Ubuntu **22.04** también funciona; la única diferencia es que instala PostgreSQL 14 en vez de 16. Los comandos de esta guía se adaptan solos.

---

## 4. Crear la máquina virtual

En el **Administrador de Hyper-V**: panel derecho → **Nuevo → Máquina virtual…**

| Pantalla del asistente | Valor |
|---|---|
| Especificar nombre | `banco-alimentos-vm` |
| Especificar generación | **Generación 2** |
| Asignar memoria | `2048` MB (deja marcada *memoria dinámica*) |
| Configurar funciones de red | **Default Switch** |
| Conectar disco duro virtual | Crear uno nuevo de **25 GB** |
| Opciones de instalación | **Instalar un sistema operativo desde un archivo de imagen de arranque** → elige la ISO |

Pulsa **Finalizar**. **Antes de encenderla**, ajusta dos cosas: clic derecho sobre la VM → **Configuración…**

1. **Seguridad** → *Plantilla*: **Entidad de certificación UEFI de Microsoft** (*Microsoft UEFI Certificate Authority*).
   Sin esto, Ubuntu no arranca (pantalla de error de arranque seguro).
2. **Procesador** → **2** procesadores virtuales.

Pulsa **Aceptar**, luego doble clic en la VM para abrir su ventana y **Iniciar**.

---

## 5. Instalar Ubuntu en la VM

### 5.1 Ubuntu Server

Sigue el instalador con las opciones por defecto (idioma, teclado **Spanish (Latin American)** si es tu caso, red automática, disco completo). En las pantallas importantes:

- **Profile setup:** tu nombre, nombre del servidor (ej. `banco-vm`), **usuario** y contraseña.
  > ⚠️ **Anota el usuario y la contraseña.** Si los olvidas, ve a [Problemas comunes](#11-problemas-comunes).
- **SSH Setup:** marca ✅ **Install OpenSSH server**.
- **Featured server snaps:** no marques nada.

Al terminar, elige **Reboot Now**. Si se queda en *"Please remove the installation medium"*, pulsa Enter.

### 5.2 Ubuntu Desktop

Instala normalmente. Al terminar, sigue el paso 5.3.

### 5.3 Solo Desktop: arrancar en modo texto

La interfaz gráfica consume entre 1 y 1.5 GB de RAM que el servidor no necesita. Abre una terminal en la VM y escribe:
```bash
sudo systemctl set-default multi-user.target
sudo reboot
```
A partir de ahora arranca en una pantalla negra de login. Para volver a la interfaz gráfica: `sudo systemctl set-default graphical.target`.

---

## 6. Primeros comandos en la consola de la VM

La consola de Hyper-V **no permite pegar** con clic derecho ni `Ctrl+V`. Por eso aquí escribiremos **solo lo mínimo a mano** y todo lo demás lo haremos desde VS Code (paso 7), donde sí se puede pegar.

Inicia sesión con tu usuario y escribe:

```bash
sudo apt update
sudo apt install -y openssh-server
hostname
ip -4 -br addr
```

Anota:
- El **hostname** (ej. `banco-vm`).
- La IP de la línea `eth0` (ej. `172.29.19.6/20`; solo la parte antes de la `/`).

> La IP del *Default Switch* **puede cambiar** cuando reinicias Windows. Por eso, en vez de la IP, usaremos el nombre **`<hostname>.mshome.net`** (ej. `banco-vm.mshome.net`), que Windows mantiene actualizado.

**Comprobación** (en **PowerShell de Windows**):
```powershell
Test-NetConnection banco-vm.mshome.net -Port 22
```
Debe decir `TcpTestSucceeded : True`.

---

## 7. Conectar VS Code a la VM por SSH

### 7.1 Registrar la VM en VS Code

1. En VS Code (en Windows, **sin** estar conectado a WSL), pulsa `F1` → **Remote-SSH: Open SSH Configuration File…**
2. Elige `C:\Users\<tu_usuario>\.ssh\config`.
3. Agrega al final (cambia `banco-vm` y `tu_usuario_vm` por los tuyos):

   ```
   # VM Hyper-V del proyecto banco-alimentos.
   # PostgreSQL de la VM queda disponible en localhost:5434.
   Host vm-banco
     HostName banco-vm.mshome.net
     User tu_usuario_vm
     LocalForward 127.0.0.1:5434 localhost:5432
   ```

4. Guarda (`Ctrl+S`).

**¿Qué hace `LocalForward`?** Mientras VS Code esté conectado a la VM, todo lo que en tu equipo se conecte a `localhost:5434` llega al PostgreSQL de la VM, cifrado dentro de SSH. Usamos el **5434** porque:

| Puerto local | Uso |
|---|---|
| 5432 | Reservado para un PostgreSQL que ya tengas en tu equipo (ej. Odoo) |
| 5433 | Base del proyecto en Docker (Guía 1) |
| **5434** | **Base de la VM** |

### 7.2 Evitar que VS Code ocupe el puerto 5432

Al conectarse a la VM, VS Code detecta que PostgreSQL escucha en el 5432 y lo **reenvía solo** al 5432 de tu equipo. Si tienes otro PostgreSQL en ese puerto (ej. Odoo), lo bloquea, o peor, ese programa termina conectado a la base de la VM.

Para evitarlo: `F1` → **Preferences: Open User Settings (JSON)** y agrega dentro de las llaves `{ }`:

```json
"remote.portsAttributes": {
    "5432": {
        "label": "PostgreSQL remoto (no usar 5432 local)",
        "onAutoForward": "ignore"
    }
},
```

Guarda con `Ctrl+S`. Si VS Code marca error, revisa las comas entre ajustes.

### 7.3 Conectarse

1. `F1` → **Remote-SSH: Connect to Host…** → **`vm-banco`**.
2. Si pregunta la plataforma, elige **Linux**.
3. La primera vez preguntará si confías en la huella de la máquina: **Continue**.
4. Escribe la contraseña de tu usuario de la VM (arriba, en la barra de comandos).

**Comprobación:** abajo a la izquierda debe decir **`SSH: vm-banco`**. Abre una terminal (**Terminal → New Terminal**): es la terminal de la VM, y aquí **sí puedes pegar** con `Ctrl+Shift+V` o clic derecho.

> Usa **Archivo → Abrir carpeta** para navegar y editar archivos de la VM desde VS Code.

---

## 8. Instalar y configurar PostgreSQL

Todo esto va en la **terminal de VS Code conectada a la VM**.

> ⚠️ **Pega los bloques de uno en uno**, y los comandos que piden contraseña, **solos**. Si pegas varios comandos y uno pide contraseña, la **siguiente línea pegada se usa como contraseña** y el comando falla.

### 8.1 Instalar

```bash
sudo apt update
sudo apt install -y postgresql git
sudo systemctl enable --now postgresql ssh
```

Guarda la versión instalada en una variable (14 en Ubuntu 22.04, 16 en 24.04):
```bash
PGV=$(ls /etc/postgresql) && echo "PostgreSQL $PGV"
```

### 8.2 Crear el usuario y la base

Cambia `TU_CLAVE` por una contraseña:
```bash
sudo -u postgres psql -c "CREATE USER admin WITH PASSWORD 'TU_CLAVE';"
sudo -u postgres createdb -O admin bancoalimentos
```

> El aviso `could not change directory to "/home/...": Permission denied` es normal: ignóralo.

### 8.3 Cargar el esquema del proyecto

```bash
git clone https://github.com/starlincruz/banco-alimentos.git ~/banco-alimentos
```

Ahora, **solo**, este comando (te pedirá `TU_CLAVE`):
```bash
psql -h localhost -U admin -d bancoalimentos -f ~/banco-alimentos/db/esquema.sql
```

Verás varias líneas `CREATE TABLE`, `CREATE INDEX`, `CREATE VIEW` e `INSERT 0 3`.

> **¿Por qué como `admin` y no con `sudo -u postgres`?** Así las tablas quedan a nombre de `admin`. Si las crea `postgres`, después `admin` no tendría permiso para usarlas.

**Comprobación:**
```bash
psql -h localhost -U admin -d bancoalimentos -c "\dt"
```
Debe mostrar **11 tablas**.

Para no escribir la contraseña cada vez (opcional):
```bash
echo "localhost:5432:bancoalimentos:admin:TU_CLAVE" > ~/.pgpass && chmod 600 ~/.pgpass
```

### 8.4 Permitir conexiones remotas (requisito de la asignatura)

```bash
sudo sed -i "s/^#listen_addresses = 'localhost'/listen_addresses = '*'/" /etc/postgresql/$PGV/main/postgresql.conf
echo "host    bancoalimentos    admin    172.16.0.0/12    scram-sha-256" | sudo tee -a /etc/postgresql/$PGV/main/pg_hba.conf
sudo systemctl restart postgresql
```

- `listen_addresses = '*'`: PostgreSQL acepta conexiones por la red, no solo desde dentro de la VM.
- La línea de `pg_hba.conf` permite al usuario `admin` entrar a `bancoalimentos` desde el rango `172.16.0.0/12`, que cubre cualquier IP que asigne el *Default Switch* de Hyper-V, aunque cambie.

> Si abriste una terminal nueva desde el paso 8.1, la variable `$PGV` se perdió: vuelve a ejecutar la línea `PGV=...`.

### 8.5 Firewall

```bash
sudo ufw allow OpenSSH
sudo ufw allow from 172.16.0.0/12 to any port 5432 proto tcp
sudo ufw --force enable
sudo ufw status
```

> **Siempre** permite `OpenSSH` **antes** de activar el firewall; si no, te quedas fuera de la VM.

**Comprobación de la configuración remota** (en **PowerShell de Windows**):
```powershell
Test-NetConnection banco-vm.mshome.net -Port 5432
```
Debe decir `TcpTestSucceeded : True`.

---

## 9. Verificar desde tu equipo

Con VS Code conectado a `vm-banco`, la base de la VM está en `localhost:5434`.

### Desde WSL

Requiere Windows 11 y que WSL comparta la red de Windows (*modo espejo*). En **PowerShell**, `notepad $HOME\.wslconfig`, y bajo `[wsl2]` agrega:

```ini
[wsl2]
networkingMode=mirrored
```

Guarda y ejecuta `wsl --shutdown`. Después, en la terminal de Ubuntu:

```bash
PGCONNECT_TIMEOUT=5 psql -h localhost -p 5434 -U admin -d bancoalimentos -c "\dt"
```

Debe mostrar las 11 tablas.

> **¿Por qué no se conecta WSL directo a la IP de la VM?** WSL y el *Default Switch* de Hyper-V son redes virtuales separadas y Windows no deja pasar tráfico entre ellas. El túnel SSH de VS Code resuelve eso: la conexión sale desde Windows, que sí ve a la VM.

### Con un cliente gráfico (DBeaver, pgAdmin, extensión de VS Code)

| Campo | Valor |
|---|---|
| Host | `localhost` |
| Puerto | `5434` |
| Base | `bancoalimentos` |
| Usuario | `admin` |
| Contraseña | `TU_CLAVE` |

---

## 10. Uso diario

**Encender:**
1. Administrador de Hyper-V → clic derecho en la VM → **Iniciar**. No hace falta abrir su ventana.
2. VS Code → `F1` → **Remote-SSH: Connect to Host** → `vm-banco`.
3. Mientras esa ventana esté abierta, la base de la VM está en `localhost:5434`.

**Apagar** (desde la terminal de la VM):
```bash
sudo poweroff
```

**Que arranque sola con Windows** (opcional): clic derecho en la VM → **Configuración → Acción de inicio automática** → **Iniciar siempre esta máquina virtual automáticamente**.

**Actualizar el esquema** cuando cambie `db/esquema.sql` en `main`:
```bash
cd ~/banco-alimentos && git pull
sudo -u postgres dropdb bancoalimentos           # ⚠️ borra la base y sus datos
sudo -u postgres createdb -O admin bancoalimentos
psql -h localhost -U admin -d bancoalimentos -f db/esquema.sql
```

---

## 11. Problemas comunes

| Síntoma | Causa | Solución |
|---|---|---|
| La VM no arranca: *"The image's hash and certificate are not allowed"* o similar | Plantilla de arranque seguro incorrecta | Con la VM apagada: *Configuración → Seguridad →* **Entidad de certificación UEFI de Microsoft**. |
| `Get-VM` o el Administrador de Hyper-V dice que no tienes permiso | Tu usuario no administra Hyper-V | Ábrelo **como administrador** o agrégate a *Administradores de Hyper-V* (paso 1). |
| `E: Unable to locate package ...` o *"has no installation candidate"* | No corriste `sudo apt update`, el nombre está mal escrito, o la VM no tiene repositorios | Revisa el nombre (`openssh-server`, no `openssh`). Corre `sudo apt update`. Comprueba internet con `ping -c 2 8.8.8.8`. Si `/etc/apt/sources.list` solo tiene `deb cdrom:`, agrega los repositorios oficiales de tu versión. |
| `ping` falla dentro de la VM | El adaptador de red no está conectado | VM apagada → *Configuración → Adaptador de red →* **Default Switch**. |
| Olvidaste el usuario de la VM | — | Reinicia la VM y pulsa **Esc** repetidamente al arrancar → *Advanced options* → *(recovery mode)* → **root**. Escribe `ls /home`: ese es tu usuario. Para cambiar la contraseña: `mount -o remount,rw /` y `passwd TU_USUARIO`. Luego `reboot`. |
| VS Code no conecta a `vm-banco` | La VM está apagada, o el hostname está mal escrito | En PowerShell: `Test-NetConnection <hostname>.mshome.net -Port 22`. Revisa el `HostName` en `~/.ssh/config`. |
| `git clone` pide usuario y contraseña | El repositorio no es público | Pide a la coordinadora que confirme que el repo es público. |
| `password authentication failed for user "admin"` | La contraseña no coincide | `sudo -u postgres psql -c "ALTER USER admin WITH PASSWORD 'TU_CLAVE';"` |
| `\dt` dice *Did not find any relations* | El esquema no se cargó | Repite el paso 8.3 (el comando `-f`, solo). |
| `/etc/postgresql/14/main/...: No such file` | Tu versión de PostgreSQL es otra | `ls /etc/postgresql` y usa ese número, o define `PGV` (paso 8.1). |
| `ufw` dice *Skipping adding existing rule* | Ya habías corrido ese comando | Es inofensivo. Revisa que `pg_hba.conf` no tenga la regla repetida: `sudo tail -3 /etc/postgresql/$PGV/main/pg_hba.conf`. |
| `psql` a `localhost:5434` se queda "pensando" | VS Code no está conectado a `vm-banco` (no hay túnel) | Conéctate (paso 10). Pulsa `Ctrl+C`. Usa `PGCONNECT_TIMEOUT=5` para que se rinda solo. |
| Tu PostgreSQL local (ej. Odoo) no arranca: puerto 5432 en uso | VS Code reenvió el 5432 de la VM | Pestaña **Ports** → clic derecho en 5432 → **Stop Forwarding Port**. Aplica el paso 7.2 para que no se repita. |
