from sqlalchemy.orm import Session

from database import engine
from modelos import Universidad, UniversidadCurso

with Session(engine) as sesion:
    unmsm = Universidad(siglas="UNMSM", nombre="Universidad Nacional Mayor de San Marcos")
    sesion.add(unmsm)
    sesion.flush()
 
    sesion.add(UniversidadCurso(universidad_id=unmsm.id, curso_id=1, orden=1))
    sesion.commit()