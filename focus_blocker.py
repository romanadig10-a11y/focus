"""
focus_blocker.py — недостающие классы для main.py (Focus Guardian Pro):
AppBlocker, SessionManager, UserProfileManager.

Интерфейс повторяет всё, что main.py вызывает у self.blocker (атрибуты и методы).
Блокировка: следим за приложением в ПЕРЕДНЕМ плане (Windows). Если оно не в списке
разрешённых и не в исключениях — выдаём предупреждения, после max_warnings
завершаем процесс. Системные процессы и сам Focus не трогаем никогда.
"""

import ctypes
import json
import os
import sys
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional

import psutil

try:
    from PySide6.QtCore import QObject, Signal
except ImportError:  # для тестов логики без Qt
    class QObject:  # type: ignore
        def __init__(self, parent=None):
            pass

    class _Sig:
        def __init__(self, *a):
            self._slots = []

        def connect(self, f):
            self._slots.append(f)

        def emit(self, *a):
            for f in self._slots:
                f(*a)

    def Signal(*a):  # type: ignore
        return _Sig()


CONFIG_DIR = "config"
EXCEPTIONS_FILE = os.path.join(CONFIG_DIR, "permanent_exceptions.json")
PROFILE_FILE = os.path.join(CONFIG_DIR, "user_profile.json")

# Процессы, которые нельзя завершать ни при каких настройках
PROTECTED = {
    "system", "system idle process", "registry", "smss.exe", "csrss.exe",
    "wininit.exe", "winlogon.exe", "services.exe", "lsass.exe", "svchost.exe",
    "spoolsv.exe", "dwm.exe", "explorer.exe", "taskmgr.exe", "fontdrvhost.exe",
    "sihost.exe", "ctfmon.exe", "searchhost.exe", "startmenuexperiencehost.exe",
    "shellexperiencehost.exe", "applicationframehost.exe", "textinputhost.exe",
}

DEFAULT_ALLOWED = {
    "chrome.exe", "firefox.exe", "msedge.exe", "code.exe", "pycharm64.exe",
    "notepad.exe", "winword.exe", "excel.exe", "powerpnt.exe", "python.exe",
    "pythonw.exe", "kompas3d.exe", "acrobat.exe", "sumatrapdf.exe",
}


def _foreground_pid() -> Optional[int]:
    """PID процесса окна переднего плана (только Windows)."""
    if sys.platform != "win32":
        return None
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return None
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return int(pid.value) or None
    except Exception:
        return None


class AppBlocker(QObject):
    """Блокировщик отвлекающих приложений."""

    warning_issued = Signal(str, int, int)   # имя, номер предупреждения, максимум
    app_blocked = Signal(str, int)           # имя, pid
    block_failed = Signal(str, str)          # имя, причина

    def __init__(self, parent=None, check_interval: float = 2.0,
                 warning_cooldown: float = 10.0):
        super().__init__(parent)
        self.parent = parent
        self.check_interval = check_interval
        self.warning_cooldown = warning_cooldown

        self.is_blocking = False
        self.session_active = False
        self.session_paused = False
        self.max_warnings = 3

        self.allowed_apps = set(DEFAULT_ALLOWED)
        self.blocked_apps: Dict[str, int] = {}   # имя -> число предупреждений
        self.permanent_exceptions = set()
        self.total_warnings = 0
        self.total_blocks = 0
        self.last_block_time = None
        self.block_history: List[dict] = []

        self._last_warn: Dict[str, float] = {}
        self._own_pids = {os.getpid()}
        try:
            self._own_pids.add(psutil.Process().ppid())
        except Exception:
            pass
        self._stop = threading.Event()

        self._load_exceptions()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    # ---------- настройки ----------
    def load_settings(self, allowed_apps: List[str] = None):
        if allowed_apps:
            self.allowed_apps = {a.strip().lower() for a in allowed_apps if a.strip()}

    def _load_exceptions(self):
        try:
            with open(EXCEPTIONS_FILE, encoding="utf-8") as f:
                self.permanent_exceptions = {str(x).lower() for x in json.load(f)}
        except (OSError, ValueError):
            self.permanent_exceptions = set()

    def save_exceptions(self):
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(EXCEPTIONS_FILE, "w", encoding="utf-8") as f:
                json.dump(sorted(self.permanent_exceptions), f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def add_permanent_exception(self, process_name: str) -> bool:
        name = process_name.strip().lower()
        if not name or name in self.permanent_exceptions:
            return False
        self.permanent_exceptions.add(name)
        self.save_exceptions()
        return True

    def reset_blocked_apps(self):
        self.blocked_apps.clear()
        self._last_warn.clear()

    def stop(self):
        self._stop.set()

    # ---------- проверки ----------
    def is_protected(self, name: str, pid: int) -> bool:
        low = (name or "").lower()
        if low in PROTECTED or pid in self._own_pids or pid <= 4:
            return True
        try:
            exe = (psutil.Process(pid).exe() or "").lower()
            win = os.environ.get("SystemRoot", r"c:\windows").lower()
            if exe.startswith(win):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return True  # не можем проверить — не трогаем
        return False

    def is_allowed(self, name: str) -> bool:
        low = (name or "").lower()
        return low in self.allowed_apps or low in self.permanent_exceptions

    def _loop(self):
        while not self._stop.wait(self.check_interval):
            if self.is_blocking and self.session_active and not self.session_paused:
                try:
                    self.check_foreground()
                except Exception:
                    pass

    def check_foreground(self, pid: Optional[int] = None):
        pid = pid or _foreground_pid()
        if not pid:
            return
        try:
            name = psutil.Process(pid).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return
        self.check_process(name, pid)

    def check_process(self, name: str, pid: int):
        """Одна проверка: предупреждение или блокировка отвлекающего приложения."""
        low = name.lower()
        if self.is_allowed(low) or self.is_protected(low, pid):
            return
        now = time.time()
        if now - self._last_warn.get(low, 0) < self.warning_cooldown:
            return
        self._last_warn[low] = now
        count = self.blocked_apps.get(low, 0) + 1
        self.blocked_apps[low] = count
        if count >= self.max_warnings:
            self.block_process(low, pid, count)
        else:
            self.total_warnings += 1
            self.block_history.append({"type": "warning", "app": low,
                                       "count": count, "time": datetime.now()})
            self.warning_issued.emit(low, count, self.max_warnings)

    def block_process(self, name: str, pid: int, warnings: int = 0) -> bool:
        """Завершает процесс (сначала terminate, затем kill)."""
        if self.is_protected(name, pid):
            self.block_failed.emit(name, "защищённый процесс")
            return False
        try:
            proc = psutil.Process(pid)
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except psutil.TimeoutExpired:
                proc.kill()
        except psutil.NoSuchProcess:
            pass
        except psutil.AccessDenied:
            self.block_failed.emit(name, "нет прав (запустите от администратора)")
            return False
        self.total_blocks += 1
        self.last_block_time = datetime.now()
        self.blocked_apps[name.lower()] = self.max_warnings
        self.block_history.append({"type": "block", "app": name.lower(), "time": datetime.now()})
        self.app_blocked.emit(name.lower(), pid)
        return True

    # ---------- данные для таблицы процессов ----------
    def get_process_list(self) -> List[Dict]:
        result = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
            try:
                i = p.info
                name = i["name"] or "unknown"
                low = name.lower()
                w = self.blocked_apps.get(low, 0)
                result.append({
                    "name": name, "pid": i["pid"],
                    "cpu_percent": i["cpu_percent"] or 0.0,
                    "memory_percent": i["memory_percent"] or 0.0,
                    "status": i["status"],
                    "warnings": w,
                    "blocked": w >= self.max_warnings,
                    "exception": low in self.permanent_exceptions,
                    "allowed": self.is_allowed(low),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return result

    def get_statistics(self) -> Dict:
        return {
            "total_warnings": self.total_warnings,
            "total_blocks": self.total_blocks,
            "last_block_time": self.last_block_time,
            "blocked_apps_count": sum(1 for w in self.blocked_apps.values() if w >= self.max_warnings),
            "recent_blocks": self.block_history[-10:],
        }


class SessionManager(QObject):
    """Учёт сессий фокуса (окно сейчас хранит текущую сессию само в current_session)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.history: List[dict] = []

    def record(self, session: dict):
        if session:
            self.history.append(dict(session))

    def total_minutes(self) -> int:
        return sum(int(s.get("duration", 0)) for s in self.history)


class UserProfileManager(QObject):
    """Профиль пользователя в config/user_profile.json."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.profile = {"name": "", "daily_goal": 120}
        self.load()

    def load(self):
        try:
            with open(PROFILE_FILE, encoding="utf-8") as f:
                self.profile.update(json.load(f))
        except (OSError, ValueError):
            pass

    def save(self):
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(PROFILE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.profile, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def get(self, key, default=None):
        return self.profile.get(key, default)

    def set(self, key, value):
        self.profile[key] = value
        self.save()
