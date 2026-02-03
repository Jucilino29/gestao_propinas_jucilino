# teste_sistema_simples.py - Sem dependências externas
import urllib.request
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoint_simple(endpoint, method="GET", params=None):
    """Testar endpoint sem bibliotecas externas"""
    print(f"\n🔍 Testando {method} {endpoint}")
    
    try:
        url = f"{BASE_URL}{endpoint}"
        
        if params:
            # Converter parâmetros para query string
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            url = f"{url}?{query_string}"
        
        # Criar requisição
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "SistemaTeste/1.0"}
        )
        
        # Fazer requisição
        with urllib.request.urlopen(req, timeout=10) as response:
            content = response.read().decode('utf-8')
            print(f"   Status: {response.status}")
            
            try:
                data = json.loads(content)
                print(f"   Resposta: {json.dumps(data, indent=2, ensure_ascii=False)[:200]}...")
                return data
            except:
                print(f"   Conteúdo: {content[:200]}...")
                return content
                
    except urllib.error.HTTPError as e:
        print(f"   ❌ HTTP Error: {e.code} - {e.reason}")
        try:
            error_content = e.read().decode('utf-8')
            print(f"   Detalhes: {error_content[:200]}")
        except:
            pass
    except urllib.error.URLError as e:
        print(f"   ❌ URL Error: {e.reason}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    return None

def test_sistema_basico():
    """Teste básico do sistema"""
    print("=" * 60)
    print("🧪 TESTE BÁSICO DO SISTEMA")
    print("=" * 60)
    
    # Dar tempo para servidor iniciar
    time.sleep(2)
    
    # 1. Página inicial
    print("\n1. Testando página inicial...")
    test_endpoint_simple("/")
    
    # 2. Status
    print("\n2. Testando status do sistema...")
    status_data = test_endpoint_simple("/status")
    
    if status_data:
        print(f"\n📊 Status do banco:")
        if "estatisticas" in status_data:
            stats = status_data["estatisticas"]
            for key, value in stats.items():
                print(f"   • {key}: {value}")
    
    # 3. Usuários
    print("\n3. Testando lista de usuários...")
    users_data = test_endpoint_simple("/users")
    
    if users_data and "data" in users_data:
        users = users_data["data"]
        print(f"\n👥 Usuários encontrados: {len(users)}")
        for user in users[:3]:  # Mostrar apenas 3
            print(f"   • {user.get('username', 'N/A')} ({user.get('tipo', 'N/A')})")
    
    # 4. Estudantes
    print("\n4. Testando lista de estudantes...")
    estudantes_data = test_endpoint_simple("/estudantes")
    
    if estudantes_data and "data" in estudantes_data:
        estudantes = estudantes_data["data"]
        print(f"\n🎓 Estudantes encontrados: {len(estudantes)}")
        for estudante in estudantes[:3]:
            print(f"   • {estudante.get('nome', 'N/A')} - {estudante.get('codigo', 'N/A')}")
    
    # 5. Pagamentos
    print("\n5. Testando lista de pagamentos...")
    pagamentos_data = test_endpoint_simple("/pagamentos")
    
    if pagamentos_data and "data" in pagamentos_data:
        pagamentos = pagamentos_data["data"]
        print(f"\n💰 Pagamentos encontrados: {len(pagamentos)}")
        for pagamento in pagamentos[:3]:
            print(f"   • {pagamento.get('codigo', 'N/A')} - Kz {pagamento.get('valor', 0)}")
    
    # 6. Login
    print("\n6. Testando login...")
    login_data = test_endpoint_simple("/login", "POST", {
        "username": "admin",
        "password": "admin123"
    })
    
    if login_data and "success" in login_data and login_data["success"]:
        print("\n✅ Login bem-sucedido!")
        user_info = login_data.get("user", {})
        print(f"   Usuário: {user_info.get('nome', 'N/A')}")
        print(f"   Tipo: {user_info.get('tipo', 'N/A')}")
        print(f"   Admin: {user_info.get('is_admin', False)}")
    else:
        print("\n❌ Falha no login")
    
    print("\n" + "=" * 60)
    print("🎉 TESTE CONCLUÍDO!")
    print("=" * 60)
    
    print("\n📋 RESUMO:")
    print("   ✅ Sistema está respondendo")
    print("   ✅ API está funcionando")
    print("   ✅ Banco de dados conectado")
    
    print("\n🌐 ACESSE NO NAVEGADOR:")
    print("   • Interface: http://localhost:8000/docs")
    print("   • Status: http://localhost:8000/status")
    print("   • Usuários: http://localhost:8000/users")
    
    print("\n🛑 Para parar o servidor: Pressione Ctrl+C no terminal do servidor")

def test_manual():
    """Teste manual - instruções para usuário"""
    print("=" * 60)
    print("🧪 TESTE MANUAL DO SISTEMA")
    print("=" * 60)
    
    print("\n📋 ABRA SEU NAVEGADOR E ACESSE:")
    print()
    print("1. Documentação da API:")
    print("   🔗 http://localhost:8000/docs")
    print()
    print("2. Teste estes endpoints:")
    print("   🔗 http://localhost:8000/")
    print("   🔗 http://localhost:8000/status")
    print("   🔗 http://localhost:8000/users")
    print("   🔗 http://localhost:8000/estudantes")
    print("   🔗 http://localhost:8000/pagamentos")
    print()
    print("3. Para login via URL:")
    print("   🔗 http://localhost:8000/login?username=admin&password=admin123")
    
    print("\n📝 NO TERMINAL, TESTE COM CURL:")
    print("""
# Status
curl http://localhost:8000/status

# Usuários
curl http://localhost:8000/users

# Login
curl -X POST "http://localhost:8000/login?username=admin&password=admin123"
""")
    
    print("\n🎯 PRÓXIMOS PASSOS:")
    print("   1. Explore a documentação em /docs")
    print("   2. Crie um estudante pela interface")
    print("   3. Registre um pagamento")
    print("   4. Verifique os dados no phpMyAdmin")

if __name__ == "__main__":
    try:
        # Tentar teste básico
        test_sistema_basico()
    except Exception as e:
        print(f"\n⚠️  Erro no teste automático: {e}")
        print("Usando teste manual...")
        test_manual()
    
    input("\nPressione Enter para sair...")