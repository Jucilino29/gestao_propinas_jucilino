import uuid
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from datetime import datetime

from ..database import DBSession
from ..models import Pagamento, Estudante

router = APIRouter(prefix="/pagamentos", tags=["pagamentos"])

@router.post("/", response_model=Pagamento)
def create_pagamento(pagamento: Pagamento, session: DBSession):
    """Criar novo pagamento"""
    # Verificar se código já existe
    existing_codigo = session.exec(
        select(Pagamento).where(Pagamento.codigo == pagamento.codigo)
    ).first()
    if existing_codigo:
        raise HTTPException(status_code=400, detail="Código de pagamento já existe")
    
    # Verificar se estudante existe
    estudante = session.get(Estudante, pagamento.estudante_id)
    if not estudante:
        raise HTTPException(status_code=404, detail="Estudante não encontrado")
    
    new_pagamento = Pagamento.model_validate(pagamento)
    session.add(new_pagamento)
    session.commit()
    session.refresh(new_pagamento)
    return new_pagamento

@router.get("/", response_model=List[Pagamento])
def get_pagamentos(
    session: DBSession,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
    mes_referencia: Optional[str] = None,
    ano_referencia: Optional[int] = None,
    status: Optional[str] = None,
    estudante_id: Optional[uuid.UUID] = None
):
    """Listar pagamentos com filtros"""
    query = select(Pagamento)
    
    if mes_referencia:
        query = query.where(Pagamento.mes_referencia == mes_referencia)
    if ano_referencia:
        query = query.where(Pagamento.ano_referencia == ano_referencia)
    if status:
        query = query.where(Pagamento.status == status)
    if estudante_id:
        query = query.where(Pagamento.estudante_id == estudante_id)
    
    pagamentos = session.exec(query.offset(offset).limit(limit)).all()
    return pagamentos

@router.get("/{pagamento_id}", response_model=Pagamento)
def read_pagamento(pagamento_id: uuid.UUID, session: DBSession):
    """Obter pagamento por ID"""
    pagamento = session.get(Pagamento, pagamento_id)
    if not pagamento:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    return pagamento

@router.get("/estudante/{estudante_id}", response_model=List[Pagamento])
def get_pagamentos_by_estudante(estudante_id: uuid.UUID, session: DBSession):
    """Obter pagamentos por estudante"""
    pagamentos = session.exec(
        select(Pagamento).where(Pagamento.estudante_id == estudante_id)
    ).all()
    return pagamentos

@router.patch("/{pagamento_id}", response_model=Pagamento)
def update_pagamento(pagamento_id: uuid.UUID, pagamento_update: Pagamento, session: DBSession):
    """Atualizar pagamento"""
    pagamento_db = session.get(Pagamento, pagamento_id)
    if not pagamento_db:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    
    update_data = pagamento_update.model_dump(exclude_unset=True)
    
    # Verificar unicidade do código
    if "codigo" in update_data and update_data["codigo"] != pagamento_db.codigo:
        existing = session.exec(
            select(Pagamento).where(Pagamento.codigo == update_data["codigo"])
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Código já existe")
    
    # Atualizar campos
    for key, value in update_data.items():
        setattr(pagamento_db, key, value)
    
    session.add(pagamento_db)
    session.commit()
    session.refresh(pagamento_db)
    return pagamento_db

@router.delete("/{pagamento_id}")
def delete_pagamento(pagamento_id: uuid.UUID, session: DBSession):
    """Deletar pagamento"""
    pagamento = session.get(Pagamento, pagamento_id)
    if not pagamento:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")
    
    session.delete(pagamento)
    session.commit()
    return {"ok": True}

@router.get("/relatorio/mensal/{ano}/{mes}")
def relatorio_mensal(ano: int, mes: str, session: DBSession):
    """Gerar relatório mensal"""
    pagamentos = session.exec(
        select(Pagamento).where(
            (Pagamento.ano_referencia == ano) &
            (Pagamento.mes_referencia == mes)
        )
    ).all()
    
    total = sum(p.valor for p in pagamentos)
    total_multa = sum(p.valor_multa for p in pagamentos)
    total_desconto = sum(p.desconto for p in pagamentos)
    
    return {
        "ano": ano,
        "mes": mes,
        "total_pagamentos": len(pagamentos),
        "valor_total": total,
        "valor_total_multa": total_multa,
        "valor_total_desconto": total_desconto,
        "pagamentos": pagamentos
    }