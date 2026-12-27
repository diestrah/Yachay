from sqlalchemy import select
from sqlalchemy.orm import Session

from modelos import Curso

CURSOS = [
    {"id": 1, "nombre": "Aritmética", "orden": 1},
    {"id": 2, "nombre": "Álgebra", "orden": 2},
    {"id": 3, "nombre": "Geometría", "orden": 3},
]


class NoEncontradoError(Exception):
    pass

class DuplicadoError(Exception):
    pass


def listar_cursos(sesion: Session):
    return sesion.scalars(select(Curso)).all()


def obtener_curso(curso_id: int):
    for curso in CURSOS:
        if curso["id"] == curso_id:
            return curso
    raise NoEncontradoError("No se encontró el curso")


def crear_curso(datos: CursoEntrada):
    nuevo = {"id": len(CURSOS) + 1, "nombre": datos.nombre, "orden": datos.orden}
    
    for c in CURSOS:
        if c["nombre"] == nuevo["nombre"]:
            raise DuplicadoError("Ya existe ese nombre")
        
    CURSOS.append(nuevo)
    return nuevo