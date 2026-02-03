import mysql.connector
from mysql.connector import Error
import os
import time
import subprocess
import sys

def check_python_version():
    """Verificar versão do Python"""
    print("🔍 Verificando versão do Python...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detectado")
        print("✅ Requerido: Python 3.8+")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def install_dependencies():
    """Instalar dependências de forma simplificada"""
    print("\n📦 Instalando dependências...")
    
    # Lista de dependências (versões compatíveis com Windows)
    dependencies = [
        "fastapi==0.103.2",
        "uvicorn==0.24.0",
        "sqlmodel==0.0.10",
        "pymysql==1.1.0",
        "python-dotenv==1.0.0",
    ]
    
    print("📋 Dependências a instalar:")
    for dep in dependencies:
        print(f"   • {dep}")
    
    for dep in dependencies:
        print(f"\n⬇️  Instalando {dep}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✅ {dep} instalado")
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao instalar {dep}: {e}")
            print("⚠️  Tentando sem versão específica...")
            try:
                package_name = dep.split('==')[0]
                subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
                print(f"✅ {package_name} instalado")
            except:
                print(f"❌ Falha crítica com {package_name}")
                return False
    
    return True

def test_mysql_connection():
    """Testar diferentes configurações de conexão MySQL"""
    print("\n🔌 Testando conexão com MySQL...")
    
    configs = [
        {"host": "localhost", "user": "root", "password": ""},
        {"host": "127.0.0.1", "user": "root", "password": ""},
        {"host": "localhost", "user": "root", "password": "root"},
        {"host": "localhost", "user": "root", "password": "password"},
        {"host": "localhost", "user": "root", "password": "123456"},
    ]
    
    for config in configs:
        try:
            print(f"   Tentando: {config['user']}@{config['host']}...")
            connection = mysql.connector.connect(**config)
            if connection.is_connected():
                print(f"✅ Conectado como {config['user']}")
                connection.close()
                return config
        except Error as e:
            if "Access denied" in str(e):
                print(f"   ❌ Acesso negado para {config['user']}")
            else:
                print(f"   ❌ {e}")
    
    print("\n❌ Não foi possível conectar ao MySQL!")
    print("\n🔧 Soluções:")
    print("1. Inicie o XAMPP Control Panel")
    print("2. Clique em START no MySQL")
    print("3. Aguarde o ícone ficar verde")
    print("\nOu tente manualmente:")
    print("   mysql -u root -p")
    print("   (pressione Enter se não tiver senha)")
    return None

def create_simple_database(connection_config):
    """Criar banco de dados simplificado"""
    print("\n🗄️  Criando banco de dados...")
    
    try:
        connection = mysql.connector.connect(**connection_config)
        cursor = connection.cursor()
        
        # Criar banco de dados
        cursor.execute("CREATE DATABASE IF NOT EXISTS gestao_propinas")
        print("✅ Banco de dados 'gestao_propinas' criado")
        
        # Usar o banco
        cursor.execute("USE gestao_propinas")
        
        # Criar tabela users
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id CHAR(36) NOT NULL PRIMARY KEY,
                username VARCHAR(80) NOT NULL UNIQUE,
                email VARCHAR(120) NOT NULL UNIQUE,
                nome VARCHAR(150) NOT NULL,
                password_hash VARCHAR(256) NOT NULL,
                tipo VARCHAR(20) NOT NULL DEFAULT 'funcionario',
                ativo BOOLEAN DEFAULT TRUE,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✅ Tabela 'users' criada")
        
        # Criar tabela estudantes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estudantes (
                id CHAR(36) NOT NULL PRIMARY KEY,
                codigo VARCHAR(20) NOT NULL UNIQUE,
                nome VARCHAR(200) NOT NULL,
                classe VARCHAR(20) NOT NULL,
                curso VARCHAR(100) NOT NULL,
                numero_processo VARCHAR(50) NOT NULL UNIQUE,
                contacto VARCHAR(20) DEFAULT NULL,
                ativo BOOLEAN DEFAULT TRUE,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id CHAR(36) NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        print("✅ Tabela 'estudantes' criada")
        
        # Criar tabela pagamentos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pagamentos (
                id CHAR(36) NOT NULL PRIMARY KEY,
                codigo VARCHAR(50) NOT NULL UNIQUE,
                estudante_id CHAR(36) NOT NULL,
                user_id CHAR(36) NOT NULL,
                mes_referencia VARCHAR(20) NOT NULL,
                ano_referencia INT NOT NULL,
                valor DECIMAL(10,2) NOT NULL,
                status VARCHAR(20) DEFAULT 'Pago',
                numero_fatura VARCHAR(50) DEFAULT NULL UNIQUE,
                pago_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (estudante_id) REFERENCES estudantes(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        print("✅ Tabela 'pagamentos' criada")
        
        # Inserir admin padrão
        cursor.execute("""
            INSERT IGNORE INTO users (id, username, email, nome, password_hash, tipo) 
            VALUES (
                UUID(),
                'admin', 
                'admin@escola.com', 
                'Administrador Principal',
                '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW',
                'admin'
            )
        """)
        print("✅ Usuário admin criado (senha: admin123)")
        
        # Inserir funcionário exemplo
        cursor.execute("""
            INSERT IGNORE INTO users (id, username, email, nome, password_hash, tipo, funcao) 
            VALUES (
                UUID(),
                'maria', 
                'maria@escola.com', 
                'Maria Silva',
                '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW',
                'funcionario',
                'Secretária'
            )
        """)
        print("✅ Usuário funcionário criado (senha: admin123)")
        
        connection.commit()
        
        # Mostrar resumo
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\n📊 RESUMO DO BANCO:")
        print("   Tabelas criadas:")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"   • {table[0]} - {count} registros")
        
        cursor.close()
        connection.close()
        
        return True
        
    except Error as e:
        print(f"❌ Erro ao criar banco: {e}")
        return False

def create_app_files():
    """Criar arquivos principais da aplicação"""
    print("\n📝 Criando arquivos da aplicação...")
    
    # app.py
    app_content = """
import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel, create_engine, Session, select
from contextlib import asynccontextmanager
from typing import List, Optional
from pydantic import BaseModel

# Configuração do banco de dados
DATABASE_URL = "mysql+pymysql://root:@localhost/gestao_propinas"
engine = create_engine(DATABASE_URL)

# Modelos
class User(SQLModel, table=True):
    id: str = uuid.uuid4().hex
    username: str
    email: str
    nome: str
    password_hash: str
    tipo: str = "funcionario"
    ativo: bool = True

class UserCreate(BaseModel):
    username: str
    email: str
    nome: str
    password: str
    tipo: Optional[str] = "funcionario"

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    nome: str
    tipo: str
    ativo: bool

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("=" * 50)
    print("SISTEMA DE GESTÃO DE PROPINAS - INICIANDO")
    print("=" * 50)
    
    # Criar tabelas
    SQLModel.metadata.create_all(engine)
    
    # Verificar se admin existe
    with Session(engine) as session:
        admin = session.exec(select(User).where(User.username == "admin")).first()
        if not admin:
            admin_user = User(
                id=str(uuid.uuid4()),
                username="admin",
                email="admin@escola.com",
                nome="Administrador Principal",
                password_hash="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
                tipo="admin"
            )
            session.add(admin_user)
            session.commit()
            print("✅ Admin criado (admin / admin123)")
    
    yield
    # Shutdown
    print("Sistema encerrando...")

app = FastAPI(title="Sistema de Gestão de Propinas", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Bem-vindo ao Sistema de Gestão de Propinas",
        "version": "1.0.0",
        "endpoints": {
            "users": "/users",
            "docs": "/docs",
            "status": "/status"
        }
    }

@app.get("/status")
def status():
    with Session(engine) as session:
        total_users = session.exec(select(User)).all()
    return {
        "status": "ativo",
        "usuarios": len(total_users),
        "sistema": "100%"
    }

@app.get("/users", response_model=List[UserResponse])
def get_users():
    with Session(engine) as session:
        users = session.exec(select(User)).all()
    return users

@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    with Session(engine) as session:
        db_user = User(
            id=str(uuid.uuid4()),
            username=user.username,
            email=user.email,
            nome=user.nome,
            password_hash=user.password,  # Em produção, usar hash
            tipo=user.tipo
        )
        session.add(db_user)
        session.commit()
        session.refresh(db_user)
    return db_user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
    
    with open("app.py", "w", encoding="utf-8") as f:
        f.write(app_content)
    print("✅ Arquivo app.py criado")
    
    # requirements.txt
    with open("requirements.txt", "w", encoding="utf-8") as f:
        f.write("""fastapi==0.103.2
uvicorn==0.24.0
sqlmodel==0.0.10
pymysql==1.1.0
python-dotenv==1.0.0""")
    print("✅ Arquivo requirements.txt criado")
    
    # start.py
    with open("start.py", "w", encoding="utf-8") as f:
        f.write("""import uvicorn

if __name__ == "__main__":
    print("🚀 Iniciando Sistema de Gestão de Propinas...")
    print("=" * 50)
    print("🌐 Acesse: http://localhost:8000")
    print("📚 Documentação: http://localhost:8000/docs")
    print("=" * 50)
    print("👤 Admin: admin / admin123")
    print("=" * 50)
    print("\\nPressione Ctrl+C para parar\\n")
    
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
""")
    print("✅ Arquivo start.py criado")

def main():
    """Função principal"""
    print("=" * 60)
    print("SISTEMA DE GESTÃO DE PROPINAS - SETUP COMPLETO")
    print("=" * 60)
    
    # Verificar Python
    if not check_python_version():
        print("\n❌ Python 3.8+ é necessário!")
        return
    
    # Instalar dependências
    if not install_dependencies():
        print("\n❌ Erro ao instalar dependências!")
        return
    
    # Testar MySQL
    mysql_config = test_mysql_connection()
    if not mysql_config:
        print("\n⚠️  Configure o MySQL manualmente e tente novamente.")
        return
    
    # Criar banco de dados
    if not create_simple_database(mysql_config):
        print("\n❌ Erro ao criar banco de dados!")
        return
    
    # Criar arquivos da aplicação
    create_app_files()
    
    print("\n" + "=" * 60)
    print("🎉 SETUP CONCLUÍDO COM SUCESSO!")
    print("=" * 60)
    print("\n📝 RESUMO DA INSTALAÇÃO:")
    print("   ✅ Python 3.8+ verificado")
    print("   ✅ Dependências instaladas")
    print("   ✅ MySQL configurado")
    print("   ✅ Banco de dados criado")
    print("   ✅ Arquivos da aplicação gerados")
    
    print("\n🚀 PARA INICIAR O SISTEMA:")
    print("   1. Execute: python start.py")
    print("   2. Acesse: http://localhost:8000/docs")
    print("   3. Login: admin / admin123")
    
    print("\n📁 ESTRUTURA CRIADA:")
    print("   • app.py - Aplicação principal")
    print("   • start.py - Iniciador do sistema")
    print("   • requirements.txt - Dependências")
    
    print("\n⏳ Iniciando o sistema em 5 segundos...")
    time.sleep(5)
    
    # Tentar iniciar o sistema
    try:
        print("\n🚀 INICIANDO SISTEMA...")
        subprocess.Popen([sys.executable, "start.py"])
    except:
        print("\n⚠️  Execute manualmente:")
        print("   python start.py")

if __name__ == "__main__":
    try:
        main()
        print("\n✅ Setup completo! Pressione Enter para sair...")
        input()
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        print("\n⚠️  Pressione Enter para sair...")
        input()