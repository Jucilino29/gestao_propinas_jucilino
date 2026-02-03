import uuid
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ..database import DBSession
from ..models import Estudante

router = APIRouter(prefix="/estudantes", tags=["estudantes"])

@router.post("/", response_model=Estudante)
def create_estudante(estudante: Estudante, session: DBSession):
    """Criar novo estudante"""
    # Verificar se código já existe
    existing_codigo = session.exec(
        select(Estudante).where(Estudante.codigo == estudante.codigo)
    ).first()
    if existing_codigo:
        raise HTTPException(status_code=400, detail="Código já existe")
    
    # Verificar se número de processo já existe
    existing_processo = session.exec(
        select(Estudante).where(Estudante.numero_processo == estudante.numero_processo)
    ).first()
    if existing_processo:
        raise HTTPException(status_code=400, detail="Número de processo já existe")
    
    new_estudante = Estudante.model_validate(estudante)
    session.add(new_estudante)
    session.commit()
    session.refresh(new_estudante)
    return new_estudante

@router.get("/", response_model=List[Estudante])
def get_estudantes(
    session: DBSession,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
    classe: Optional[str] = None,
    curso: Optional[str] = None,
    ano_letivo: Optional[str] = None,
    ativo: Optional[bool] = None
):
    """Listar estudantes com filtros"""
    query = select(Estudante)
    
    if classe:
        query = query.where(Estudante.classe == classe)
    if curso:
        query = query.where(Estudante.curso == curso)
    if ano_letivo:
        query = query.where(Estudante.ano_letivo == ano_letivo)
    if ativo is not None:
        query = query.where(Estudante.ativo == ativo)
    
    estudantes = session.exec(query.offset(offset).limit(limit)).all()
    return estudantes

@router.get("/{estudante_id}", response_model=Estudante)
def read_estudante(estudante_id: uuid.UUID, session: DBSession):
    """Obter estudante por ID"""
    estudante = session.get(Estudante, estudante_id)
    if not estudante:
        raise HTTPException(status_code=404, detail="Estudante não encontrado")
    return estudante

@router.patch("/{estudante_id}", response_model=Estudante)
def update_estudante(estudante_id: uuid.UUID, estudante_update: Estudante, session: DBSession):
    """Atualizar estudante"""
    estudante_db = session.get(Estudante, estudante_id)
    if not estudante_db:
        raise HTTPException(status_code=404, detail="Estudante não encontrado")
    
    update_data = estudante_update.model_dump(exclude_unset=True)
    
    # Verificar unicidade do código
    if "codigo" in update_data and update_data["codigo"] != estudante_db.codigo:
        existing = session.exec(
            select(Estudante).where(Estudante.codigo == update_data["codigo"])
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Código já existe")
    
    # Verificar unicidade do número de processo
    if "numero_processo" in update_data and update_data["numero_processo"] != estudante_db.numero_processo:
        existing = session.exec(
            select(Estudante).where(Estudante.numero_processo == update_data["numero_processo"])
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Número de processo já existe")
    
    # Atualizar campos
    for key, value in update_data.items():
        setattr(estudante_db, key, value)
    
    session.add(estudante_db)
    session.commit()
    session.refresh(estudante_db)
    return estudante_db

@router.delete("/{estudante_id}")
def delete_estudante(estudante_id: uuid.UUID, session: DBSession):
    """Deletar estudante"""
    estudante = session.get(Estudante, estudante_id)
    if not estudante:
        raise HTTPException(status_code=404, detail="Estudante não encontrado")
    
    session.delete(estudante)
    session.commit()
    return {"ok": True}

@router.get("/classe/{classe}", response_model=List[Estudante])
def get_estudantes_by_classe(classe: str, session: DBSession):
    """Obter estudantes por classe"""
    estudantes = session.exec(
        select(Estudante).where(Estudante.classe == classe)
    ).all()
    return estudantes

@router.get("/curso/{curso}", response_model=List[Estudante])
def get_estudantes_by_curso(curso: str, session: DBSession):
    """Obter estudantes por curso"""
    estudantes = session.exec(
        select(Estudante).where(Estudante.curso == curso)
    ).all()
    return estudantes