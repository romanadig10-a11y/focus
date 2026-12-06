@echo off
chcp 65001 >nul
REM Положите этот файл и focus_guardian.iss рядом с main.py и запустите.
REM Нужны: Python 3.11 (numpy 1.24.3 не работает на 3.12+) и Inno Setup 6.
setlocal
cd /d "%~dp0"

if not exist .venv-build (
    py -3.11 -m venv .venv-build || goto :err
)
call .venv-build\Scripts\activate || goto :err
python -m pip install --upgrade pip
pip install -r requirements_fixed.txt pyinstaller==6.3.0 || goto :err

pyinstaller --noconfirm --clean --windowed --name FocusGuardianPro main.py || goto :err

set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist %ISCC% (
    echo Inno Setup 6 не найден. Установите его с jrsoftware.org и запустите скрипт снова.
    goto :err
)
%ISCC% focus_guardian.iss || goto :err

echo.
echo Готово: installer_out\FocusGuardianPro-Setup-2.0.0.exe
exit /b 0

:err
echo.
echo Сборка остановилась с ошибкой, см. сообщения выше.
exit /b 1
