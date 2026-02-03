# check_and_run.py
import socket
import subprocess
import sys
import time
import os

def check_server(port=8000):
    """Verificar se servidor está rodando"""
    print(f"🔍 Verificando servidor na porta {port}...")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        
        if result == 0:
            print(f"✅ Servidor está rodando na porta {port}")
            return True
        else:
            print(f"❌ Servidor NÃO está rodando na porta {port}")
            return False
    except:
        print(f"❌ Erro ao verificar porta {port}")
        return False

def start_server():
    """Iniciar servidor"""
    print("\n🚀 Iniciando servidor...")
    
    # Verificar se app_simple.py existe
    if not os.path.exists("app_simple.py"):
        print("❌ app_simple.py não encontrado!")
        print("📁 Arquivos disponíveis:")
        for f in os.listdir("."):
            if f.endswith(".py"):
                print(f"   • {f}")
        return False
    
    print("=" * 60)
    print("   SISTEMA DE GESTÃO DE PROPINAS")
    print("=" * 60)
    print("📦 Iniciando API FastAPI...")
    
    try:
        # Usar subprocess para rodar em segundo plano
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app_simple:app", 
             "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Dar tempo para iniciar
        print("⏳ Aguardando inicialização...")
        time.sleep(5)
        
        # Verificar se iniciou
        if check_server():
            print("\n✅ Servidor iniciado com sucesso!")
            print("🌐 URLs disponíveis:")
            print("   • http://localhost:8000/")
            print("   • http://localhost:8000/docs")
            print("   • http://localhost:8000/status")
            
            # Tentar abrir navegador
            try:
                import webbrowser
                webbrowser.open("http://localhost:8000/docs")
            except:
                pass
            
            # Mostrar primeiras linhas de output
            print("\n📋 Log do servidor (aguarde mais mensagens):")
            try:
                for _ in range(3):  # Ler algumas linhas
                    line = process.stdout.readline()
                    if line:
                        print(f"   {line.strip()}")
            except:
                pass
            
            return process
        else:
            print("❌ Servidor não iniciou corretamente")
            process.terminate()
            return None
            
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        return None

def test_connection():
    """Testar conexão com servidor"""
    print("\n🧪 Testando conexão...")
    time.sleep(2)
    
    if check_server():
        print("\n✅ Conexão estabelecida!")
        
        # Testar endpoint básico
        try:
            import urllib.request
            import json
            
            req = urllib.request.Request("http://localhost:8000/")
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                print(f"📄 Resposta da API: {data.get('message', 'OK')}")
                
            # Testar status
            req = urllib.request.Request("http://localhost:8000/status")
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode('utf-8'))
                print(f"📊 Status: {data.get('status', 'N/A')}")
                
        except Exception as e:
            print(f"⚠️  Erro no teste: {e}")
    else:
        print("❌ Não foi possível conectar ao servidor")

def main():
    """Função principal"""
    print("=" * 60)
    print("   VERIFICADOR E INICIADOR DO SISTEMA")
    print("=" * 60)
    
    # Verificar se já está rodando
    if check_server():
        print("\n📋 O servidor JÁ está rodando!")
        test_connection()
    else:
        print("\n📋 Servidor não está rodando. Iniciando...")
        process = start_server()
        
        if process:
            print("\n🔄 Servidor em execução...")
            print("🛑 Para parar: Pressione Ctrl+C neste terminal")
            
            try:
                # Manter script rodando e mostrar logs
                while True:
                    line = process.stdout.readline()
                    if line:
                        print(f"   {line.strip()}")
                    time.sleep(0.1)
            except KeyboardInterrupt:
                print("\n\n👋 Encerrando servidor...")
                process.terminate()
                process.wait()
                print("✅ Servidor encerrado")
        else:
            print("\n❌ Falha ao iniciar servidor")
            print("\n🔧 Soluções:")
            print("   1. Execute manualmente: python app_simple.py")
            print("   2. Verifique erros no arquivo app_simple.py")
            print("   3. Use: python -m uvicorn app_simple:app --port 8001")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Programa encerrado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
    finally:
        input("\nPressione Enter para sair...")