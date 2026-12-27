from pydantic import BaseModel

from pydantic import ConfigDict

class CursoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
  
    id: int
    nombre: str
    
    
class CursoEntrada(BaseModel):
    nombre: str
    orden: int
  