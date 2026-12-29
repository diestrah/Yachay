---
title: Modelo de datos · QBank Preuniversitario
tags: qbank, base-de-datos
---

# Modelo de datos · QBank Preuniversitario

> **Estado:** borrador v0.5 · **Motor:** PostgreSQL 16 · **Responsable:** Dev A · **Relacionado:** catálogo de requisitos, contrato de API

[TOC]

## 1. Convenciones

| Aspecto | Convención | Ejemplo |
|---|---|---|
| Idioma | Español, sin tildes ni ñ en nombres técnicos | `anio`, `pregunta_version` |
| Estilo | `snake_case`, tablas en singular | `intento_examen` |
| Clave primaria | `id` de tipo `bigint` autoincremental (`GENERATED ALWAYS AS IDENTITY`) | `pregunta.id` |
| Clave foránea | `<tabla>_id` | `curso_id` |
| Tablas de relación | `<tabla1>_<tabla2>` | `pregunta_tema` |
| Fechas | `timestamptz` (con zona horaria), guardadas en UTC | `creado_en` |
| Auditoría | Toda tabla tiene `creado_en`; las editables también `actualizado_en` | — |
| Valores fijos | Tipo `text` con restricción `CHECK` (más fácil de migrar que `ENUM`) | `estado text CHECK (estado IN (...))` |
| Borrado | No se borra contenido académico ni intentos: se archiva o se cambia de estado | RN-02 |
| Cambios de esquema | Solo mediante migraciones de Alembic, nunca a mano | — |

## 2. Decisiones estructurales

Estas decisiones son caras de cambiar. Cada una debe tener su ADR.

| # | Decisión | Por qué | Requisitos |
|---|---|---|---|
| D-01 | **Las preguntas se versionan.** El contenido (enunciado, explicación, alternativas) vive en `pregunta_version`; `pregunta` guarda la identidad, la clasificación y el estado de publicación. | Historial de cambios y auditoría. | RN-03, RF-18, RF-24 |
| D-02 | **Los intentos apuntan a la versión**, no a la pregunta. | El historial del estudiante muestra exactamente lo que vio. | RN-04 |
| D-03 | **Las alternativas pertenecen a una versión.** Al crear una versión nueva se copian sus alternativas. | Corregir una alternativa no altera intentos pasados. | RN-03, RN-04 |
| D-04 | **La clasificación no se versiona.** Temas y dificultad están en `pregunta`. | Reclasificar no cambia lo que el estudiante vio. | RF-13, RF-17 |
| D-05 | **Una pregunta pertenece a un curso general y a uno o varios temas** de ese curso. Sus temas indican en qué universidades aplica. | Filtros por curso simples; una pregunta puede servir a varias universidades. | RF-13, RF-96 |
| D-06 | **El contexto (lectura, imagen, caso) es una entidad aparte**, opcional en la pregunta. En el piloto no se versiona; sus cambios se registran en el log de auditoría. | Varias preguntas comparten una lectura. | RF-14 |
| D-07 | **Las fórmulas se guardan como LaTeX dentro del texto**, delimitadas con `$...$` (en línea) y `$$...$$` (en bloque). | Un solo campo de texto; KaTeX las muestra en el frontend. | RF-15 |
| D-08 | **Las imágenes se guardan como archivos** fuera de la base de datos; en la BD solo va su URL o ruta. | La BD no crece con binarios. En local: carpeta servida por el backend. | RF-15 |
| D-09 | **El tiempo del examen lo controla el servidor** con `fin_programado` en el intento. | El dispositivo del estudiante no puede alterar el tiempo. | RNF-04, RN-08 |
| D-10 | **Las respuestas del examen se crean al iniciar el intento** (una fila por pregunta, sin alternativa) y se actualizan al responder. | El autoguardado es un `UPDATE` simple y el orden queda fijo. | RF-44, RF-45 |
| D-11 | **Los cursos son generales y se asocian a las universidades (N:M)** mediante `universidad_curso`. Los temas pertenecen a ese par, no al curso solo. El piloto solo tiene UNMSM. | Un curso existe en varias universidades, pero cada una evalúa temas distintos. | RF-10, RNF-12 |
| D-12 | **El estado de publicación y el de revisión van separados.** `pregunta.estado` dice si los estudiantes la ven; `pregunta_version.estado` dice en qué punto de la revisión está cada versión. | Una pregunta observada sigue disponible con su versión actual mientras se revisa la corregida. | RN-01, RN-05, RF-18, RF-20, RF-23 |
| D-13 | **Cada examen es de un área**, y `area_curso` guarda cuántas preguntas de cada curso lleva esa área. | En la UNMSM hay áreas A–E y el prospecto da el total de preguntas por curso, que cambia según el área. | RF-40 |
| D-14 | **Un examen aleatorio se guarda como un examen más** (`tipo = generado`), con sus preguntas fijas en `examen_pregunta`. | Se puede repetir el mismo examen y comparar intentos. | RF-49 |
| D-15 | **Autenticación propia**: la contraseña (como hash) y la recuperación de acceso se guardan en nuestra base de datos. | Decisión del equipo. | RF-03, RNF-06 |

## 3. Diagrama entidad-relación

```mermaid
erDiagram
    USUARIO ||--o{ USUARIO_ROL : tiene
    ROL ||--o{ USUARIO_ROL : asignado
    UNIVERSIDAD ||--o{ UNIVERSIDAD_CURSO : ofrece
    CURSO ||--o{ UNIVERSIDAD_CURSO : ofrecido
    UNIVERSIDAD_CURSO ||--o{ TEMA : conforma
    UNIVERSIDAD ||--o{ AREA : tiene
    AREA ||--o{ AREA_CURSO : distribuye
    UNIVERSIDAD_CURSO ||--o{ AREA_CURSO : incluye
    AREA ||--o{ EXAMEN : tiene
    USUARIO |o--o{ EXAMEN : genera
    CURSO ||--o{ PREGUNTA : agrupa
    PREGUNTA ||--|{ PREGUNTA_TEMA : clasifica
    TEMA ||--o{ PREGUNTA_TEMA : clasifica
    CONTEXTO |o--o{ PREGUNTA : comparte
    PREGUNTA ||--|{ PREGUNTA_VERSION : versiona
    PREGUNTA_VERSION ||--|{ ALTERNATIVA : tiene
    PREGUNTA_VERSION ||--o{ REVISION : recibe
    USUARIO ||--o{ SESION_ESTUDIO : inicia
    SESION_ESTUDIO ||--o{ RESPUESTA_ESTUDIO : contiene
    PREGUNTA_VERSION ||--o{ RESPUESTA_ESTUDIO : responde
    EXAMEN ||--|{ EXAMEN_PREGUNTA : contiene
    PREGUNTA ||--o{ EXAMEN_PREGUNTA : incluida
    USUARIO ||--o{ INTENTO_EXAMEN : rinde
    EXAMEN ||--o{ INTENTO_EXAMEN : tiene
    INTENTO_EXAMEN ||--|{ RESPUESTA_EXAMEN : guarda
    PREGUNTA_VERSION ||--o{ RESPUESTA_EXAMEN : presenta
    PREGUNTA ||--o{ REPORTE : recibe
    USUARIO ||--o{ REPORTE : envia
    USUARIO ||--o{ AUDITORIA : realiza
```

**Módulo dueño de cada tabla** (regla del monolito modular: solo el dueño escribe en ella):

| Módulo | Tablas |
|---|---|
| `usuarios` | usuario, rol, usuario_rol, token_recuperacion |
| `contenido` | universidad, curso, universidad_curso, tema, area, area_curso, contexto, pregunta, pregunta_version, alternativa, pregunta_tema |
| `calidad` | revision, reporte, auditoria |
| `estudio` | sesion_estudio, respuesta_estudio |
| `examenes` | examen, examen_pregunta, intento_examen, respuesta_examen |
| `progreso` | (ninguna; consulta a `estudio` y `examenes`) |

## 4. Diccionario de datos

> Leyenda: **PK** clave primaria · **FK** clave foránea · **U** único · **NN** obligatorio (not null)

### 4.1 Módulo `usuarios`

#### `usuario`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| nombre | text | NN | — |
| apellido | text | NN | — |
| email | text | NN, U | Se guarda en minúsculas. |
| password_hash | text | NN | Hash bcrypt/argon2 (RNF-06). Nunca la contraseña. |
| rango_edad | text | NN, CHECK | `menor_14`, `14_17`, `18_mas`. Rango y no fecha exacta (RN-11). |
| carrera_interes | text | — | Texto libre en el piloto. |
| activo | boolean | NN, default `true` | Permite desactivar sin borrar. |
| creado_en / actualizado_en | timestamptz | NN | — |

> `[PENDIENTE]` Si `rango_edad = menor_14`, ¿se exige consentimiento de padres antes de activar la cuenta? Ver RN-11.

#### `rol`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| codigo | text | NN, U | `estudiante`, `revisor`, `admin`. Luego `profesor`, `padre`. |
| nombre | text | NN | Nombre visible. |

#### `usuario_rol`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| usuario_id | bigint | PK, FK → usuario | — |
| rol_id | bigint | PK, FK → rol | — |
| asignado_en | timestamptz | NN | — |

#### `token_recuperacion`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| usuario_id | bigint | NN, FK → usuario | — |
| token_hash | text | NN, U | Se guarda el hash del token, no el token. |
| expira_en | timestamptz | NN | RF-03 |
| usado_en | timestamptz | — | Nulo hasta que se usa. Un solo uso. |

> La autenticación es propia (D-15), así que esta tabla y `password_hash` son necesarias.

### 4.2 Módulo `contenido`

#### `universidad`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| siglas | text | NN, U | `UNMSM` |
| nombre | text | NN | Universidad Nacional Mayor de San Marcos |
| activa | boolean | NN, default `true` | — |

#### `curso`
Catálogo general de cursos, sin repetir por universidad (D-11).

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| nombre | text | NN, U | Álgebra, Física, Razonamiento Verbal... |

#### `universidad_curso`
Qué cursos evalúa cada universidad. Es la agregación del DER.

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | Lo usan `tema`, `area_curso` y `sesion_estudio`. |
| universidad_id | bigint | NN, FK → universidad | — |
| curso_id | bigint | NN, FK → curso | — |
| orden | int | NN | Orden de presentación en esa universidad. |
| | | U (universidad_id, c
urso_id) | — |

#### `tema`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| universidad_curso_id | bigint | NN, FK → universidad_curso | D-11 |
| nombre | text | NN | Según el prospecto de admisión de esa universidad. |
| orden | int | NN | — |
| | | U (universidad_curso_id, nombre) | — |

> Subtemas: fuera del piloto. Si se necesitan, se agrega `tema_padre_id` (FK a `tema`) sin romper nada.

#### `area`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| universidad_id | bigint | NN, FK → universidad | — |
| codigo | text | NN | `A`, `B`, `C`, `D`, `E` en la UNMSM. |
| nombre | text | NN | Nombre visible del área. |
| duracion_min | int | NN, CHECK (> 0) | Duración estándar del examen del área. Se copia a los exámenes `generado`. `[PENDIENTE: P-02, valor]` |
| | | U (universidad_id, codigo) | — |

> Si una universidad no divide su examen por áreas, se crea una sola área general.

#### `area_curso`
Cuántas preguntas de cada curso lleva el examen de un área (D-13).

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| area_id | bigint | PK, FK → area | — |
| universidad_curso_id | bigint | PK, FK → universidad_curso | Debe ser de la misma universidad que el área (validado en el servicio). |
| cantidad | smallint | NN, CHECK (> 0) | Número de preguntas. `[PENDIENTE: P-02, valores por área]` |

> Si un curso no entra en un área, no tiene fila.

#### `contexto`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| tipo | text | NN, CHECK | `lectura`, `imagen`, `caso` |
| titulo | text | — | Opcional. |
| contenido | text | — | Texto con LaTeX (D-07). |
| imagen_url | text | — | D-08 |
| creado_en / actualizado_en | timestamptz | NN | — |

#### `pregunta`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| codigo | text | NN, U | Código legible para el área académica, p. ej. `ALG-00123`. Viene en la plantilla. |
| curso_id | bigint | NN, FK → curso | Curso general (D-05). |
| contexto_id | bigint | FK → contexto | Opcional (D-06). |
| dificultad | smallint | NN, CHECK (1–4) | RF-17. 1: repaso (no viene en admisión) · 2: nivel admisión · 3: admisión difícil · 4: extra (no viene en admisión). |
| estado | text | NN, CHECK | Estado de publicación (D-12): `borrador`, `publicada`, `observada`, `archivada`. Los estudiantes ven `publicada` y `observada`. |
| version_actual_id | bigint | FK → pregunta_version | La versión que ven hoy los estudiantes. Nulo hasta la primera aprobación; siempre apunta a una versión `aprobada` de la misma pregunta. |
| fuente | text | — | Origen: propia, examen de admisión, etc. |
| anio | smallint | — | Año del examen de origen, si aplica. |
| autor_id | bigint | FK → usuario | Quien la creó o importó. |
| creado_en / actualizado_en | timestamptz | NN | — |

**Transiciones de estado de publicación permitidas** (`pregunta.estado`)

```mermaid
stateDiagram-v2
    [*] --> borrador : importar / crear
    borrador --> publicada : se aprueba su primera versión
    publicada --> observada : llega un reporte
    observada --> publicada : no quedan reportes pendientes
    publicada --> archivada : archivar
    observada --> archivada : archivar
    borrador --> archivada : archivar
```

> Un reporte está pendiente si su estado es `abierto` o `en_revision`. Las transiciones de la revisión están en `pregunta_version`.

#### `pregunta_version`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| pregunta_id | bigint | NN, FK → pregunta | — |
| numero | int | NN | 1, 2, 3... |
| enunciado | text | NN | Texto con LaTeX. |
| imagen_url | text | — | Imagen del enunciado. |
| explicacion | text | NN | Contexto teórico + resolución (RF-16). |
| explicacion_imagen_url | text | — | Imagen resumen (v1.1). |
| autor_id | bigint | NN, FK → usuario | Quien creó esta versión. |
| motivo_cambio | text | — | Obligatorio desde la versión 2. |
| estado | text | NN, CHECK, default `borrador` | Estado de revisión (D-12): `borrador`, `en_revision`, `aprobada`, `rechazada`. |
| creado_en | timestamptz | NN | El contenido de una versión nunca se edita; solo cambia su `estado`. |
| | | U (pregunta_id, numero) | — |

> **Regla:** una versión aprobada es inmutable. Corregirla = crear una versión nueva (D-01).

**Transiciones de estado de revisión permitidas** (`pregunta_version.estado`)

```mermaid
stateDiagram-v2
    [*] --> borrador : importar / crear versión
    borrador --> en_revision : enviar a revisión
    en_revision --> aprobada : aprobar
    en_revision --> rechazada : rechazar (con comentario)
```

- **Al aprobar**, en una sola transacción: se registra la `revision`, la versión pasa a `aprobada` y `pregunta.version_actual_id` apunta a ella. Si la pregunta estaba en `borrador`, pasa a `publicada`.
- **Al rechazar**, `version_actual_id` y el estado de la pregunta no cambian. Para corregirla se crea otra versión en `borrador`.

**Corregir una pregunta observada**
1. La pregunta sigue `observada` y los estudiantes siguen viendo su versión actual (RN-05).
2. Se crea la versión nueva y se envía a revisión.
3. Al aprobarla, los estudiantes pasan a ver la versión nueva.
4. Se resuelven los reportes. Cuando no queda ninguno pendiente, la pregunta vuelve a `publicada`.

> **Índice parcial sugerido:** una sola versión en preparación por pregunta: `UNIQUE (pregunta_id) WHERE estado IN ('borrador', 'en_revision')`.

#### `alternativa`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| pregunta_version_id | bigint | NN, FK → pregunta_version | D-03 |
| letra | char(1) | NN | A, B, C, D, E |
| texto | text | — | Con LaTeX. Puede estar vacío si solo hay imagen. |
| imagen_url | text | — | — |
| es_correcta | boolean | NN | Exactamente una por versión (RN-13). |
| motivo_descarte | text | — | Obligatorio si `es_correcta = false` para publicar (RN-13). |
| | | U (pregunta_version_id, letra) | — |

> El orden de las alternativas no se cambia al presentarlas: en el examen de admisión las letras importan.

#### `pregunta_tema`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| pregunta_id | bigint | PK, FK → pregunta | — |
| tema_id | bigint | PK, FK → tema | El tema debe ser del mismo curso de la pregunta, en cualquier universidad (validado en el servicio). |

### 4.3 Módulo `calidad`

#### `revision`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| pregunta_version_id | bigint | NN, FK → pregunta_version | — |
| revisor_id | bigint | NN, FK → usuario | — |
| decision | text | NN, CHECK | `aprobada`, `rechazada` |
| comentario | text | — | Obligatorio si es `rechazada`. |
| creado_en | timestamptz | NN | — |

#### `reporte`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| pregunta_id | bigint | NN, FK → pregunta | — |
| pregunta_version_id | bigint | NN, FK → pregunta_version | La versión que vio el estudiante. |
| usuario_id | bigint | NN, FK → usuario | Quien reporta. |
| tipo | text | NN, CHECK | `clave_incorrecta`, `enunciado`, `ambiguedad`, `explicacion`, `mejora`, `otro` |
| descripcion | text | NN | — |
| estado | text | NN, CHECK | `abierto`, `en_revision`, `resuelto`, `descartado` |
| responsable_id | bigint | FK → usuario | Revisor asignado. |
| resolucion | text | — | Obligatoria al resolver o descartar. |
| creado_en / resuelto_en | timestamptz | — | — |

#### `auditoria`
Log genérico de cambios para lo que no se versiona (contextos, estados, roles, cursos, temas).

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| usuario_id | bigint | FK → usuario | Quien hizo el cambio. |
| entidad | text | NN | `pregunta`, `contexto`, `usuario_rol`... |
| entidad_id | bigint | NN | — |
| accion | text | NN | `crear`, `editar`, `cambiar_estado`, `archivar`... |
| datos_antes | jsonb | — | — |
| datos_despues | jsonb | — | — |
| creado_en | timestamptz | NN | — |

### 4.4 Módulo `estudio`

#### `sesion_estudio`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| usuario_id | bigint | NN, FK → usuario | — |
| universidad_curso_id | bigint | NN, FK → universidad_curso | El curso en la universidad que prepara el estudiante. |
| filtros | jsonb | NN | Temas y dificultad elegidos, p. ej. `{"temas":[3,4],"dificultad":2}` |
| iniciada_en | timestamptz | NN | — |
| finalizada_en | timestamptz | — | — |

#### `respuesta_estudio`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| sesion_estudio_id | bigint | NN, FK → sesion_estudio | — |
| usuario_id | bigint | NN, FK → usuario | Redundante a propósito: acelera las estadísticas. |
| pregunta_version_id | bigint | NN, FK → pregunta_version | D-02 |
| alternativa_id | bigint | NN, FK → alternativa | — |
| correcta | boolean | NN | Calculado al guardar. |
| tiempo_seg | int | — | Segundos que tardó en responder. |
| creado_en | timestamptz | NN | — |

### 4.5 Módulo `examenes`

#### `examen`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| area_id | bigint | NN, FK → area | Indica también la universidad (D-13). |
| tipo | text | NN, CHECK | `predefinido` (lo arma el administrador) o `generado` (preguntas al azar, D-14). |
| usuario_id | bigint | FK → usuario | Estudiante para quien se generó. Obligatorio si es `generado`; nulo si es `predefinido`. |
| nombre | text | NN | "Simulacro UNMSM · Área A · N.º 1" |
| descripcion | text | — | Instrucciones. |
| duracion_min | int | NN, CHECK (> 0) | En un `generado` se copia de `area.duracion_min`; en un `predefinido` la fija el administrador. |
| publicado | boolean | NN, default `false` | Solo para los `predefinido`. Un examen `generado` lo ve únicamente su estudiante. |
| creado_en / actualizado_en | timestamptz | NN | — |

**Cómo se genera un examen aleatorio**
1. El estudiante elige un área.
2. Por cada fila de `area_curso`, se eligen al azar `cantidad` preguntas `publicada` u `observada` de ese curso, sin repetir ninguna. Solo entran las que tienen algún tema de esa universidad.
3. Se crean el `examen` y sus filas en `examen_pregunta`, en una sola transacción. La duración se copia del área. Desde ahí sus preguntas ya no cambian.
4. Cada vez que lo rinde se crea un `intento_examen`. Para tener otras preguntas, se genera otro examen.

> El reparto entre los temas de un curso es al azar, porque el prospecto solo fija el total por curso.
> Si un curso no tiene preguntas suficientes, no se genera el examen y se informa al estudiante.
> Fuera del piloto: el examen personalizado, donde el estudiante elige cursos, cantidad y duración (RF-50, v1.1).

#### `examen_pregunta`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| examen_id | bigint | PK, FK → examen | — |
| pregunta_id | bigint | PK, FK → pregunta | Se apunta a la pregunta; la versión se fija al iniciar cada intento. |
| orden | int | NN | U (examen_id, orden) |

#### `intento_examen`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| id | bigint | PK | — |
| usuario_id | bigint | NN, FK → usuario | — |
| examen_id | bigint | NN, FK → examen | — |
| estado | text | NN, CHECK | `en_curso`, `finalizado`, `expirado` |
| iniciado_en | timestamptz | NN | — |
| fin_programado | timestamptz | NN | `iniciado_en + duracion_min` (D-09). |
| finalizado_en | timestamptz | — | — |
| correctas / incorrectas / en_blanco | int | — | Calculados al finalizar. |
| puntaje | numeric(8,3) | — | `[PENDIENTE: P-03]` |

> **Índice parcial sugerido:** un solo intento `en_curso` por usuario y examen: `UNIQUE (usuario_id, examen_id) WHERE estado = 'en_curso'`.

#### `respuesta_examen`
| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| intento_examen_id | bigint | PK, FK → intento_examen | — |
| orden | int | PK | Posición de la pregunta en el intento. |
| pregunta_version_id | bigint | NN, FK → pregunta_version | Versión fijada al iniciar (D-02, D-10). |
| alternativa_id | bigint | FK → alternativa | Nulo = en blanco. |
| marcada_revisar | boolean | NN, default `false` | "Volver a esta pregunta". |
| correcta | boolean | — | Se calcula al finalizar. |
| actualizada_en | timestamptz | — | Momento del último autoguardado. |

## 5. Índices iniciales

| Tabla | Índice | Para qué |
|---|---|---|
| pregunta | (curso_id, estado, dificultad) | Filtros del modo estudio |
| pregunta_tema | (tema_id) | Buscar preguntas por tema |
| respuesta_estudio | (usuario_id, creado_en) | Estadísticas e historial |
| respuesta_estudio | (usuario_id, pregunta_version_id) | "Mis errores" (v1.1) |
| intento_examen | (usuario_id, examen_id) | Lista de intentos del estudiante |
| reporte | (estado, creado_en) | Bandeja de reportes |
| auditoria | (entidad, entidad_id) | Historial de un registro |

Las claves foráneas también llevan índice (PostgreSQL no lo crea solo).

## 6. Plantilla de importación de preguntas (propuesta)

Formato recomendado: **JSON** (las preguntas tienen estructura anidada: alternativas, temas, contexto). Para el área académica puede ofrecerse una hoja de cálculo que se convierte a JSON con un script.

```json
{
  "universidad": "UNMSM",
  "contextos": [
    {
      "ref": "LEC-001",
      "tipo": "lectura",
      "titulo": "El agua en la Amazonía",
      "contenido": "Texto completo de la lectura..."
    }
  ],
  "preguntas": [
    {
      "codigo": "ALG-00001",
      "curso": "Álgebra",
      "temas": ["Ecuaciones de segundo grado"],
      "dificultad": 2,
      "fuente": "propia",
      "anio": null,
      "contexto_ref": null,
      "enunciado": "Halle la suma de raíces de $x^2 - 5x + 6 = 0$.",
      "imagen": null,
      "explicacion": "Por Cardano-Vieta, la suma de raíces es $-\\frac{b}{a} = 5$.",
      "alternativas": [
        { "letra": "A", "texto": "$5$",  "correcta": true },
        { "letra": "B", "texto": "$6$",  "correcta": false, "descarte": "Es el producto de las raíces, no la suma." },
        { "letra": "C", "texto": "$-5$", "correcta": false, "descarte": "Error de signo al aplicar $-b/a$." },
        { "letra": "D", "texto": "$1$",  "correcta": false, "descarte": "Es la diferencia de las raíces." },
        { "letra": "E", "texto": "$-6$", "correcta": false, "descarte": "Producto con signo cambiado." }
      ]
    }
  ]
}
```

**Validaciones de la importación (RF-12, RN-13)**
- `codigo` único; el curso y los temas existen, y los temas son de ese curso en la universidad del archivo.
- Exactamente una alternativa correcta; letras sin repetir.
- Explicación no vacía y `descarte` en cada alternativa incorrecta (si falta, se importa pero no podrá publicarse).
- `contexto_ref` existe en el mismo archivo o ya en la base de datos.
- Las imágenes se suben aparte y se referencian por nombre de archivo `[PENDIENTE: definir carpeta y convención de nombres]`.

> `[PENDIENTE: P-01]` Validar esta plantilla con el área académica en la semana 1.

## 7. Historial del documento

| Versión | Fecha | Cambio | Autor |
|---|---|---|---|
| 0.1 | 13/12/2026 | Borrador inicial | `[nombre]` |
| 0.2 | 24/12/2026 | Estado de revisión separado del de publicación (D-12); dificultad con 4 niveles | `[nombre]` |
| 0.3 | 24/12/2026 | Cursos compartidos entre universidades (D-11); áreas y distribución por tema (D-13); exámenes aleatorios (D-14); autenticación propia (D-15) | `[nombre]` |
| 0.4 | 24/12/2026 | La cantidad de preguntas por área se define por curso (`area_curso`), no por tema; `intento` pasa a llamarse `respuesta_estudio` | `[nombre]` |
| 0.5 | 24/12/2026 | Duración estándar por área (`area.duracion_min`) para los exámenes aleatorios | `[nombre]` |
