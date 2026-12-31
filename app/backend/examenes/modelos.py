from datetime import datetime

from sqlalchemy import BigInteger, Integer, DateTime, Text, Boolean, Numeric
from sqlalchemy import Identity, ForeignKey, CheckConstraint, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base
from contenido.modelos import Alternativa, Area, Pregunta, PreguntaVersion
from usuarios.modelos import Usuario

class Examen(Base):
    __tablename__ = "examen"
    __table_args__= (CheckConstraint("tipo in ('predefinido', 'generado')", name="ck_examen_tipo"),
                     CheckConstraint("duracion_min > 0", name="ck_examen_duracion"))
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    area_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("area.id"))
    tipo: Mapped[str] = mapped_column(Text)
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=True)
    nombre: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str] = mapped_column(Text, nullable=True)
    duracion_min: Mapped[int] = mapped_column(Integer)
    publicado: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    area: Mapped["Area"] = relationship()
    usuario: Mapped["Usuario | None"] = relationship()


class ExamenPregunta(Base):
    __tablename__ = "examen_pregunta"
    __table_args__ = (UniqueConstraint("examen_id", "orden"),)
    
    examen_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("examen.id"), primary_key=True)
    pregunta_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta.id"), primary_key=True)
    orden: Mapped[int] = mapped_column(Integer)

    examen: Mapped["Examen"] = relationship()
    pregunta: Mapped["Pregunta"] = relationship()


class IntentoExamen(Base):
    __tablename__ = "intento_examen"
    __table_args__ = (CheckConstraint("estado in ('en_curso', 'finalizado', 'expirado')", name="ck_intento_examen_estado"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    examen_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("examen.id"))
    estado: Mapped[str] = mapped_column(Text)
    iniciado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fin_programado: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finalizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    correctas: Mapped[int] = mapped_column(Integer, nullable=True)
    incorrectas: Mapped[int] = mapped_column(Integer, nullable=True)
    en_blanco: Mapped[int] = mapped_column(Integer, nullable=True)
    puntaje: Mapped[float] = mapped_column(Numeric(8, 3), nullable=True)

    usuario: Mapped["Usuario"] = relationship()
    examen: Mapped["Examen"] = relationship()


class RespuestaExamen(Base):
    __tablename__ = "respuesta_examen"
    
    intento_examen_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("intento_examen.id"), primary_key=True)
    orden: Mapped[int] = mapped_column(Integer, primary_key=True)
    pregunta_version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta_version.id"))
    alternativa_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("alternativa.id"), nullable=True)
    marcada_revisar: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    correcta: Mapped[bool] = mapped_column(Boolean, nullable=True)
    actualizada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    intento_examen: Mapped["IntentoExamen"] = relationship()
    pregunta_version: Mapped["PreguntaVersion"] = relationship()
    alternativa: Mapped["Alternativa | None"] = relationship()
