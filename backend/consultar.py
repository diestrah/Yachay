from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from modelos import Curso, UniversidadCurso


consulta = (
    select(Curso.nombre, UniversidadCurso.orden)
    .join(UniversidadCurso)
    .order_by(UniversidadCurso.orden)
)

with Session(engine) as sesion:
    for fila in sesion.execute(consulta):
        print(fila.orden, fila.nombre)
