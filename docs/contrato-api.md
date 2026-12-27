---
title: Contrato de API · QBank Preuniversitario
tags: qbank, api
---

# Contrato de API · QBank Preuniversitario

> **Estado:** borrador v0.3 · **Backend:** FastAPI · **Documentación viva:** `http://localhost:8000/docs` (Swagger, generada automáticamente)
> Este documento define las **convenciones** y el **inventario** de endpoints. El detalle de cada endpoint se cierra en la planificación del lunes de la semana en que se construye. Cuando el endpoint ya existe, **Swagger es la fuente de verdad**.

[TOC]

## 1. Convenciones generales

| Aspecto | Convención |
|---|---|
| URL base | `/api/v1` |
| Formato | JSON, `Content-Type: application/json; charset=utf-8` |
| Nombres de rutas | Español, en plural, minúsculas y con guiones: `/intentos-examen` |
| Nombres de campos JSON | `camelCase` (la BD usa `snake_case`; Pydantic convierte con alias) |
| Identificadores | Números enteros (`id`) |
| Fechas | ISO 8601 en UTC: `"2026-12-14T15:30:00Z"`. El frontend las muestra en hora de Lima. |
| Textos con fórmulas | Se envían tal cual con LaTeX (`$...$`); el frontend los muestra con KaTeX. |
| Campos vacíos | Se envían como `null`, no se omiten. |
| Versionado | Un cambio incompatible crea `/api/v2`; en el piloto no debería pasar. |

### 1.1 Métodos HTTP

| Método | Uso | Ejemplo |
|---|---|---|
| `GET` | Leer, sin efectos | `GET /cursos` |
| `POST` | Crear o ejecutar una acción | `POST /sesiones-estudio`, `POST /intentos-examen/{id}/finalizar` |
| `PUT` | Reemplazar un recurso o fijar un valor | `PUT /intentos-examen/{id}/respuestas/{orden}` |
| `PATCH` | Modificar algunos campos | `PATCH /reportes/{id}` |
| `DELETE` | Casi no se usa: el contenido se archiva (RN-02) | — |

Las acciones que no son CRUD se modelan como sub-recurso con verbo: `/preguntas/{id}/enviar-revision`, `/preguntas/{id}/archivar`.

### 1.2 Autenticación y autorización

- Login con `POST /auth/login`: devuelve un **access token JWT** de corta duración `[PENDIENTE: p. ej. 30 min]` y un mecanismo de renovación `[PENDIENTE: refresh token en cookie httpOnly o renovación simple; decidir en el ADR de autenticación]`.
- Las peticiones protegidas envían: `Authorization: Bearer <token>`.
- El token incluye el id del usuario y sus roles. El **rol activo** lo elige el frontend; el backend siempre verifica que el usuario tenga el rol que el endpoint exige (RNF-08).
- Columna **Rol** del inventario: `público` (sin token), `autenticado` (cualquier rol), `estudiante`, `revisor`, `admin`.

### 1.3 Códigos de estado

| Código | Cuándo |
|---|---|
| 200 OK | Lectura o acción correcta con cuerpo de respuesta |
| 201 Created | Recurso creado; el cuerpo devuelve el recurso |
| 204 No Content | Acción correcta sin cuerpo (p. ej. logout) |
| 400 Bad Request | Petición mal formada |
| 401 Unauthorized | Falta el token o es inválido o expiró |
| 403 Forbidden | El token es válido pero el rol no tiene permiso |
| 404 Not Found | No existe, **o pertenece a otro usuario** (no revelar su existencia, RNF-11) |
| 409 Conflict | Choca con el estado actual (p. ej. responder un examen ya finalizado, correo ya registrado) |
| 422 Unprocessable Entity | Datos con formato válido pero que no cumplen reglas de validación |
| 500 Internal Server Error | Error no controlado (nunca debe mostrar detalles internos) |

### 1.4 Formato único de errores

Todas las respuestas de error usan esta forma:

```json
{
  "error": {
    "codigo": "EXAMEN_FINALIZADO",
    "mensaje": "El examen ya terminó y no admite más respuestas.",
    "detalles": null
  }
}
```

- `codigo`: constante en MAYÚSCULAS, estable; el frontend decide qué hacer según este valor.
- `mensaje`: texto en español que puede mostrarse al usuario.
- `detalles`: opcional; en errores de validación, la lista de campos:

```json
{
  "error": {
    "codigo": "VALIDACION",
    "mensaje": "Hay datos inválidos.",
    "detalles": [ { "campo": "email", "mensaje": "El correo no es válido." } ]
  }
}
```

> FastAPI devuelve por defecto otro formato para los errores 422. Se configura un *exception handler* global para que siga esta forma.

**Catálogo inicial de códigos de error** (se amplía en cada rebanada)

| Código | HTTP | Significado |
|---|---|---|
| `VALIDACION` | 422 | Campos inválidos |
| `NO_AUTENTICADO` | 401 | Falta el token o es inválido |
| `SIN_PERMISO` | 403 | El rol no permite la acción |
| `NO_ENCONTRADO` | 404 | El recurso no existe o no es accesible |
| `CREDENCIALES_INVALIDAS` | 401 | Correo o contraseña incorrectos |
| `EMAIL_REGISTRADO` | 409 | El correo ya tiene cuenta |
| `TOKEN_EXPIRADO` | 401 | Enlace de recuperación vencido o usado |
| `SIN_PREGUNTAS` | 409 | No hay preguntas para los filtros elegidos |
| `PREGUNTAS_INSUFICIENTES` | 409 | Un curso no tiene preguntas suficientes para generar el examen del área |
| `SESION_FINALIZADA` | 409 | La sesión de estudio ya terminó |
| `EXAMEN_FINALIZADO` | 409 | El intento de examen ya terminó o expiró |
| `TRANSICION_INVALIDA` | 409 | Cambio de estado no permitido (p. ej. publicar un borrador sin revisión) |
| `PREGUNTA_INCOMPLETA` | 422 | Falta explicación, descarte o alternativa correcta (RN-13) |

### 1.5 Listados y paginación

- Parámetros: `?pagina=1&tamano=20` (máximo 100).
- Respuesta:

```json
{
  "items": [ ... ],
  "pagina": 1,
  "tamano": 20,
  "total": 134
}
```

- Filtros como parámetros de consulta: `GET /admin/preguntas?cursoId=2&estado=observada&estadoRevision=en_revision`.
- Orden: `?orden=creadoEn` o `?orden=-creadoEn` (descendente).

### 1.6 Trabajo en paralelo con mocks

- El frontend guarda mocks con **exactamente** los ejemplos de este documento en `frontend/lib/api/mocks/`.
- Una variable de entorno (`NEXT_PUBLIC_USAR_MOCKS=true`) alterna entre mocks y backend real.
- Si el backend necesita cambiar un contrato ya acordado, **avisa antes** y actualiza este documento.

---

## 2. Inventario de endpoints del piloto

La columna **Sem.** indica la semana del plan en que se construye. **RF** enlaza con el catálogo de requisitos.

### 2.1 Salud del sistema

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| GET | `/salud` | público | Verifica que el backend y la BD responden | — | 1 |

### 2.2 Autenticación y usuarios (`usuarios`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| POST | `/auth/registro` | público | Crea una cuenta de estudiante | RF-01 | 2 |
| POST | `/auth/login` | público | Inicia sesión y devuelve el token | RF-02 | 2 |
| POST | `/auth/logout` | autenticado | Cierra la sesión | RF-04 | 2 |
| POST | `/auth/recuperar` | público | Envía el correo de recuperación | RF-03 | 2 |
| POST | `/auth/restablecer` | público | Fija una nueva contraseña con el token del correo | RF-03 | 2 |
| GET | `/yo` | autenticado | Datos del usuario actual y sus roles | RF-05, RF-07 | 2 |
| PATCH | `/yo` | autenticado | Edita su perfil | RF-07 | 2 |
| GET | `/admin/usuarios` | admin | Lista usuarios (paginado, búsqueda) | RF-06 | 3 |
| PUT | `/admin/usuarios/{id}/roles` | admin | Fija los roles de un usuario | RF-06 | 3 |

### 2.3 Estructura académica (`contenido`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| GET | `/universidades` | autenticado | Lista universidades activas | RF-10 | 1 |
| GET | `/cursos?universidadId=` | autenticado | Lista los cursos de una universidad | RF-10 | 1 |
| GET | `/cursos/{id}/temas?universidadId=` | autenticado | Lista los temas de un curso en una universidad, con conteo de preguntas disponibles | RF-10 | 2 |
| GET | `/areas?universidadId=` | autenticado | Lista las áreas de una universidad | RF-10 | 3 |
| POST / PATCH | `/admin/cursos`, `/admin/cursos/{id}` | admin | Crea o edita cursos del catálogo general | RF-10 | 2 |
| POST / PATCH | `/admin/universidades-cursos`, `/admin/universidades-cursos/{id}` | admin | Asocia un curso a una universidad y fija su orden | RF-10 | 2 |
| POST / PATCH | `/admin/temas`, `/admin/temas/{id}` | admin | Crea o edita temas de un curso en una universidad (`universidadCursoId`) | RF-10 | 2 |
| POST / PATCH | `/admin/areas`, `/admin/areas/{id}` | admin | Crea o edita áreas | RF-10 | 3 |
| PUT | `/admin/areas/{id}/cursos` | admin | Fija la cantidad de preguntas por curso del área | RF-10 | 3 |

> `cursoId` es el curso del catálogo general; `universidadCursoId` es ese curso en una universidad concreta.

### 2.4 Banco de preguntas (`contenido` y `calidad`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| POST | `/admin/importaciones` | admin | Sube un archivo JSON de preguntas; devuelve resumen y errores por fila | RF-11, RF-12 | 2 |
| POST | `/admin/imagenes` | admin | Sube una imagen; devuelve su URL | RF-15 | 2 |
| GET | `/admin/preguntas` | admin, revisor | Lista preguntas con filtros (curso, tema, `estado` de publicación, `estadoRevision` de la versión, dificultad) | — | 2 |
| GET | `/admin/preguntas/{id}` | admin, revisor | Detalle con la versión actual y la versión en preparación, si existen | — | 2 |
| GET | `/admin/preguntas/{id}/versiones` | admin, revisor | Historial de versiones | RF-24 | 3 |
| POST | `/admin/preguntas/{id}/versiones` | admin, revisor | Crea una versión corregida en `borrador`. Si ya hay una en preparación → `TRANSICION_INVALIDA` (409) | RF-18 | 3 |
| POST | `/admin/preguntas/{id}/enviar-revision` | admin | Envía a revisión la versión en `borrador`; el estado de la pregunta no cambia | RF-20 | 2 |
| POST | `/admin/preguntas/{id}/revisiones` | revisor | Aprueba o rechaza, con comentario, la versión `en_revision` | RF-20 | 2 |
| POST | `/admin/preguntas/{id}/archivar` | admin | Archiva la pregunta | RF-19 | 3 |

### 2.5 Modo estudio (`estudio`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| POST | `/sesiones-estudio` | estudiante | Inicia una sesión con filtros | RF-30 | 2 |
| GET | `/sesiones-estudio/{id}/siguiente` | estudiante | Devuelve la siguiente pregunta (sin la clave) | RF-31 | 2 |
| POST | `/sesiones-estudio/{id}/respuestas` | estudiante | Responde y recibe el feedback | RF-32 | 2 |
| POST | `/sesiones-estudio/{id}/finalizar` | estudiante | Cierra la sesión y devuelve el resumen | RF-34 | 2 |

### 2.6 Modo examen (`examenes`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| GET | `/examenes?areaId=&tipo=` | estudiante | Lista los exámenes publicados y los generados por el propio estudiante | RF-41 | 3 |
| POST | `/examenes/generados` | estudiante | Genera un examen aleatorio de un área | RF-51 | 3 |
| GET | `/examenes/{id}` | estudiante | Detalle e instrucciones | RF-41 | 3 |
| POST | `/examenes/{id}/intentos` | estudiante | Inicia un intento (o devuelve el que está en curso) | RF-42, RF-45 | 3 |
| GET | `/intentos-examen/{id}` | estudiante | Estado del intento: preguntas, respuestas guardadas, tiempo restante | RF-45 | 3 |
| PUT | `/intentos-examen/{id}/respuestas/{orden}` | estudiante | Autoguarda una respuesta (o la deja en blanco) | RF-43, RF-44 | 3 |
| POST | `/intentos-examen/{id}/finalizar` | estudiante | Finaliza y calcula el puntaje | RF-46, RF-47 | 3 |
| GET | `/intentos-examen/{id}/resultado` | estudiante | Puntaje, resultados por curso y revisión pregunta por pregunta | RF-48 | 3 |
| GET | `/intentos-examen?examenId=` | estudiante | Lista sus intentos | RF-49, RF-61 | 3 |
| POST / PATCH | `/admin/examenes`, `/admin/examenes/{id}` | admin | Crea o edita un examen `predefinido`, su área y su lista de preguntas | RF-40 | 3 |

### 2.7 Reportes (`calidad`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| POST | `/preguntas/{id}/reportes` | estudiante | Reporta una pregunta | RF-21, RF-23 | 3 |
| GET | `/admin/reportes` | revisor, admin | Bandeja de reportes con filtros | RF-22 | 3 |
| PATCH | `/admin/reportes/{id}` | revisor, admin | Asigna, cambia estado, registra resolución | RF-22 | 3 |

### 2.8 Progreso (`progreso`)

| Método | Ruta | Rol | Descripción | RF | Sem. |
|---|---|---|---|---|---|
| GET | `/progreso/resumen` | estudiante | % de aciertos por curso | RF-60 | 4 |
| GET | `/progreso/cursos/{id}?universidadId=` | estudiante | % de aciertos por tema de un curso en una universidad | RF-60 | 4 |

---

## 3. Contratos detallados (semanas 1 y 2)

### 3.1 `GET /api/v1/cursos?universidadId=1` (esqueleto andante)

**Respuesta 200**
```json
{
  "items": [
    { "universidadCursoId": 11, "cursoId": 1, "nombre": "Aritmética", "orden": 1 },
    { "universidadCursoId": 12, "cursoId": 2, "nombre": "Álgebra", "orden": 2 }
  ],
  "pagina": 1,
  "tamano": 20,
  "total": 2
}
```
> En la semana 1 puede ser público para simplificar el esqueleto; desde la semana 2 exige token.

### 3.2 `POST /api/v1/auth/registro`

**Request**
```json
{
  "nombre": "Lucía",
  "apellido": "Quispe",
  "email": "lucia@example.com",
  "password": "********",
  "rangoEdad": "14_17",
  "carreraInteres": "Medicina Humana",
  "aceptaPolitica": true
}
```
**Respuesta 201**
```json
{
  "id": 15,
  "nombre": "Lucía",
  "apellido": "Quispe",
  "email": "lucia@example.com",
  "roles": ["estudiante"]
}
```
**Errores:** `VALIDACION` (422), `EMAIL_REGISTRADO` (409). Si `aceptaPolitica` es `false` → `VALIDACION`.

### 3.3 `POST /api/v1/auth/login`

**Request**
```json
{ "email": "lucia@example.com", "password": "********" }
```
**Respuesta 200**
```json
{
  "accessToken": "eyJhbGciOi...",
  "tipo": "Bearer",
  "expiraEn": 1800,
  "usuario": {
    "id": 15,
    "nombre": "Lucía",
    "apellido": "Quispe",
    "roles": ["estudiante"]
  }
}
```
**Errores:** `CREDENCIALES_INVALIDAS` (401), con el mismo mensaje exista o no el correo.

### 3.4 `POST /api/v1/auth/recuperar` y `POST /api/v1/auth/restablecer`

```json
// recuperar · Request
{ "email": "lucia@example.com" }
```
**Respuesta 204** siempre, exista o no el correo (no revelar qué correos están registrados).

```json
// restablecer · Request
{ "token": "abc123...", "nuevaPassword": "********" }
```
**Respuesta 204.** **Errores:** `TOKEN_EXPIRADO` (401), `VALIDACION` (422).

### 3.5 `GET /api/v1/yo`

**Respuesta 200**
```json
{
  "id": 15,
  "nombre": "Lucía",
  "apellido": "Quispe",
  "email": "lucia@example.com",
  "rangoEdad": "14_17",
  "carreraInteres": "Medicina Humana",
  "roles": ["estudiante"]
}
```

### 3.6 `POST /api/v1/sesiones-estudio`

**Request**
```json
{ "universidadCursoId": 12, "temaIds": [5, 6], "dificultad": null }
```
**Respuesta 201**
```json
{ "id": 301, "universidadCursoId": 12, "temaIds": [5, 6], "dificultad": null, "preguntasDisponibles": 48 }
```
**Errores:** `SIN_PREGUNTAS` (409) si no hay preguntas publicadas u observadas para el filtro; `VALIDACION` (422) si algún tema no pertenece a ese `universidadCursoId`.

### 3.7 `GET /api/v1/sesiones-estudio/{id}/siguiente`

**Respuesta 200** (la clave y las explicaciones **no** se envían antes de responder)
```json
{
  "preguntaVersionId": 8812,
  "codigo": "ALG-00001",
  "temas": ["Ecuaciones de segundo grado"],
  "dificultad": 2,
  "contexto": null,
  "enunciado": "Halle la suma de raíces de $x^2 - 5x + 6 = 0$.",
  "imagenUrl": null,
  "alternativas": [
    { "id": 1, "letra": "A", "texto": "$5$", "imagenUrl": null },
    { "id": 2, "letra": "B", "texto": "$6$", "imagenUrl": null },
    { "id": 3, "letra": "C", "texto": "$-5$", "imagenUrl": null },
    { "id": 4, "letra": "D", "texto": "$1$", "imagenUrl": null },
    { "id": 5, "letra": "E", "texto": "$-6$", "imagenUrl": null }
  ],
  "progreso": { "respondidas": 7, "disponibles": 48 }
}
```
Si la pregunta tiene contexto:
```json
"contexto": { "id": 40, "tipo": "lectura", "titulo": "El agua en la Amazonía", "contenido": "...", "imagenUrl": null }
```
**Respuesta 204** cuando ya no quedan preguntas sin responder en la sesión.

### 3.8 `POST /api/v1/sesiones-estudio/{id}/respuestas`

**Request**
```json
{ "preguntaVersionId": 8812, "alternativaId": 3, "tiempoSeg": 74 }
```
**Respuesta 201**
```json
{
  "respuestaId": 99120,
  "correcta": false,
  "alternativaElegidaId": 3,
  "alternativaCorrectaId": 1,
  "explicacion": "Por Cardano-Vieta, la suma de raíces es $-\\frac{b}{a} = 5$.",
  "explicacionImagenUrl": null,
  "descartes": [
    { "alternativaId": 2, "letra": "B", "motivo": "Es el producto de las raíces, no la suma." },
    { "alternativaId": 3, "letra": "C", "motivo": "Error de signo al aplicar $-b/a$." },
    { "alternativaId": 4, "letra": "D", "motivo": "Es la diferencia de las raíces." },
    { "alternativaId": 5, "letra": "E", "motivo": "Producto con signo cambiado." }
  ]
}
```
**Errores:** `SESION_FINALIZADA` (409), `VALIDACION` (422) si la alternativa no pertenece a esa versión, `NO_ENCONTRADO` (404) si la sesión es de otro usuario.

### 3.9 `POST /api/v1/sesiones-estudio/{id}/finalizar`

**Respuesta 200**
```json
{
  "respondidas": 12,
  "correctas": 8,
  "porTema": [
    { "temaId": 5, "tema": "Ecuaciones de segundo grado", "respondidas": 7, "correctas": 5 },
    { "temaId": 6, "tema": "Inecuaciones", "respondidas": 5, "correctas": 3 }
  ]
}
```

### 3.10 `POST /api/v1/admin/importaciones` (multipart)

**Request:** `multipart/form-data` con el campo `archivo` (JSON según la plantilla del documento de modelo de datos).
**Respuesta 201**
```json
{
  "importadas": 47,
  "conErrores": 3,
  "errores": [
    { "fila": 12, "codigo": "ALG-00012", "campo": "alternativas", "mensaje": "Tiene dos alternativas correctas." },
    { "fila": 30, "codigo": "FIS-00004", "campo": "temas", "mensaje": "El tema 'Óptica' no existe en el curso Física de la UNMSM." },
    { "fila": 41, "codigo": "ALG-00002", "campo": "codigo", "mensaje": "El código ya existe." }
  ]
}
```

---

## 4. Contratos por definir (semana 3 en adelante)

Se detallan en la planificación del lunes correspondiente. Puntos ya acordados:

- **Generar examen aleatorio** (`POST /examenes/generados` con `{ "areaId": 1 }`): crea un examen `generado` con sus preguntas ya fijas y devuelve 201 con `id`, `nombre`, `areaId`, `duracionMin` y `totalPreguntas`. No inicia el intento: para rendirlo se usa `POST /examenes/{id}/intentos`. Si falta alguna pregunta → `PREGUNTAS_INSUFICIENTES` (409) y no se crea nada (RF-51). La duración depende de P-02.
- **Examen generado por otro estudiante**: cualquier ruta sobre él responde `NO_ENCONTRADO` (404) (RNF-11).
- **Iniciar examen** (`POST /examenes/{id}/intentos`): si ya hay un intento `en_curso` sin vencer, devuelve ese mismo (200) en lugar de crear otro (201).
- **Estado del intento** (`GET /intentos-examen/{id}`): incluye `segundosRestantes`, calculados por el servidor a partir de `fin_programado` (RNF-04).
- **Autoguardado** (`PUT .../respuestas/{orden}` con `{ "alternativaId": 3 | null, "marcadaRevisar": false }`): idempotente. Si llega después de `fin_programado` → `EXAMEN_FINALIZADO` (409) y el intento pasa a `expirado` (RN-08).
- **Reporte** (`POST /preguntas/{id}/reportes` con `{ "preguntaVersionId", "tipo", "descripcion" }`): si la pregunta estaba `publicada`, pasa a `observada` (RF-23).

## 5. Historial del documento

| Versión | Fecha | Cambio | Autor |
|---|---|---|---|
| 0.1 | 13/12/2026 | Borrador inicial: convenciones, inventario y contratos de semanas 1–2 | `[nombre]` |
| 0.2 | 24/12/2026 | Estados de publicación y de revisión separados en el banco de preguntas; `SIN_PREGUNTAS` incluye las observadas | `[nombre]` |
| 0.3 | 24/12/2026 | Cursos por universidad (`universidadCursoId`), áreas y exámenes aleatorios; `/sesiones-estudio/{id}/intentos` pasa a `/respuestas` | `[nombre]` |
