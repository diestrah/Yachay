from pydantic import BaseModel, ConfigDict, Field

# Curso
class CursoEntrada(BaseModel):
    nombre: str

class CursoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
  
    id: int
    nombre: str
        

# Universidad
class UniversidadSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    siglas: str
    nombre: str
    activa: bool


# UniversidadCurso
class UniversidadCursoEntrada(BaseModel):
    universidad_id: int
    curso_id: int
    orden: int
    
class UniversidadCursoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    universidad_id: int
    curso_id: int
    orden: int

class CursoDeUniversidadSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    universidad_curso_id: int
    curso_id: int
    nombre: str
    orden: int

class UniversidadCursoEditar(BaseModel):
    orden: int

    
# Tema    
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
    
class TemaEditar(BaseModel):
    nombre: str | None = None
    orden: int | None = None


# Area
class AreaEntrada(BaseModel):
    universidad_id: int
    codigo: str
    nombre: str
    duracion_min: int = Field(gt=0)
    
class AreaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    universidad_id: int
    codigo: str
    nombre: str
    duracion_min: int 

class AreaEditar(BaseModel):
    codigo: str | None = None
    nombre: str | None = None
    duracion_min: int | None = Field(default=None, gt=0)


# AreaCurso
class AreaCursoEntrada(BaseModel):
    universidad_curso_id: int
    cantidad: int = Field(gt=0)
    
class AreaCursoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    area_id: int
    universidad_curso_id: int
    cantidad: int
    
"""
# ContextoEntrada
class ContextoEntrada(BaseModel):
    tipo: str 
    titulo: str | None = None
    contenido: str | None = None    
    imagen_url: str | None = None   
    
class ContextoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    tipo: str
    titulo: str
    contenido: str
    imagen_url: str    
"""
