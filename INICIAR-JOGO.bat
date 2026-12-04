@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "node_modules\electron" (
  echo Instalando o Electron pela primeira vez, aguarde...
  call npm install --save-dev electron electron-builder
)
call npm start
