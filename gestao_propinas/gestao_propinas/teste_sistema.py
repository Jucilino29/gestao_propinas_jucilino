# teste_sistema.py
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(endpoint, method="GET", data=None, params=None):
    """Testar um endpoint"""
    print(f"\n🔍 Testando {method} {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}", params=params)
        elif method == "POST":
            response = requests.post(f"{BASE_URL}{endpoint}", params=params, json=data)
        else:
            response = requests.get(f"{BASE_URL}{endpoint}")
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"   Resposta: {json.dumps(data, indent=2, ensure_ascii=False)}")
                return data
            except:
                print(f"   Conteúdo: {response.text}")
        else:
            print(f"   Erro: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Não conectado. Verifique se o servidor está rodando.")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    return None

def test_sistema_completo():
    """Testar todos os endpoints"""
    print("=" * 60)
    print("🧪 TESTE COMPLETO DO SISTEMA")
    print("=" * 60)
    
    # 1. Página inicial
    test_endpoint("/")
    
    # 2. Status
    status_data = test_endpoint("/status")
    
    # 3. Usuários
    users_data = test_endpoint("/users")
    
    # 4. Estudantes
    estudantes_data = test_endpoint("/estudantes")
    
    # 5. Pagamentos
    pagamentos_data = test_endpoint("/pagamentos")
    
    # 6. Login
    login_data = test_endpoint("/login", "POST", params={
        "username": "admin",
        "password": "admin123"
    })
    
    if login_data and "user" in login_data:
        user_id = login_data["user"]["id"]
        print(f"\n✅ Login bem-sucedido! User ID: {user_id}")
        
        # 7. Criar estudante (se login OK)
        print("\n📝 Criando estudante de teste...")
        estudante_data = test_endpoint("/estudantes", "POST", params={
            "nome": "João Silva Teste",
            "classe": "10ª",
            "curso": "Informática",
            "numero_processo": "TESTE001",
            "user_id": user_id,
            "contacto": "912345678",
            "genero": "Masculino",
            "turno": "Manhã",
            "ano_letivo": "2024/2025"
        })
        
        if estudante_data and "success" in estudante_data and estudante_data["success"]:
            estudante_id = estudante_data.get("estudante", {}).get("id")
            if estudante_id:
                # 8. Criar pagamento
                print("\n💰 Criando pagamento de teste...")
                pagamento_data = test_endpoint("/pagamentos", "POST", params={
                    "estudante_id": estudante_id,
                    "user_id": user_id,
                    "mes_referencia": "Janeiro",
                    "ano_referencia": 2024,
                    "valor": 5000.00,
                    "metodo_pagamento": "Dinheiro"
                })
    
    # Resumo
    print("\n" + "=" * 60)
    print("📊 RESUMO DO TESTE")
    print("=" * 60)
    
    endpoints = [
        ("/", "GET"),
        ("/status", "GET"),
        ("/users", "GET"),
        ("/estudantes", "GET"),
        ("/pagamentos", "GET"),
        ("/login", "POST")
    ]
    
    for endpoint, method in endpoints:
        try:
            if method == "GET":
                r = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
            else:
                r = requests.post(f"{BASE_URL}{endpoint}", params={"username": "admin", "password": "admin123"}, timeout=5)
            
            status = "✅" if r.status_code == 200 else "❌"
            print(f"{status} {method} {endpoint}: {r.status_code}")
        except:
            print(f"❌ {method} {endpoint}: Erro de conexão")
    
    print("=" * 60)
    print("🎉 Teste concluído! Acesse http://localhost:8000/docs")

if __name__ == "__main__":
    # Dar tempo para servidor iniciar
    time.sleep(2)
    test_sistema_completo()
    
    print("\n📋 Para mais testes, acesse a interface web:")
    print("   • http://localhost:8000/docs")
    print("   • http://localhost:8000/redoc")
    
    input("\nPressione Enter para sair...")