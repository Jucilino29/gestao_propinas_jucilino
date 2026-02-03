import uuid
from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from werkzeug.security import generate_password_hash, check_password_hash

from ..database import DBSession
from ..models import User

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=User)
def create_user(user: User, session: DBSession):
    """Criar novo usuário"""
    # Verificar se username já existe
    existing_user = session.exec(
        select(User).where(User.username == user.username)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username já existe")
    
    # Verificar se email já existe
    existing_email = session.exec(
        select(User).where(User.email == user.email)
    ).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Email já registrado")
    
    # Hash da senha
    user.password_hash = generate_password_hash(user.password_hash)
    
    new_user = User.model_validate(user)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user

@router.get("/", response_model=List[User])
def get_users(
    session: DBSession,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
    tipo: Optional[str] = None,
    ativo: Optional[bool] = None
):
    """Listar usuários com filtros"""
    query = select(User)
    
    if tipo:
        query = query.where(User.tipo == tipo)
    if ativo is not None:
        query = query.where(User.ativo == ativo)
    
    users = session.exec(query.offset(offset).limit(limit)).all()
    return users

@router.get("/{user_id}", response_model=User)
def read_user(user_id: uuid.UUID, session: DBSession):
    """Obter usuário por ID"""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return user

@router.patch("/{user_id}", response_model=User)
def update_user(user_id: uuid.UUID, user_update: User, session: DBSession):
    """Atualizar usuário"""
    user_db = session.get(User, user_id)
    if not user_db:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    # Atualizar apenas campos fornecidos
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Não permitir atualizar username/email se já existirem
    if "username" in update_data and update_data["username"] != user_db.username:
        existing = session.exec(
            select(User).where(User.username == update_data["username"])
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username já existe")
    
    if "email" in update_data and update_data["email"] != user_db.email:
        existing = session.exec(
            select(User).where(User.email == update_data["email"])
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email já registrado")
    
    # Hash da senha se for fornecida
    if "password_hash" in update_data:
        update_data["password_hash"] = generate_password_hash(update_data["password_hash"])
    
    # Atualizar campos
    for key, value in update_data.items():
        setattr(user_db, key, value)
    
    session.add(user_db)
    session.commit()
    session.refresh(user_db)
    return user_db

@router.delete("/{user_id}")
def delete_user(user_id: uuid.UUID, session: DBSession):
    """Deletar usuário"""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    session.delete(user)
    session.commit()
    return {"ok": True}

@router.post("/{user_id}/login")
def login_user(user_id: uuid.UUID, password: str, session: DBSession):
    """Login do usuário"""
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if not check_password_hash(user.password_hash, password):
        raise HTTPException(status_code=401, detail="Senha incorreta")
    
    # Atualizar último login
    from datetime import datetime
    user.ultimo_login = datetime.utcnow()
    session.add(user)
    session.commit()
    
    return {
        "message": "Login realizado com sucesso",
        "user": user,
        "is_admin": user.tipo == "admin"
    }