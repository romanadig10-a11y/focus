# Сборка установщика для Windows

1. Поставьте Python 3.11 (не 3.12+) и Inno Setup 6.
2. Скопируйте в одну папку: `main.py`, `focus_blocker.py`, `requirements_fixed.txt`, `build_windows.bat`, `focus_guardian.iss`.
3. Запустите `build_windows.bat`. Результат: `installer_out\FocusGuardianPro-Setup-2.0.0.exe`.
4. Проверьте установщик на чистом Windows (виртуальная машина): установка, запуск, сессия, блокировка, удаление.
5. Выложите `.exe` в GitHub Releases и создайте релиз в https://github.com/romanadig10-a11y/focus/releases и приложите файл с тем же именем: кнопка на сайте уже ведёт туда.

Версия задаётся в двух местах: `SystemConstants.VERSION` в `main.py` и `AppVersion` в `.iss`.
Установка идёт в профиль пользователя (без прав администратора), потому что приложение пишет `config\` и логи рядом с exe.
