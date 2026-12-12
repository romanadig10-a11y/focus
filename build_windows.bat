@echo off
REM Put this file and focus_guardian.iss next to main.py and run it.
REM Needs: Python 3.11 (numpy 1.24.3 does not work on 3.12+) and Inno Setup 6.
setlocal
cd /d "%~dp0"

if not exist .venv-build (
    py -3.11 -m venv .venv-build
    if errorlevel 1 goto err
)
call .venv-build\Scripts\activate.bat
if errorlevel 1 goto err

python -m pip install --upgrade pip
pip install -r requirements_fixed.txt pyinstaller==6.3.0
if errorlevel 1 goto err

pyinstaller --noconfirm --clean --windowed --icon logo.ico --add-data "logo.png;." --name FocusGuardianPro main.py
if errorlevel 1 goto err

set "ISCC="
for %%V in (7 6) do (
    if not defined ISCC if exist "%ProgramFiles%\Inno Setup %%V\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup %%V\ISCC.exe"
    if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup %%V\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup %%V\ISCC.exe"
    if not defined ISCC if exist "%LOCALAPPDATA%\Programs\Inno Setup %%V\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup %%V\ISCC.exe"
)
if not defined ISCC (
    echo Inno Setup not found. Install it from jrsoftware.org and run again.
    goto err
)
"%ISCC%" focus_guardian.iss
if errorlevel 1 goto err

echo.
echo DONE: installer_out\FocusGuardianPro-Setup-2.0.0.exe
pause
exit /b 0

:err
echo.
echo Build stopped with an error, see messages above.
pause
exit /b 1
