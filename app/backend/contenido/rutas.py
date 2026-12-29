from fastapi import FastAPI, HTTPException, Depends
from backend.contenido.schemas import CursoSalida, CursoEntrada, TemaEntrada, TemaSalida
from sqlalchemy.orm import Session
from database import obtener_sesion

import backend.contenido.service as service

app = FastAPI()

# Cursos

@app.get("/cursos")
def listar_cursos(sesion: Session = Depends(obtener_sesion)) -> list[CursoSalida]:
    return service.listar_cursos(sesion)


@app.get("/cursos/{curso_id}")
def obtener_curso(curso_id: int, sesion: Session = Depends(obtener_sesion)) -> CursoSalida:
    try:
        return service.obtener_curso(sesion, curso_id)
    except service.NoEncontradoError as error:
        raise HTTPException(404, str(error))


@app.post("/cursos", status_code=201)
def crear_curso(datos: CursoEntrada, sesion: Session = Depends(obtener_sesion)) -> CursoSalida:
    try:
        return service.crear_curso(sesion, datos)
    except service.DuplicadoError as error:
        raise HTTPException(409, str(error))

    
# Tema

@app.get("/cursos/{curso_id}/temas")
def listar_temas(curso_id: int, universidad_id: int, sesion: Session = Depends(obtener_sesion)) -> list[TemaSalida]:
    return service.listar_temas(sesion, curso_id, universidad_id)


@app.post("/temas", status_code=201)
def crear_tema(datos: TemaEntrada, sesion: Session = Depends(obtener_sesion)) -> TemaSalida:
    try:
        return service.crear_tema(sesion, datos)
    except service.NoEncontradoError as error:
        raise HTTPException(404, str(error))
    except service.DuplicadoError as error:
        raise HTTPException(409, str(error))