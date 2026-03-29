@echo off
echo ===================================================
echo [Babye] Silicon Lifeform Incubator - Full Stack
echo ===================================================
echo.

echo [0/3] Compiling the UI Sandbox...
cd frontend
if not exist node_modules (
    echo Installing React dependencies...
    npm install
)
echo Building updated UI...
call npm run build
cd ..
echo.

echo [1/3] Starting God's Eye Backend (Port 8124)...
start "Babye Backend" cmd /k "uvicorn main:app --port 8124"

echo [2/3] Spawning Genesis Organism...
timeout /t 3 /nobreak >nul
start "Babye Genesis" cmd /k "python daemon.py"

echo.
echo ===================================================
echo The incubator is alive.
echo Open http://127.0.0.1:8124 in your browser.
echo You can run python daemon.py anytime to add cells.
echo ===================================================
pause
