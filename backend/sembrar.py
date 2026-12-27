from sqlalchemy.orm import Session

from database import engine
from modelos import Curso

with Session(engine) as sesion:
    curso = Curso(nombre="Álgebra")
    sesion.add(curso)
    sesion.commit()
    print(curso.id, curso.nombre)