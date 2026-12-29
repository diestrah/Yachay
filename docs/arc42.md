---
title: Arquitectura (arc42) · QBank Preuniversitario
tags: qbank, arquitectura, arc42
---

# Documentación de arquitectura (arc42) · QBank Preuniversitario

> **Estado:** borrador v0.1 · **Plantilla:** arc42, versión ligera (las secciones marcadas *Completar después* se llenan durante el desarrollo) · **Responsable:** Dev B
> **Documentos relacionados:** catálogo de requisitos · modelo de datos · contrato de API · ADRs (`docs/adr/`)

[TOC]

## 1. Introducción y metas

### 1.1 Descripción

Plataforma web para que los postulantes a la **Universidad Nacional Mayor de San Marcos (UNMSM)** se preparen para el examen de admisión: banco de preguntas con **feedback inmediato**, **modo estudio**, **modo examen** con autoguardado y **estadísticas por tema**, con control de calidad estricto del contenido.

### 1.2 Requisitos clave del piloto

El detalle está en el catálogo de requisitos. Los que más condicionan la arquitectura:

| ID | Requisito |
|---|---|
| RF-32 | Feedback inmediato con explicación y descarte de alternativas |
| RF-44 / RF-45 | Autoguardado de cada respuesta del examen y posibilidad de retomarlo |
| RF-18 / RN-03 / RN-04 | Versionado de preguntas; los intentos guardan la versión vista |
| RF-20 / RN-01 | Flujo de revisión: nada se publica sin revisión humana |
| RF-15 | Fórmulas (LaTeX) e imágenes en preguntas y explicaciones |
| RNF-12 | Preparado para varias universidades aunque el piloto tenga solo una |

### 1.3 Metas de calidad

| Prioridad | Meta | Escenario concreto |
|---|---|---|
| 1 | **Confiabilidad** | Si se corta la conexión durante un examen, no se pierde ninguna respuesta confirmada por el servidor. |
| 2 | **Integridad del contenido** | Ninguna pregunta llega al estudiante sin revisión; todo cambio queda registrado. |
| 3 | **Mantenibilidad** | Un desarrollador nuevo levanta el proyecto y entiende un módulo en un día. |
| 4 | **Usabilidad** | El estudiante practica cómodamente desde un celular. |
| 5 | **Escalabilidad** | Agregar otra universidad no requiere cambiar el esquema ni la arquitectura. |

### 1.4 Stakeholders

| Rol | Interés |
|---|---|
| Área académica y coordinación general | Contenido correcto, flujo de revisión ágil, validar los requisitos |
| Área comercial y finanzas | Producto atractivo para el postulante; base para suscripciones (v1.1) |
| Equipo de software (4 desarrolladores) | Arquitectura comprensible, aprender el stack, entregar a tiempo |
| Estudiantes (postulantes a UNMSM) | Practicar, entender sus errores y medir su avance |
| Padres o tutores | Privacidad y seguridad de los datos de sus hijos |

## 2. Restricciones

| Tipo | Restricción | Consecuencia |
|---|---|---|
| Plazo | Piloto en enero de 2027 (~4 semanas, con fiestas de fin de año) | Alcance reducido, fases Piloto / v1.1 / Futuro |
| Presupuesto | Sin presupuesto para nube | Desarrollo local con Docker; demo con túnel o planes gratuitos |
| Equipo | 4 estudiantes de 6to ciclo aprendiendo el stack | Tecnologías estándar y bien documentadas; arquitectura simple |
| Tecnología | Next.js + TypeScript, Python + FastAPI, PostgreSQL | Decidido por el equipo (ver ADRs) |
| Legal | Ley 29733 de Protección de Datos Personales y su reglamento (D.S. 016-2024-JUS); usuarios mayormente menores de edad | Datos mínimos, política de privacidad en lenguaje simple (RN-11) |
| Alcance | Solo UNMSM en el piloto | Modelo multi-universidad, datos de una sola |
| Dispositivos | Laptop y celular | Interfaz responsive (RNF-01) |

## 3. Contexto y alcance

### 3.1 Contexto de negocio

```mermaid
flowchart LR
    E([Estudiante]) -->|practica, rinde exámenes, reporta errores| S[QBank Preuniversitario]
    R([Revisor]) -->|revisa preguntas, atiende reportes| S
    A([Administrador]) -->|importa preguntas, gestiona cursos, exámenes y usuarios| S
    S -->|envía correos de recuperación| C[(Servicio de correo)]
    S -.->|cobros · v1.1| P[(Pasarela de pago)]
```

| Socio | Entrada | Salida |
|---|---|---|
| Estudiante | Respuestas, filtros, reportes | Preguntas, feedback, puntajes, estadísticas |
| Revisor | Aprobaciones, rechazos, resoluciones | Preguntas pendientes, reportes |
| Administrador | Archivos de preguntas, estructura académica, exámenes, roles | Resúmenes de importación, listados |
| Servicio de correo | — | Correos de recuperación de contraseña `[PENDIENTE: elegir proveedor con plan gratuito]` |
| Pasarela de pago (v1.1) | Confirmaciones de pago | Solicitudes de cobro |

### 3.2 Contexto técnico

| Canal | Tecnología |
|---|---|
| Navegador ↔ Frontend | HTTPS (en la demo) · HTML/JS servido por Next.js |
| Frontend ↔ Backend | HTTP/JSON, REST, token JWT (ver contrato de API) |
| Backend ↔ Base de datos | PostgreSQL vía SQLAlchemy |
| Backend ↔ Correo | SMTP o API del proveedor |

## 4. Estrategia de solución

| Decisión | Cómo ayuda a las metas | ADR |
|---|---|---|
| **Monolito modular** con módulos alineados al dominio (usuarios, contenido, calidad, estudio, examenes, progreso) | Mantenibilidad; trabajo en paralelo sin pisarse; posibilidad de extraer módulos después | ADR-001 |
| **Frontend Next.js + TypeScript** separado del backend | Usabilidad (responsive); aprendizaje del equipo | ADR-002 |
| **Backend FastAPI** con contrato OpenAPI automático | Trabajo en paralelo front/back con contratos claros | ADR-003 |
| **PostgreSQL** con migraciones Alembic | Integridad; mismo esquema en todas las máquinas | ADR-004 |
| **Versionado de preguntas**; intentos apuntan a la versión | Integridad del contenido; historial fiel | ADR-005 |
| **Tiempo del examen controlado por el servidor** + autoguardado por respuesta | Confiabilidad | ADR-006 |
| **Docker Compose** para todo el entorno | Mantenibilidad; portabilidad a la nube más adelante | ADR-007 |
| **Construcción por rebanadas verticales** | Riesgo de integración bajo; algo funcionando cada semana | — |

## 5. Vista de bloques

### 5.1 Nivel 1: contenedores (C4)

```mermaid
flowchart TB
    U([Usuario: navegador en laptop o celular])
    subgraph sistema [Sistema QBank]
        FE[Frontend<br/>Next.js + TypeScript<br/>Tailwind, KaTeX]
        BE[Backend API<br/>Python + FastAPI<br/>monolito modular]
        DB[(PostgreSQL)]
        FS[(Almacenamiento de imágenes<br/>carpeta local en el piloto)]
    end
    MAIL[(Servicio de correo)]
    U --> FE
    FE -->|REST/JSON + JWT| BE
    BE --> DB
    BE --> FS
    BE --> MAIL
```

### 5.2 Nivel 2: módulos del backend

```mermaid
flowchart LR
    subgraph backend [Backend FastAPI]
        USU[usuarios]
        CON[contenido]
        CAL[calidad]
        EST[estudio]
        EXA[examenes]
        PRO[progreso]
        CORE[core: config, BD, seguridad, errores]
    end
    CAL --> CON
    EST --> CON
    EXA --> CON
    PRO --> EST
    PRO --> EXA
    USU --> CORE
    CON --> CORE
    CAL --> CORE
    EST --> CORE
    EXA --> CORE
    PRO --> CORE
```

| Módulo | Responsabilidad | Interfaz pública (funciones que otros módulos pueden llamar) |
|---|---|---|
| `core` | Configuración, conexión a BD, seguridad (JWT, permisos), formato de errores | `get_db`, `usuario_actual`, `requiere_rol` |
| `usuarios` | Registro, login, recuperación, roles, perfil | `obtener_usuario(id)` |
| `contenido` | Universidades, cursos, temas, contextos, preguntas, versiones, importación | `version_actual(pregunta_id)`, `preguntas_para_filtro(...)`, `cambiar_estado(...)` |
| `calidad` | Revisiones, reportes, auditoría | `registrar_auditoria(...)` |
| `estudio` | Sesiones de estudio e intentos | `aciertos_por_tema(usuario_id)` |
| `examenes` | Exámenes, intentos, autoguardado, puntaje | `resultados_por_curso(usuario_id)` |
| `progreso` | Estadísticas | — |

**Reglas:** cada módulo es dueño de sus tablas; se comunican solo por su interfaz pública; las dependencias van en una sola dirección (sin ciclos).

### 5.3 Frontend

| Carpeta | Contenido |
|---|---|
| `app/(publico)/` | Página informativa, registro, login, recuperación |
| `app/(estudiante)/` | Práctica, exámenes, progreso, perfil |
| `app/(admin)/` | Preguntas, importación, revisiones, reportes, exámenes, usuarios |
| `components/` | Componentes reutilizables: `Pregunta`, `Alternativa`, `Formula`, `Cronometro`... |
| `lib/api/` | Funciones que llaman al backend y mocks |

## 6. Vista de ejecución

### 6.1 Responder en modo estudio

```mermaid
sequenceDiagram
    actor E as Estudiante
    participant FE as Frontend
    participant BE as Backend (estudio)
    participant CO as contenido
    participant DB as PostgreSQL
    E->>FE: Elige una alternativa
    FE->>BE: POST /sesiones-estudio/{id}/respuestas
    BE->>CO: Obtener versión y alternativas
    CO->>DB: SELECT pregunta_version, alternativa
    BE->>DB: INSERT respuesta_estudio (con pregunta_version_id)
    BE-->>FE: correcta, clave, explicación, descartes
    FE-->>E: Muestra el feedback
```

### 6.2 Autoguardado y fin de un examen

```mermaid
sequenceDiagram
    actor E as Estudiante
    participant FE as Frontend
    participant BE as Backend (examenes)
    participant DB as PostgreSQL
    E->>FE: Marca la alternativa C en la pregunta 7
    FE->>BE: PUT /intentos-examen/{id}/respuestas/7
    BE->>DB: Leer intento (estado, fin_programado)
    alt Dentro del tiempo
        BE->>DB: UPDATE respuesta_examen
        BE-->>FE: 200 guardado
        FE-->>E: Indicador "guardado"
    else Tiempo vencido
        BE->>DB: Marcar intento como expirado y calcular puntaje
        BE-->>FE: 409 EXAMEN_FINALIZADO
        FE-->>E: Muestra el resultado
    end
```

> Si la petición falla por red, el frontend reintenta y muestra "sin conexión: tus respuestas se enviarán al reconectar" `[PENDIENTE: definir estrategia de reintentos]`.

### 6.3 Ciclo de vida de una pregunta

Ver el diagrama de estados del modelo de datos (sección `pregunta`).

## 7. Vista de despliegue

### 7.1 Desarrollo (piloto)

| Nodo | Contenido |
|---|---|
| PC de cada desarrollador | Docker Compose con 3 contenedores: `frontend` (puerto 3000), `backend` (puerto 8000), `db` (PostgreSQL, volumen persistente) |

### 7.2 Demo con usuarios (semana 4)

`[Completar después]` Opción elegida: túnel desde una PC o planes gratuitos (Vercel + Render + Neon/Supabase). Documentar URL, variables de entorno y cómo se cargan los datos.

### 7.3 Producción (v1.1)

`[Completar después]` Candidato: instancia EC2 con Docker Compose, o servicios gestionados.

## 8. Conceptos transversales

| Concepto | Decisión |
|---|---|
| **Autenticación** | JWT de corta duración enviado en `Authorization: Bearer`. Contraseñas con hash seguro. `[PENDIENTE: refresh token]` |
| **Autorización** | Roles en la tabla `usuario_rol`; cada endpoint declara el rol requerido con la dependencia `requiere_rol(...)`. Nunca se confía solo en el frontend. |
| **Acceso a datos propios** | Toda consulta del estudiante filtra por `usuario_id` del token; un recurso ajeno responde 404. |
| **Errores** | Formato único `{ "error": { "codigo", "mensaje", "detalles" } }` (contrato de API, 1.4). |
| **Validación** | Pydantic en la entrada de la API; reglas de negocio en `service.py`; restricciones en la BD como última defensa. |
| **Versionado de contenido** | Preguntas inmutables por versión; cambios no versionados van a `auditoria`. |
| **Fórmulas** | LaTeX dentro del texto (`$...$`), renderizado con KaTeX en el frontend. |
| **Imágenes** | Archivos fuera de la BD; la BD guarda la URL. |
| **Fechas y zonas horarias** | UTC en BD y API; hora de Lima solo al mostrar. |
| **Configuración y secretos** | Variables de entorno (`.env`, nunca en Git); `.env.example` documentado. |
| **Pruebas** | pytest para servicios y endpoints del backend; pruebas manuales guiadas en el frontend para el piloto. |
| **Logs** | Logs estructurados del backend en la salida estándar del contenedor. Nunca registrar contraseñas ni tokens. |
| **Idioma** | Código, BD y API en español sin tildes en los identificadores; interfaz en español. |

## 9. Decisiones de arquitectura

Las decisiones se registran como ADR en `docs/adr/`, un archivo por decisión, con contexto, decisión y consecuencias.

| ADR | Título | Estado |
|---|---|---|
| ADR-001 | Monolito modular | Propuesta |
| ADR-002 | Next.js + TypeScript para el frontend | Propuesta |
| ADR-003 | Python + FastAPI para el backend | Propuesta |
| ADR-004 | PostgreSQL con migraciones Alembic | Propuesta |
| ADR-005 | Versionado de preguntas; intentos apuntan a la versión | Propuesta |
| ADR-006 | Tiempo del examen controlado por el servidor | Propuesta |
| ADR-007 | Docker Compose para el entorno | Propuesta |
| ADR-008 | Estrategia de autenticación (librería propia con JWT o proveedor externo) | `[PENDIENTE]` |

## 10. Requisitos de calidad

### 10.1 Árbol de calidad

- **Confiabilidad**: autoguardado (RNF-03), tiempo en servidor (RNF-04)
- **Integridad**: revisión obligatoria (RN-01), versionado (RN-03), auditoría (RNF-14)
- **Seguridad y privacidad**: permisos en backend (RNF-08), datos propios (RNF-11), datos mínimos (RNF-10)
- **Usabilidad**: responsive (RNF-01), inicio rápido (RNF-02), accesibilidad básica (RNF-17)
- **Mantenibilidad**: CI (RNF-15), Docker (RNF-16), módulos con límites claros

### 10.2 Escenarios de calidad

| # | Estímulo | Respuesta esperada |
|---|---|---|
| Q1 | El estudiante pierde la conexión en la pregunta 40 de un examen y vuelve 5 minutos después | Retoma en la pregunta 40 con todas sus respuestas confirmadas guardadas; el tiempo restante descontó los 5 minutos |
| Q2 | Un revisor corrige la clave de una pregunta que 200 estudiantes ya respondieron | Se crea la versión 2; los 200 intentos siguen mostrando la versión 1; los nuevos estudiantes ven la versión 2 |
| Q3 | Un estudiante intenta abrir el resultado del examen de otro cambiando el id en la URL | Recibe 404 |
| Q4 | Un estudiante cambia la hora de su celular para tener más tiempo | El tiempo restante no cambia |
| Q5 | Se decide agregar la UNI | Se insertan datos (universidad, cursos, temas, preguntas) sin migraciones de esquema |

## 11. Riesgos y deuda técnica

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Falta de contenido revisado para el piloto | Alto | Plantilla cerrada en semana 1; área académica produce en paralelo |
| Curva de aprendizaje del stack | Alto | Tutoriales limitados a 2 días; aprender dentro de tareas reales; mini charlas |
| Fiestas de fin de año reducen la capacidad | Medio | Acordar días libres; regla de corte de alcance |
| Errores en la lógica de tiempo o autoguardado del examen | Alto | Pruebas automáticas específicas de los escenarios Q1 y Q4 |
| Tratamiento inadecuado de datos de menores | Alto | Datos mínimos; política simple; revisión legal antes de cobrar |
| Imágenes en carpeta local no sirven para producción | Bajo (piloto) | Deuda aceptada; migrar a almacenamiento de objetos en v1.1 |

**Deuda técnica aceptada conscientemente en el piloto** `[completar durante el desarrollo]`
- Contextos sin versionado (solo auditoría).
- Sin pruebas automáticas de frontend.

## 12. Glosario

| Término | Significado |
|---|---|
| **Alternativa** | Opción de respuesta de una pregunta (A–E). |
| **Archivar** | Retirar una pregunta de circulación sin borrarla. |
| **Clave** | Alternativa correcta. |
| **Contexto** | Lectura, imagen o caso que comparten varias preguntas. |
| **Descarte** | Explicación de por qué una alternativa incorrecta no es la respuesta. |
| **Intento** | Respuesta de un estudiante a una pregunta en modo estudio. |
| **Intento de examen** | Cada vez que un estudiante rinde un examen; puede repetirse. |
| **Modo estudio** | Práctica con feedback inmediato después de cada pregunta. |
| **Modo examen** | Práctica de corrido, con tiempo, y feedback al final. |
| **Observada** | Pregunta publicada que recibió un reporte y está en revisión; sigue disponible. |
| **Rebanada vertical** | Funcionalidad completa que atraviesa base de datos, backend y frontend. |
| **Reporte** | Aviso de un estudiante sobre un posible error en una pregunta. |
| **Revisión** | Aprobación o rechazo de una versión de pregunta por un revisor. |
| **Sesión de estudio** | Conjunto de preguntas respondidas en modo estudio con un mismo filtro. |
| **Versión** | Estado inmutable del contenido de una pregunta en un momento dado. |

## Historial del documento

| Versión | Fecha | Cambio | Autor |
|---|---|---|---|
| 0.1 | 13/12/2026 | Borrador inicial con secciones 1–5, 8, 9, 11 y 12 | `[nombre]` |
