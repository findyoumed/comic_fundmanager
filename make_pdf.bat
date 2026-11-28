@echo off
setlocal
cd /d "%~dp0"
set "COMIC_EPISODE="
set /p "COMIC_EPISODE=Episode (example: 04-01): "
if not defined COMIC_EPISODE set "COMIC_EPISODE=04-01"

set "PDF_SCRIPT="
for %%f in ("scripts\06_*.py") do set "PDF_SCRIPT=%%~f"
if not defined PDF_SCRIPT (
    echo ERROR: PDF script was not found under scripts\.
    pause
    exit /b 1
)

python "%PDF_SCRIPT%" "%COMIC_EPISODE%" --pdf
if errorlevel 1 (
    echo PDF export failed.
    pause
    exit /b 1
)
pause
