from fastapi import FastAPI, HTTPException, Depends
from schemas import CursoSalida, CursoEntrada
from sqlalchemy.orm import Session
from database import obtener_sesion

import service

app = FastAPI()

@app.get("/cursos/{curso_id}")
def obtener_curso(curso_id: int) -> CursoSalida:
    try:
        return service.obtener_curso(curso_id)
    except service.NoEncontradoError as error:
        raise HTTPException(404, str(error))


@app.get("/cursos")
def listar_cursos(sesion: Session = Depends(obtener_sesion)) -> list[CursoSalida]:
    return service.listar_cursos(sesion)


@app.post("/cursos", status_code=201)
def crear_curso(datos: CursoEntrada) -> CursoSalida:
    try:
        return service.crear_curso(datos)
    except service.DuplicadoError as error:
        raise HTTPException(409, str(error))
    
