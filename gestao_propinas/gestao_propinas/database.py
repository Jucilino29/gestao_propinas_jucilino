import uuid
from typing import Annotated
from sqlmodel import Field, Session, SQLModel, create_engine, select
from fastapi import Depends, FastAPI, HTTPException, Query

# Configuração do banco de dados
DB_NAME = "gestao_propinas"
DB_USER = "propinas_app"
DB_PASSWORD = "Propinas@2024"
DB_HOST = "localhost"

# URL de conexão MySQL
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"

# Criar engine
engine = create_engine(DATABASE_URL)

def create_db_and_tables():
    """Cria o banco de dados e tabelas"""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Sessão do banco de dados"""
    with Session(engine) as session:
        yield session

DBSession = Annotated[Session, Depends(get_session)]