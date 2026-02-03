import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import create_db_and_tables, engine
from routes import users, estudantes, pagamentos

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("=" * 70)
    print("SISTEMA DE GESTÃO DE PROPINAS - INICIANDO")
    print("=" * 70)
    print("Banco de dados: gestao_propinas")
    print("Usuário admin: admin / admin123")
    print("Servidor: http://localhost:8000")
    print("Documentação: http://localhost:8000/docs")
    print("=" * 70)
    
    # Criar tabelas
    create_db_and_tables()
    
    # Criar admin padrão se não existir
    from sqlmodel import Session, select
    from models import User
    from werkzeug.security import generate_password_hash
    
    with Session(engine) as session:
        admin = session.exec(
            select(User).where(User.username == "admin")
        ).first()
        
        if not admin:
            admin_user = User(
                id=uuid.uuid4(),
                username="admin",
                email="admin@escola.com",
                nome="Administrador Principal",
                password_hash=generate_password_hash("admin123"),
                tipo="admin",
                funcao="Administrador do Sistema"
            )
            session.add(admin_user)
            session.commit()
            print("✅ Admin padrão criado (admin / admin123)")
    
    yield
    # Shutdown
    print("Sistema encerrando...")

app = FastAPI(
    title="Sistema de Gestão de Propinas",
    description="Sistema completo para gestão de propinas escolares",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rotas
app.include_router(users.router)
app.include_router(estudantes.router)
app.include_router(pagamentos.router)

@app.get("/")
def home():
    """Página inicial"""
    return {
        "message": "Bem-vindo ao Sistema de Gestão de Propinas",
        "version": "1.0.0",
        "endpoints": {
            "users": "/users",
            "estudantes": "/estudantes",
            "pagamentos": "/pagamentos",
            "docs": "/docs"
        }
    }

@app.get("/status")
def status():
    """Status do sistema"""
    from sqlmodel import Session, select, func
    from models import User, Estudante, Pagamento
    
    with Session(engine) as session:
        total_users = session.exec(select(func.count(User.id))).one()
        total_estudantes = session.exec(select(func.count(Estudante.id))).one()
        total_pagamentos = session.exec(select(func.count(Pagamento.id))).one()
    
    return {
        "status": "ativo",
        "usuarios": total_users,
        "estudantes": total_estudantes,
        "pagamentos": total_pagamentos,
        "sistema": "100%"
    }