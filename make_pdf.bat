@echo off
setlocal
cd /d "%~dp0"
set "COMIC_EPISODE="
set /p "COMIC_EPISODE=Episode (example: 05-01): "
if not defined COMIC_EPISODE set "COMIC_EPISODE=05-01"
python scripts\06_인쇄용_PDF_만들기.py "%COMIC_EPISODE%" --pdf
pause
