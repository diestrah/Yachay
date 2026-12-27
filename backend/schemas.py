from pydantic import BaseModel

class CursoSalida(BaseModel):
    id: int
    nombre: str
    orden: int   
    
class CursoEntrada(BaseModel):
    nombre: str
    orden: int
  