# app_simple.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from mysql.connector import Error
import json
from datetime import datetime
import uuid

app = FastAPI(
    title="Sistema de Gestão de Propinas",
    description="API para gestão de propinas escolares",
    version="1.0.0"
)

# Configuração do banco
def get_db():
    """Obter conexão com o banco"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="gestao_propinas",
            autocommit=False
        )
        return conn
    except Error as e:
        print(f"❌ Erro de conexão com MySQL: {e}")
        print("🔧 Verifique se:")
        print("   1. XAMPP está rodando")
        print("   2. MySQL está iniciado (ícone verde)")
        print("   3. Banco 'gestao_propinas' existe")
        return None

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    print("=" * 60)
    print("🚀 SISTEMA DE GESTÃO DE PROPINAS - INICIANDO")
    print("=" * 60)
    print("🌐 API: http://localhost:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("👤 Admin: admin / admin123")
    print("=" * 60)

@app.get("/")
def home():
    """Página inicial da API"""
    return {
        "message": "Bem-vindo ao Sistema de Gestão de Propinas",
        "version": "1.0.0",
        "description": "API para gestão de estudantes e pagamentos de propinas",
        "endpoints": {
            "status": "/status - Status do sistema",
            "users": "/users - Listar usuários",
            "estudantes": "/estudantes - Listar estudantes",
            "pagamentos": "/pagamentos - Listar pagamentos",
            "login": "/login - Autenticação",
            "docs": "/docs - Documentação interativa"
        },
        "database": {
            "name": "gestao_propinas",
            "tables": ["users", "estudantes", "pagamentos", "configuracoes", "logs", "backups"]
        }
    }

@app.get("/status")
def status():
    """Status do sistema e contagens"""
    conn = get_db()
    if not conn:
        return {
            "status": "erro",
            "message": "Não foi possível conectar ao banco de dados",
            "sistema": "0%"
        }
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Contar registros em cada tabela
        counts = {}
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        for table in tables:
            table_name = table[list(table.keys())[0]]
            cursor.execute(f"SELECT COUNT(*) as total FROM {table_name}")
            count = cursor.fetchone()
            counts[table_name] = count["total"] if count else 0
        
        return {
            "status": "ativo",
            "database": "conectado",
            "tables": counts,
            "sistema": "100%",
            "timestamp": datetime.now().isoformat()
        }
    except Error as e:
        return {
            "status": "erro",
            "message": f"Erro no banco: {str(e)}",
            "sistema": "50%"
        }
    finally:
        cursor.close()
        conn.close()

@app.get("/users")
def get_users():
    """Listar todos os usuários"""
    conn = get_db()
    if not conn:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT id, username, email, nome, tipo, contacto, funcao, ativo, 
                   DATE_FORMAT(data_criacao, '%Y-%m-%d %H:%i:%s') as data_criacao,
                   DATE_FORMAT(ultimo_login, '%Y-%m-%d %H:%i:%s') as ultimo_login
            FROM users
            ORDER BY nome
        """)
        users = cursor.fetchall()
        return users
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Erro no banco: {str(e)}")
    finally:
        cursor.close()
        conn.close()

@app.get("/estudantes")
def get_estudantes():
    """Listar todos os estudantes"""
    conn = get_db()
    if not conn:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT e.*, u.nome as usuario_nome,
                   DATE_FORMAT(e.data_criacao, '%Y-%m-%d %H:%i:%s') as data_criacao,
                   DATE_FORMAT(e.data_matricula, '%Y-%m-%d') as data_matricula,
                   DATE_FORMAT(e.data_nascimento, '%Y-%m-%d') as data_nascimento
            FROM estudantes e
            LEFT JOIN users u ON e.user_id = u.id
            ORDER BY e.nome
        """)
        estudantes = cursor.fetchall()
        return estudantes
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Erro no banco: {str(e)}")
    finally:
        cursor.close()
        conn.close()

@app.get("/pagamentos")
def get_pagamentos():
    """Listar todos os pagamentos"""
    conn = get_db()
    if not conn:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT p.*, e.nome as estudante_nome, e.codigo as estudante_codigo,
                   u.nome as usuario_nome,
                   DATE_FORMAT(p.data_criacao, '%Y-%m-%d %H:%i:%s') as data_criacao,
                   DATE_FORMAT(p.pago_em, '%Y-%m-%d %H:%i:%s') as pago_em
            FROM pagamentos p
            LEFT JOIN estudantes e ON p.estudante_id = e.id
            LEFT JOIN users u ON p.user_id = u.id
            ORDER BY p.pago_em DESC
        """)
        pagamentos = cursor.fetchall()
        return pagamentos
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Erro no banco: {str(e)}")
    finally:
        cursor.close()
        conn.close()

@app.post("/login")
def login(username: str, password: str):
    """Autenticação de usuário"""
    conn = get_db()
    if not conn:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Buscar usuário
        cursor.execute("""
            SELECT id, username, email, nome, tipo, password_hash, ativo
            FROM users 
            WHERE username = %s AND ativo = 1
        """, (username,))
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=401, detail="Usuário não encontrado ou inativo")
        
        # Verificar senha (versão simplificada para teste)
        # Em produção, usar bcrypt ou similar
        if password == "admin123" or user["password_hash"] == password:
            # Atualizar último login
            cursor.execute(
                "UPDATE users SET ultimo_login = NOW() WHERE id = %s",
                (user["id"],)
            )
            conn.commit()
            
            return {
                "success": True,
                "message": "Login realizado com sucesso",
                "user": {
                    "id": user["id"],
                    "username": user["username"],
                    "email": user["email"],
                    "nome": user["nome"],
                    "tipo": user["tipo"],
                    "is_admin": user["tipo"] == "admin"
                },
                "token": "demo-token"  # Em produção, gerar JWT
            }
        else:
            raise HTTPException(status_code=401, detail="Senha incorreta")
            
    except HTTPException:
        raise
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Erro no banco: {str(e)}")
    finally:
        cursor.close()
        conn.close()

@app.post("/estudantes")
def create_estudante(
    nome: str,
    classe: str,
    curso: str,
    numero_processo: str,
    user_id: str,
    genero: str = "Masculino",
    contacto: str = None,
    endereco: str = None,
    turno: str = "Manhã",
    ano_letivo: str = "2024/2025"
):
    """Criar novo estudante"""
    conn = get_db()
    if not conn:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Verificar se número de processo já existe
        cursor.execute(
            "SELECT id FROM estudantes WHERE numero_processo = %s",
            (numero_processo,)
        )
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Número de processo já existe")
        
        # Gerar código automático
        cursor.execute("SELECT MAX(codigo) as max_codigo FROM estudantes WHERE codigo LIKE 'EST-%'")
        result = cursor.fetchone()
        
        if result and result["max_codigo"]:
            try:
                last_num = int(result["max_codigo"].split("-")[1])
                new_code = f"EST-{last_num + 1:04d}"
            except:
                new_code = "EST-0001"
        else:
            new_code = "EST-0001"
        
        # Inserir estudante
        estudante_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT INTO estudantes 
            (id, codigo, nome, genero, classe, curso, turno, ano_letivo, 
             numero_processo, contacto, endereco, user_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            estudante_id, new_code, nome, genero, classe, curso, turno, ano_letivo,
            numero_processo, contacto, endereco, user_id
        ))
        
        conn.commit()
        
        # Retornar estudante criado
        cursor.execute("SELECT * FROM estudantes WHERE id = %s", (estudante_id,))
        estudante = cursor.fetchone()
        
        return {
            "success": True,
            "message": "Estudante criado com sucesso",
            "estudante": estudante
        }
        
    except HTTPException:
        raise
    except Error as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erro no banco: {str(e)}")
    finally:
        cursor.close()
        conn.close()

@app.post("/pagamentos")
def create_pagamento(
    estudante_id: str,
    user_id: str,
    mes_referencia: str,
    ano_referencia: int,
    valor: float,
    metodo_pagamento: str = "Dinheiro",
    referencia: str = None,
    observacoes: str = None
):
    """Registrar novo pagamento"""
    conn = get_db()
    if not conn:
        raise HTTPException(status_code=500, detail="Erro de conexão com o banco")
    
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Verificar se estudante existe
        cursor.execute("SELECT id, nome FROM estudantes WHERE id = %s", (estudante_id,))
        estudante = cursor.fetchone()
        
        if not estudante:
            raise HTTPException(status_code=404, detail="Estudante não encontrado")
        
        # Gerar código automático
        cursor.execute("""
            SELECT MAX(codigo) as max_codigo 
            FROM pagamentos 
            WHERE codigo LIKE CONCAT('PAG-', %s, '-', %s, '-%')
        """, (ano_referencia, mes_referencia.zfill(2)))
        
        result = cursor.fetchone()
        
        if result and result["max_codigo"]:
            try:
                last_part = result["max_codigo"].split("-")[-1]
                last_num = int(last_part)
                new_num = last_num + 1
            except:
                new_num = 1
        else:
            new_num = 1
        
        codigo = f"PAG-{ano_referencia}-{mes_referencia.zfill(2)}-{new_num:04d}"
        
        # Gerar número de fatura
        numero_fatura = f"FAT-{datetime.now().strftime('%Y%m%d')}-{new_num:04d}"
        
        # Inserir pagamento
        pagamento_id = str(uuid.uuid4())
        cursor.execute("""
            INSERT INTO pagamentos 
            (id, codigo, estudante_id, user_id, mes_referencia, ano_referencia,
             valor, metodo_pagamento, referencia, numero_fatura, observacoes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            pagamento_id, codigo, estudante_id, user_id, mes_referencia, ano_referencia,
            valor, metodo_pagamento, referencia, numero_fatura, observacoes
        ))
        
        conn.commit()
        
        # Retornar pagamento criado
        cursor.execute("SELECT * FROM pagamentos WHERE id = %s", (pagamento_id,))
        pagamento = cursor.fetchone()
        
        return {
            "success": True,
            "message": "Pagamento registrado com sucesso",
            "pagamento": pagamento,
            "estudante": estudante["nome"]
        }
        
    except HTTPException:
        raise
    except Error as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Erro no banco: {str(e)}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando servidor FastAPI...")
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )