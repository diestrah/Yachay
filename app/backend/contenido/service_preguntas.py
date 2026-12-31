import json
import uuid
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from core.auditoria import registrar_auditoria
from core.errores import ConflictoError, DatosInvalidosError, DuplicadoError, NoEncontradoError
from core.paginacion import paginar
from contenido.modelos import Alternativa, Contexto, Curso, Pregunta, PreguntaTema, PreguntaVersion
from contenido.modelos import Tema, Universidad, UniversidadCurso
from contenido.schemas_preguntas import ArchivoImportar, ContextoImportar, PreguntaImportar, VersionEntrada

# Las que ven los estudiantes
ESTADOS_VISIBLES = ("publicada", "observada")
# Versiones que todavía no terminan su revisión
ESTADOS_EN_PREPARACION = ("borrador", "en_revision")

# De cada estado de publicación, a cuáles se puede pasar (modelo-datos.md, sección pregunta)
TRANSICIONES = {
    "borrador": ("publicada", "archivada"),
    "publicada": ("observada", "archivada"),
    "observada": ("publicada", "archivada"),
    "archivada": (),
}

CARPETA_IMAGENES = Path(__file__).resolve().parent.parent / "imagenes"
TAMANO_MAXIMO_IMAGEN = 5 * 1024 * 1024   # 5 MB


# Interfaz para los demás módulos

def preguntas_para_filtro(universidad_curso: UniversidadCurso, tema_ids: list[int] | None = None,
                          dificultad: int | None = None):
    # Devuelve la consulta sin ejecutarla: quien la llama decide si cuenta, limita o mezcla.
    en_temas = (
        select(PreguntaTema.pregunta_id)
        .join(PreguntaTema.tema)
        .where(Tema.universidad_curso_id == universidad_curso.id)
    )
    if tema_ids:
        en_temas = en_temas.where(Tema.id.in_(tema_ids))

    consulta = select(Pregunta).where(
        Pregunta.curso_id == universidad_curso.curso_id,
        Pregunta.estado.in_(ESTADOS_VISIBLES),
        Pregunta.version_actual_id.is_not(None),
        Pregunta.id.in_(en_temas),
    )
    if dificultad is not None:
        consulta = consulta.where(Pregunta.dificultad == dificultad)
    return consulta

def contar(sesion: Session, consulta):
    return sesion.scalar(select(func.count()).select_from(consulta.subquery()))

def bloquear_pregunta(sesion: Session, pregunta_id: int):
    # La fila queda reservada hasta el commit: nadie más cambia su estado mientras tanto.
    pregunta = sesion.get(Pregunta, pregunta_id, with_for_update=True)
    if pregunta is None:
        raise NoEncontradoError("No existe la pregunta")
    return pregunta

def cambiar_estado(sesion: Session, pregunta: Pregunta, nuevo: str, usuario_id: int):
    # No hace commit: siempre forma parte de una operación más grande.
    anterior = pregunta.estado
    if nuevo not in TRANSICIONES[anterior]:
        raise ConflictoError(f"Una pregunta {anterior} no puede pasar a {nuevo}", "TRANSICION_INVALIDA")
    pregunta.estado = nuevo
    registrar_auditoria(
        sesion, usuario_id, "pregunta", pregunta.id,
        "archivar" if nuevo == "archivada" else "cambiar_estado",
        antes={"estado": anterior}, despues={"estado": nuevo},
    )

def version_en_estado(sesion: Session, pregunta_id: int, estados: tuple[str, ...]):
    consulta = (
        select(PreguntaVersion)
        .where(PreguntaVersion.pregunta_id == pregunta_id, PreguntaVersion.estado.in_(estados))
        .order_by(PreguntaVersion.numero.desc())
        .limit(1)
    )
    return sesion.scalar(consulta)

def cambiar_estado_version(sesion: Session, version: PreguntaVersion, nuevo: str, usuario_id: int):
    registrar_auditoria(
        sesion, usuario_id, "pregunta_version", version.id, "cambiar_estado",
        antes={"estado": version.estado}, despues={"estado": nuevo},
    )
    version.estado = nuevo

def aprobar_version(sesion: Session, pregunta: Pregunta, version: PreguntaVersion, usuario_id: int):
    validar_completa(version)
    cambiar_estado_version(sesion, version, "aprobada", usuario_id)
    pregunta.version_actual_id = version.id
    if pregunta.estado == "borrador":
        cambiar_estado(sesion, pregunta, "publicada", usuario_id)

def validar_completa(version: PreguntaVersion):
    # RN-13: sin esto no puede llegar a los estudiantes.
    correctas = [a for a in version.alternativas if a.es_correcta]
    sin_descarte = [a.letra for a in version.alternativas if not a.es_correcta and not a.motivo_descarte]
    if len(correctas) != 1:
        raise DatosInvalidosError("Debe tener exactamente una alternativa correcta", "PREGUNTA_INCOMPLETA")
    if not version.explicacion.strip():
        raise DatosInvalidosError("Falta la explicación", "PREGUNTA_INCOMPLETA")
    if sin_descarte:
        letras = ", ".join(sin_descarte)
        raise DatosInvalidosError(f"Falta el motivo de descarte en: {letras}", "PREGUNTA_INCOMPLETA")

def armar_para_estudiante(version: PreguntaVersion, universidad_id: int):
    # Sin explicación ni clave. PreguntaEstudianteSalida tampoco deja pasar es_correcta.
    pregunta = version.pregunta
    return {
        "pregunta_version_id": version.id,
        "codigo": pregunta.codigo,
        "temas": [t.nombre for t in pregunta.temas if t.universidad_curso.universidad_id == universidad_id],
        "dificultad": pregunta.dificultad,
        "contexto": pregunta.contexto,
        "enunciado": version.enunciado,
        "imagen_url": version.imagen_url,
        "alternativas": version.alternativas,
    }

def armar_descartes(version: PreguntaVersion):
    return [
        {"alternativa_id": a.id, "letra": a.letra, "motivo": a.motivo_descarte}
        for a in version.alternativas if not a.es_correcta
    ]

def alternativa_correcta(version: PreguntaVersion):
    # next devuelve el primer elemento que cumple, como First() en LINQ.
    return next(a for a in version.alternativas if a.es_correcta)


# Consultas

def listar_temas_con_conteo(sesion: Session, curso_id: int, universidad_id: int):
    # Cuántas preguntas disponibles tiene cada tema. outerjoin conserva los temas con 0.
    consulta = (
        select(Tema.id, Tema.universidad_curso_id, Tema.nombre, Tema.orden,
               func.count(Pregunta.id).label("preguntas_disponibles"))
        .join(Tema.universidad_curso)
        .outerjoin(PreguntaTema, PreguntaTema.tema_id == Tema.id)
        .outerjoin(Pregunta, (Pregunta.id == PreguntaTema.pregunta_id)
                   & Pregunta.estado.in_(ESTADOS_VISIBLES)
                   & Pregunta.version_actual_id.is_not(None))
        .where(UniversidadCurso.curso_id == curso_id, UniversidadCurso.universidad_id == universidad_id)
        .group_by(Tema.id)
        .order_by(Tema.orden, Tema.id)
    )
    return sesion.execute(consulta).all()

def listar_preguntas(sesion: Session, curso_id: int | None = None, tema_id: int | None = None,
                     estado: str | None = None, estado_revision: str | None = None,
                     dificultad: int | None = None, pagina: int = 1, tamano: int = 20):
    # El número de la versión más reciente de cada pregunta
    ultimo_numero = (
        select(func.max(PreguntaVersion.numero))
        .where(PreguntaVersion.pregunta_id == Pregunta.id)
        .correlate(Pregunta)
        .scalar_subquery()
    )
    consulta = (
        select(PreguntaVersion)
        .join(PreguntaVersion.pregunta)
        .where(PreguntaVersion.numero == ultimo_numero)
        .options(
            joinedload(PreguntaVersion.pregunta).joinedload(Pregunta.curso),
            joinedload(PreguntaVersion.pregunta).selectinload(Pregunta.temas),
        )
        .order_by(Pregunta.codigo)
    )
    if curso_id is not None:
        consulta = consulta.where(Pregunta.curso_id == curso_id)
    if tema_id is not None:
        consulta = consulta.where(Pregunta.id.in_(
            select(PreguntaTema.pregunta_id).where(PreguntaTema.tema_id == tema_id)))
    if estado is not None:
        consulta = consulta.where(Pregunta.estado == estado)
    if estado_revision is not None:
        consulta = consulta.where(PreguntaVersion.estado == estado_revision)
    if dificultad is not None:
        consulta = consulta.where(Pregunta.dificultad == dificultad)

    resultado = paginar(sesion, consulta, pagina, tamano)
    resultado["items"] = [
        {
            "id": version.pregunta.id,
            "codigo": version.pregunta.codigo,
            "curso_id": version.pregunta.curso_id,
            "curso": version.pregunta.curso.nombre,
            "temas": [tema.nombre for tema in version.pregunta.temas],
            "dificultad": version.pregunta.dificultad,
            "estado": version.pregunta.estado,
            "estado_revision": version.estado,
            "enunciado": version.enunciado,
            "creado_en": version.pregunta.creado_en,
        }
        for version in resultado["items"]
    ]
    return resultado

def obtener_pregunta(sesion: Session, pregunta_id: int):
    pregunta = sesion.get(Pregunta, pregunta_id)
    if pregunta is None:
        raise NoEncontradoError("No existe la pregunta")
    return {
        "id": pregunta.id,
        "codigo": pregunta.codigo,
        "curso_id": pregunta.curso_id,
        "curso": pregunta.curso.nombre,
        "dificultad": pregunta.dificultad,
        "estado": pregunta.estado,
        "fuente": pregunta.fuente,
        "anio": pregunta.anio,
        "temas": pregunta.temas,
        "contexto": pregunta.contexto,
        "version_actual": pregunta.version_actual,
        "version_en_preparacion": version_en_estado(sesion, pregunta_id, ESTADOS_EN_PREPARACION),
    }

def listar_versiones(sesion: Session, pregunta_id: int):
    if sesion.get(Pregunta, pregunta_id) is None:
        raise NoEncontradoError("No existe la pregunta")
    consulta = (
        select(PreguntaVersion)
        .where(PreguntaVersion.pregunta_id == pregunta_id)
        .options(joinedload(PreguntaVersion.autor), selectinload(PreguntaVersion.alternativas))
        .order_by(PreguntaVersion.numero.desc())
    )
    return sesion.scalars(consulta).all()


# Cambios

def crear_version(sesion: Session, datos: VersionEntrada, pregunta_id: int, autor_id: int):
    pregunta = bloquear_pregunta(sesion, pregunta_id)
    if pregunta.estado == "archivada":
        raise ConflictoError("La pregunta está archivada", "TRANSICION_INVALIDA")
    if version_en_estado(sesion, pregunta_id, ESTADOS_EN_PREPARACION) is not None:
        raise ConflictoError("Ya hay una versión en preparación", "TRANSICION_INVALIDA")

    ultimo = sesion.scalar(
        select(func.max(PreguntaVersion.numero)).where(PreguntaVersion.pregunta_id == pregunta_id))
    version = PreguntaVersion(
        pregunta_id=pregunta_id,
        numero=(ultimo or 0) + 1,
        enunciado=datos.enunciado,
        imagen_url=datos.imagen_url,
        explicacion=datos.explicacion,
        explicacion_imagen_url=datos.explicacion_imagen_url,
        motivo_cambio=datos.motivo_cambio,
        autor_id=autor_id,
        estado="borrador",
        # Gracias al relationship, SQLAlchemy pone solo el pregunta_version_id de cada una.
        alternativas=[
            Alternativa(
                letra=a.letra,
                texto=a.texto,
                imagen_url=a.imagen_url,
                es_correcta=a.es_correcta,
                motivo_descarte=a.motivo_descarte,
            )
            for a in datos.alternativas
        ],
    )
    sesion.add(version)
    sesion.commit()
    return version

def enviar_revision(sesion: Session, pregunta_id: int, usuario_id: int):
    pregunta = bloquear_pregunta(sesion, pregunta_id)
    version = version_en_estado(sesion, pregunta_id, ("borrador",))
    if pregunta.estado == "archivada" or version is None:
        raise ConflictoError("No hay una versión en borrador para enviar", "TRANSICION_INVALIDA")
    validar_completa(version)
    cambiar_estado_version(sesion, version, "en_revision", usuario_id)
    sesion.commit()
    return version

def archivar_pregunta(sesion: Session, pregunta_id: int, usuario_id: int):
    pregunta = bloquear_pregunta(sesion, pregunta_id)
    cambiar_estado(sesion, pregunta, "archivada", usuario_id)
    sesion.commit()
    return obtener_pregunta(sesion, pregunta_id)


# Imágenes

def guardar_imagen(contenido: bytes):
    if len(contenido) > TAMANO_MAXIMO_IMAGEN:
        raise DatosInvalidosError("La imagen supera los 5 MB")

    # Se mira el inicio del archivo y no su nombre, porque el nombre se puede falsear.
    if contenido.startswith(b"\x89PNG\r\n\x1a\n"):
        extension = "png"
    elif contenido.startswith(b"\xff\xd8\xff"):
        extension = "jpg"
    elif contenido[:4] == b"RIFF" and contenido[8:12] == b"WEBP":
        extension = "webp"
    else:
        raise DatosInvalidosError("Solo se aceptan imágenes PNG, JPG o WEBP")

    CARPETA_IMAGENES.mkdir(exist_ok=True)
    nombre = f"{uuid.uuid4().hex}.{extension}"
    (CARPETA_IMAGENES / nombre).write_bytes(contenido)
    return {"url": f"/imagenes/{nombre}"}


# Importación

def importar_preguntas(sesion: Session, contenido: bytes, autor_id: int):
    archivo = _leer_archivo(contenido)
    universidad = sesion.scalar(select(Universidad).where(Universidad.siglas == archivo.universidad))
    if universidad is None:
        raise DatosInvalidosError(f"No existe la universidad '{archivo.universidad}'")

    # Todo lo necesario para validar se lee una sola vez, antes de recorrer las filas.
    cursos = {   # nombre del curso -> su UniversidadCurso
        uc.curso.nombre: uc
        for uc in sesion.scalars(
            select(UniversidadCurso)
            .where(UniversidadCurso.universidad_id == universidad.id)
            .options(joinedload(UniversidadCurso.curso)))
    }
    temas = {    # (universidad_curso_id, nombre del tema) -> id
        (tema.universidad_curso_id, tema.nombre): tema.id
        for tema in sesion.scalars(
            select(Tema).join(Tema.universidad_curso)
            .where(UniversidadCurso.universidad_id == universidad.id))
    }
    codigos_archivo = [str(fila.get("codigo")) for fila in archivo.preguntas]
    codigos_usados = set(sesion.scalars(
        select(Pregunta.codigo).where(Pregunta.codigo.in_(codigos_archivo))))
    contextos = _leer_contextos(archivo.contextos)

    errores = []
    importadas = 0
    # enumerate da el número de fila junto con cada elemento
    for numero, fila in enumerate(archivo.preguntas, start=1):
        errores_fila = []
        try:
            datos = PreguntaImportar.model_validate(fila)
        except ValidationError as error:
            errores_fila = _traducir_errores(error)
        else:
            errores_fila = _validar_fila(datos, universidad.siglas, cursos, temas, codigos_usados, contextos)

        if errores_fila:
            codigo = fila.get("codigo")
            for campo, mensaje in errores_fila:
                errores.append({
                    "fila": numero,
                    "codigo": str(codigo) if codigo is not None else None,
                    "campo": campo,
                    "mensaje": mensaje,
                })
            continue

        codigos_usados.add(datos.codigo)
        universidad_curso = cursos[datos.curso]
        tema_ids = {temas[(universidad_curso.id, nombre)] for nombre in datos.temas}
        contexto = contextos[datos.contexto_ref] if datos.contexto_ref else None
        _agregar_pregunta(sesion, datos, universidad_curso.curso_id, tema_ids, contexto, autor_id)
        importadas += 1

    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Otra importación acaba de usar uno de estos códigos. Vuelve a intentarlo")

    return {
        "importadas": importadas,
        "con_errores": len(archivo.preguntas) - importadas,
        "errores": errores,
    }

def _leer_archivo(contenido: bytes):
    try:
        return ArchivoImportar.model_validate(json.loads(contenido.decode("utf-8-sig")))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise DatosInvalidosError("El archivo no es un JSON válido en UTF-8")
    except ValidationError:
        raise DatosInvalidosError("El archivo debe tener 'universidad' y una lista 'preguntas'")

def _leer_contextos(filas: list[dict]):
    # Los contextos aún no se guardan: solo se crearán los que use alguna pregunta válida.
    contextos = {}
    for fila in filas:
        try:
            datos = ContextoImportar.model_validate(fila)
        except ValidationError:
            continue   # las preguntas que lo usen darán error en contexto_ref
        contextos[datos.ref] = Contexto(
            tipo=datos.tipo, titulo=datos.titulo, contenido=datos.contenido, imagen_url=datos.imagen)
    return contextos

def _validar_fila(datos: PreguntaImportar, siglas: str, cursos: dict, temas: dict,
                  codigos_usados: set[str], contextos: dict):
    errores = []
    if datos.codigo in codigos_usados:
        errores.append(("codigo", "El código ya existe."))

    universidad_curso = cursos.get(datos.curso)
    if universidad_curso is None:
        errores.append(("curso", f"El curso '{datos.curso}' no existe en la {siglas}."))
    else:
        for nombre in datos.temas:
            if (universidad_curso.id, nombre) not in temas:
                errores.append(("temas", f"El tema '{nombre}' no existe en el curso {datos.curso} de la {siglas}."))

    if datos.contexto_ref and datos.contexto_ref not in contextos:
        errores.append(("contexto_ref", f"El contexto '{datos.contexto_ref}' no está en el archivo o no es válido."))
    return errores

def _traducir_errores(error: ValidationError):
    errores = []
    for detalle in error.errors():
        campo = ".".join(str(parte) for parte in detalle["loc"])
        if detalle["type"] == "missing":
            mensaje = "Falta este campo."
        elif detalle["type"] == "value_error":
            mensaje = str(detalle["ctx"]["error"])   # el texto de nuestros ValueError
        else:
            mensaje = "El valor no es válido."
        errores.append((campo, mensaje))
    return errores

def _agregar_pregunta(sesion: Session, datos: PreguntaImportar, curso_id: int, tema_ids: set[int],
                      contexto: Contexto | None, autor_id: int):
    pregunta = Pregunta(
        codigo=datos.codigo,
        curso_id=curso_id,
        contexto=contexto,
        dificultad=datos.dificultad,
        estado="borrador",
        fuente=datos.fuente,
        anio=datos.anio,
        autor_id=autor_id,
    )
    version = PreguntaVersion(
        pregunta=pregunta,
        numero=1,
        enunciado=datos.enunciado,
        imagen_url=datos.imagen,
        explicacion=datos.explicacion,
        autor_id=autor_id,
        estado="borrador",
        alternativas=[
            Alternativa(
                letra=a.letra,
                texto=a.texto,
                imagen_url=a.imagen,
                es_correcta=a.correcta,
                motivo_descarte=a.descarte,
            )
            for a in datos.alternativas
        ],
    )
    # Al agregar la versión se agregan también la pregunta, el contexto y las alternativas.
    sesion.add(version)
    sesion.add_all([PreguntaTema(pregunta=pregunta, tema_id=tema_id) for tema_id in tema_ids])
