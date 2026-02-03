# main.py - Ponto de entrada principal
import uvicorn
from app_simple import app  # Importar a aplicação

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 SISTEMA DE GESTÃO DE PROPINAS")
    print("=" * 60)
    print("📋 INFORMACOES DO SISTEMA:")
    print(f"   • Porta: 8000")
    print(f"   • Host: 0.0.0.0")
    print(f"   • URL: http://localhost:8000")
    print(f"   • Docs: http://localhost:8000/docs")
    print(f"   • Admin: admin / admin123")
    print("=" * 60)
    print("\n📊 ENDPOINTS DISPONIVEIS:")
    print("   GET  /              - Pagina inicial")
    print("   GET  /status        - Status do sistema")
    print("   GET  /users         - Listar usuarios")
    print("   GET  /estudantes    - Listar estudantes")
    print("   GET  /pagamentos    - Listar pagamentos")
    print("   POST /login         - Login (admin/admin123)")
    print("   POST /estudantes    - Criar estudante")
    print("   POST /pagamentos    - Registrar pagamento")
    print("=" * 60)
    print("\n🛑 Pressione CTRL+C para parar o servidor\n")
    
    # Iniciar servidor SEM reload
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )