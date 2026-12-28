from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Text, text
from sqlalchemy import ForeignKey, func, Identity, UniqueConstraint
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
    
 
class UniversidadCurso(Base):
    __tablename__ = "universidad_curso"
    __table_args__ = (UniqueConstraint("universidad_id", "curso_id"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    universidad_id: Mapped[int] = mapped_column(ForeignKey("universidad.id"))
    curso_id: Mapped[int] = mapped_column(ForeignKey("curso.id"))
    orden: Mapped[int]
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Tema(Base):
    __tablename__ = "tema"
    __table_args__ = (UniqueConstraint("universidad_curso_id", "nombre"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    universidad_curso_id: Mapped[int] = mapped_column(ForeignKey("universidad_curso.id"))
    nombre: Mapped[str] = mapped_column(Text)
    orden: Mapped[int]
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    