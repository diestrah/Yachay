from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from core.auditoria import registrar_auditoria
from core.errores import ConflictoError, DatosInvalidosError, NoEncontradoError
from core.paginacion import paginar
from calidad.modelos import Reporte, Revision
from calidad.schemas import ReporteEditar, ReporteEntrada, RevisionEntrada
from contenido.modelos import PreguntaVersion
from contenido.service_preguntas import aprobar_version, bloquear_pregunta, cambiar_estado
from contenido.service_preguntas import cambiar_estado_version, version_en_estado
from usuarios.service import obtener_roles, obtener_usuario

ESTADOS_PENDIENTES = ("abierto", "en_revision")
ESTADOS_CERRADOS = ("resuelto", "descartado")


# Revision
def revisar_version(sesion: Session, datos: RevisionEntrada, pregunta_id: int, revisor_id: int):
    # Todo ocurre en una sola transacción: hay un único commit al final.
    pregunta = bloquear_pregunta(sesion, pregunta_id)
    version = version_en_estado(sesion, pregunta_id, ("en_revision",))
    if pregunta.estado == "archivada" or version is None:
        raise ConflictoError("No hay una versión en revisión", "TRANSICION_INVALIDA")

    revision = Revision(
        pregunta_version_id=version.id,
        revisor_id=revisor_id,
        decision=datos.decision,
        comentario=datos.comentario,
    )
    if datos.decision == "aprobada":
        aprobar_version(sesion, pregunta, version, revisor_id)
    else:
        # Al rechazar, la pregunta no cambia: los estudiantes siguen viendo la versión actual.
        cambiar_estado_version(sesion, version, "rechazada", revisor_id)
    sesion.add(revision)
    sesion.commit()
    return revision


# Reporte
def crear_reporte(sesion: Session, datos: ReporteEntrada, pregunta_id: int, usuario_id: int):
    pregunta = bloquear_pregunta(sesion, pregunta_id)
    if pregunta.estado == "borrador":
        # Un estudiante no debe saber que existe una pregunta sin publicar.
        raise NoEncontradoError("No existe la pregunta")

    version = sesion.get(PreguntaVersion, datos.pregunta_version_id)
    if version is None or version.pregunta_id != pregunta_id or version.estado != "aprobada":
        raise DatosInvalidosError("La versión no corresponde a esa pregunta")

    reporte = Reporte(
        pregunta_id=pregunta_id,
        pregunta_version_id=datos.pregunta_version_id,
        usuario_id=usuario_id,
        tipo=datos.tipo,
        descripcion=datos.descripcion,
        estado="abierto",
    )
    sesion.add(reporte)
    if pregunta.estado == "publicada":
        cambiar_estado(sesion, pregunta, "observada", usuario_id)
    sesion.commit()
    return reporte

def listar_reportes(sesion: Session, estado: str | None = None, tipo: str | None = None,
                    pregunta_id: int | None = None, responsable_id: int | None = None,
                    pagina: int = 1, tamano: int = 20):
    consulta = select(Reporte).order_by(Reporte.creado_en, Reporte.id)
    if estado is not None:
        consulta = consulta.where(Reporte.estado == estado)
    if tipo is not None:
        consulta = consulta.where(Reporte.tipo == tipo)
    if pregunta_id is not None:
        consulta = consulta.where(Reporte.pregunta_id == pregunta_id)
    if responsable_id is not None:
        consulta = consulta.where(Reporte.responsable_id == responsable_id)
    return paginar(sesion, consulta, pagina, tamano)

def atender_reporte(sesion: Session, datos: ReporteEditar, reporte_id: int, usuario_id: int):
    reporte = sesion.get(Reporte, reporte_id)
    if reporte is None:
        raise NoEncontradoError("No existe el reporte")

    # Primero se bloquea la pregunta y luego se vuelve a leer el reporte, ya sin que nadie lo cambie.
    pregunta = bloquear_pregunta(sesion, reporte.pregunta_id)
    sesion.refresh(reporte)
    if reporte.estado in ESTADOS_CERRADOS:
        raise ConflictoError("El reporte ya está cerrado", "TRANSICION_INVALIDA")

    antes = _datos_auditoria(reporte)
    if datos.responsable_id is not None:
        _comprobar_responsable(sesion, datos.responsable_id)
        reporte.responsable_id = datos.responsable_id
    if datos.resolucion is not None:
        reporte.resolucion = datos.resolucion
    if datos.estado is not None:
        reporte.estado = datos.estado

    if reporte.estado in ESTADOS_CERRADOS:
        if not (reporte.resolucion or "").strip():
            sesion.rollback()
            raise DatosInvalidosError("Para cerrar el reporte hay que escribir la resolución")
        reporte.resuelto_en = datetime.now(timezone.utc)

    registrar_auditoria(sesion, usuario_id, "reporte", reporte.id, "editar",
                        antes=antes, despues=_datos_auditoria(reporte))
    sesion.flush()

    # Si era el último pendiente, la pregunta vuelve a publicada (RF-23).
    pendientes = sesion.scalar(
        select(func.count())
        .select_from(Reporte)
        .where(Reporte.pregunta_id == pregunta.id, Reporte.estado.in_(ESTADOS_PENDIENTES))
    )
    if pendientes == 0 and pregunta.estado == "observada":
        cambiar_estado(sesion, pregunta, "publicada", usuario_id)
    sesion.commit()
    return reporte

def _comprobar_responsable(sesion: Session, responsable_id: int):
    obtener_usuario(sesion, responsable_id)
    roles = obtener_roles(sesion, responsable_id)
    if "revisor" not in roles and "admin" not in roles:
        raise DatosInvalidosError("El responsable debe ser revisor o administrador")

def _datos_auditoria(reporte: Reporte):
    return {
        "estado": reporte.estado,
        "responsable_id": reporte.responsable_id,
        "resolucion": reporte.resolucion,
    }
