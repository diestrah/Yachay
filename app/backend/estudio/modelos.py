from datetime import datetime

from sqlalchemy import BigInteger, Integer, DateTime, Boolean
from sqlalchemy import ForeignKey, Identity, func, UniqueConstraint 
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base
from contenido.modelos import Alternativa, PreguntaVersion, UniversidadCurso
from usuarios.modelos import Usuario

class SesionEstudio(Base):
    __tablename__ = "sesion_estudio"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    universidad_curso_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("universidad_curso.id"))
    filtros: Mapped[dict] = mapped_column(JSONB)
    iniciada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finalizada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    usuario: Mapped["Usuario"] = relationship()
    universidad_curso: Mapped["UniversidadCurso"] = relationship()


class RespuestaEstudio(Base):
    __tablename__ = "respuesta_estudio"
    __table_args__ = (UniqueConstraint("sesion_estudio_id","pregunta_version_id", name="uq_respuesta_estudio_sesion_pregunta"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    sesion_estudio_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("sesion_estudio.id"))
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    pregunta_version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta_version.id"))
    alternativa_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("alternativa.id"))
    correcta: Mapped[bool] = mapped_column(Boolean)
    tiempo_seg: Mapped[int] = mapped_column(Integer, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    sesion_estudio: Mapped["SesionEstudio"] = relationship()
    usuario: Mapped["Usuario"] = relationship()
    pregunta_version: Mapped["PreguntaVersion"] = relationship()
    alternativa: Mapped["Alternativa"] = relationship()
