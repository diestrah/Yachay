from sqlalchemy import text

from database import engine

with engine.connect() as conexion:
    filas = conexion.execute(text("SELECT * FROM prueba"))
    for fila in filas:
        print(fila.id, fila.nombre)