@echo off
setlocal EnableExtensions
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 goto :use_py
where python >nul 2>nul
if errorlevel 1 goto :no_python
python run_yaz.py
goto :finished

:use_py
py -3 run_yaz.py
goto :finished

:no_python
echo No se encontro Python 3.10 o superior.
echo Instala Python desde https://www.python.org/downloads/ y vuelve a abrir este archivo.
echo.
pause
exit /b 1

:finished
if errorlevel 1 (
  echo.
  echo YAZ no pudo iniciar. Revisa el mensaje anterior y vuelve a intentarlo.
  pause
)
endlocal
