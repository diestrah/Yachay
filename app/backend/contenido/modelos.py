from datetime import datetime

from sqlalchemy import BigInteger, Integer, SmallInteger, DateTime, Text, CHAR, Boolean, text
from sqlalchemy import ForeignKey, func, Identity, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base
from usuarios.modelos import Usuario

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
    curso: Mapped["Curso"] = relationship()

    universidad: Mapped["Universidad"] = relationship()


class Tema(Base):
    __tablename__ = "tema"
    __table_args__ = (UniqueConstraint("universidad_curso_id", "nombre"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    universidad_curso_id: Mapped[int] = mapped_column(ForeignKey("universidad_curso.id"))
    nombre: Mapped[str] = mapped_column(Text)
    orden: Mapped[int]
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    universidad_curso: Mapped["UniversidadCurso"] = relationship()


class Area(Base):
    __tablename__ = "area"
    __table_args__ = (UniqueConstraint("universidad_id", "codigo"),
                      CheckConstraint("duracion_min > 0", name="ck_area_duracion"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    universidad_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("universidad.id"))
    codigo: Mapped[str] = mapped_column(Text)
    nombre: Mapped[str] = mapped_column(Text)
    duracion_min: Mapped[int] = mapped_column(Integer,) 
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    universidad: Mapped["Universidad"] = relationship()


class AreaCurso(Base):
    __tablename__ = "area_curso"
    __table_args__= (CheckConstraint("cantidad > 0", name="ck_area_curso_cant"),)
    
    area_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("area.id"), primary_key=True)
    universidad_curso_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("universidad_curso.id"), primary_key=True)
    cantidad: Mapped[int] = mapped_column(SmallInteger)

    area: Mapped["Area"] = relationship()
    universidad_curso: Mapped["UniversidadCurso"] = relationship()


class Contexto(Base):
    __tablename__ = "contexto"
    __table_args__= (CheckConstraint("tipo IN ('lectura', 'imagen', 'caso')", name="ck_contexto_tipo"),)
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    tipo: Mapped[str] = mapped_column(Text) 
    titulo: Mapped[str] = mapped_column(Text, nullable=True)
    contenido: Mapped[str] = mapped_column(Text, nullable=True)
    imagen_url: Mapped[str] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    

class Pregunta(Base):
    __tablename__ = "pregunta"
    __table_args__= (CheckConstraint("dificultad <= 4 AND dificultad > 0", name="ck_pregunta_dificultad"),
                     CheckConstraint("estado IN ('borrador', 'publicada', 'observada', 'archivada')", 
                                     name="ck_pregunta_estado"))
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    codigo: Mapped[str] = mapped_column(Text, unique=True)
    curso_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("curso.id"))
    contexto_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("contexto.id"), nullable=True)
    dificultad: Mapped[int] = mapped_column(SmallInteger) 
    estado: Mapped[str] = mapped_column(Text) 
    version_actual_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta_version.id", use_alter=True, 
                                                                          name="fk_pregunta_version_actual"), nullable=True)
    fuente: Mapped[str] = mapped_column(Text, nullable=True)
    anio: Mapped[int] = mapped_column(SmallInteger, nullable=True)
    autor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now() , onupdate=func.now())

    curso: Mapped["Curso"] = relationship()
    contexto: Mapped["Contexto | None"] = relationship()
    autor: Mapped["Usuario"] = relationship()
    # Hay dos FK entre pregunta y pregunta_version: foreign_keys dice cuál usar.
    # viewonly: solo para leer. Para cambiarla se asigna version_actual_id.
    version_actual: Mapped["PreguntaVersion | None"] = relationship(foreign_keys=[version_actual_id], viewonly=True)
    temas: Mapped[list["Tema"]] = relationship(secondary="pregunta_tema", viewonly=True, order_by="Tema.id")


class PreguntaVersion(Base):
    __tablename__ = "pregunta_version"
    __table_args__ = (UniqueConstraint("pregunta_id", "numero"),
                      CheckConstraint("estado IN ('borrador', 'en_revision', 'aprobada', 'rechazada')", 
                                      name="ck_preg_version_estado"))
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    pregunta_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta.id"))
    numero: Mapped[int] = mapped_column(Integer)
    enunciado: Mapped[str] = mapped_column(Text)
    imagen_url: Mapped[str] = mapped_column(Text, nullable=True)
    explicacion: Mapped[str] = mapped_column(Text)
    explicacion_imagen_url: Mapped[str] = mapped_column(Text, nullable=True)
    autor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    motivo_cambio: Mapped[str] = mapped_column(Text, nullable=True)
    estado: Mapped[str] = mapped_column(Text, server_default="borrador") 
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    pregunta: Mapped["Pregunta"] = relationship(foreign_keys=[pregunta_id])
    autor: Mapped["Usuario"] = relationship()
    alternativas: Mapped[list["Alternativa"]] = relationship(back_populates="pregunta_version", order_by="Alternativa.letra")


class Alternativa(Base):
    __tablename__ = "alternativa"
    __table_args__= (UniqueConstraint("pregunta_version_id", "letra"),
                     CheckConstraint("letra IN ('A', 'B', 'C', 'D', 'E')", name="ck_alternativa_letra"))
    
    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    pregunta_version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta_version.id"))
    letra: Mapped[str] = mapped_column(CHAR(1))
    texto: Mapped[str] = mapped_column(Text, nullable=True)
    imagen_url: Mapped[str] = mapped_column(Text, nullable=True)
    es_correcta: Mapped[bool] = mapped_column(Boolean)
    motivo_descarte: Mapped[str] = mapped_column(Text, nullable=True)

    pregunta_version: Mapped["PreguntaVersion"] = relationship(back_populates="alternativas")


class PreguntaTema(Base):
    __tablename__ = "pregunta_tema"
    
    pregunta_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pregunta.id") ,primary_key=True)
    tema_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tema.id"), primary_key=True)

    pregunta: Mapped["Pregunta"] = relationship()
    tema: Mapped["Tema"] = relationship()
