from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from contenido.schemas_preguntas import DescarteSalida, PreguntaEstudianteSalida

TipoExamen = Literal["predefinido", "generado"]


# Examen
class ExamenEntrada(BaseModel):
    area_id: int
    nombre: str = Field(min_length=1)
    descripcion: str | None = None
    duracion_min: int = Field(gt=0)
    publicado: bool = False
    pregunta_ids: list[int] = Field(min_length=1)   # en el orden del examen

class ExamenEditar(BaseModel):
    area_id: int | None = None
    nombre: str | None = Field(default=None, min_length=1)
    descripcion: str | None = None
    duracion_min: int | None = Field(default=None, gt=0)
    publicado: bool | None = None
    pregunta_ids: list[int] | None = Field(default=None, min_length=1)

class ExamenGenerarEntrada(BaseModel):
    area_id: int

class ExamenSalida(BaseModel):
    id: int
    area_id: int
    area: str
    tipo: str
    nombre: str
    descripcion: str | None
    duracion_min: int
    publicado: bool
    total_preguntas: int


# IntentoExamen
class IntentoResumenSalida(BaseModel):
    # No incluye preguntas: sirve para la lista y para la respuesta de finalizar.
    id: int
    examen_id: int
    examen: str
    estado: str
    iniciado_en: datetime
    finalizado_en: datetime | None
    correctas: int | None
    incorrectas: int | None
    en_blanco: int | None
    puntaje: float | None

class PreguntaIntentoSalida(PreguntaEstudianteSalida):
    orden: int
    alternativa_id: int | None
    marcada_revisar: bool

class IntentoSalida(BaseModel):
    id: int
    examen_id: int
    examen: str
    estado: str
    iniciado_en: datetime
    fin_programado: datetime
    segundos_restantes: int
    preguntas: list[PreguntaIntentoSalida]


# RespuestaExamen
class RespuestaExamenEntrada(BaseModel):
    # Obligatoria aunque acepte null: así nadie deja una respuesta en blanco por olvidar el campo.
    alternativa_id: int | None
    marcada_revisar: bool = False

class RespuestaExamenSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    orden: int
    alternativa_id: int | None
    marcada_revisar: bool
    actualizada_en: datetime


# Resultado
class ResultadoCursoSalida(BaseModel):
    curso_id: int
    curso: str
    total: int
    correctas: int
    incorrectas: int
    en_blanco: int

class ResultadoPreguntaSalida(PreguntaEstudianteSalida):
    orden: int
    curso: str
    alternativa_elegida_id: int | None
    alternativa_correcta_id: int
    correcta: bool | None
    explicacion: str
    explicacion_imagen_url: str | None
    descartes: list[DescarteSalida]

class ResultadoSalida(IntentoResumenSalida):
    por_curso: list[ResultadoCursoSalida]
    preguntas: list[ResultadoPreguntaSalida]
