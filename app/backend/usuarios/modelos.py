from datetime import datetime

from sqlalchemy import BigInteger, Text, Boolean, DateTime, text, func
from sqlalchemy import Identity, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base

class Usuario(Base):
    __tablename__ = "usuario"
    __table_args__ = (CheckConstraint("rango_edad in ('menor_14', '14_17', '18_mas')", name="ck_usuario_rango_edad"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    nombre: Mapped[str] = mapped_column(Text)
    apellido: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    rango_edad: Mapped[str] = mapped_column(Text)
    carrera_interes: Mapped[str] = mapped_column(Text, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    

class Rol(Base):
    __tablename__ = "rol"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    codigo: Mapped[str] = mapped_column(Text, unique=True)
    nombre: Mapped[str] = mapped_column(Text)
    

class UsuarioRol(Base):
    __tablename__ = "usuario_rol"
    
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), primary_key=True)
    rol_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("rol.id"), primary_key=True)
    asignado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    usuario: Mapped["Usuario"] = relationship()
    rol: Mapped["Rol"] = relationship()


class TokenRecuperacion(Base):
    __tablename__ = "token_recuperacion"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    usuario: Mapped["Usuario"] = relationship()
