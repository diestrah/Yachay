# Errores que lanzan los services. Las rutas los convierten en respuestas HTTP.
# `codigo` es la constante que usa el frontend (contrato-api.md, sección 1.4).

class ErrorNegocio(Exception):
    codigo = "ERROR"

    def __init__(self, mensaje: str, codigo: str | None = None):
        super().__init__(mensaje)
        if codigo is not None:
            self.codigo = codigo

# 404
class NoEncontradoError(ErrorNegocio):
    codigo = "NO_ENCONTRADO"

# 409: ya existe
class DuplicadoError(ErrorNegocio):
    codigo = "DUPLICADO"

# 409: choca con el estado actual
class ConflictoError(ErrorNegocio):
    codigo = "CONFLICTO"

# 422: el formato es correcto, pero no cumple una regla
class DatosInvalidosError(ErrorNegocio):
    codigo = "VALIDACION"

# 401
class NoAutenticadoError(ErrorNegocio):
    codigo = "NO_AUTENTICADO"
