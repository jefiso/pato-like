@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "node_modules\electron-builder" (
  echo Instalando as ferramentas pela primeira vez, aguarde...
  call npm install --save-dev electron electron-builder
)
echo Gerando o .exe portatil...
call npm run dist:portable
if exist dist start "" dist
echo.
echo Pronto! O arquivo Rougue-Pato-...-portable.exe esta na pasta dist.
pause
