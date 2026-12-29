# Guía: trabajar la documentación con GitHub + Live Share

> Para el equipo de QBank. Pensada para quien **nunca** ha trabajado así. Si sigues los pasos en orden, el lunes estás listo.
> Tiempo estimado: 30–45 minutos la primera vez.

## Índice

1. [La idea en 1 minuto](#1-la-idea-en-1-minuto)
2. [Conceptos básicos](#2-conceptos-básicos)
3. [Preparar tu computadora (todos)](#3-preparar-tu-computadora-todos)
4. [Crear el repositorio (solo una persona)](#4-crear-el-repositorio-solo-una-persona)
5. [Clonar el repositorio (todos)](#5-clonar-el-repositorio-todos)
6. [El ciclo de trabajo diario](#6-el-ciclo-de-trabajo-diario)
7. [Cerrar una versión: pull request y squash merge](#7-cerrar-una-versión-pull-request-y-squash-merge)
8. [Editar juntos en tiempo real con Live Share](#8-editar-juntos-en-tiempo-real-con-live-share)
9. [Cómo combinamos todo](#9-cómo-combinamos-todo)
10. [Conflictos: qué son y cómo resolverlos](#10-conflictos-qué-son-y-cómo-resolverlos)
11. [Problemas frecuentes](#11-problemas-frecuentes)
12. [Chuleta de comandos](#12-chuleta-de-comandos)

---

## 1. La idea en 1 minuto

- Los documentos (`.md`) viven en un **repositorio de GitHub**, junto con el código.
- Cada uno edita en su computadora con **VS Code** y guarda sus avances con **commits** en una **rama** de trabajo. Puedes hacer todos los commits que quieras, aunque sea por un espacio: no ensucian nada.
- Cuando terminamos algo (por ejemplo, el modelo de datos v0.2), abrimos un **pull request** y lo fusionamos con **squash merge**: todos esos commits chiquitos se convierten en **uno solo** en la rama principal (`main`).
- Cuando queremos escribir **todos a la vez** (sesiones de diseño), usamos **Live Share**: uno comparte su VS Code y los demás editan el mismo archivo en tiempo real, como en Google Docs.

```mermaid
flowchart LR
    A[Rama de trabajo<br/>muchos commits pequeños] -->|pull request<br/>+ squash merge| B[main<br/>1 commit limpio]
    C[Sesión Live Share<br/>todos editan a la vez] -->|el anfitrión hace commit| A
```

---

## 2. Conceptos básicos

| Concepto | Qué es | Analogía |
|---|---|---|
| **Git** | Programa que guarda el historial de cambios de una carpeta | El "historial de versiones" de Google Docs, pero para todo un proyecto |
| **GitHub** | Sitio web donde guardamos el repositorio compartido | Google Drive para proyectos con Git |
| **Repositorio (repo)** | La carpeta del proyecto con todo su historial | — |
| **Clonar** | Descargar el repo a tu computadora | Descargar la carpeta compartida |
| **Commit** | Un punto guardado en el historial, con un mensaje | Una "versión guardada" con nombre |
| **Push** | Subir tus commits a GitHub | Sincronizar hacia la nube |
| **Pull** | Bajar los commits de los demás | Sincronizar desde la nube |
| **Rama (branch)** | Una línea de trabajo paralela | Una copia del documento para hacer cambios sin tocar el original |
| **main** | La rama principal: la versión "oficial" | El documento original |
| **Pull request (PR)** | Una solicitud para fusionar una rama con `main`; los demás revisan antes | "Propongo estos cambios, ¿los aprueban?" |
| **Squash merge** | Fusionar una rama juntando todos sus commits en uno solo | Entregar solo la versión final, no cada borrador |
| **Conflicto** | Dos personas cambiaron la misma línea y Git no sabe cuál dejar | Dos personas editando la misma frase sin verse |
| **Live Share** | Extensión de VS Code para editar los mismos archivos en tiempo real | Google Docs dentro de VS Code |

---

## 3. Preparar tu computadora (todos)

### 3.1 Crea tu cuenta de GitHub

1. Entra a [github.com](https://github.com) y regístrate (si ya tienes cuenta, sáltate este paso).
2. **Recomendado:** solicita el **GitHub Student Developer Pack** con tu correo universitario en [education.github.com/pack](https://education.github.com/pack). Incluye GitHub Pro gratis mientras seas estudiante, que permite **proteger la rama `main` en repositorios privados** (ver 4.3). La aprobación puede tardar unos días: pídelo hoy.

### 3.2 Instala las herramientas

| Herramienta | Dónde | Notas |
|---|---|---|
| **Git** | [git-scm.com/downloads](https://git-scm.com/downloads) | En Windows, deja las opciones por defecto del instalador. |
| **VS Code** | [code.visualstudio.com](https://code.visualstudio.com) | — |

Comprueba que Git quedó instalado. Abre una terminal (en VS Code: menú **Terminal → New Terminal**) y escribe:

```bash
git --version
```

Debe mostrar algo como `git version 2.x.x`.

### 3.3 Dile a Git quién eres (una sola vez)

En la terminal, con **tu** nombre y el **mismo correo de tu cuenta de GitHub**:

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tucorreo@ejemplo.com"
git config --global init.defaultBranch main
git config --global pull.rebase false
```

> En Windows, agrega también esta línea para evitar problemas con los saltos de línea entre Windows, Mac y Linux:
> ```bash
> git config --global core.autocrlf true
> ```

### 3.4 Instala estas extensiones de VS Code

Abre la pestaña **Extensions** (icono de cuadrados en la barra izquierda o `Ctrl+Shift+X`) y busca:

| Extensión | Para qué |
|---|---|
| **Live Share** (Microsoft) | Editar en tiempo real (sección 8) |
| **Markdown Preview Mermaid Support** (Matt Bierner) | Ver los diagramas Mermaid en la vista previa |
| **GitHub Pull Requests** (GitHub) | Crear y revisar pull requests sin salir de VS Code (opcional) |

### 3.5 Conecta VS Code con tu cuenta de GitHub

1. En VS Code, haz clic en el icono de **cuenta** (abajo a la izquierda) → **Sign in with GitHub** (o "Backup and Sync Settings" → GitHub).
2. Se abre el navegador; autoriza el acceso.

Así VS Code podrá hacer push y pull sin pedirte contraseña cada vez.

---

## 4. Crear el repositorio (solo una persona)

> Lo hace **una sola persona** (sugerido: Dev B, responsable de Docker y CI). Los demás esperan la invitación.

### 4.1 Crear el repo

1. En GitHub: botón **New** (o el **+** arriba a la derecha → **New repository**).
2. Configura:
   - **Repository name:** `qbank`
   - **Visibility:** **Private** (recomendado)
   - Marca **Add a README file**.
   - **Add .gitignore:** elige `Python` (luego agregaremos lo de Node).
3. **Create repository**.

### 4.2 Invitar al equipo

1. En el repo: **Settings → Collaborators** (puede pedir tu contraseña).
2. **Add people** → escribe el usuario de GitHub de cada compañero → **Add**.
3. Cada compañero recibe un correo y debe **aceptar la invitación**.

### 4.3 Subir los documentos iniciales

Esto se hace **antes** de proteger `main` (4.5), porque es la única vez que se sube algo directo a `main`.

1. En tu computadora, crea una carpeta llamada `docs` y pon dentro los archivos: `catalogo-requisitos.md`, `modelo-datos.md`, `contrato-api.md`, `arc42.md` y `guia-github-live-share.md`.
2. En el repo, en GitHub: **Add file → Upload files**.
3. **Arrastra la carpeta `docs` completa** a la página (así se conserva la carpeta).
4. Abajo, en *Commit changes*, escribe `docs: documentos iniciales` y elige **Commit directly to the main branch** → **Commit changes**.

### 4.4 Permitir solo "squash merge"

1. **Settings → General →** baja hasta **Pull Requests**.
2. Deja marcada solo **Allow squash merging** y desmarca *Allow merge commits* y *Allow rebase merging*.
3. En **Default commit message** de squash, elige **Pull request title**.
4. Marca **Automatically delete head branches** (borra la rama al fusionar el PR).

### 4.5 Proteger la rama `main`

Así nadie sube cambios directo a `main` por accidente: todo pasa por pull request.

1. **Settings → Branches → Add branch ruleset** (o **Add classic branch protection rule**).
2. Nombre de la regla: `proteger-main`. **Target branches:** `main` (Include default branch).
3. Activa:
   - **Require a pull request before merging** → **Required approvals: 1**.
   - **Block force pushes**.
4. **Enforcement status: Active** → **Create**.

> **Importante:** en una cuenta gratuita, GitHub solo permite proteger ramas en **repositorios públicos**. Para un repo **privado** se necesita GitHub Pro, que viene gratis con el Student Developer Pack (3.1). Si todavía no lo tienen, el repo funciona igual: solo acuerden **no hacer push directo a `main`** hasta activar la protección.

---

## 5. Clonar el repositorio (todos)

1. En GitHub, en la página del repo: botón verde **Code** → copia la URL **HTTPS** (termina en `.git`).
2. En VS Code: `Ctrl+Shift+P` → escribe **Git: Clone** → pega la URL.
3. Elige una carpeta en tu computadora (por ejemplo, `Documentos/proyectos`).
4. Cuando pregunte, **Open** el repositorio.

Listo: ahora tienes la carpeta `qbank` en tu computadora, conectada a GitHub.

---

## 6. El ciclo de trabajo diario

### 6.1 Regla de oro de las ramas

> **Una rama por tema, de vida corta.** Ejemplo: `docs/modelo-datos-v02`. Cuando se fusiona, se borra. Para el siguiente tema, se crea otra desde `main` actualizado.

¿Por qué no una rama `docs` permanente? Porque el **squash merge** crea en `main` un commit nuevo que la rama vieja no reconoce. Si la reutilizas, el siguiente pull request vuelve a mostrar cambios ya fusionados y aparecen conflictos raros. Ramas nuevas = cero problemas.

**Nombres de ramas:**

| Tipo | Formato | Ejemplo |
|---|---|---|
| Documentación | `docs/<tema>` | `docs/catalogo-v02`, `docs/arc42-contexto` |
| Funcionalidad (más adelante) | `feature/<tema>` | `feature/modo-estudio` |
| Corrección | `fix/<tema>` | `fix/autoguardado` |

Varias personas **pueden trabajar en la misma rama** (por ejemplo, todos en `docs/sesion-dia2`), siempre que hagan `pull` antes de empezar y antes de hacer `push`.

### 6.2 El ciclo, paso a paso

Puedes hacerlo con **comandos** o con los **botones de VS Code**. Ambos hacen lo mismo.

| Paso | Comando | En VS Code |
|---|---|---|
| **1. Actualiza `main`** | `git switch main`<br>`git pull` | Abajo a la izquierda, clic en el nombre de la rama → `main`. Luego icono ↻ (Sync) |
| **2. Crea tu rama** (o entra a una existente) | `git switch -c docs/modelo-datos-v02`<br>*(existente: `git switch docs/modelo-datos-v02` y `git pull`)* | Clic en el nombre de la rama → **Create new branch...** |
| **3. Edita** los archivos y guarda (`Ctrl+S`) | — | — |
| **4. Revisa qué cambió** | `git status` | Pestaña **Source Control** (`Ctrl+Shift+G`) |
| **5. Haz commit** | `git add .`<br>`git commit -m "docs: agrega tabla reporte"` | Escribe el mensaje arriba y pulsa **Commit** (si pregunta, "Yes" para incluir todos los cambios) |
| **6. Sube tus cambios** | `git push`<br>*(la primera vez: `git push -u origin docs/modelo-datos-v02`)* | Botón **Sync Changes** / **Publish Branch** |

Repite los pasos 3 a 6 todas las veces que quieras. **Haz commit seguido**: es tu red de seguridad.

> **Antes de empezar a trabajar cada día, y antes de hacer push:** `git pull` en tu rama. Así recibes lo que hicieron los demás y evitas conflictos.

### 6.3 Mensajes de commit

Formato corto: `tipo: qué hiciste`, en presente.

```
docs: agrega diccionario de la tabla intento
docs: corrige estados de reporte
docs: mueve archivos a la carpeta docs
```

En una rama de trabajo los mensajes pueden ser informales; el que importa es el **título del pull request**, porque será el único commit que quede en `main`.

### 6.4 Ejemplo completo

Dev A va a completar el diccionario de la tabla `reporte`:

```bash
git switch main
git pull
git switch -c docs/modelo-datos-v02
# ...edita docs/modelo-datos.md y guarda...
git add .
git commit -m "docs: completa diccionario de reporte"
# ...sigue editando...
git add .
git commit -m "docs: agrega estados de reporte"
git push -u origin docs/modelo-datos-v02
```

Cuando el tema está listo, abre el pull request (sección 7).

---

## 7. Cerrar una versión: pull request y squash merge

Cuando un tema está listo para ser "oficial":

### 7.1 Abrir el pull request

1. Haz `push` de tu último commit.
2. En GitHub aparece un aviso amarillo **"docs/... had recent pushes" → Compare & pull request**. (O ve a la pestaña **Pull requests → New pull request**, base: `main`, compare: tu rama.)
3. **Título:** será el commit final en `main`. Que sea claro:
   `docs: modelo de datos v0.2 (tablas de calidad y exámenes)`
4. **Descripción:** qué cambió y qué deben revisar. Puedes usar esta plantilla:

   ```markdown
   ## Qué cambia
   - Agrega diccionario de las tablas de calidad.
   - Define estados de reporte.

   ## Qué revisar
   - ¿Los estados de reporte cubren lo que pidió el área académica?

   ## Pendientes que quedan abiertos
   - P-03: cálculo del puntaje.
   ```
5. En **Reviewers** (derecha) elige al menos a un compañero → **Create pull request**.

### 7.2 Revisar un pull request (el revisor)

1. Pestaña **Files changed**: ves en verde lo agregado y en rojo lo borrado.
2. Para comentar una línea, pasa el mouse sobre ella → **+** → escribe → **Start a review**.
3. Al terminar: **Review changes** → **Approve** (o **Request changes** con tus comentarios).

Si se piden cambios, el autor los hace en la **misma rama**, hace commit y push: el PR se actualiza solo.

### 7.3 Fusionar con squash merge

1. Con la aprobación, pulsa **Squash and merge**.
2. Revisa el título del commit → **Confirm squash and merge**.
3. La rama se borra automáticamente (4.4).

### 7.4 Después de fusionar (todos)

```bash
git switch main
git pull
git branch -d docs/modelo-datos-v02   # borra tu copia local de la rama
```

> Si `git branch -d` dice que la rama "no está fusionada", es normal con squash merge. Usa `git branch -D docs/modelo-datos-v02` (con D mayúscula) **solo si ya confirmaste en GitHub que el PR se fusionó**.

---

## 8. Editar juntos en tiempo real con Live Share

### 8.1 Cómo funciona

- Una persona es el **anfitrión (host)**: comparte la carpeta del proyecto desde su VS Code.
- Los demás son **invitados (guests)**: se unen con un enlace y editan los mismos archivos, viendo los cursores de todos.
- **Los archivos solo existen en la computadora del anfitrión.** Los invitados editan "a distancia". Por eso, **al terminar, el anfitrión hace commit y push**. Los invitados no hacen commit de lo editado en la sesión.

### 8.2 Configuración (una sola vez)

1. Ya instalaste la extensión **Live Share** (3.4). En la barra izquierda aparece su icono (una flecha circular).
2. **Solo el anfitrión**, para permitir más de 5 invitados (opcional con 4 personas, pero útil si se suman el área académica u otros):
   `Ctrl+Shift+P` → **Preferences: Open User Settings (JSON)** → agrega:

   ```json
   "liveshare.increasedGuestLimit": true
   ```

### 8.3 Iniciar una sesión (anfitrión)

1. Abre la carpeta `qbank` en VS Code y **cambia a la rama de la sesión** (por ejemplo, `docs/sesion-dia2`), con `git pull` hecho.
2. Clic en **Live Share** en la barra inferior (o en su icono → **Share**).
3. La primera vez pide iniciar sesión: elige **GitHub**.
4. Se copia un **enlace** al portapapeles. Pégalo en el chat del equipo.
5. Cuando alguien se une, aparece una notificación: **Accept**.

### 8.4 Unirse a una sesión (invitado)

1. Abre el enlace que compartió el anfitrión.
2. Elige **Open in VS Code** (recomendado) o **Continue in browser** (si no tienes VS Code a mano).
3. Inicia sesión con GitHub si lo pide.
4. Ya puedes abrir y editar los archivos del anfitrión.

### 8.5 Funciones útiles durante la sesión

| Función | Cómo |
|---|---|
| Ver quién está | Pestaña Live Share → lista de participantes |
| **Seguir** a alguien (tu pantalla va adonde va esa persona) | Clic en su nombre en la lista |
| **Pedir que todos te sigan** (para explicar algo) | Icono **Focus participants** en la pestaña Live Share |
| Ver la vista previa del Markdown con diagramas | Abre el `.md` y pulsa `Ctrl+Shift+V` (o `Ctrl+K V` para verla al costado) |
| Sesión de solo lectura (para presentar) | Anfitrión: al iniciar, elige **Share (read-only)** |
| Expulsar a alguien | Clic derecho en su nombre → **Remove participant** |
| Hablar | Live Share no trae audio: usen Discord, Meet o WhatsApp en paralelo |

### 8.6 Terminar la sesión (anfitrión)

1. Asegúrate de que todos guardaron (`Ctrl+S`).
2. **Stop collaboration session** (en la pestaña Live Share o la barra inferior).
3. Haz commit y push de lo trabajado:
   ```bash
   git add .
   git commit -m "docs: sesión día 2 - modelo de datos y contratos"
   git push
   ```
4. Avisa en el chat; los demás hacen `git pull` en esa rama si van a seguir trabajando.

### 8.7 Seguridad

- Comparte el enlace **solo con el equipo**. Quien entra puede ver y editar los archivos compartidos y, si lo permites, usar tu terminal.
- No compartas la terminal salvo que haga falta.
- Termina la sesión cuando acaben; no la dejes abierta.

> Microsoft mantiene Live Share en "modo mantenimiento" (funciona, pero no agrega funciones nuevas). Si algún día deja de servir, la alternativa es seguir con ramas y pull requests, o editar por turnos.

---

## 9. Cómo combinamos todo

| Situación | Qué usamos |
|---|---|
| **Sesión de diseño** (todos a la vez, p. ej. día 2: modelo de datos y contratos) | **Live Share**, con un anfitrión. Al final, el anfitrión hace commit y push. |
| **Trabajo individual** (cada uno avanza su documento) | **Tu propia rama** (`docs/catalogo-v02`), commits libres, push al terminar el día. |
| **Cerrar una versión** ("el modelo de datos v0.2 está listo") | **Pull request + squash merge** a `main`, con revisión de al menos un compañero. |
| **Cambio rápido** (una errata) | Editor web de GitHub (tecla `.` en el repo) → crea rama y PR desde ahí. |
| **Pedido del área académica** (no usan Git) | Abren un **Issue** en GitHub, o lo dicen por el chat y el responsable del documento lo registra. |

**Responsables sugeridos de cada documento** (quien integra los cambios y abre el PR):

| Documento | Responsable |
|---|---|
| `docs/catalogo-requisitos.md` | Dev D (con el área académica) |
| `docs/modelo-datos.md` | Dev A |
| `docs/contrato-api.md` | Dev A + Dev C (back + front) |
| `docs/arc42.md` | Dev B |

> Para evitar conflictos: si dos personas van a tocar **el mismo documento** a la vez, mejor háganlo en una sesión de Live Share que cada uno por su lado.

---

## 10. Conflictos: qué son y cómo resolverlos

### 10.1 Qué es un conflicto

Ocurre cuando **dos personas cambian las mismas líneas** de un archivo en commits distintos y Git no sabe cuál conservar. **No es grave ni se pierde nada**: Git te muestra las dos versiones y tú eliges.

Suele aparecer al hacer `git pull` o en un pull request.

### 10.2 Cómo se ve

```text
<<<<<<< HEAD
| estado | text | NN | `abierto`, `en_revision`, `resuelto` |
=======
| estado | text | NN | `abierto`, `en_revision`, `resuelto`, `descartado` |
>>>>>>> origin/docs/modelo-datos-v02
```

- Entre `<<<<<<<` y `=======`: **tu** versión.
- Entre `=======` y `>>>>>>>`: la versión **del otro**.

### 10.3 Resolverlo en VS Code

1. VS Code marca el archivo en **Source Control** como "Merge Changes".
2. Ábrelo. Sobre el conflicto verás opciones: **Accept Current Change** (la tuya), **Accept Incoming Change** (la del otro), **Accept Both Changes**, o edita a mano para dejar la versión correcta. También puedes pulsar **Resolve in Merge Editor** para una vista más cómoda.
3. Asegúrate de que no queden marcas `<<<<<<<`, `=======`, `>>>>>>>`.
4. Guarda, y luego:
   ```bash
   git add .
   git commit -m "docs: resuelve conflicto en tabla reporte"
   git push
   ```

> Si no sabes cuál versión es la correcta, **pregunta al compañero** antes de elegir.

### 10.4 Cómo evitarlos

- `git pull` antes de empezar y antes de hacer push.
- Commits y push frecuentes (no acumules un día entero de cambios).
- Acordar quién edita qué documento, o editar juntos con Live Share.

---

## 11. Problemas frecuentes

| Mensaje o situación | Qué significa | Solución |
|---|---|---|
| `! [rejected] ... (fetch first)` o `non-fast-forward` al hacer push | Alguien subió cambios a esa rama antes que tú | `git pull`, resuelve conflictos si hay, y vuelve a hacer `git push` |
| `Authentication failed` | VS Code o Git no tienen tu sesión de GitHub | Vuelve a iniciar sesión en VS Code (3.5). En la terminal, Git abrirá el navegador para autenticarte. |
| `protected branch hook declined` / `push declined` | Intentaste hacer push directo a `main` | Bien: la protección funciona. Crea una rama con tus commits (siguiente fila) |
| Hiciste commits en `main` por error (aún sin push) | — | `git switch -c docs/mi-tema` (tus commits pasan a la nueva rama) y luego `git branch -f main origin/main` para dejar `main` como en GitHub |
| `error: Your local changes would be overwritten` al cambiar de rama | Tienes cambios sin commit | Haz commit antes de cambiar de rama (o `git stash` para guardarlos temporalmente y `git stash pop` para recuperarlos) |
| `fatal: not a git repository` | Abriste la terminal fuera de la carpeta del repo | En VS Code: **File → Open Folder** → la carpeta `qbank` |
| Los diagramas Mermaid no se ven en la vista previa | Falta la extensión | Instala *Markdown Preview Mermaid Support* (3.4). En GitHub se ven sin hacer nada. |
| No sé en qué rama estoy | — | `git branch` (la que tiene `*`) o mira abajo a la izquierda en VS Code |
| Quiero ver el historial | — | `git log --oneline` o la sección **Timeline** en VS Code |

> **Lo único que no debes hacer** sin preguntar al equipo: `git push --force`, `git reset --hard` sobre una rama compartida, o borrar ramas de otros. Pueden borrar trabajo ajeno.

---

## 12. Chuleta de comandos

```bash
# --- Empezar el día ---
git switch main
git pull
git switch -c docs/mi-tema          # rama nueva
# o, si la rama ya existe:
git switch docs/mi-tema
git pull

# --- Mientras trabajas ---
git status                          # qué cambió
git add .                           # preparar todos los cambios
git commit -m "docs: qué hice"      # guardar un punto en el historial
git push                            # subir (1.ª vez: git push -u origin docs/mi-tema)

# --- Después de que fusionan tu PR ---
git switch main
git pull
git branch -D docs/mi-tema          # solo si el PR ya está fusionado en GitHub

# --- Consultas ---
git branch                          # ramas locales y en cuál estás
git log --oneline                   # historial resumido
```

**Checklist para el lunes**

- [ ] Cuenta de GitHub creada y Student Developer Pack solicitado.
- [ ] Git y VS Code instalados; `git config` hecho (3.3).
- [ ] Extensiones Live Share y Markdown Preview Mermaid Support instaladas.
- [ ] Invitación al repo aceptada y repo clonado.
- [ ] Prueba en equipo: una sesión de Live Share de 10 minutos, un commit, un PR y un squash merge con un cambio pequeño (por ejemplo, poner tu nombre en el README).
