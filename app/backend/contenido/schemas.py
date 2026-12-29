from pydantic import BaseModel

from pydantic import ConfigDict

# DTOs Curso
class CursoEntrada(BaseModel):
    nombre: str

class CursoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
  
    id: int
    nombre: str
    

# DTOs Tema    
class TemaEntrada(BaseModel):
    universidad_curso_id: int
    nombre: str
    orden: int
    
class TemaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    universidad_curso_id: int
    nombre: str
    orden: int
    

class UniversidadSalida(BaseModel):
    
    
    SSid: int
    siglas: str
    nombre: str
    activa: bool