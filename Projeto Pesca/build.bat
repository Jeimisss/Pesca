@echo off
title Compilador do Bot para EXE
echo Iniciando o processo de compilacao...
echo.

:: Ativa o ambiente virtual para pegar as bibliotecas exatas que estao funcionando
call venv312\Scripts\activate.bat

echo 1. Verificando o PyInstaller...
pip install pyinstaller Pillow

echo.
echo 2. Transformando em executavel...
:: --noconfirm = sobrescreve builds anteriores sem perguntar
:: --onedir = cria uma pasta com os arquivos (melhor performance e menos chance de ser barrado por Antivirus do que --onefile)
:: --windowed = esconde a tela preta do prompt (CMD) atras da interface
:: --collect-all customtkinter = garante que os temas visuais azuis/escuros sejam empacotados
:: --name = o nome do arquivo final
pyinstaller --noconfirm --onedir --windowed --collect-all customtkinter --name "WoWFishingBot" main.py

echo.
echo ========================================================
echo SUCESSO! O programa foi compilado.
echo ========================================================
echo.
echo 1. Abra a nova pasta chamada "dist" que acabou de aparecer.
echo 2. La dentro existe uma pasta chamada "WoWFishingBot".
echo 3. O arquivo "WoWFishingBot.exe" esta la dentro!
echo.
echo Para passar para outras pessoas, basta compactar (zipar) a pasta "WoWFishingBot" inteira e enviar. Eles so precisarao clicar no EXE para abrir, sem instalar nenhum Python!
echo.
pause
