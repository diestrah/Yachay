from pydantic import BaseModel


class ProgresoCursoSalida(BaseModel):
    curso_id: int
    curso: str
    respondidas: int
    correctas: int
    porcentaje: float | None   # null si todavía no respondió nada

class ProgresoTemaSalida(BaseModel):
    tema_id: int
    tema: str
    respondidas: int
    correctas: int
    porcentaje: float | None
