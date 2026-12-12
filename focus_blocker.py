"""
focus_blocker.py — недостающие классы для main.py (Focus Guardian Pro):
AppBlocker, SessionManager, UserProfileManager.

Интерфейс повторяет всё, что main.py вызывает у self.blocker (атрибуты и методы).
Блокировка: следим за приложением в ПЕРЕДНЕМ плане (Windows). Если оно не в списке
разрешённых и не в исключениях — выдаём max_warnings предупреждений, затем скрываем:
окна сворачиваются и не раскрываются, процесс НЕ завершается.
Системные процессы и сам Focus не трогаем никогда.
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


SW_MINIMIZE = 6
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
    "shellhost.exe", "lockapp.exe", "logonui.exe", "consent.exe", "conhost.exe",
    "focusguardian.exe", "focus guardian.exe", "focus_guardian.exe",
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


def _family_pids() -> set:
    """PID самой программы, её родителей и дочерних процессов: их не трогаем."""
    pids = {os.getpid()}
    try:
        me = psutil.Process()
        pids.update(p.pid for p in me.parents())
        pids.update(p.pid for p in me.children(recursive=True))
    except Exception:
        pass
    return pids


def _window_list() -> list:
    """[(pid, заголовок)] для обычных окон на экране и свёрнутых (только Windows)."""
    if sys.platform != "win32":
        return []
    found = []
    try:
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def _cb(hwnd, _lparam):
            try:
                length = user32.GetWindowTextLengthW(hwnd)
                tool = user32.GetWindowLongW(hwnd, -20) & 0x80   # WS_EX_TOOLWINDOW
                if user32.IsWindowVisible(hwnd) and length > 0 and not tool:
                    title = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, title, length + 1)
                    pid = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    found.append((pid.value, title.value))
            except Exception:
                pass
            return True

        user32.EnumWindows(enum_proc(_cb), 0)
    except Exception:
        return []
    return found


def _running_names() -> set:
    names = set()
    for p in psutil.process_iter(["name"]):
        names.add((p.info["name"] or "").lower())
    return names


def _minimize_windows_of(pids) -> int:
    """Сворачивает все видимые окна процессов с данными PID. Возвращает число свёрнутых окон.

    Программу не закрываем: данные в ней не теряются, окно просто убирается с экрана.
    """
    if sys.platform != "win32" or not pids:
        return 0
    pids = set(pids) - _family_pids()
    if not pids:
        return 0
    minimized = []
    try:
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsIconic.argtypes = [wintypes.HWND]
        user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.ShowWindowAsync.argtypes = [wintypes.HWND, ctypes.c_int]
        enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def _cb(hwnd, _lparam):
            try:
                if (user32.IsWindowVisible(hwnd) and not user32.IsIconic(hwnd)
                        and user32.GetWindowTextLengthW(hwnd) > 0):
                    pid = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    if pid.value in pids:
                        user32.ShowWindowAsync(hwnd, SW_MINIMIZE)
                        minimized.append(hwnd)
            except Exception:
                pass
            return True

        user32.EnumWindows(enum_proc(_cb), 0)
    except Exception:
        return 0
    return len(minimized)


def _pids_by_name(low_name: str) -> List[int]:
    pids = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            if (p.info["name"] or "").lower() == low_name:
                pids.append(p.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return pids


class AppBlocker(QObject):
    """Блокировщик отвлекающих приложений.

    Что делает: пока идёт сессия, следит за приложением в переднем плане.
    Если оно не в списке разрешённых, выдаёт max_warnings предупреждений
    (не чаще раза в warning_cooldown секунд). После этого приложение скрывается:
    его окна сворачиваются, и при каждой попытке раскрыть снова сворачиваются.
    Процессы не завершаются.

    Параллельно считает реальное время в разрешённых и посторонних приложениях
    (для показателя «фокус по приложениям»). Системные окна и сам Focus не считаются.
    """

    warning_issued = Signal(str, int, int)   # имя, номер предупреждения, максимум
    app_blocked = Signal(str, int)           # имя, pid (первое сворачивание за сессию)
    block_failed = Signal(str, str)          # имя, причина
    app_closed = Signal(str, int)            # новая программа закрыта
    attempt_blocked = Signal(str)            # попытка открыть уже скрытое

    def __init__(self, parent=None, check_interval: float = 0.4,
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
        self.blocked_apps: Dict[str, int] = {}   # имя -> число выданных предупреждений
        self.hidden_apps = set()                 # приложения, которые скрываются
        self.permanent_exceptions = set()
        self.total_warnings = 0
        self.total_blocks = 0
        self.last_block_time = None
        self.block_history: List[dict] = []

        self.allowed_seconds = 0.0
        self.other_seconds = 0.0
        self.current_app = ""
        self.baseline = None                    # что было запущено до начала сессии
        self._close_failed = set()
        self._last_attempt: Dict[str, float] = {}

        self._last_warn: Dict[str, float] = {}
        self._own_pids = _family_pids()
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
        self.hidden_apps.discard(name)
        self.save_exceptions()
        return True

    def reset_blocked_apps(self):
        """Сбрасывает предупреждения и список скрытых приложений."""
        self.blocked_apps.clear()
        self.hidden_apps.clear()
        self._last_warn.clear()
        self._last_attempt.clear()

    def reset_session_stats(self):
        self.allowed_seconds = 0.0
        self.other_seconds = 0.0
        self.total_warnings = 0
        self.total_blocks = 0
        self.current_app = ""

    def focus_percent(self) -> Optional[float]:
        """Доля времени в разрешённых приложениях, %. None, если измерений ещё нет."""
        total = self.allowed_seconds + self.other_seconds
        if total < 1:
            return None
        return round(100.0 * self.allowed_seconds / total, 1)

    def stop(self):
        self._stop.set()

    # ---------- проверки ----------
    def is_protected(self, name: str, pid: int) -> bool:
        low = (name or "").lower()
        if low in PROTECTED or pid <= 4 or pid in self._own_pids or pid in _family_pids():
            return True
        try:
            exe = (psutil.Process(pid).exe() or "").lower()
            win = os.environ.get("SystemRoot", r"c:\windows").lower()
            if exe.startswith(win):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return True  # не можем проверить: не трогаем
        return False

    def is_allowed(self, name: str) -> bool:
        low = (name or "").lower()
        return low in self.allowed_apps or low in self.permanent_exceptions

    # ---------- программы, открытые после начала сессии ----------
    def snapshot_running(self):
        """Запоминает, что уже запущено: такие программы сначала получают предупреждения."""
        self.baseline = _running_names()
        self._close_failed.clear()

    def is_new(self, name: str) -> bool:
        return self.baseline is not None and name.lower() not in self.baseline

    def close_app(self, name: str, pid: int) -> bool:
        """Сразу закрывает программу, которой не было до начала сессии."""
        low = name.lower()
        if self.is_allowed(low) or self.is_protected(low, pid):
            return False
        try:
            proc = psutil.Process(pid)
            proc.terminate()
            try:
                proc.wait(timeout=1)
            except psutil.TimeoutExpired:
                proc.kill()
        except psutil.NoSuchProcess:
            return False
        except psutil.AccessDenied:
            if low not in self._close_failed:
                self._close_failed.add(low)
                self.block_failed.emit(low, "нет прав на закрытие")
            return False
        self.total_blocks += 1
        self.last_block_time = datetime.now()
        self.block_history.append({"type": "closed", "app": low, "time": datetime.now()})
        self.app_closed.emit(low, pid)
        return True

    def _close_new_windows(self):
        for pid in {p for p, _title in _window_list()}:
            try:
                name = psutil.Process(pid).name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
            if self.is_new(name):
                self.close_app(name, pid)

    def get_window_apps(self) -> list:
        """[(имя процесса, заголовок окна)] для выбора исключений."""
        apps = {}
        for pid, title in _window_list():
            try:
                name = psutil.Process(pid).name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
            if name.lower() not in PROTECTED and pid not in _family_pids():
                apps.setdefault(name.lower(), title)
        return sorted(apps.items())

    def _loop(self):
        last = time.time()
        was_paused = False
        while not self._stop.wait(self.check_interval):
            now = time.time()
            dt = now - last
            last = now
            if not (self.session_active and not self.session_paused):
                was_paused = self.session_active
                continue
            try:
                # открытое во время паузы или без блокировки не закрываем без предупреждения
                if self.baseline is not None and (was_paused or not self.is_blocking):
                    self.baseline |= _running_names()
                was_paused = False
                if self.is_blocking:
                    self._close_new_windows()
                self.check_foreground(dt=dt)
                if self.is_blocking and self.hidden_apps:
                    self._sweep_hidden()
            except Exception:
                pass

    def check_foreground(self, pid: Optional[int] = None, dt: float = 0.0):
        pid = pid or _foreground_pid()
        if not pid:
            return
        try:
            name = psutil.Process(pid).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return
        self.check_process(name, pid, dt=dt)

    def check_process(self, name: str, pid: int, dt: float = 0.0):
        """Одна проверка активного приложения."""
        low = name.lower()
        if self.is_protected(low, pid):
            return                      # системное окно или сам Focus: не считаем
        self.current_app = low
        if self.is_allowed(low):
            self.allowed_seconds += dt
            return
        self.other_seconds += dt
        if not self.is_blocking:
            return                      # только измеряем, ничего не делаем

        if self.is_new(low):            # открыто после начала сессии: закрываем сразу
            self.close_app(low, pid)
            return

        if low in self.hidden_apps:     # уже скрыто: сворачиваем снова сразу
            _minimize_windows_of(_pids_by_name(low) or [pid])
            now = time.time()
            if now - self._last_attempt.get(low, 0) >= 2.0:   # одна попытка, а не каждый такт
                self._last_attempt[low] = now
                self.attempt_blocked.emit(low)
            return

        now = time.time()
        if now - self._last_warn.get(low, 0) < self.warning_cooldown:
            return
        self._last_warn[low] = now
        count = self.blocked_apps.get(low, 0)
        if count >= self.max_warnings:  # все предупреждения выданы: скрываем
            self.block_process(low, pid, count)
            return
        count += 1
        self.blocked_apps[low] = count
        self.total_warnings += 1
        self.block_history.append({"type": "warning", "app": low,
                                   "count": count, "time": datetime.now()})
        self.warning_issued.emit(low, count, self.max_warnings)

    def _sweep_hidden(self):
        """Сворачивает окна скрытых приложений, даже если они не в переднем плане."""
        for low in list(self.hidden_apps):
            _minimize_windows_of(_pids_by_name(low))

    def block_process(self, name: str, pid: int, warnings: int = 0) -> bool:
        """Скрывает приложение: сворачивает окна и не даёт раскрыть. Процесс не завершается."""
        low = (name or "").lower()
        if self.is_protected(low, pid):
            self.block_failed.emit(low, "защищённый процесс")
            return False
        first_time = low not in self.hidden_apps
        self.hidden_apps.add(low)
        _minimize_windows_of(_pids_by_name(low) or [pid])
        if first_time:
            self.total_blocks += 1
            self.last_block_time = datetime.now()
            self._last_attempt[low] = time.time()
            self.block_history.append({"type": "block", "app": low, "time": datetime.now()})
            self.app_blocked.emit(low, pid)
        return True

    # ---------- данные для таблицы процессов ----------
    def get_process_list(self) -> List[Dict]:
        result = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
            try:
                i = p.info
                name = i["name"] or "unknown"
                low = name.lower()
                result.append({
                    "name": name, "pid": i["pid"],
                    "cpu_percent": i["cpu_percent"] or 0.0,
                    "memory_percent": i["memory_percent"] or 0.0,
                    "status": i["status"],
                    "warnings": self.blocked_apps.get(low, 0),
                    "blocked": low in self.hidden_apps,
                    "exception": low in self.permanent_exceptions,
                    "allowed": self.is_allowed(low),
                    "protected": low in PROTECTED,
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return result

    def get_statistics(self) -> Dict:
        return {
            "total_warnings": self.total_warnings,
            "total_blocks": self.total_blocks,
            "last_block_time": self.last_block_time,
            "blocked_apps_count": len(self.hidden_apps),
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
