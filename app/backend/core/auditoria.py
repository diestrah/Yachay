from sqlalchemy.orm import Session

from core.modelos import Auditoria


def registrar_auditoria(
    sesion: Session,
    usuario_id: int,
    entidad: str,
    entidad_id: int,
    accion: str,
    antes: dict | None = None,
    despues: dict | None = None,
):
    # No hace commit: se guarda junto con el cambio que registra, o no se guarda ninguno.
    sesion.add(Auditoria(
        usuario_id=usuario_id,
        entidad=entidad,
        entidad_id=entidad_id,
        accion=accion,
        datos_antes=antes,
        datos_despues=despues,
    ))
