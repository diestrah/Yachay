from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

# Literal solo acepta los valores de la lista, como un enum.
RangoEdad = Literal["menor_14", "14_17", "18_mas"]
CodigoRol = Literal["estudiante", "revisor", "admin"]


# Registro
class RegistroEntrada(BaseModel):
    nombre: str = Field(min_length=1)
    apellido: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    rango_edad: RangoEdad
    carrera_interes: str | None = None
    acepta_politica: Literal[True]


# Login
class LoginEntrada(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)

class UsuarioLoginSalida(BaseModel):
    id: int
    nombre: str
    apellido: str
    roles: list[str]

class LoginSalida(BaseModel):
    access_token: str
    tipo: str = "Bearer"
    expira_en: int
    usuario: UsuarioLoginSalida


# Recuperar contraseña
class RecuperarEntrada(BaseModel):
    email: EmailStr

class RestablecerEntrada(BaseModel):
    token: str
    nueva_password: str = Field(min_length=8, max_length=128)


# Usuario
class UsuarioSalida(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: str
    rango_edad: str
    carrera_interes: str | None
    roles: list[str]

class UsuarioAdminSalida(UsuarioSalida):
    activo: bool
    creado_en: datetime

class PerfilEditar(BaseModel):
    nombre: str | None = Field(default=None, min_length=1)
    apellido: str | None = Field(default=None, min_length=1)
    email: EmailStr | None = None
    rango_edad: RangoEdad | None = None
    carrera_interes: str | None = None

class RolesEntrada(BaseModel):
    roles: list[CodigoRol] = Field(min_length=1)
