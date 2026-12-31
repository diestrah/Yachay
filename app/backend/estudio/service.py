from datetime import datetime, timezone

from sqlalchemy import Integer, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.errores import ConflictoError, DatosInvalidosError, DuplicadoError, NoEncontradoError
from contenido.modelos import Curso, Pregunta, PreguntaTema, PreguntaVersion, Tema, UniversidadCurso
from contenido.service_preguntas import alternativa_correcta, armar_descartes, armar_para_estudiante
from contenido.service_preguntas import contar, preguntas_para_filtro
from estudio.modelos import RespuestaEstudio, SesionEstudio
from estudio.schemas import RespuestaEstudioEntrada, SesionEstudioEntrada

# Suma 1 por cada respuesta correcta: convierte true/false en 1/0.
CORRECTAS = func.coalesce(func.sum(RespuestaEstudio.correcta.cast(Integer)), 0)


# Funciones de apoyo
def _obtener_sesion_abierta(sesion: Session, sesion_estudio_id: int, usuario_id: int):
    # Bloquea la fila para que no se pueda responder y finalizar al mismo tiempo.
    sesion_estudio = sesion.get(SesionEstudio, sesion_estudio_id, with_for_update=True)
    # Si es de otro estudiante responde igual que si no existiera (RNF-11).
    if sesion_estudio is None or sesion_estudio.usuario_id != usuario_id:
        raise NoEncontradoError("No existe la sesión de estudio")
    if sesion_estudio.finalizada_en is not None:
        raise ConflictoError("La sesión de estudio ya terminó", "SESION_FINALIZADA")
    return sesion_estudio

def _preguntas_de(sesion_estudio: SesionEstudio):
    filtros = sesion_estudio.filtros
    return preguntas_para_filtro(sesion_estudio.universidad_curso, filtros["temas"], filtros["dificultad"])

def _preguntas_respondidas(sesion_estudio_id: int):
    return (
        select(PreguntaVersion.pregunta_id)
        .join(RespuestaEstudio, RespuestaEstudio.pregunta_version_id == PreguntaVersion.id)
        .where(RespuestaEstudio.sesion_estudio_id == sesion_estudio_id)
    )


# SesionEstudio
def iniciar_sesion(sesion: Session, datos: SesionEstudioEntrada, usuario_id: int):
    universidad_curso = sesion.get(UniversidadCurso, datos.universidad_curso_id)
    if universidad_curso is None:
        raise NoEncontradoError("No existe ese curso en la universidad")

    tema_ids = sorted(set(datos.tema_ids))   # set quita los repetidos
    validos = contar(sesion, select(Tema.id).where(
        Tema.id.in_(tema_ids), Tema.universidad_curso_id == universidad_curso.id))
    if validos != len(tema_ids):
        raise DatosInvalidosError("Hay temas que no pertenecen a ese curso")

    disponibles = contar(sesion, preguntas_para_filtro(universidad_curso, tema_ids, datos.dificultad))
    if disponibles == 0:
        raise ConflictoError("No hay preguntas para esos filtros", "SIN_PREGUNTAS")

    sesion_estudio = SesionEstudio(
        usuario_id=usuario_id,
        universidad_curso_id=universidad_curso.id,
        filtros={"temas": tema_ids, "dificultad": datos.dificultad},
    )
    sesion.add(sesion_estudio)
    sesion.commit()
    return {
        "id": sesion_estudio.id,
        "universidad_curso_id": sesion_estudio.universidad_curso_id,
        "tema_ids": tema_ids,
        "dificultad": datos.dificultad,
        "preguntas_disponibles": disponibles,
    }

def siguiente_pregunta(sesion: Session, sesion_estudio_id: int, usuario_id: int):
    sesion_estudio = _obtener_sesion_abierta(sesion, sesion_estudio_id, usuario_id)
    consulta = _preguntas_de(sesion_estudio)
    respondidas = _preguntas_respondidas(sesion_estudio_id)

    pregunta = sesion.scalar(
        consulta.where(Pregunta.id.not_in(respondidas)).order_by(func.random()).limit(1))
    if pregunta is None:
        return None   # la ruta responderá 204

    resultado = armar_para_estudiante(pregunta.version_actual, sesion_estudio.universidad_curso.universidad_id)
    resultado["progreso"] = {
        "respondidas": contar(sesion, respondidas),
        "disponibles": contar(sesion, consulta),
    }
    return resultado

def responder(sesion: Session, datos: RespuestaEstudioEntrada, sesion_estudio_id: int, usuario_id: int):
    sesion_estudio = _obtener_sesion_abierta(sesion, sesion_estudio_id, usuario_id)

    # Se acepta cualquier versión aprobada, no solo la actual: pudo salir una versión nueva
    # mientras el estudiante pensaba, y se guarda la que él vio (RN-04).
    version = sesion.get(PreguntaVersion, datos.pregunta_version_id)
    if version is None or version.estado != "aprobada" or not _es_de_la_sesion(version, sesion_estudio):
        raise DatosInvalidosError("La pregunta no pertenece a esta sesión")

    alternativa = next((a for a in version.alternativas if a.id == datos.alternativa_id), None)
    if alternativa is None:
        raise DatosInvalidosError("La alternativa no pertenece a esa pregunta")

    ya_respondida = contar(sesion, _preguntas_respondidas(sesion_estudio_id)
                           .where(PreguntaVersion.pregunta_id == version.pregunta_id))
    if ya_respondida:
        raise DuplicadoError("Ya respondiste esta pregunta en la sesión", "PREGUNTA_RESPONDIDA")

    respuesta = RespuestaEstudio(
        sesion_estudio_id=sesion_estudio_id,
        usuario_id=usuario_id,
        pregunta_version_id=version.id,
        alternativa_id=alternativa.id,
        correcta=alternativa.es_correcta,
        tiempo_seg=datos.tiempo_seg,
    )
    sesion.add(respuesta)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ya respondiste esta pregunta en la sesión", "PREGUNTA_RESPONDIDA")

    return {
        "respuesta_id": respuesta.id,
        "correcta": respuesta.correcta,
        "alternativa_elegida_id": respuesta.alternativa_id,
        "alternativa_correcta_id": alternativa_correcta(version).id,
        "explicacion": version.explicacion,
        "explicacion_imagen_url": version.explicacion_imagen_url,
        "descartes": armar_descartes(version),
    }

def _es_de_la_sesion(version: PreguntaVersion, sesion_estudio: SesionEstudio):
    temas_pregunta = {tema.id for tema in version.pregunta.temas}
    return not temas_pregunta.isdisjoint(sesion_estudio.filtros["temas"])

def finalizar_sesion(sesion: Session, sesion_estudio_id: int, usuario_id: int):
    sesion_estudio = _obtener_sesion_abierta(sesion, sesion_estudio_id, usuario_id)
    sesion_estudio.finalizada_en = datetime.now(timezone.utc)
    sesion.commit()

    respondidas, correctas = sesion.execute(
        select(func.count(RespuestaEstudio.id), CORRECTAS)
        .where(RespuestaEstudio.sesion_estudio_id == sesion_estudio_id)
    ).one()

    # Una pregunta con dos temas elegidos cuenta en ambos.
    por_tema = sesion.execute(
        _respuestas_por_tema()
        .where(RespuestaEstudio.sesion_estudio_id == sesion_estudio_id,
               Tema.id.in_(sesion_estudio.filtros["temas"]))
    ).all()
    return {
        "respondidas": respondidas,
        "correctas": correctas,
        "por_tema": [
            {"tema_id": fila.id, "tema": fila.nombre, "respondidas": fila.respondidas, "correctas": fila.correctas}
            for fila in por_tema
        ],
    }


# Interfaz para progreso
def _respuestas_por_tema():
    return (
        select(Tema.id, Tema.nombre,
               func.count(RespuestaEstudio.id).label("respondidas"),
               CORRECTAS.label("correctas"))
        .select_from(RespuestaEstudio)
        .join(RespuestaEstudio.pregunta_version)
        .join(PreguntaTema, PreguntaTema.pregunta_id == PreguntaVersion.pregunta_id)
        .join(PreguntaTema.tema)
        .group_by(Tema.id)
        .order_by(Tema.orden, Tema.id)
    )

def aciertos_por_tema(sesion: Session, usuario_id: int, universidad_curso_id: int):
    consulta = _respuestas_por_tema().where(
        RespuestaEstudio.usuario_id == usuario_id,
        Tema.universidad_curso_id == universidad_curso_id,
    )
    return sesion.execute(consulta).all()

def aciertos_por_curso(sesion: Session, usuario_id: int):
    consulta = (
        select(Curso.id, Curso.nombre,
               func.count(RespuestaEstudio.id).label("respondidas"),
               CORRECTAS.label("correctas"))
        .select_from(RespuestaEstudio)
        .join(RespuestaEstudio.pregunta_version)
        .join(PreguntaVersion.pregunta)
        .join(Pregunta.curso)
        .where(RespuestaEstudio.usuario_id == usuario_id)
        .group_by(Curso.id)
    )
    return sesion.execute(consulta).all()
