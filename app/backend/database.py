import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session, DeclarativeBase


load_dotenv()

url = URL.create(
    drivername="postgresql+psycopg",
    username="yachay",
    password=os.environ["POSTGRES_PASSWORD"],
    host="localhost",
    port=5433,
    database="yachay",
)

engine = create_engine(url, echo=True)

def obtener_sesion():
    with Session(engine) as sesion:
        yield sesion
        
class Base(DeclarativeBase):
    pass