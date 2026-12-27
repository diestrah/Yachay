from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Identity, Text, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column




class Base(DeclarativeBase):
    pass


class Curso(Base):
    __tablename__ = "curso"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    nombre: Mapped[str] = mapped_column(Text, unique=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
class Universidad(Base):
    __tablename__ = "universidad"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    siglas: Mapped[str] = mapped_column(Text, unique=True)
    nombre: Mapped[str] = mapped_column(Text)
    activa: Mapped[bool] = mapped_column(server_default=text("true"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())