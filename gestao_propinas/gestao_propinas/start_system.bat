@echo off
chcp 65001 > nul
title Sistema de Gestão de Propinas
color 0A
cls

echo ========================================
echo    SISTEMA DE GESTÃO DE PROPINAS
echo ========================================
echo.

:check_python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    pause
    exit /b 1
)

echo ✅ Python OK
echo.

:check_file
if not exist "app_simple.py" (
    echo ❌ app_simple.py não encontrado!
    echo.
    echo Criando arquivo básico...
    
    (
    echo from fastapi import FastAPI
    echo.
    echo app = FastAPI^(^)
    echo.
    echo @app.get^("/"^)
    echo def home^(^):
    echo     return {"message": "Sistema online"}
    echo.
    echo if __name__ == "__main__":
    echo     import uvicorn
    echo     uvicorn.run^(app, host="0.0.0.0", port=8000^)
    ) > app_simple.py
    
    echo ✅ app_simple.py criado
)

:start_server
echo.
echo 🚀 Iniciando servidor...
echo.
echo ========================================
echo    URL: http://localhost:8000
echo    DOCS: http://localhost:8000/docs
echo    ADMIN: admin / admin123
echo ========================================
echo.

timeout /t 3 /nobreak > nul
start http://localhost:8000/docs

echo 📋 LOG DO SERVIDOR:
echo ========================================
python app_simple.py

if errorlevel 1 (
    echo.
    echo ❌ Erro ao iniciar servidor!
    echo.
    echo Tentando alternativa...
    python -m uvicorn app_simple:app --host 0.0.0.0 --port 8000
)

pause