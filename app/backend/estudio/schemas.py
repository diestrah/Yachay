from pydantic import BaseModel, Field

from contenido.schemas_preguntas import DescarteSalida, PreguntaEstudianteSalida


# SesionEstudio
class SesionEstudioEntrada(BaseModel):
    universidad_curso_id: int
    tema_ids: list[int] = Field(min_length=1)
    dificultad: int | None = Field(default=None, ge=1, le=4)

class SesionEstudioSalida(BaseModel):
    id: int
    universidad_curso_id: int
    tema_ids: list[int]
    dificultad: int | None
    preguntas_disponibles: int


# Siguiente pregunta
class ProgresoSesionSalida(BaseModel):
    respondidas: int
    disponibles: int

class SiguientePreguntaSalida(PreguntaEstudianteSalida):
    progreso: ProgresoSesionSalida


# RespuestaEstudio
class RespuestaEstudioEntrada(BaseModel):
    pregunta_version_id: int
    alternativa_id: int
    tiempo_seg: int | None = Field(default=None, ge=0)

class RespuestaEstudioSalida(BaseModel):
    respuesta_id: int
    correcta: bool
    alternativa_elegida_id: int
    alternativa_correcta_id: int
    explicacion: str
    explicacion_imagen_url: str | None
    descartes: list[DescarteSalida]


# Resumen
class ResumenTemaSalida(BaseModel):
    tema_id: int
    tema: str
    respondidas: int
    correctas: int

class ResumenSesionSalida(BaseModel):
    respondidas: int
    correctas: int
    por_tema: list[ResumenTemaSalida]
