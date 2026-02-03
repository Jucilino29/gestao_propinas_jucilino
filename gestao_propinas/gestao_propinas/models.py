import uuid
from datetime import datetime
from sqlmodel import Field, SQLModel, Column, String
from typing import Optional
from pydantic import EmailStr

class User(SQLModel, table=True):
    """Modelo de Usuário"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    username: str = Field(index=True, unique=True, nullable=False)
    email: EmailStr = Field(index=True, unique=True, nullable=False)
    nome: str = Field(nullable=False)
    contacto: Optional[str] = Field(default=None, max_length=20)
    tipo: str = Field(default="funcionario")  # admin, funcionario
    password_hash: str = Field(nullable=False)
    funcao: Optional[str] = Field(default=None)
    ativo: bool = Field(default=True)
    data_criacao: datetime = Field(default_factory=datetime.utcnow)
    ultimo_login: Optional[datetime] = Field(default=None)


class Estudante(SQLModel, table=True):
    """Modelo de Estudante"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    codigo: str = Field(index=True, unique=True, nullable=False)
    nome: str = Field(nullable=False)
    genero: str = Field(nullable=False)  # Masculino, Feminino
    data_nascimento: Optional[str] = None
    nome_pai: Optional[str] = None
    nome_mae: Optional[str] = None
    contacto: Optional[str] = None
    endereco: Optional[str] = None
    classe: str = Field(nullable=False)
    curso: str = Field(nullable=False)
    turno: str = Field(nullable=False)  # Manhã, Tarde, Noite
    ano_letivo: str = Field(nullable=False)
    numero_processo: str = Field(index=True, unique=True, nullable=False)
    data_matricula: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    ativo: bool = Field(default=True)
    data_criacao: datetime = Field(default_factory=datetime.utcnow)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)


class Pagamento(SQLModel, table=True):
    """Modelo de Pagamento"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    codigo: str = Field(index=True, unique=True, nullable=False)
    estudante_id: uuid.UUID = Field(foreign_key="estudante.id", nullable=False)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    mes_referencia: str = Field(nullable=False)
    ano_referencia: int = Field(nullable=False)
    valor: float = Field(nullable=False)
    valor_propina: Optional[float] = None
    valor_multa: float = Field(default=0.0)
    desconto: float = Field(default=0.0)
    metodo_pagamento: str = Field(nullable=False)  # Dinheiro, Transferência, etc.
    referencia: Optional[str] = None
    status: str = Field(default="Pago")  # Pendente, Pago, Cancelado
    numero_fatura: Optional[str] = Field(default=None, unique=True)
    emitir_fatura: bool = Field(default=True)
    pago_em: datetime = Field(default_factory=datetime.utcnow)
    data_criacao: datetime = Field(default_factory=datetime.utcnow)
    observacoes: Optional[str] = None


class Configuracao(SQLModel, table=True):
    """Modelo de Configurações do Sistema"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    nome_escola: str = Field(default="Sistema de Gestão de Propinas")
    slogan_escola: Optional[str] = None
    nif: Optional[str] = None
    endereco: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    moeda: str = Field(default="Kz")
    valor_propina_padrao: float = Field(default=5000.00)
    multa_atraso_percent: float = Field(default=0.0)
    dia_vencimento: int = Field(default=10)
    ano_letivo_atual: str = Field(default="2024/2025")
    backup_automatico: bool = Field(default=False)
    frequencia_backup: str = Field(default="Semanal")
    ultimo_backup: Optional[datetime] = None
    atualizado_em: datetime = Field(default_factory=datetime.utcnow)
    atualizado_por: Optional[uuid.UUID] = Field(foreign_key="user.id", default=None)


class Log(SQLModel, table=True):
    """Modelo de Logs do Sistema"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    tipo_acao: str = Field(nullable=False)  # login, create, update, delete
    entidade: str = Field(nullable=False)
    entidade_id: Optional[str] = None
    descricao: str = Field(nullable=False)
    detalhes: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    data_hora: datetime = Field(default_factory=datetime.utcnow)