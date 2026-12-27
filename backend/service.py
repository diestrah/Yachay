from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from modelos import Curso
from schemas import CursoEntrada

class NoEncontradoError(Exception):
    pass

class DuplicadoError(Exception):
    pass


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