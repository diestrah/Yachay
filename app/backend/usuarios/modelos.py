from datetime import datetime

from sqlalchemy import BigInteger, Text, Boolean, DateTime, text, func
from sqlalchemy import Identity, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass


## Pendiente: ¿agregamos edad? Cuanto menos datos del usuario, mejor para evitar conflictos legales
class Usuario(Base):
    __tablename__ = "usuario"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity, primary_key=True)
    nombre: Mapped[str] = mapped_column(Text)
    apellido: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    rango_edad: Mapped[str] = mapped_column(Text)
    carrera_interes: Mapped[str] = mapped_column(Text, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, server_default=text(True))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now())
    

class Rol(Base):
    __tablename__ = "rol"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity, primary_key=True)
    codigo: Mapped[str] = mapped_column(Text, unique=True)
    nombre: Mapped[str] = mapped_column(Text)
    

class UsuarioRol(Base):
    __tablename__ = "usuario_rol"
    
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), primary_key=True)
    rol_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("rol.id"), primary_key=True)
    asignado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    

class TokenRecuperacion(Base):
    __tablename__ = "token_recuperacion"
    
    id: Mapped[int] = mapped_column(BigInteger, Identity, primary_key=True)
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    usado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), nullable=True) 