from datetime import datetime

from sqlalchemy import BigInteger, Text, DateTime
from sqlalchemy import ForeignKey, CheckConstraint, Identity, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

from database import Base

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
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    resuelto_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)


class Auditoria(Base):
    __tablename__ = "auditoria"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=True) 
    entidad: Mapped[str] = mapped_column(Text)
    entidad_id: Mapped[int] = mapped_column(BigInteger)
    accion: Mapped[str] = mapped_column(Text) 
    datos_antes: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    datos_despues: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())