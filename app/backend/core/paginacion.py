from pydantic import BaseModel
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

TAMANO_MAXIMO = 100


# Pagina[UsuarioSalida] es como Pagina<UsuarioSalida> en C#.
class Pagina[T](BaseModel):
    items: list[T]
    pagina: int
    tamano: int
    total: int


def paginar(sesion: Session, consulta: Select, pagina: int, tamano: int):
    # Devuelve los objetos de esa página y el total de resultados.
    pagina = max(pagina, 1)
    tamano = min(max(tamano, 1), TAMANO_MAXIMO)

    total = sesion.scalar(select(func.count()).select_from(consulta.order_by(None).subquery()))
    items = sesion.scalars(consulta.limit(tamano).offset((pagina - 1) * tamano)).all()
    return {"items": items, "pagina": pagina, "tamano": tamano, "total": total}
