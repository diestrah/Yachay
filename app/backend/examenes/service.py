from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import Integer, delete, func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from core.auditoria import registrar_auditoria
from core.errores import ConflictoError, DatosInvalidosError, NoEncontradoError
from contenido.modelos import Area, AreaCurso, Curso, Pregunta, PreguntaTema, PreguntaVersion, Tema
from contenido.modelos import UniversidadCurso
from contenido.service_preguntas import ESTADOS_VISIBLES, alternativa_correcta, armar_descartes
from contenido.service_preguntas import armar_para_estudiante, contar, preguntas_para_filtro
from examenes.modelos import Examen, ExamenPregunta, IntentoExamen, RespuestaExamen
from examenes.schemas import ExamenEditar, ExamenEntrada, ExamenGenerarEntrada, RespuestaExamenEntrada

# [PENDIENTE: P-03] Valores provisionales: los debe confirmar el área académica.
PUNTOS_CORRECTA = Decimal("20")
PUNTOS_INCORRECTA = Decimal("-1.125")
PUNTOS_EN_BLANCO = Decimal("0")


def _ahora():
    return datetime.now(timezone.utc)


# Examen
def _armar_examenes(sesion: Session, examenes: list[Examen]):
    totales = dict(sesion.execute(
        select(ExamenPregunta.examen_id, func.count())
        .where(ExamenPregunta.examen_id.in_([examen.id for examen in examenes]))
        .group_by(ExamenPregunta.examen_id)
    ).all())
    return [
        {
            "id": examen.id,
            "area_id": examen.area_id,
            "area": examen.area.nombre,
            "tipo": examen.tipo,
            "nombre": examen.nombre,
            "descripcion": examen.descripcion,
            "duracion_min": examen.duracion_min,
            "publicado": examen.publicado,
            "total_preguntas": totales.get(examen.id, 0),
        }
        for examen in examenes
    ]

def _visible_para(usuario_id: int):
    # Los publicados por el administrador y los que generó el propio estudiante (RF-41).
    return or_(
        (Examen.tipo == "predefinido") & Examen.publicado,
        (Examen.tipo == "generado") & (Examen.usuario_id == usuario_id),
    )

def listar_examenes(sesion: Session, usuario_id: int, area_id: int | None = None, tipo: str | None = None):
    consulta = (
        select(Examen)
        .where(_visible_para(usuario_id))
        .options(joinedload(Examen.area))
        .order_by(Examen.creado_en.desc(), Examen.id.desc())
    )
    if area_id is not None:
        consulta = consulta.where(Examen.area_id == area_id)
    if tipo is not None:
        consulta = consulta.where(Examen.tipo == tipo)
    return _armar_examenes(sesion, sesion.scalars(consulta).all())

def obtener_examen(sesion: Session, examen_id: int, usuario_id: int):
    examen = sesion.scalar(select(Examen).where(Examen.id == examen_id, _visible_para(usuario_id)))
    if examen is None:
        raise NoEncontradoError("No existe el examen")
    return _armar_examenes(sesion, [examen])[0]

def generar_examen(sesion: Session, datos: ExamenGenerarEntrada, usuario_id: int):
    area = sesion.get(Area, datos.area_id)
    if area is None:
        raise NoEncontradoError("No existe el área")

    distribucion = sesion.scalars(
        select(AreaCurso)
        .join(AreaCurso.universidad_curso)
        .where(AreaCurso.area_id == area.id)
        .options(joinedload(AreaCurso.universidad_curso).joinedload(UniversidadCurso.curso))
        .order_by(UniversidadCurso.orden, UniversidadCurso.id)
    ).all()
    if not distribucion:
        raise ConflictoError("El área todavía no tiene cursos asignados", "PREGUNTAS_INSUFICIENTES")

    pregunta_ids = []
    for area_curso in distribucion:
        elegidas = sesion.scalars(
            preguntas_para_filtro(area_curso.universidad_curso)
            .order_by(func.random())
            .limit(area_curso.cantidad)
        ).all()
        if len(elegidas) < area_curso.cantidad:
            curso = area_curso.universidad_curso.curso.nombre
            raise ConflictoError(f"No hay preguntas suficientes de {curso}", "PREGUNTAS_INSUFICIENTES")
        pregunta_ids.extend(pregunta.id for pregunta in elegidas)   # extend = AddRange en C#

    anteriores = contar(sesion, select(Examen.id).where(
        Examen.tipo == "generado", Examen.usuario_id == usuario_id, Examen.area_id == area.id))
    examen = Examen(
        area_id=area.id,
        tipo="generado",
        usuario_id=usuario_id,
        nombre=f"Examen aleatorio · Área {area.codigo} · N.º {anteriores + 1}",
        duracion_min=area.duracion_min,
    )
    sesion.add(examen)
    sesion.flush()   # para tener examen.id
    _agregar_preguntas(sesion, examen.id, pregunta_ids)
    sesion.commit()
    return _armar_examenes(sesion, [examen])[0]


# Examen predefinido (administrador)
def crear_examen(sesion: Session, datos: ExamenEntrada, admin_id: int):
    _comprobar_area(sesion, datos.area_id)
    _comprobar_preguntas(sesion, datos.pregunta_ids)
    examen = Examen(
        area_id=datos.area_id,
        tipo="predefinido",
        nombre=datos.nombre,
        descripcion=datos.descripcion,
        duracion_min=datos.duracion_min,
        publicado=datos.publicado,
    )
    sesion.add(examen)
    sesion.flush()
    _agregar_preguntas(sesion, examen.id, datos.pregunta_ids)
    registrar_auditoria(sesion, admin_id, "examen", examen.id, "crear", despues=datos.model_dump())
    sesion.commit()
    return _armar_examenes(sesion, [examen])[0]

def editar_examen(sesion: Session, datos: ExamenEditar, examen_id: int, admin_id: int):
    # Los intentos ya hechos no cambian: cada uno guardó sus propias preguntas.
    examen = sesion.get(Examen, examen_id, with_for_update=True)
    if examen is None or examen.tipo != "predefinido":
        raise NoEncontradoError("No existe el examen")

    antes = {
        "area_id": examen.area_id,
        "nombre": examen.nombre,
        "descripcion": examen.descripcion,
        "duracion_min": examen.duracion_min,
        "publicado": examen.publicado,
        "pregunta_ids": list(sesion.scalars(
            select(ExamenPregunta.pregunta_id)
            .where(ExamenPregunta.examen_id == examen_id)
            .order_by(ExamenPregunta.orden))),
    }
    if datos.area_id is not None:
        _comprobar_area(sesion, datos.area_id)
        examen.area_id = datos.area_id
    if datos.nombre is not None:
        examen.nombre = datos.nombre
    if "descripcion" in datos.model_fields_set:
        examen.descripcion = datos.descripcion
    if datos.duracion_min is not None:
        examen.duracion_min = datos.duracion_min
    if datos.publicado is not None:
        examen.publicado = datos.publicado
    if datos.pregunta_ids is not None:
        _comprobar_preguntas(sesion, datos.pregunta_ids)
        sesion.execute(delete(ExamenPregunta).where(ExamenPregunta.examen_id == examen_id))
        _agregar_preguntas(sesion, examen_id, datos.pregunta_ids)

    registrar_auditoria(sesion, admin_id, "examen", examen_id, "editar",
                        antes=antes, despues=datos.model_dump(exclude_unset=True))
    sesion.commit()
    return _armar_examenes(sesion, [examen])[0]

def _comprobar_area(sesion: Session, area_id: int):
    if sesion.get(Area, area_id) is None:
        raise NoEncontradoError("No existe el área")

def _comprobar_preguntas(sesion: Session, pregunta_ids: list[int]):
    if len(set(pregunta_ids)) != len(pregunta_ids):
        raise DatosInvalidosError("Hay preguntas repetidas en la lista")
    validas = contar(sesion, select(Pregunta.id).where(
        Pregunta.id.in_(pregunta_ids), Pregunta.estado.in_(ESTADOS_VISIBLES)))
    if validas != len(pregunta_ids):
        raise DatosInvalidosError("Solo se pueden incluir preguntas publicadas u observadas")   # RN-14

def _agregar_preguntas(sesion: Session, examen_id: int, pregunta_ids: list[int]):
    sesion.add_all([
        ExamenPregunta(examen_id=examen_id, pregunta_id=pregunta_id, orden=orden)
        for orden, pregunta_id in enumerate(pregunta_ids, start=1)
    ])


# IntentoExamen
def iniciar_intento(sesion: Session, examen_id: int, usuario_id: int):
    # Devuelve (intento, creado): la ruta responde 201 si creado es True y 200 si no.
    # El bloqueo evita que dos clics seguidos creen dos intentos.
    examen = sesion.scalar(
        select(Examen).where(Examen.id == examen_id, _visible_para(usuario_id)).with_for_update())
    if examen is None:
        raise NoEncontradoError("No existe el examen")

    ahora = _ahora()
    en_curso = sesion.scalar(select(IntentoExamen).where(
        IntentoExamen.examen_id == examen_id,
        IntentoExamen.usuario_id == usuario_id,
        IntentoExamen.estado == "en_curso",
    ))
    if en_curso is not None:
        if en_curso.fin_programado > ahora:
            return _armar_intento(sesion, en_curso), False
        _cerrar(sesion, en_curso, "expirado", en_curso.fin_programado)

    # Se fija la versión de cada pregunta (RN-04). Las archivadas ya no se muestran (RF-19).
    versiones = sesion.scalars(
        select(Pregunta.version_actual_id)
        .join(ExamenPregunta, ExamenPregunta.pregunta_id == Pregunta.id)
        .where(ExamenPregunta.examen_id == examen_id, Pregunta.estado.in_(ESTADOS_VISIBLES))
        .order_by(ExamenPregunta.orden)
    ).all()
    if not versiones:
        raise ConflictoError("El examen no tiene preguntas disponibles", "SIN_PREGUNTAS")

    intento = IntentoExamen(
        usuario_id=usuario_id,
        examen_id=examen_id,
        estado="en_curso",
        iniciado_en=ahora,
        fin_programado=ahora + timedelta(minutes=examen.duracion_min),
    )
    sesion.add(intento)
    sesion.flush()
    sesion.add_all([
        RespuestaExamen(intento_examen_id=intento.id, orden=orden, pregunta_version_id=version_id)
        for orden, version_id in enumerate(versiones, start=1)
    ])
    sesion.commit()
    return _armar_intento(sesion, intento), True

def obtener_intento(sesion: Session, intento_id: int, usuario_id: int):
    intento = _obtener_propio(sesion, intento_id, usuario_id)
    return _armar_intento(sesion, intento)

def guardar_respuesta(sesion: Session, datos: RespuestaExamenEntrada, intento_id: int, orden: int, usuario_id: int):
    intento = _obtener_propio(sesion, intento_id, usuario_id)
    if intento.estado != "en_curso":
        raise ConflictoError("El examen ya terminó y no admite más respuestas", "EXAMEN_FINALIZADO")

    respuesta = sesion.get(RespuestaExamen, (intento_id, orden))   # la clave primaria son dos columnas
    if respuesta is None:
        raise NoEncontradoError("No existe esa pregunta en el examen")

    if datos.alternativa_id is not None:
        validas = [a.id for a in respuesta.pregunta_version.alternativas]
        if datos.alternativa_id not in validas:
            raise DatosInvalidosError("La alternativa no pertenece a esa pregunta")

    respuesta.alternativa_id = datos.alternativa_id
    respuesta.marcada_revisar = datos.marcada_revisar
    sesion.commit()
    return respuesta

def finalizar_intento(sesion: Session, intento_id: int, usuario_id: int):
    intento = _obtener_propio(sesion, intento_id, usuario_id, cerrar_vencido=False)
    if intento.estado != "en_curso":
        raise ConflictoError("El examen ya terminó", "EXAMEN_FINALIZADO")
    ahora = _ahora()
    if ahora > intento.fin_programado:
        # El tiempo se acabó antes de pulsar Finalizar: se envía lo respondido (RN-08).
        _cerrar(sesion, intento, "expirado", intento.fin_programado)
    else:
        _cerrar(sesion, intento, "finalizado", ahora)
    sesion.commit()
    return _armar_resumen(intento)

def listar_intentos(sesion: Session, usuario_id: int, examen_id: int | None = None):
    consulta = (
        select(IntentoExamen)
        .where(IntentoExamen.usuario_id == usuario_id)
        .options(joinedload(IntentoExamen.examen))
        .order_by(IntentoExamen.iniciado_en.desc(), IntentoExamen.id.desc())
    )
    if examen_id is not None:
        consulta = consulta.where(IntentoExamen.examen_id == examen_id)
    cerrar_vencidos(sesion, usuario_id)
    return [_armar_resumen(intento) for intento in sesion.scalars(consulta)]

def obtener_resultado(sesion: Session, intento_id: int, usuario_id: int):
    intento = _obtener_propio(sesion, intento_id, usuario_id)
    if intento.estado == "en_curso":
        raise ConflictoError("El examen todavía no termina", "EXAMEN_EN_CURSO")

    universidad_id = intento.examen.area.universidad_id
    por_curso = {}
    preguntas = []
    for respuesta in _respuestas(sesion, intento_id):
        version = respuesta.pregunta_version
        curso = version.pregunta.curso

        # setdefault devuelve el valor que ya existe o guarda este la primera vez.
        fila = por_curso.setdefault(curso.id, {
            "curso_id": curso.id, "curso": curso.nombre,
            "total": 0, "correctas": 0, "incorrectas": 0, "en_blanco": 0,
        })
        fila["total"] += 1
        fila[_clasificar(respuesta)] += 1

        pregunta = armar_para_estudiante(version, universidad_id)
        pregunta.update({
            "orden": respuesta.orden,
            "curso": curso.nombre,
            "alternativa_elegida_id": respuesta.alternativa_id,
            "alternativa_correcta_id": alternativa_correcta(version).id,
            "correcta": respuesta.correcta,
            "explicacion": version.explicacion,
            "explicacion_imagen_url": version.explicacion_imagen_url,
            "descartes": armar_descartes(version),
        })
        preguntas.append(pregunta)

    resultado = _armar_resumen(intento)
    resultado["por_curso"] = list(por_curso.values())
    resultado["preguntas"] = preguntas
    return resultado


# Funciones de apoyo de los intentos
def _obtener_propio(sesion: Session, intento_id: int, usuario_id: int, cerrar_vencido: bool = True):
    # Bloquea la fila: guardar una respuesta y finalizar no pueden ocurrir a la vez.
    intento = sesion.get(IntentoExamen, intento_id, with_for_update=True)
    if intento is None or intento.usuario_id != usuario_id:
        raise NoEncontradoError("No existe el intento")
    if cerrar_vencido and intento.estado == "en_curso" and _ahora() > intento.fin_programado:
        _cerrar(sesion, intento, "expirado", intento.fin_programado)
        sesion.commit()
    return intento

def cerrar_vencidos(sesion: Session, usuario_id: int):
    # Nadie avisa cuando se acaba el tiempo: se cierran al consultarlos.
    vencidos = sesion.scalars(
        select(IntentoExamen)
        .where(IntentoExamen.usuario_id == usuario_id,
               IntentoExamen.estado == "en_curso",
               IntentoExamen.fin_programado < _ahora())
        .with_for_update()
    ).all()
    for intento in vencidos:
        _cerrar(sesion, intento, "expirado", intento.fin_programado)
    sesion.commit()

def _cerrar(sesion: Session, intento: IntentoExamen, estado: str, momento: datetime):
    # No hace commit. Califica las respuestas y calcula el puntaje.
    conteo = {"correctas": 0, "incorrectas": 0, "en_blanco": 0}
    respuestas = sesion.scalars(
        select(RespuestaExamen)
        .where(RespuestaExamen.intento_examen_id == intento.id)
        .options(joinedload(RespuestaExamen.alternativa))
    )
    for respuesta in respuestas:
        if respuesta.alternativa is not None:
            respuesta.correcta = respuesta.alternativa.es_correcta
        conteo[_clasificar(respuesta)] += 1

    intento.estado = estado
    intento.finalizado_en = momento
    intento.correctas = conteo["correctas"]
    intento.incorrectas = conteo["incorrectas"]
    intento.en_blanco = conteo["en_blanco"]
    intento.puntaje = calcular_puntaje(**conteo)   # ** reparte el diccionario en los parámetros

def calcular_puntaje(correctas: int, incorrectas: int, en_blanco: int):
    return correctas * PUNTOS_CORRECTA + incorrectas * PUNTOS_INCORRECTA + en_blanco * PUNTOS_EN_BLANCO

def _clasificar(respuesta: RespuestaExamen):
    if respuesta.correcta is None:
        return "en_blanco"
    return "correctas" if respuesta.correcta else "incorrectas"

def _respuestas(sesion: Session, intento_id: int):
    # Trae todo lo que se va a mostrar en pocas consultas, sin importar cuántas preguntas haya.
    version = joinedload(RespuestaExamen.pregunta_version)
    pregunta = version.joinedload(PreguntaVersion.pregunta)
    return sesion.scalars(
        select(RespuestaExamen)
        .where(RespuestaExamen.intento_examen_id == intento_id)
        .options(
            version.selectinload(PreguntaVersion.alternativas),
            pregunta.joinedload(Pregunta.curso),
            pregunta.joinedload(Pregunta.contexto),
            pregunta.selectinload(Pregunta.temas).joinedload(Tema.universidad_curso),
        )
        .order_by(RespuestaExamen.orden)
    ).all()

def _armar_intento(sesion: Session, intento: IntentoExamen):
    universidad_id = intento.examen.area.universidad_id
    preguntas = []
    for respuesta in _respuestas(sesion, intento.id):
        pregunta = armar_para_estudiante(respuesta.pregunta_version, universidad_id)
        pregunta["orden"] = respuesta.orden
        pregunta["alternativa_id"] = respuesta.alternativa_id
        pregunta["marcada_revisar"] = respuesta.marcada_revisar
        preguntas.append(pregunta)

    restantes = 0
    if intento.estado == "en_curso":
        restantes = max(0, int((intento.fin_programado - _ahora()).total_seconds()))
    return {
        "id": intento.id,
        "examen_id": intento.examen_id,
        "examen": intento.examen.nombre,
        "estado": intento.estado,
        "iniciado_en": intento.iniciado_en,
        "fin_programado": intento.fin_programado,
        "segundos_restantes": restantes,
        "preguntas": preguntas,
    }

def _armar_resumen(intento: IntentoExamen):
    return {
        "id": intento.id,
        "examen_id": intento.examen_id,
        "examen": intento.examen.nombre,
        "estado": intento.estado,
        "iniciado_en": intento.iniciado_en,
        "finalizado_en": intento.finalizado_en,
        "correctas": intento.correctas,
        "incorrectas": intento.incorrectas,
        "en_blanco": intento.en_blanco,
        "puntaje": intento.puntaje,
    }


# Interfaz para progreso: las respuestas en blanco no cuentan como respondidas
def _contar_aciertos(*columnas):
    return (
        select(*columnas,
               func.count(RespuestaExamen.correcta).label("respondidas"),
               func.coalesce(func.sum(RespuestaExamen.correcta.cast(Integer)), 0).label("correctas"))
        .select_from(RespuestaExamen)
        .join(RespuestaExamen.intento_examen)
        .join(RespuestaExamen.pregunta_version)
        .where(RespuestaExamen.correcta.is_not(None))
    )

def aciertos_por_tema(sesion: Session, usuario_id: int, universidad_curso_id: int):
    consulta = (
        _contar_aciertos(Tema.id, Tema.nombre)
        .join(PreguntaTema, PreguntaTema.pregunta_id == PreguntaVersion.pregunta_id)
        .join(PreguntaTema.tema)
        .where(IntentoExamen.usuario_id == usuario_id, Tema.universidad_curso_id == universidad_curso_id)
        .group_by(Tema.id)
    )
    return sesion.execute(consulta).all()

def aciertos_por_curso(sesion: Session, usuario_id: int):
    consulta = (
        _contar_aciertos(Curso.id, Curso.nombre)
        .join(PreguntaVersion.pregunta)
        .join(Pregunta.curso)
        .where(IntentoExamen.usuario_id == usuario_id)
        .group_by(Curso.id)
    )
    return sesion.execute(consulta).all()
