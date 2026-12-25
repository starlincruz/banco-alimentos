# Cómo contribuir a Banco de Alimentos

## Primero: prepara tu entorno

| Guía | Quién la sigue | Qué obtienes |
|---|---|---|
| [**Guía 1: WSL, Docker y VS Code**](docs/guia-wsl-docker.md) | **Todos los integrantes** | Tu copia del proyecto y tu propia base de datos local para programar y probar. |
| [**Guía 3: Entorno web local**](docs/guia-entorno-web.md) | **Todos los integrantes** | El sistema completo funcionando en `localhost:8080`. |
| [Guía 2: VM en Hyper-V con VS Code](docs/guia-vm-hyperv.md) | Opcional | Un servidor Ubuntu con PostgreSQL y SSH, como el entorno de presentación. |

Cada integrante trabaja con **su propia base local**. Lo que compartimos es el **código** en GitHub.

## Reglas del equipo

1. **Nadie sube cambios directo a `main`.** Trabaja en una rama: `feature/...`, `fix/...`, `docs/...` o `test/...`.
2. Sube tu rama y abre un **pull request** hacia `main`. La coordinadora lo revisa y hace el *merge*.
3. Mensajes de commit claros, con tipo: `feat: registrar donación con fecha de vencimiento`.
4. **Nunca subas `.env`** ni contraseñas. Revisa `git status` antes de cada commit.
5. Si tu cambio modifica `db/esquema.sql`, dilo en el pull request: el resto del equipo tendrá que recrear su base.
6. Antes de abrir el PR, trae lo último de `main` a tu rama (`git merge main`) y comprueba que todo sigue funcionando.

El paso a paso de ramas, commits y pull requests está en la [sección 9 de la Guía 1](docs/guia-wsl-docker.md#9-cómo-trabajar-ramas-y-pull-requests).

## Para la coordinadora

### Dar acceso a un integrante

Repositorio en GitHub → **Settings → Collaborators → Add people** → su usuario de GitHub. El integrante debe **aceptar la invitación** antes de poder subir ramas.

### Proteger `main`

**Settings → Rules → Rulesets → New ruleset → New branch ruleset**:

| Campo | Valor |
|---|---|
| Ruleset Name | `proteger-main` |
| Enforcement status | **Active** |
| Bypass list | **Repository admin**, en modo **For pull requests only** |
| Target branches | **Include default branch** (`main`) |

En **Branch rules**:

- ✅ **Restrict updates**: solo la coordinadora (bypass list) puede cambiar `main`; los integrantes no pueden hacer merge.
- ✅ **Restrict deletions**
- ✅ **Require a pull request before merging** → *Required approvals*: **1**
- ✅ **Block force pushes**
- Opcional: ✅ *Require status checks to pass*, cuando se agregue una revisión automática con GitHub Actions.

Resultado:

| Quién | Push directo a `main` | Abrir PR | Merge |
|---|---|---|---|
| Integrantes | ❌ | ✅ | ❌ |
| Coordinadora, en PR de un integrante | ❌ | — | ✅ tras aprobarlo |
| Coordinadora, en su propio PR | ❌ | ✅ | ✅ marcando el *bypass* al hacer merge (GitHub no permite aprobar el PR propio) |

Para comprobar que funciona: `git commit --allow-empty -m "prueba" && git push` debe fallar con `GH013: Repository rule violations found`. Después, `git reset --hard origin/main` para descartar el commit de prueba.

### Revisar y unir un pull request

1. En la pestaña **Pull requests**, abre el PR y revisa **Files changed**.
2. Para probarlo en tu equipo:
   ```bash
   gh pr checkout <número>
   ```
3. Si hace falta, pide cambios con **Review changes → Request changes**. Si todo está bien, **Approve**.
4. **Merge pull request** y luego **Delete branch**.
5. Actualiza tu copia:
   ```bash
   git switch main && git pull
   ```
