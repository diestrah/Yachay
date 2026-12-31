from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from contenido.schemas import TemaSalida

Letra = Literal["A", "B", "C", "D", "E"]


# Regla compartida por la versión nueva y la importación (RN-13)
def comprobar_alternativas(letras: list[str], correctas: list[bool]):
    if len(set(letras)) != len(letras):
        raise ValueError("Hay letras repetidas.")
    if correctas.count(True) != 1:
        raise ValueError("Debe tener exactamente una alternativa correcta.")


# Contexto
class ContextoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tipo: str
    titulo: str | None
    contenido: str | None
    imagen_url: str | None


# Alternativa
class AlternativaEntrada(BaseModel):
    letra: Letra
    texto: str | None = None
    imagen_url: str | None = None
    es_correcta: bool
    motivo_descarte: str | None = None

    @model_validator(mode="after")
    def tener_contenido(self):
        if not self.texto and not self.imagen_url:
            raise ValueError("La alternativa necesita texto o imagen.")
        return self

class AlternativaSalida(BaseModel):
    # Para admin y revisor: incluye la clave.
    model_config = ConfigDict(from_attributes=True)

    id: int
    letra: str
    texto: str | None
    imagen_url: str | None
    es_correcta: bool
    motivo_descarte: str | None

class AlternativaEstudianteSalida(BaseModel):
    # Para el estudiante: sin es_correcta ni motivo_descarte, que revelan la clave.
    model_config = ConfigDict(from_attributes=True)

    id: int
    letra: str
    texto: str | None
    imagen_url: str | None

class DescarteSalida(BaseModel):
    alternativa_id: int
    letra: str
    motivo: str | None


class PreguntaEstudianteSalida(BaseModel):
    # Lo que ve el estudiante antes de responder. La usan estudio y examenes.
    pregunta_version_id: int
    codigo: str
    temas: list[str]
    dificultad: int
    contexto: ContextoSalida | None
    enunciado: str
    imagen_url: str | None
    alternativas: list[AlternativaEstudianteSalida]


# PreguntaVersion
class VersionEntrada(BaseModel):
    enunciado: str = Field(min_length=1)
    imagen_url: str | None = None
    explicacion: str = Field(min_length=1)
    explicacion_imagen_url: str | None = None
    motivo_cambio: str = Field(min_length=1)
    alternativas: list[AlternativaEntrada] = Field(min_length=2)

    @field_validator("alternativas")
    @classmethod
    def validar_alternativas(cls, valor: list[AlternativaEntrada]):
        comprobar_alternativas([a.letra for a in valor], [a.es_correcta for a in valor])
        return valor

class AutorSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str

class VersionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pregunta_id: int
    numero: int
    enunciado: str
    imagen_url: str | None
    explicacion: str
    explicacion_imagen_url: str | None
    motivo_cambio: str | None
    estado: str
    autor: AutorSalida
    creado_en: datetime
    alternativas: list[AlternativaSalida]


# Pregunta
class PreguntaResumenSalida(BaseModel):
    # Una fila de la lista. El enunciado y estado_revision son de la versión más reciente.
    id: int
    codigo: str
    curso_id: int
    curso: str
    temas: list[str]
    dificultad: int
    estado: str
    estado_revision: str
    enunciado: str
    creado_en: datetime

class PreguntaDetalleSalida(BaseModel):
    id: int
    codigo: str
    curso_id: int
    curso: str
    dificultad: int
    estado: str
    fuente: str | None
    anio: int | None
    temas: list[TemaSalida]
    contexto: ContextoSalida | None
    version_actual: VersionSalida | None
    version_en_preparacion: VersionSalida | None

class TemaConConteoSalida(TemaSalida):
    preguntas_disponibles: int


# Importación: los nombres son los de la plantilla (modelo-datos.md, sección 6)
class AlternativaImportar(BaseModel):
    letra: Letra
    texto: str | None = None
    imagen: str | None = None
    correcta: bool
    descarte: str | None = None

class ContextoImportar(BaseModel):
    ref: str = Field(min_length=1)
    tipo: Literal["lectura", "imagen", "caso"]
    titulo: str | None = None
    contenido: str | None = None
    imagen: str | None = None

class PreguntaImportar(BaseModel):
    codigo: str = Field(min_length=1)
    curso: str
    temas: list[str] = Field(min_length=1)
    dificultad: int = Field(ge=1, le=4)
    fuente: str | None = None
    anio: int | None = Field(default=None, ge=1900, le=2100)
    contexto_ref: str | None = None
    enunciado: str = Field(min_length=1)
    imagen: str | None = None
    explicacion: str = Field(min_length=1)
    alternativas: list[AlternativaImportar] = Field(min_length=2)

    @field_validator("alternativas")
    @classmethod
    def validar_alternativas(cls, valor: list[AlternativaImportar]):
        comprobar_alternativas([a.letra for a in valor], [a.correcta for a in valor])
        if any(not a.texto and not a.imagen for a in valor):
            raise ValueError("Cada alternativa necesita texto o imagen.")
        return valor

class ArchivoImportar(BaseModel):
    # Listas de dict: cada fila se valida aparte, para que una mala no anule las demás.
    universidad: str
    contextos: list[dict] = []
    preguntas: list[dict]

class ErrorImportacionSalida(BaseModel):
    fila: int
    codigo: str | None
    campo: str
    mensaje: str

class ImportacionSalida(BaseModel):
    importadas: int
    con_errores: int
    errores: list[ErrorImportacionSalida]

class ImagenSalida(BaseModel):
    url: str
