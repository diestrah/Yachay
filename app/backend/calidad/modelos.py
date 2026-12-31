from datetime import datetime

from sqlalchemy import BigInteger, Text, DateTime
from sqlalchemy import ForeignKey, CheckConstraint, Identity, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.database import Base
from contenido.modelos import Pregunta, PreguntaVersion
from usuarios.modelos import Usuario

class Revision(Base):
    __tablename__ = "revision"
    __table_args__= (CheckConstraint("decision in ('aprobada', 'rechazada')",name="ck_revision_decision"),
        CheckConstraint("decision <> 'rechazada' OR comentario IS NOT NULL", name="ck_revision_comentario"),)
        
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    pregunta_version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta_version.id"))
    revisor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    decision: Mapped[str] = mapped_column(Text) 
    comentario: Mapped[str] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    pregunta_version: Mapped["PreguntaVersion"] = relationship()
    revisor: Mapped["Usuario"] = relationship()


class Reporte(Base):
    __tablename__ = "reporte"
    __table_args__ = (CheckConstraint("tipo in ('clave_incorrecta', 'enunciado', 'ambiguedad', 'explicacion', 'mejora', 'otro')", 
                                      name="ck_reporte_tipo"),
                      CheckConstraint("estado in ('abierto', 'en_revision', 'resuelto', 'descartado')",
                                      name="ck_reporte_estado"))
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    pregunta_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta.id"))
    pregunta_version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta_version.id"))
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    tipo: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str] = mapped_column(Text)
    estado: Mapped[str] = mapped_column(Text)
    responsable_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=True)
    resolucion: Mapped[str] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    resuelto_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    pregunta: Mapped["Pregunta"] = relationship()
    pregunta_version: Mapped["PreguntaVersion"] = relationship()
    # Dos FK a usuario: foreign_keys dice cuál usa cada relación.
    usuario: Mapped["Usuario"] = relationship(foreign_keys=[usuario_id])
    responsable: Mapped["Usuario | None"] = relationship(foreign_keys=[responsable_id])
