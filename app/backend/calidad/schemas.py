from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

TipoReporte = Literal["clave_incorrecta", "enunciado", "ambiguedad", "explicacion", "mejora", "otro"]
EstadoReporte = Literal["abierto", "en_revision", "resuelto", "descartado"]


# Revision
class RevisionEntrada(BaseModel):
    decision: Literal["aprobada", "rechazada"]
    comentario: str | None = None

    @model_validator(mode="after")
    def exigir_comentario(self):
        if self.decision == "rechazada" and not (self.comentario or "").strip():
            raise ValueError("Al rechazar hay que escribir un comentario.")
        return self

class RevisionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pregunta_version_id: int
    revisor_id: int
    decision: str
    comentario: str | None
    creado_en: datetime


# Reporte
class ReporteEntrada(BaseModel):
    pregunta_version_id: int
    tipo: TipoReporte
    descripcion: str = Field(min_length=1)

class ReporteSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pregunta_id: int
    pregunta_version_id: int
    usuario_id: int
    tipo: str
    descripcion: str
    estado: str
    responsable_id: int | None
    resolucion: str | None
    creado_en: datetime
    resuelto_en: datetime | None

class ReporteEditar(BaseModel):
    estado: EstadoReporte | None = None
    responsable_id: int | None = None
    resolucion: str | None = None
