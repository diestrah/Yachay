from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.contenido.modelos import Curso, Tema, UniversidadCurso
from backend.contenido.schemas import CursoEntrada, TemaEntrada

# Exceptions:
class NoEncontradoError(Exception):
    pass

class DuplicadoError(Exception):
    pass


# Curso

def listar_cursos(sesion: Session):
    return sesion.scalars(select(Curso)).all()

def obtener_curso(sesion: Session, curso_id: int):
    curso = sesion.get(Curso, curso_id)
    if curso is None:
        raise NoEncontradoError("No encontró el curso")
    return curso

def crear_curso(sesion: Session, datos: CursoEntrada):
    curso = Curso(nombre=datos.nombre)
    sesion.add(curso)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ya existe ese nombre")
    return curso


# Tema
def listar_temas(sesion: Session, curso_id: int, universidad_id: int):
    consulta= (
        select(Tema)
        .join(UniversidadCurso)
        .where(
            UniversidadCurso.curso_id == curso_id,
            UniversidadCurso.universidad_id == universidad_id
        )
        .order_by(Tema.orden)
    )
    return sesion.scalars(consulta).all()

def crear_tema(sesion: Session, datos: TemaEntrada):
    universidad_curso = sesion.get(UniversidadCurso, datos.universidad_curso_id)
    if universidad_curso is None:
        raise NoEncontradoError("No existe ese curso en la universidad")
    
    tema = Tema(
        universidad_curso_id=datos.universidad_curso_id,
        nombre=datos.nombre,
        orden=datos.orden,
        )
    sesion.add(tema)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ese tema ya existe en el curso")
    return tema

