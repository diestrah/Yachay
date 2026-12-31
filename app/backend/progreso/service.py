from sqlalchemy import select
from sqlalchemy.orm import Session

import estudio.service as estudio
import examenes.service as examenes
from core.errores import NoEncontradoError
from contenido.modelos import UniversidadCurso
from contenido.service import listar_temas

# Este módulo no tiene tablas: suma lo que le dan estudio y examenes.
# [PENDIENTE: P-06] Falta confirmar que las estadísticas combinen ambos modos (RF-60).


def _porcentaje(correctas: int, respondidas: int):
    if respondidas == 0:
        return None
    return round(correctas * 100 / respondidas, 1)

def _sumar(*listas):
    # Junta las filas con el mismo id (de curso o de tema).
    totales = {}
    for lista in listas:
        for fila in lista:
            total = totales.setdefault(fila.id, {"nombre": fila.nombre, "respondidas": 0, "correctas": 0})
            total["respondidas"] += fila.respondidas
            total["correctas"] += fila.correctas
    return totales


def resumen_por_curso(sesion: Session, usuario_id: int):
    examenes.cerrar_vencidos(sesion, usuario_id)   # para contar los que se quedaron sin tiempo
    totales = _sumar(
        estudio.aciertos_por_curso(sesion, usuario_id),
        examenes.aciertos_por_curso(sesion, usuario_id),
    )
    filas = [
        {
            "curso_id": curso_id,
            "curso": total["nombre"],
            "respondidas": total["respondidas"],
            "correctas": total["correctas"],
            "porcentaje": _porcentaje(total["correctas"], total["respondidas"]),
        }
        for curso_id, total in totales.items()
    ]
    return sorted(filas, key=lambda fila: fila["curso"])

def progreso_por_tema(sesion: Session, usuario_id: int, curso_id: int, universidad_id: int):
    universidad_curso = sesion.scalar(select(UniversidadCurso).where(
        UniversidadCurso.curso_id == curso_id, UniversidadCurso.universidad_id == universidad_id))
    if universidad_curso is None:
        raise NoEncontradoError("No existe ese curso en la universidad")

    examenes.cerrar_vencidos(sesion, usuario_id)
    totales = _sumar(
        estudio.aciertos_por_tema(sesion, usuario_id, universidad_curso.id),
        examenes.aciertos_por_tema(sesion, usuario_id, universidad_curso.id),
    )
    # Aparecen todos los temas del curso, también los que aún no practicó.
    filas = []
    for tema in listar_temas(sesion, curso_id, universidad_id):
        total = totales.get(tema.id, {"respondidas": 0, "correctas": 0})
        filas.append({
            "tema_id": tema.id,
            "tema": tema.nombre,
            "respondidas": total["respondidas"],
            "correctas": total["correctas"],
            "porcentaje": _porcentaje(total["correctas"], total["respondidas"]),
        })
    return filas
