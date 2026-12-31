from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, Text, Identity, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from core.database import Base

# core no importa de ningún módulo. Esto solo lo lee el editor, no se ejecuta;
# SQLAlchemy encuentra la clase por su nombre: "Usuario".
if TYPE_CHECKING:
    from usuarios.modelos import Usuario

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

    usuario: Mapped["Usuario | None"] = relationship()
