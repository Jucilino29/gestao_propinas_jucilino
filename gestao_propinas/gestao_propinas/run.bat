@echo off
title Sistema de Gestao de Propinas
color 0A
cls

echo ========================================
echo    SISTEMA DE GESTAO DE PROPINAS
echo ========================================
echo.

echo Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    pause
    exit /b 1
)

echo ✅ Python OK
echo.

echo Verificando arquivos...
if exist "app_simple.py" (
    echo ✅ app_simple.py encontrado
    set APP_FILE=app_simple
) else if exist "app.py" (
    echo ✅ app.py encontrado
    set APP_FILE=app
) else (
    echo ❌ Nenhum arquivo de aplicacao encontrado!
    pause
    exit /b 1
)

echo.
echo Iniciando sistema...
echo.
echo ========================================
echo    URL: http://localhost:8000
echo    DOCS: http://localhost:8000/docs
echo    ADMIN: admin / admin123
echo ========================================
echo.

timeout /t 2 /nobreak >nul

echo 🚀 Iniciando servidor...
echo.

python -c "import uvicorn; uvicorn.run('%APP_FILE%:app', host='0.0.0.0', port=8000, log_level='info')"

if errorlevel 1 (
    echo.
    echo ❌ Erro ao iniciar servidor!
    echo.
    echo Soluqoes:
    echo 1. Verifique se a porta 8000 esta livre
    echo 2. Execute: netstat -ano | findstr :8000
    echo 3. Mude a porta em main.py para 8001
    pause
)