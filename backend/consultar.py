from sqlalchemy.orm import Session

import service
from database import engine

with Session(engine) as sesion:
    for curso in service.listar_cursos(sesion):
        print(curso.id, curso.nombre)
