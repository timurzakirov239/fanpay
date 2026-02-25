@echo off
chcp 65001 >nul
echo =======================================
echo    FunPay AI Seller - Запуск проекта
echo =======================================
echo.

:: 1. Проверка Docker
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ОШИБКА] Docker не запущен! Запустите Docker Desktop и попробуйте снова.
    pause
    exit /b 1
)

:: 2. Запуск PostgreSQL
echo [1/4] Запуск PostgreSQL...
docker-compose up -d
if %errorlevel% neq 0 (
    echo [ОШИБКА] Не удалось запустить Docker контейнеры.
    pause
    exit /b 1
)
echo [OK] PostgreSQL запущен.
echo.

:: 3. Настройка .env
if not exist backend\.env (
    echo [2/4] Создание .env из .env.example...
    copy .env.example backend\.env >nul
    echo [OK] .env создан. Отредактируйте backend\.env при необходимости.
) else (
    echo [2/4] .env уже существует, пропускаем.
)
echo.

:: 4. Запуск Backend
echo [3/4] Запуск Backend (http://localhost:8000)...
cd backend
pip install -e "." >nul 2>&1
alembic upgrade head >nul 2>&1
start "FunPay Backend" cmd /k "uvicorn app.main:app --reload"
cd ..
echo [OK] Backend запущен в отдельном окне.
echo.

:: 5. Запуск Frontend
echo [4/4] Запуск Frontend (http://localhost:3000)...
cd frontend
if not exist node_modules (
    echo      Установка зависимостей npm...
    call npm install >nul 2>&1
)
start "FunPay Frontend" cmd /k "npm run dev"
cd ..
echo [OK] Frontend запущен в отдельном окне.
echo.

echo =======================================
echo    Все сервисы запущены!
echo =======================================
echo.
echo    Backend:  http://localhost:8000
echo    Swagger:  http://localhost:8000/docs
echo    Frontend: http://localhost:3000
echo.
echo    Закройте это окно или нажмите любую клавишу.
pause >nul
