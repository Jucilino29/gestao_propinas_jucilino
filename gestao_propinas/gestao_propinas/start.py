# start.py - CORRIGIDO
import uvicorn
import os
import sys

if __name__ == "__main__":
    print("🚀 SISTEMA DE GESTÃO DE PROPINAS")
    print("=" * 50)
    print("📦 Versão: FastAPI + MySQL")
    print("🌐 URL: http://localhost:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("👤 Admin: admin / admin123")
    print("=" * 50)
    print("\n🛑 Pressione Ctrl+C para parar\n")
    
    # Verificar se o arquivo app.py existe
    if not os.path.exists("app.py"):
        print("❌ ERRO: Arquivo app.py não encontrado!")
        print("\n📁 Arquivos disponíveis:")
        for file in os.listdir("."):
            if file.endswith(".py"):
                print(f"   • {file}")
        
        resposta = input("\nQual arquivo contém a aplicação? (ex: app_simple.py): ").strip()
        if resposta and os.path.exists(resposta):
            module_name = resposta.replace(".py", "")
        else:
            print("❌ Nenhum arquivo válido especificado")
            sys.exit(1)
    else:
        module_name = "app"
    
    try:
        uvicorn.run(
            f"{module_name}:app",
            host="0.0.0.0",
            port=8000,
            reload=False,  # IMPORTANTE: Desativar reload
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\n👋 Servidor encerrado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        input("\nPressione Enter para sair...")