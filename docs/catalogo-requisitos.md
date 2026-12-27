---
title: Catálogo de requisitos · QBank Preuniversitario
tags: qbank, requisitos
---

# Catálogo de requisitos · QBank Preuniversitario

> **Estado:** borrador v0.3 · **Fuente:** cuestionario de requisitos y sus respuestas (dic. 2026) · **Valida:** coordinación general / área académica `[PENDIENTE: confirmar persona]`

[TOC]

## 1. Cómo leer este catálogo

| Prefijo | Tipo | Qué describe |
|---|---|---|
| **RF** | Requisito funcional | Algo que el sistema **hace** |
| **RNF** | Requisito no funcional | **Cómo** debe comportarse el sistema (calidad, seguridad, rendimiento...) |
| **RN** | Regla de negocio | Una regla que el sistema **siempre** debe respetar |

**Fases**
- **Piloto**: se construye para enero de 2027.
- **v1.1**: siguiente versión después del piloto.
- **Futuro**: cuando el producto esté validado.

**Fuente:** sección del cuestionario de donde sale el requisito (por ejemplo, `C3` = sección 3, "Usuarios, cuentas y permisos").

**Reglas para editar**
- Los IDs **no se reutilizan** ni tienen que ser consecutivos: un requisito nuevo toma el siguiente número libre. Si un requisito se descarta, se marca como ~~tachado~~ con el motivo y no se borra.
- Cada historia de usuario del tablero debe citar al menos un ID de este catálogo.
- Los requisitos marcados con `[PENDIENTE]` dependen de una decisión aún abierta (sección 6).

---

## 2. Requisitos funcionales

### 2.1 Usuarios y cuentas (módulo `usuarios`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-01 | El visitante se registra con nombre, apellido, correo, contraseña, rango de edad y carrera de interés. | Piloto | C3 | El correo es único; si ya existe, se muestra un error claro. La contraseña cumple la política mínima (RNF-07). |
| RF-02 | El usuario inicia sesión con correo y contraseña. | Piloto | C3 | Con credenciales válidas entra a su panel; con inválidas ve un mensaje genérico (no revela si el correo existe). |
| RF-03 | El usuario recupera su contraseña mediante un enlace enviado a su correo. | Piloto | C3 | El enlace caduca `[PENDIENTE: p. ej. 1 hora]` y solo puede usarse una vez. |
| RF-04 | El usuario cierra sesión. | Piloto | C3 | Tras cerrar sesión, las páginas privadas redirigen al login. |
| RF-05 | Una cuenta puede tener varios roles y el usuario elige con qué rol trabajar. | Piloto | C3 | Un usuario con roles *estudiante* y *revisor* puede cambiar de rol sin volver a iniciar sesión. |
| RF-06 | El administrador asigna y quita roles a los usuarios. | Piloto | C3 | El cambio de rol se aplica en el siguiente inicio de sesión o renovación de token. |
| RF-07 | El usuario consulta y edita los datos de su perfil. | Piloto | C3 | No puede cambiar su correo a uno ya registrado. |
| RF-08 | Se piden DNI, teléfono y código de postulante. | Futuro | C3 | Solo cuando exista política de privacidad y consentimiento adecuados (RN-11). |

### 2.2 Contenido académico (módulo `contenido`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-10 | El administrador gestiona universidades, cursos, temas y áreas, con la cantidad de preguntas por curso de cada área. | Piloto | C4 | Los cursos, temas y áreas (A–E) de la UNMSM siguen el prospecto de admisión. Un curso puede estar en varias universidades; cada tema pertenece a un curso dentro de una universidad. |
| RF-11 | El administrador importa preguntas desde la plantilla oficial (JSON/CSV). | Piloto | C6 | Las preguntas importadas quedan en estado *borrador*. |
| RF-12 | La importación valida cada pregunta y reporta los errores por fila sin importar las filas inválidas. | Piloto | C6 | El reporte indica fila, campo y motivo (p. ej. "no tiene alternativa correcta"). |
| RF-13 | Una pregunta se asocia a uno o varios temas. | Piloto | C5 | Al filtrar por cualquiera de sus temas, la pregunta aparece. |
| RF-14 | Varias preguntas pueden compartir un mismo contexto (lectura, imagen o caso). | Piloto | C5 | En modo estudio y examen, el contexto se muestra junto a cada pregunta que lo usa. |
| RF-15 | Enunciados, alternativas y explicaciones admiten fórmulas (LaTeX) e imágenes. | Piloto | C5, C8 | Las fórmulas se ven correctamente en celular y laptop. |
| RF-16 | Cada pregunta tiene una explicación (contexto teórico y resolución) y un motivo de descarte por cada alternativa incorrecta. | Piloto | C8 | No se puede publicar una pregunta sin explicación ni descartes (RN-01). |
| RF-17 | Cada pregunta tiene una dificultad: 1 (repaso, no viene en admisión), 2 (nivel admisión), 3 (admisión difícil) o 4 (extra, no viene en admisión). | Piloto | C4 | Solo se aceptan valores del 1 al 4. `[PENDIENTE: P-04]` |
| RF-18 | Al editar una pregunta publicada u observada se crea una nueva versión, que debe aprobarse antes de mostrarse. | Piloto | C6, C10 | La versión anterior se conserva con autor y fecha (RN-03) y sigue visible para los estudiantes hasta que se apruebe la nueva. |
| RF-19 | El administrador archiva una pregunta; deja de mostrarse a los estudiantes. | Piloto | C6 | La pregunta archivada sigue visible en el historial de intentos (RN-02). |
| RF-96 | Una pregunta puede marcarse como exclusiva de una universidad. | v1.1 | C4 | — |
| RF-97 | Videos de teoría y de resolución asociados a temas y preguntas. | Futuro | C5 | — |
| RF-98 | Material descargable: separatas, libros, exámenes pasados. | Futuro | C2 | Sujeto a derechos de uso. |

### 2.3 Calidad del contenido (módulo `calidad`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-20 | El revisor ve las versiones *en revisión* y las aprueba o las rechaza con un comentario. Al aprobar, esa versión pasa a ser la que ven los estudiantes; si la pregunta era *borrador*, pasa a *publicada*. Al rechazar, el estado de la pregunta no cambia y se corrige creando otra versión. | Piloto | C6 | Toda aprobación o rechazo queda registrada con revisor, fecha y comentario. |
| RF-21 | El estudiante reporta una pregunta indicando el tipo (error en la clave, error en el enunciado, ambigüedad, explicación incompleta, mejora) y una descripción. | Piloto | C10 | El reporte se guarda aunque la misma pregunta ya tenga otros reportes (RN-06). |
| RF-22 | El revisor o administrador lista los reportes, los asigna, cambia su estado y registra la resolución. | Piloto | C10 | Estados: *abierto*, *en revisión*, *resuelto*, *descartado*. |
| RF-23 | Al recibir un reporte, una pregunta publicada pasa a estado *observada* y sigue disponible. | Piloto | C10 | El estudiante puede seguir respondiéndola (RN-05). Vuelve a *publicada* cuando no quedan reportes abiertos ni en revisión. |
| RF-24 | El administrador consulta el historial de cambios de una pregunta. | Piloto | C10 | Muestra persona, fecha, enunciado y alternativas antes y después. |
| RF-25 | El estudiante recibe un aviso cuando su reporte se resuelve. | v1.1 | C10 | — |
| RF-26 | Crear y editar preguntas desde un panel web, sin importar archivos. | v1.1 | C6 | — |
| RF-27 | La IA genera borradores de preguntas y explicaciones. | v1.1 | C6, C8 | Los borradores entran como *borrador* y nunca se publican sin revisión (RN-01). |

### 2.4 Modo estudio (módulo `estudio`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-30 | El estudiante inicia una sesión de estudio eligiendo un curso de su universidad, uno o varios temas y, opcionalmente, dificultad. | Piloto | C7 | Si no hay preguntas publicadas u observadas para el filtro, se le informa. |
| RF-31 | El sistema muestra preguntas publicadas u observadas al azar, sin repetir dentro de la misma sesión. | Piloto | C7 | En una sesión, la misma pregunta no aparece dos veces. |
| RF-32 | Al responder, el estudiante ve de inmediato si acertó, la alternativa correcta, la explicación y los motivos de descarte. | Piloto | C7, C8 | La respuesta queda guardada con la versión de la pregunta (RN-04). |
| RF-33 | El estudiante puede tachar alternativas antes de responder. | Piloto | C4 | Tachar es solo visual y no cuenta como respuesta. |
| RF-34 | Al terminar la sesión, el estudiante ve un resumen: preguntas respondidas y aciertos por tema. | Piloto | C9 | — |
| RF-35 | Marcar preguntas como favoritas. | v1.1 | C9 | — |
| RF-36 | Practicar solo las preguntas falladas ("mis errores"). | v1.1 | C9 | — |
| RF-37 | Resaltar texto del enunciado o de la lectura. | v1.1 | C4 | — |
| RF-38 | Priorizar preguntas de los temas donde el estudiante suele equivocarse. | Futuro | C7 | — |

### 2.5 Modo examen (módulo `examenes`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-40 | El administrador define un examen: área, nombre, duración y lista ordenada de preguntas. | Piloto | C7 | Solo se pueden incluir preguntas publicadas u observadas (RN-14). |
| RF-41 | El estudiante ve la lista de exámenes disponibles con su área, duración y número de preguntas. | Piloto | C7 | Ve los exámenes publicados por el administrador y los que él mismo generó (RF-51), nunca los generados por otro estudiante. |
| RF-42 | El estudiante inicia un intento de examen; empieza una cuenta regresiva. | Piloto | C7 | El tiempo lo controla el servidor, no solo el navegador. |
| RF-43 | Durante el examen puede avanzar, retroceder, omitir preguntas y cambiar respuestas. | Piloto | C7 | — |
| RF-44 | Cada respuesta se guarda en el servidor en el momento en que se marca. | Piloto | C12 | Si se recarga la página, las respuestas marcadas siguen ahí (RN-07). |
| RF-45 | Si sale del examen y vuelve, lo retoma donde lo dejó; el tiempo siguió corriendo. | Piloto | C12 | — |
| RF-46 | El examen termina al pulsar *Finalizar* o al acabar el tiempo, enviando lo respondido. | Piloto | C7 | Las respuestas recibidas después del tiempo límite se rechazan (RN-08). |
| RF-47 | Al finalizar se calcula el puntaje. | Piloto | C7 | `[PENDIENTE: regla de puntaje de correctas, incorrectas y en blanco según el esquema UNMSM]` |
| RF-48 | Tras finalizar, el estudiante ve su puntaje, resultados por curso y, por pregunta, su respuesta, la correcta y la explicación. | Piloto | C7, C8 | — |
| RF-49 | El estudiante puede repetir un examen sin límite; cada intento se guarda aparte. | Piloto | C7 | RN-09 |
| RF-50 | Examen personalizado: el estudiante elige cursos, cantidad de preguntas y duración. | v1.1 | C7 | — |
| RF-51 | El estudiante genera un examen aleatorio eligiendo solo el área. | Piloto | C7 | Por cada curso trae la cantidad de preguntas definida para esa área, elegidas al azar y sin repetir. Una vez generado, sus preguntas no cambian y puede repetirlo (RN-09). Si un curso no tiene preguntas suficientes, no se genera y se le informa. |

### 2.6 Progreso (módulo `progreso`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-60 | El estudiante ve su % de aciertos por curso y por tema. | Piloto | C9 | Combina intentos de modo estudio y exámenes `[PENDIENTE: confirmar]`. |
| RF-61 | El estudiante ve la lista de sus intentos de examen con fecha y puntaje. | Piloto | C9 | — |
| RF-62 | Evolución en el tiempo: puntajes y tiempos por semana. | v1.1 | C9 | — |
| RF-63 | Indicador de nivel de comprensión por tema. | Futuro | C9 | — |
| RF-64 | Predicción de la nota de admisión. | Futuro | C2 | Requiere datos históricos suficientes. |

### 2.7 Flashcards (módulo `flashcards`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-70 | El estudiante ve las flashcards de un tema. | v1.1 | C9 | — |
| RF-71 | El sistema programa repasos con repetición espaciada (SM-2) según cómo califique el estudiante cada tarjeta. | v1.1 | C9 | — |
| RF-72 | El estudiante puede posponer o modificar sus repasos. | v1.1 | C9 | — |

### 2.8 Planes y pagos (módulo `pagos`)

| ID | Requisito | Fase | Fuente | Criterio de aceptación |
|---|---|---|---|---|
| RF-80 | Planes mensual y trimestral para acceder al banco de preguntas. | v1.1 | C11 | — |
| RF-81 | Prueba gratis de 3 días. | v1.1 | C11 | — |
| RF-82 | Pago con tarjeta mediante una pasarela externa. | v1.1 | C11 | La plataforma nunca almacena datos de tarjeta. |
| RF-83 | Renovación automática o manual, a elección del usuario. | v1.1 | C11 | — |
| RF-84 | Registro de planes y pagos: persona, fecha, monto, medio de pago. | v1.1 | C11 | — |
| RF-85 | Aviso anticipado a suscriptores ante cambios de tarifa. | v1.1 | C11 | RN-12 |
| RF-86 | Plan gratuito permanente. | v1.1 | C11 | `[PENDIENTE: alcance y acceso al historial al vencer]` |

### 2.9 Futuro

| ID | Requisito | Fase | Fuente |
|---|---|---|---|
| RF-90 | Cuenta de padre o tutor vinculada a la de un estudiante menor de edad. | Futuro | C3 |
| RF-91 | El profesor comenta y propone contenido para validación. | Futuro | C3 |
| RF-92 | El profesor publica videos. | Futuro | C3 |
| RF-93 | Verificación de ingreso (constancia o DNI, con consentimiento). | Futuro | C2 |
| RF-94 | Simulacros programados con muchos usuarios a la vez. | Futuro | C12 |
| ~~RF-95~~ | ~~IA que planifica el estudio.~~ **Descartado** (13/12/2026). | — | C2 |

---

## 3. Requisitos no funcionales

| ID | Categoría | Requisito | Fase | Cómo se verifica |
|---|---|---|---|---|
| RNF-01 | Usabilidad | La interfaz funciona en celular y laptop (diseño responsive). | Piloto | Prueba manual en pantallas de 360 px y 1366 px de ancho. |
| RNF-02 | Usabilidad | Un estudiante nuevo puede empezar a practicar en menos de 2 minutos desde que se registra. | Piloto | Observación en las pruebas con usuarios. |
| RNF-03 | Confiabilidad | Ninguna respuesta de examen ya confirmada por el servidor se pierde si se corta la conexión o se cierra la página. | Piloto | Prueba: responder, cortar la red, recargar. |
| RNF-04 | Confiabilidad | El tiempo del examen se controla en el servidor. | Piloto | Cambiar la hora del dispositivo no altera el tiempo restante. |
| RNF-05 | Rendimiento | Guardar una respuesta y mostrar el feedback tarda menos de 1 s en el 95 % de los casos con la carga del piloto. | Piloto | Medición en la demo. `[PENDIENTE: validar meta]` |
| RNF-06 | Seguridad | Las contraseñas se guardan con un algoritmo de hash seguro (p. ej. bcrypt o argon2), nunca en texto plano. | Piloto | Revisión de código. |
| RNF-07 | Seguridad | La contraseña tiene al menos 8 caracteres. | Piloto | Prueba de registro. |
| RNF-08 | Seguridad | Los permisos por rol se validan en el backend, no solo ocultando botones. | Piloto | Prueba: llamar a un endpoint de admin con token de estudiante → 403. |
| RNF-09 | Seguridad | La demo pública funciona solo por HTTPS. | Piloto | Revisión de la URL de la demo. |
| RNF-10 | Privacidad | Se recogen solo los datos mínimos de la fase actual y hay una política de privacidad en lenguaje simple. | Piloto | Revisión del formulario y de la política (RN-11). |
| RNF-11 | Privacidad | Un estudiante no puede acceder a datos de otro estudiante. | Piloto | Prueba: pedir el intento de otro usuario → 404/403. |
| RNF-12 | Escalabilidad | El modelo de datos admite varias universidades sin cambiar el esquema. | Piloto | Revisión del modelo. |
| RNF-13 | Escalabilidad | La arquitectura soporta 30 000 usuarios registrados y 1 000 suscriptores activos sin rediseño. | v1.1 | Prueba de carga antes del lanzamiento comercial. |
| RNF-14 | Auditabilidad | Todo cambio en preguntas y reportes registra quién, cuándo y qué cambió. | Piloto | Revisión del historial de una pregunta editada. |
| RNF-15 | Mantenibilidad | Lint y pruebas automáticas pasan en cada pull request. | Piloto | GitHub Actions en verde. |
| RNF-16 | Portabilidad | Todo el sistema se levanta con `docker compose up`. | Piloto | Prueba en las 4 máquinas del equipo. |
| RNF-17 | Accesibilidad | Contraste legible, navegación con teclado en el examen y textos alternativos en imágenes. | Piloto (básico) | Revisión con herramienta de accesibilidad del navegador. `[PENDIENTE: confirmar alcance]` |
| RNF-18 | Compatibilidad | Funciona en las dos últimas versiones de Chrome, Edge, Firefox y Safari. | Piloto | Prueba manual. |
| RNF-19 | Idioma | Toda la interfaz está en español. | Piloto | — |

---

## 4. Reglas de negocio

| ID | Regla | Requisitos relacionados |
|---|---|---|
| RN-01 | Ninguna pregunta ni explicación se publica sin revisión humana. El contenido generado con IA es solo un borrador. | RF-16, RF-20, RF-27 |
| RN-02 | Las preguntas no se eliminan: se archivan. | RF-19 |
| RN-03 | Cada cambio en una pregunta crea una nueva versión con autor, fecha, contenido anterior y nuevo. | RF-18, RF-24 |
| RN-04 | Cada intento guarda la versión de la pregunta que vio el estudiante. | RF-32, RF-44 |
| RN-05 | Una pregunta reportada sigue disponible mientras se revisa (estado *observada*). | RF-23 |
| RN-06 | Se aceptan varios reportes sobre la misma pregunta; cada uno tiene estado, responsable y resolución. | RF-21, RF-22 |
| RN-07 | En modo examen, cada respuesta se guarda al marcarla. | RF-44 |
| RN-08 | Al acabar el tiempo, el examen se envía con lo respondido; no se aceptan respuestas posteriores. | RF-46 |
| RN-09 | Un examen puede repetirse sin límite; cada intento se guarda aparte. | RF-49 |
| RN-10 | Cada estudiante solo puede ver su propia información. | RNF-11 |
| RN-11 | Se piden solo los datos personales necesarios para la fase actual. Los datos de menores siguen la Ley 29733 y su reglamento (D.S. 016-2024-JUS). | RF-01, RF-08, RNF-10 |
| RN-12 | Los cambios de tarifa se avisan con anticipación a los suscriptores. | RF-85 |
| RN-13 | Una pregunta solo puede publicarse si tiene exactamente una alternativa correcta, explicación y motivo de descarte en cada alternativa incorrecta. | RF-12, RF-16 |
| RN-14 | Un examen solo puede contener preguntas publicadas u observadas. | RF-40, RF-51 |

---

## 5. Actores

| Actor | Descripción | Fase |
|---|---|---|
| Visitante | Persona sin cuenta; ve la página informativa y se registra. | Piloto |
| Estudiante | Postulante a la UNMSM que practica. | Piloto |
| Revisor | Miembro del área académica que valida contenido y atiende reportes. | Piloto |
| Administrador | Gestiona usuarios, estructura académica, importación y exámenes. | Piloto |
| Servicio de correo | Sistema externo que envía los correos de recuperación de contraseña. | Piloto |
| Pasarela de pago | Sistema externo que procesa los cobros. | v1.1 |
| Profesor, padre o tutor, ingresante | Ver documento de producto. | Futuro |

---

## 6. Decisiones pendientes que afectan requisitos

| # | Decisión | Requisitos afectados | Responsable | Antes de |
|---|---|---|---|---|
| P-01 | Plantilla de pregunta (campos y formato) | RF-11, RF-12 | Académica + Software | Semana 1 |
| P-02 | Examen UNMSM: duración y cantidad de preguntas por curso en cada área (A–E), según el prospecto | RF-10, RF-40, RF-47, RF-51 | Académica | Semana 2 |
| P-03 | Cálculo del puntaje: correctas, incorrectas, en blanco | RF-47 | Académica | Semana 2 |
| P-04 | Nivel de dificultad 4: precisar su criterio y en qué se diferencia del nivel 1 | RF-17 | Académica | Semana 1 |
| P-05 | Al corregir una pregunta, ¿se recalculan puntajes pasados? | RF-18, RF-47 | Académica + Software | Semana 3 |
| P-06 | ¿Las estadísticas combinan modo estudio y exámenes? | RF-60 | Académica + Software | Semana 3 |
| P-07 | Caducidad del enlace de recuperación de contraseña | RF-03 | Software | Semana 2 |
| P-08 | Alcance de accesibilidad para el piloto | RNF-17 | Software | Semana 2 |
| P-09 | Plan gratuito y acceso al historial al vencer | RF-86 | Comercial | Antes de v1.1 |
| P-10 | Quién valida este catálogo y acepta el piloto | Todos | Coordinación general | Semana 1 |

---

## 7. Historial del documento

| Versión | Fecha | Cambio | Autor |
|---|---|---|---|
| 0.1 | 13/12/2026 | Borrador inicial a partir del cuestionario | `[nombre]` |
| 0.2 | 24/12/2026 | Dificultad con 4 niveles (RF-17, P-04); la revisión se hace por versión y las observadas siguen disponibles (RF-18, RF-20, RF-23) | `[nombre]` |
| 0.3 | 24/12/2026 | Cursos compartidos entre universidades y áreas (RF-10, RF-30); examen por área (RF-40, RF-41); examen aleatorio (RF-51) | `[nombre]` |
