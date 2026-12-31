from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from contenido.modelos import Curso, Tema, Universidad, UniversidadCurso, Area, AreaCurso
from contenido.schemas import CursoEntrada, TemaEntrada, TemaEditar
from contenido.schemas import AreaEntrada, AreaEditar, AreaCursoEntrada
from contenido.schemas import UniversidadCursoEntrada, UniversidadCursoEditar


# Exceptions:
class NoEncontradoError(Exception):
    pass

class DuplicadoError(Exception):
    pass

# Curso
def listar_cursos(sesion: Session):
    return sesion.scalars(select(Curso)).all()

def obtener_curso(sesion: Session, curso_id: int):
    curso = sesion.get(Curso, curso_id)
    if curso is None:
        raise NoEncontradoError("No encontró el curso")
    return curso

def crear_curso(sesion: Session, datos: CursoEntrada):
    curso = Curso(nombre=datos.nombre)
    sesion.add(curso)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ya existe ese nombre")
    return curso

def editar_curso(sesion: Session, datos: CursoEntrada, curso_id: int):
    curso = sesion.get(Curso, curso_id)
    if curso is None:
        raise NoEncontradoError("No existe este curso")
    if datos.nombre is not None:
        curso.nombre = datos.nombre
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ya existe un curso con ese nombre")
    return curso


# Universidad
def listar_universidades(sesion: Session):
    consulta = (
        select(Universidad)
        .where(Universidad.activa==True)
        .order_by(Universidad.nombre)
    )
    return sesion.scalars(consulta).all()


# UniversidadCurso
def listar_cursos_universidades(sesion: Session, universidad_id: int):
    consulta = (
        select(UniversidadCurso.id.label("universidad_curso_id"), 
               UniversidadCurso.curso_id, 
               Curso.nombre,
               UniversidadCurso.orden)
        .join(UniversidadCurso.curso)
        .where(UniversidadCurso.universidad_id==universidad_id)
        .order_by(UniversidadCurso.orden)
    )
    return sesion.execute(consulta).all()

def editar_universidad_curso(sesion: Session, datos: UniversidadCursoEditar, universidad_curso_id: int):
    universidad_curso = sesion.get(UniversidadCurso, universidad_curso_id)
    if universidad_curso is None:
        raise NoEncontradoError("No existe el curso en esta universidad")
    if datos.orden is not None:
        universidad_curso.orden = datos.orden
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ya existe esa curso con ese orden")
    return universidad_curso

def asociar_curso(sesion: Session, datos: UniversidadCursoEntrada):
    universidad = sesion.get(Universidad, datos.universidad_id)
    if universidad is None:
        raise NoEncontradoError("No existe la universidad")
    
    curso = sesion.get(Curso, datos.curso_id)
    if curso is None:
        raise NoEncontradoError("No existe el curso")
    
    universidad_curso = UniversidadCurso(
        curso_id=datos.curso_id,
        universidad_id=datos.universidad_id,
        orden=datos.orden
    )
    sesion.add(universidad_curso)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("El curso ya está asociado a una universidad")
        
    return universidad_curso


# Tema
def listar_temas(sesion: Session, curso_id: int, universidad_id: int):
    consulta = (
        select(Tema)
        .join(UniversidadCurso)
        .where(
            UniversidadCurso.curso_id == curso_id,
            UniversidadCurso.universidad_id == universidad_id
        )
        .order_by(Tema.orden)
    )
    return sesion.scalars(consulta).all()

def crear_tema(sesion: Session, datos: TemaEntrada):
    universidad_curso = sesion.get(UniversidadCurso, datos.universidad_curso_id)
    if universidad_curso is None:
        raise NoEncontradoError("No existe ese curso en la universidad")
    
    tema = Tema(
        universidad_curso_id=datos.universidad_curso_id,
        nombre=datos.nombre,
        orden=datos.orden,
    )
    sesion.add(tema)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ese tema ya existe en el curso")
    return tema

def editar_tema(sesion: Session, datos: TemaEditar, tema_id: int):
    tema = sesion.get(Tema, tema_id)
    if tema is None:
        raise NoEncontradoError("No existe el tema")
    if datos.nombre is not None:
        tema.nombre = datos.nombre
    if datos.orden is not None:
        tema.orden = datos.orden
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("No se pudo actualizar el tema")
    return tema
    
        
# Area
def listar_areas(sesion: Session, universidad_id: int):
    consulta = (select(Area)
                .where(Area.universidad_id==universidad_id)
                .order_by(Area.codigo))
    return sesion.scalars(consulta).all()

def crear_area(sesion: Session, datos: AreaEntrada):
    universidad = sesion.get(Universidad, datos.universidad_id)
    if universidad is None:
        raise NoEncontradoError("No existe la universidad")
    
    area = Area(
        universidad_id = datos.universidad_id,
        codigo=datos.codigo,
        duracion_min=datos.duracion_min,
        nombre=datos.nombre
    )
    sesion.add(area)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("El area ya existe")
    return area

def editar_area(sesion: Session, datos: AreaEditar, area_id: int):
    area = sesion.get(Area, area_id)
    if area is None:
        raise NoEncontradoError("No existe el area")
    if datos.nombre is not None: 
        area.nombre = datos.nombre
    if datos.duracion_min is not None:
        area.duracion_min = datos.duracion_min
    if datos.codigo is not None:
        area.codigo = datos.codigo
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("No se pudo editar el area")
    return area

def fijar_cursos_areas(sesion: Session, datos: list[AreaCursoEntrada], area_id: int):
    area = sesion.get(Area, area_id)
    if area is None:
        raise NoEncontradoError("No existe el area")
    
    sesion.execute(delete(AreaCurso)
                   .where(AreaCurso.area_id == area_id))
    nuevos = []
    for area_curso in datos:
        universidad_curso = sesion.get(UniversidadCurso, area_curso.universidad_curso_id)
        if universidad_curso is None or universidad_curso.universidad_id != area.universidad_id:
            raise NoEncontradoError("El curso no pertenece a la universidad del área")

        nuevo = AreaCurso(
            area_id=area_id,
            universidad_curso_id=area_curso.universidad_curso_id, 
            cantidad=area_curso.cantidad
        )
        nuevos.append(nuevo)

    sesion.add_all(nuevos)
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Hay un curso repetido en la lista")
    return nuevos