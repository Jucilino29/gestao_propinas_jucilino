import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("🧪 Testando endpoints da API...")
    print("=" * 50)
    
    try:
        # 1. Testar home
        print("1. Testando /")
        response = requests.get(f"{BASE_URL}/")
        print(f"   Status: {response.status_code}")
        print(f"   Resposta: {json.dumps(response.json(), indent=2)}")
        print()
        
        # 2. Testar status
        print("2. Testando /status")
        response = requests.get(f"{BASE_URL}/status")
        print(f"   Status: {response.status_code}")
        print(f"   Resposta: {json.dumps(response.json(), indent=2)}")
        print()
        
        # 3. Testar usuários
        print("3. Testando /users")
        response = requests.get(f"{BASE_URL}/users")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            users = response.json()
            print(f"   Total de usuários: {len(users)}")
            for user in users:
                print(f"   • {user['username']} ({user['tipo']})")
        print()
        
        # 4. Testar login
        print("4. Testando login")
        response = requests.post(f"{BASE_URL}/login", params={
            "username": "admin",
            "password": "admin123"
        })
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Login bem-sucedido!")
        print()
        
    except requests.exceptions.ConnectionError:
        print("❌ Não foi possível conectar à API")
        print("Verifique se o servidor está rodando:")
        print("   python start.py")
    except Exception as e:
        print(f"❌ Erro: {e}")

def create_test_data():
    """Criar dados de teste"""
    print("\n📝 Criando dados de teste...")
    
    # Login para obter user_id
    login_response = requests.post(f"{BASE_URL}/login", params={
        "username": "admin",
        "password": "admin123"
    })
    
    if login_response.status_code != 200:
        print("❌ Falha no login")
        return
    
    user_data = login_response.json()
    user_id = user_data["user"]["id"]
    
    # Criar estudante
    estudante_data = {
        "nome": "João Silva",
        "classe": "10ª",
        "curso": "Informática",
        "numero_processo": "2024001",
        "contacto": "912345678",
        "user_id": user_id
    }
    
    response = requests.post(f"{BASE_URL}/estudantes", json=estudante_data)
    if response.status_code == 200:
        estudante = response.json()
        print(f"✅ Estudante criado: {estudante['nome']} ({estudante['codigo']})")
        
        # Criar pagamento
        pagamento_response = requests.post(f"{BASE_URL}/pagamentos", params={
            "estudante_id": estudante["id"],
            "user_id": user_id,
            "mes_referencia": "Janeiro",
            "ano_referencia": 2024,
            "valor": 5000.00
        })
        
        if pagamento_response.status_code == 200:
            pagamento = pagamento_response.json()
            print(f"✅ Pagamento criado: {pagamento['codigo']} - Kz {pagamento['valor']}")
    else:
        print(f"❌ Erro ao criar estudante: {response.text}")

if __name__ == "__main__":
    print("🧪 TESTADOR DA API - SISTEMA DE GESTÃO DE PROPINAS")
    print("=" * 60)
    
    test_endpoints()
    
    # Perguntar se quer criar dados de teste
    resposta = input("\nDeseja criar dados de teste? (s/n): ")
    if resposta.lower() == 's':
        create_test_data()
    
    print("\n✅ Teste concluído!")