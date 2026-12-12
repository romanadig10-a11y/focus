"""Версия 8: группы приложений, замок сессии, синхронизация настроек, простой вид, удаление, логотип."""
import os, subprocess, sys

import psutil
from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QFrame, QGroupBox, QMessageBox, QPushButton,
                               QTabWidget, QToolBar)

import focus_blocker as fb

GROUPS = {
    "game": {"steam.exe", "steamwebhelper.exe", "epicgameslauncher.exe", "battle.net.exe", "riotclientservices.exe",
             "robloxplayerbeta.exe", "minecraft.exe", "minecraftlauncher.exe", "cs2.exe", "dota2.exe", "gta5.exe",
             "valorant.exe", "fortniteclient-win64-shipping.exe", "genshinimpact.exe", "worldoftanks.exe"},
    "fun": {"telegram.exe", "discord.exe", "whatsapp.exe", "vk.exe", "spotify.exe", "яндекс музыка.exe",
            "vlc.exe", "potplayermini64.exe", "tiktok.exe", "itunes.exe", "aimp.exe"},
    "browser": {"chrome.exe", "firefox.exe", "msedge.exe", "browser.exe", "opera.exe", "brave.exe"},
    "dev": {"code.exe", "pycharm64.exe", "idea64.exe", "devenv.exe", "python.exe", "pythonw.exe", "cmd.exe",
            "powershell.exe", "windowsterminal.exe", "notepad.exe", "notepad++.exe", "arduino ide.exe"},
}
GAME_DIRS = ("\\steamapps\\", "\\epic games\\", "\\riot games\\", "\\xboxgames\\", "\\roblox\\", "\\games\\")
BAD_SITES = ("youtube", "rutube", "tiktok", "twitch", "instagram", "facebook", "вконтакте", "| vk",
             "одноклассники", "netflix", "кинопоиск", "spotify", "яндекс музыка", "дзен", "смотреть онлайн",
             "онлайн игр", "игры онлайн", "яндекс игры")


def group_of(name, pid=None):
    low = (name or "").lower()
    for group, names in GROUPS.items():
        if low in names:
            return group
    if pid:
        try:
            if any(d in psutil.Process(pid).exe().lower() for d in GAME_DIRS):
                return "game"
        except (psutil.Error, OSError):
            pass
    return "other"


class GroupBlocker(fb.AppBlocker):
    def is_allowed(self, name):
        group = group_of(name)
        if group in ("game", "fun"):
            return False              # даже если записано в исключения
        return group in ("browser", "dev") or super().is_allowed(name)

    def check_process(self, name, pid, dt=0.0):
        low = name.lower()
        if self.is_protected(low, pid):
            return
        group = group_of(low, pid)
        if group == "game":
            self.other_seconds += dt
            if self.is_blocking and not self.close_new(low, pid):
                self.block_process(low, pid)
            return
        if group == "browser" and self.is_blocking:
            title = next((t for p, t in fb._window_list() if p == pid), "").lower()
            if any(word in title for word in BAD_SITES):
                self.other_seconds += dt
                fb._minimize_windows_of([pid])
                self.attempt_blocked.emit(low)
                return
        super().check_process(name, pid, dt)

    def close_new(self, low, pid):
        return self.is_new(low) and self.close_app(low, pid)


def asset(name):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), name)


def upgrade(Base, main_module):
    main_module.AppBlocker = GroupBlocker

    class FocusV8(Base):
        def __init__(self):
            super().__init__()
            self.setWindowIcon(QIcon(asset("logo.png")))
            self.simplify()
            self.load_saved()
            self.add_uninstall_button()

        # ---------- настройки ----------
        def pairs(self):
            return (("session_duration", self.settings_session_duration, self.session_duration_spin),
                    ("break_duration", self.settings_break_duration, self.break_duration_spin),
                    ("max_warnings", self.settings_max_warnings, self.max_warnings_spin))

        def show_duration(self):
            if not self.session_active:
                text = f"{self.session_duration_spin.value():02d}:00"
                self.session_timer_label.setText(text)
                self.session_timer_display.setText(text)

        def load_saved(self):
            for key, settings, page in self.pairs():
                value = self.config.get_user_setting(key)
                if value:
                    settings.setValue(int(value))
                    page.setValue(int(value))
            goal = self.config.get_user_setting("daily_goal")
            if goal:
                self.settings_daily_goal.setValue(int(goal))
            self.session_duration_spin.valueChanged.connect(lambda _: self.show_duration())
            self.show_duration()

        def locked(self):
            if self.session_active:
                QMessageBox.information(self, "Сессия идёт", "Изменения недоступны до конца таймера.")
            return self.session_active

        def save_settings(self):
            if self.locked():
                return
            super().save_settings()
            for _key, settings, page in self.pairs():
                page.setValue(settings.value())
            self.show_duration()

        def apply_session_settings(self):
            if self.locked():
                return
            for _key, settings, page in self.pairs():
                settings.setValue(page.value())
                self.config.set_user_setting(_key, page.value())
            self.show_duration()
            self.add_event("Настройки сессии сохранены")

        def reset_settings(self):
            if not self.locked():
                super().reset_settings()

        # ---------- замок ----------
        def start_session(self):
            if not self.session_active:
                if QMessageBox.question(
                        self, "Начать сессию?",
                        "До конца таймера нельзя остановить сессию, поставить паузу, "
                        "закрыть программу или изменить настройки. Начать?") != QMessageBox.Yes:
                    return
                self.btn_toggle_blocking.setChecked(True)
                self.toggle_blocking()
            super().start_session()
            self.set_lock(self.session_active)

        def set_lock(self, on):
            for w in (self.btn_pause_session, self.btn_stop_session, self.btn_toggle_blocking,
                      self.toolbar_pause_btn, self.toolbar_stop_btn, self.toolbar_block_btn,
                      self.session_duration_spin, self.max_warnings_spin, self.settings_tabs):
                if w is not None:
                    w.setEnabled(not on)

        def stop_session(self):
            if self.session_active and self.session_time_remaining > 0:
                self.locked()
                return
            super().stop_session()
            self.set_lock(False)
            self.btn_pause_session.setEnabled(False)
            self.btn_stop_session.setEnabled(False)
            self.show_duration()

        def pause_session(self):
            if not self.locked():
                super().pause_session()

        def toggle_blocking(self):
            if self.session_active:
                self.btn_toggle_blocking.setChecked(True)
                self.locked()
                return
            super().toggle_blocking()

        def add_exception_from_table(self, name):
            if not self.locked():
                super().add_exception_from_table(name)

        def add_exception_manually(self):
            if not self.locked():
                super().add_exception_manually()
                self.drop_forbidden()

        def add_exceptions_from_running(self):
            if not self.locked():
                super().add_exceptions_from_running()
                self.drop_forbidden()

        def remove_exception(self):
            if not self.locked():
                super().remove_exception()

        def drop_forbidden(self):
            bad = {n for n in self.blocker.permanent_exceptions if group_of(n) in ("game", "fun")}
            if bad:
                self.blocker.permanent_exceptions -= bad
                self.blocker.save_exceptions()
                self.load_exceptions_to_list()
                QMessageBox.warning(self, "Нельзя", "Игры и развлечения не добавляются: " + ", ".join(bad))

        def closeEvent(self, event):
            if self.locked():
                event.ignore()
            else:
                super().closeEvent(event)

        # ---------- простой вид ----------
        def simplify(self):
            for bar in self.findChildren(QToolBar):
                bar.hide()
            self.menuBar().hide()
            left = self.findChild(QFrame, "left_panel")
            for box in left.findChildren(QGroupBox) if left else []:
                if box.title() not in ("НАВИГАЦИЯ", "БЫСТРЫЕ ДЕЙСТВИЯ"):
                    box.hide()
            for page, button in self.nav_buttons.items():
                if page not in ("dashboard", "sessions", "statistics", "settings", "all_sessions",
                                "monitoring", "esp32", "gaming"):
                    button.hide()
            self.settings_tabs = None
            for tabs in self.findChildren(QTabWidget):
                if any("Приложения" in tabs.tabText(i) for i in range(tabs.count())):
                    self.settings_tabs = tabs
                    while tabs.count() > 2:
                        tabs.removeTab(2)
            for box in self.findChildren(QGroupBox):
                if "СИСТЕМЫ" in box.title() or "БЕЗОПАСНОСТИ" in box.title():
                    box.hide()

        # ---------- удаление ----------
        def add_uninstall_button(self):
            left = self.findChild(QFrame, "left_panel")
            if left:
                button = QPushButton("🗑 Удалить приложение")
                button.setStyleSheet("background-color: #b23b3b; padding: 10px;")
                button.clicked.connect(self.uninstall)
                left.layout().addWidget(button)

        def confirm_after_delay(self, choice):
            box = QMessageBox(QMessageBox.Warning, "Подтверждение", "", parent=self)
            yes = box.addButton("Удалить", QMessageBox.DestructiveRole)
            no = box.addButton("Отмена", QMessageBox.RejectRole)
            box.setDefaultButton(no)
            yes.setEnabled(False)
            left = [10]

            def tick():
                wait = f"\nКнопка станет активной через {left[0]} с." if left[0] else ""
                box.setText(f"Точно удалить приложение? {choice}.{wait}")
                yes.setEnabled(left[0] == 0)
                left[0] = max(0, left[0] - 1)

            timer = QTimer(box)
            timer.timeout.connect(tick)
            tick()
            timer.start(1000)
            box.exec()
            return box.clickedButton() is yes

        def uninstall(self):
            if self.locked():
                return
            box = QMessageBox(QMessageBox.Warning, "Удаление", "Удалить Focus Guardian с компьютера?", parent=self)
            keep = box.addButton("Сохранить данные", QMessageBox.AcceptRole)
            wipe = box.addButton("Удалить вместе с данными", QMessageBox.DestructiveRole)
            box.addButton("Отмена", QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() not in (keep, wipe):
                return
            choice = "Данные будут сохранены" if box.clickedButton() is keep else "Данные будут стёрты без восстановления"
            if not self.confirm_after_delay(choice):
                return
            exe = os.path.join(os.path.dirname(sys.executable), "unins000.exe")
            if not getattr(sys, "frozen", False) or not os.path.exists(exe):
                QMessageBox.information(self, "Удаление", "Работает только в версии, установленной установщиком.")
                return
            command = f'ping -n 4 127.0.0.1 >nul & "{exe}" /SILENT'
            base = os.environ.get("LOCALAPPDATA")
            if box.clickedButton() is wipe and base:
                data = os.path.join(base, "FocusGuardian")
                command += f' & ping -n 6 127.0.0.1 >nul & rmdir /s /q "{data}"'
            subprocess.Popen(f'cmd /c "{command}"', creationflags=0x08000000)
            self.blocker.stop()
            QTimer.singleShot(0, lambda: os._exit(0))

    return FocusV8


# ================= версия 9 =================
import ctypes, random, time
from datetime import datetime
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import QLabel

_family, _cache = fb._family_pids, [0.0, set()]


def _family_cached():                      # полный обход процессов каждый такт тормозил программу
    if time.time() - _cache[0] > 10:
        _cache[:] = [time.time(), _family()]
    return _cache[1]


fb._family_pids = _family_cached

PHRASES = {
    "distract": ["Ты начал это не зря. Вернись к задаче.", "Развлечение подождёт, а срок нет.",
                 "Один шаг по задаче прямо сейчас.", "Вспомни, зачем ты запустил сессию.",
                 "Отвлёкся? Это бывает. Главное вернуться."],
    "tired": ["Ты уже долго работаешь. Расслабь глаза: посмотри вдаль 20 секунд.",
              "Встань, потянись и продолжай.", "Выпей воды. Ты хорошо держишься.",
              "Сделано уже немало. Разбей остаток на маленькие шаги."],
}
TOAST_KEYS = ((r"Software\Microsoft\Windows\CurrentVersion\PushNotifications", "ToastEnabled"),
              (r"Software\Microsoft\Windows\CurrentVersion\Notifications\Settings",
               "NOC_GLOBAL_SETTING_TOASTS_ENABLED"))
SAVED = "toasts_saved.json"


def mute_toasts(on):
    """Выключает всплывающие уведомления Windows и потом возвращает прежнее значение."""
    if sys.platform != "win32":
        return
    import json, winreg
    try:
        if not on and not os.path.exists(SAVED):
            return
        old = json.load(open(SAVED)) if os.path.exists(SAVED) else [None, None]
        for i, (path, name) in enumerate(TOAST_KEYS):
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_ALL_ACCESS) as key:
                if on:
                    if not os.path.exists(SAVED):
                        try:
                            old[i] = winreg.QueryValueEx(key, name)[0]
                        except OSError:
                            pass
                    winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, 0)
                else:
                    winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, 1 if old[i] is None else old[i])
        if on and not os.path.exists(SAVED):
            json.dump(old, open(SAVED, "w"))
        if not on:
            os.remove(SAVED)
    except (OSError, ValueError):
        pass


class Blocker9(GroupBlocker):
    _swept = _tab = 0.0

    def _close_new_windows(self):
        super()._close_new_windows()
        if time.time() - self._swept < 2:
            return
        self._swept = time.time()
        for p in psutil.process_iter(["name"]):     # игры и развлечения, в том числе в трее
            name = (p.info["name"] or "").lower()
            if group_of(name) in ("game", "fun") or "яндекс музыка" in name:
                try:
                    p.kill()
                    self.app_closed.emit(name, p.pid)
                except psutil.Error:
                    pass

    def check_process(self, name, pid, dt=0.0):
        if self.is_blocking and group_of(name) == "browser" and sys.platform == "win32":
            user32 = ctypes.windll.user32
            title = ctypes.create_unicode_buffer(512)
            user32.GetWindowTextW(user32.GetForegroundWindow(), title, 512)
            if any(word in title.value.lower() for word in BAD_SITES):
                self.other_seconds += dt
                if time.time() - self._tab > 2:
                    self._tab = time.time()
                    for key, flag in ((0x11, 0), (0x57, 0), (0x57, 2), (0x11, 2)):   # Ctrl+W
                        user32.keybd_event(key, 0, flag, 0)
                    self.attempt_blocked.emit(name.lower())
                return
            fb.AppBlocker.check_process(self, name, pid, dt)
            return
        super().check_process(name, pid, dt)


_upgrade_v8 = upgrade


def upgrade(Base, main_module):
    V8 = _upgrade_v8(Base, main_module)
    main_module.AppBlocker = Blocker9

    def paint_logo(widget, _event):
        painter = QPainter(widget)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.drawPixmap(widget.rect(), QPixmap(asset("logo.png")))
    main_module.AvatarWidget.paintEvent = paint_logo

    class FocusV9(V8):
        def __init__(self):
            if sys.platform == "win32":
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("FocusGuardian.Pro")
            super().__init__()
            mute_toasts(False)          # если прошлый запуск оборвался
            self.motivation_label.setMinimumHeight(60)

        def simplify(self):
            super().simplify()
            for button in (self.btn_pause_session, self.btn_stop_session, self.btn_toggle_blocking):
                button.hide()
            self.nav_buttons["monitoring"].hide()
            self.nav_buttons["esp32"].setText("📱 Устройства")
            for label in self.findChildren(QLabel):
                if label.text() == "🤖 УПРАВЛЕНИЕ ESP32":
                    label.setText("📱 УСТРОЙСТВА\nESP32: ниже. Android и iOS: подключение в разработке.")
            self.btn_start_session.setText("▶ НАЧАТЬ СЕССИЮ")

        def _connection_summary(self):
            return "ПК подключён"          # без сетевого ожидания

        def start_session(self):
            if self.session_active:
                return
            info = QMessageBox.information
            QMessageBox.information = lambda *a, **k: None      # без окна «Сессия начата»
            try:
                super().start_session()
            finally:
                QMessageBox.information = info
            if self.session_active:
                mute_toasts(True)
                self.autosave_session()     # запись появляется в истории сразу
                self.btn_start_session.setText("⏳ СЕССИЯ ИДЁТ")

        def stop_session(self):
            super().stop_session()
            if not self.session_active:
                mute_toasts(False)
                self.btn_start_session.setText("▶ НАЧАТЬ СЕССИЮ")
                self.refresh_sessions_table()

        def show_page(self, page_id):
            super().show_page(page_id)
            if page_id == "all_sessions":
                self.refresh_sessions_table()

        def say(self, kind):
            text = random.choice(PHRASES[kind])
            self.motivation_label.setText(text)
            self.show_toast("💬 " + text, msec=6000)

        def on_blocker_warning(self, *args):
            super().on_blocker_warning(*args)
            self.say("distract")

        def on_app_closed(self, *args):
            super().on_app_closed(*args)
            self.say("distract")

        def on_attempt_blocked(self, app):
            super().on_attempt_blocked(app)
            self.say("distract")

        def update_session_timer(self):
            super().update_session_timer()
            if self.session_active:
                passed = int((datetime.now() - self.current_session["start_time"]).total_seconds())
                if passed and passed % 1500 == 0:
                    self.say("tired")

        def _update_level(self, minutes, streak):
            exp = 0.0
            for s in self._load_sessions_for_ui():
                focus = s["focus"] or 0
                exp += s["duration"] * (2 if focus >= 80 else 1 if focus >= 50 else 0.1)
            super()._update_level(int(exp / 2), streak)      # базовый метод умножает на 2

    return FocusV9


# ================= версия 10: робот, предупреждения по центру, устройства =================
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout

BAD_SITES = BAD_SITES + ("telegram web", "whatsapp", "discord", "crazygames", "poki", "аниме", "steam community")


class Blocker10(Blocker9):
    _scan = 0.0

    def __init__(self, *args, **kwargs):
        self._seen = set()
        super().__init__(*args, **kwargs)

    def _close_new_windows(self):
        super()._close_new_windows()
        if time.time() - self._scan < 1:
            return
        self._scan = time.time()
        for p in psutil.process_iter(["pid"]):      # игры из игровых папок, даже без окна
            if p.pid in self._seen:
                continue
            self._seen.add(p.pid)
            try:
                if any(d in p.exe().lower() for d in GAME_DIRS):
                    name = p.name()
                    p.kill()
                    self.app_closed.emit(name.lower(), p.pid)
            except (psutil.Error, OSError):
                pass


class Robot(QWidget):
    """Робот с облачком: текст печатается по буквам, рот двигается."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(380, 150)
        self.text, self.pos_, self.color = "", 0, "#00adb5"
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)

    def speak(self, text, color="#00adb5"):
        self.text, self.pos_, self.color = text, 0, color
        self.timer.start(35)
        self.update()

    def tick(self):
        self.pos_ += 1
        if self.pos_ >= len(self.text):
            self.timer.stop()
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        def box(x, y, w, h, fill, r=10):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(fill))
            p.drawRoundedRect(QRectF(x, y, w, h), r, r)

        if self.text:
            box(5, 5, 262, 110, "#f4f4f4", 16)
            p.setPen(QColor("#14213d"))
            p.setFont(QFont("Segoe UI", 10))
            p.drawText(QRectF(15, 10, 242, 100), Qt.TextWordWrap | Qt.AlignCenter, self.text[:self.pos_])
        box(322, 14, 4, 18, "#8899aa", 2)
        box(317, 6, 14, 14, "#f5a623", 7)                     # антенна
        box(281, 30, 86, 62, self.color, 18)                  # голова
        box(291, 42, 66, 40, "#14213d")
        box(302, 50, 12, 12, "#7ffcff", 6)
        box(334, 50, 12, 12, "#7ffcff", 6)
        talking = self.timer.isActive() and self.pos_ % 6 < 3
        box(312, 68, 24, 10 if talking else 3, "#7ffcff", 2)  # рот
        box(294, 96, 60, 46, self.color, 12)                  # корпус
        box(314, 108, 20, 20, "#f4f4f4", 10)
        box(276, 100, 14, 32, "#8899aa", 7)
        box(358, 100, 14, 32, "#8899aa", 7)


_upgrade_v9 = upgrade


def upgrade(Base, main_module):
    V9 = _upgrade_v9(Base, main_module)
    main_module.AppBlocker = Blocker10

    class FocusV10(V9):
        def __init__(self):
            super().__init__()
            self.robot = Robot(self)
            self.robot.speak("Привет! Запусти сессию, и я помогу не отвлекаться.")
            self.robot.show()
            self.place_robot()
            self.device_tabs()

            self.popup = QWidget(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
            self.popup.setAttribute(Qt.WA_ShowWithoutActivating)
            self.popup.setStyleSheet("background: #14213d;")
            layout = QVBoxLayout(self.popup)
            self.popup_robot = Robot()
            layout.addWidget(self.popup_robot)
            self.popup_timer = QTimer(self)
            self.popup_timer.setSingleShot(True)
            self.popup_timer.timeout.connect(self.popup.hide)

        def place_robot(self):
            if hasattr(self, "robot"):
                self.robot.move(self.width() - 390, self.height() - 185)
                self.robot.raise_()

        def resizeEvent(self, event):
            super().resizeEvent(event)
            self.place_robot()

        def show_toast(self, text, color="#f5a623", msec=5000):
            if not hasattr(self, "popup"):
                return
            self.popup_robot.speak(text.replace("💬 ", ""), color)
            self.popup.adjustSize()
            area = QApplication.primaryScreen().availableGeometry()
            self.popup.move(area.center() - self.popup.rect().center())
            self.popup.show()
            self.popup_timer.start(msec)

        def say(self, kind):
            text = random.choice(PHRASES[kind])
            self.motivation_label.setText(text)
            self.robot.speak(text)
            self.show_toast(text, "#00adb5", 6000)

        def device_tabs(self):
            stack = self.stacked_widget
            for i in range(stack.count()):
                page = stack.widget(i)
                if any("УСТРОЙСТВА" in x.text() for x in page.findChildren(QLabel)):
                    tabs = QTabWidget()
                    stack.removeWidget(page)
                    tabs.addTab(page, "ESP32")
                    for title, text in (
                            ("Android", "Телефоны и планшеты Android.\nСейчас не подключены: связь с ПК ещё не сделана."),
                            ("iOS", "iPhone и iPad.\nСейчас не поддерживаются."),
                            ("ПК", f"Этот компьютер: {os.environ.get('COMPUTERNAME', 'ПК')} (защищается).\n"
                                   "Другие ПК пока не подключаются.")):
                        label = QLabel(text)
                        label.setAlignment(Qt.AlignCenter)
                        label.setWordWrap(True)
                        tabs.addTab(label, title)
                    stack.insertWidget(i, tabs)
                    break

    return FocusV10


# ================= версия 11: стратегии с перерывом и обновление из GitHub =================
import tempfile, threading
import requests
from PySide6.QtWidgets import QComboBox

APP_VERSION = "3.0.0"                     # повышать перед каждым новым релизом
RELEASES = "https://api.github.com/repos/romanadig10-a11y/focus/releases/latest"
PLANS = (("Начинающий: 30 / 5", 30, 5), ("Классика (Помодоро): 25 / 5", 25, 5),
         ("Средний: 45 / 10", 45, 10), ("Продвинутый: 60 / 15", 60, 15), ("Глубокая работа: 90 / 20", 90, 20))


def version_tuple(text):
    return tuple(int(x) for x in text.lstrip("vV").split(".") if x.isdigit())


_upgrade_v10 = upgrade


def upgrade(Base, main_module):
    V10 = _upgrade_v10(Base, main_module)

    class FocusV11(V10):
        def __init__(self):
            super().__init__()
            self.break_left = 0
            self.break_timer = QTimer(self)
            self.break_timer.timeout.connect(self.break_tick)
            layout = self.findChild(QFrame, "left_panel").layout()

            self.plan_box = QComboBox()
            self.plan_box.addItem("Стратегия: своя")
            for title, _work, _rest in PLANS:
                self.plan_box.addItem(title)
            self.plan_box.setCurrentIndex(int(self.config.get_user_setting("plan", 0) or 0))
            self.plan_box.currentIndexChanged.connect(self.choose_plan)
            layout.insertWidget(1, self.plan_box)

            update = QPushButton(f"⬇ Обновить (версия {APP_VERSION})")
            update.clicked.connect(self.check_update)
            layout.addWidget(update)

        def choose_plan(self, index):
            if not index or self.session_active:
                return
            _title, work, rest = PLANS[index - 1]
            self.session_duration_spin.setValue(work)
            self.break_duration_spin.setValue(rest)
            self.apply_session_settings()
            self.config.set_user_setting("plan", index)

        def set_lock(self, on):
            super().set_lock(on)
            if hasattr(self, "plan_box"):
                self.plan_box.setEnabled(not on)

        def start_session(self):
            super().start_session()
            if self.session_active:
                self.break_timer.stop()

        def stop_session(self):
            completed = self.session_active and self.session_time_remaining <= 0
            super().stop_session()
            if completed:
                self.break_left = self.break_duration_spin.value() * 60
                self.break_timer.start(1000)
                self.robot.speak("Отличная работа! Теперь перерыв: встань и отдохни.")

        def break_tick(self):
            self.break_left -= 1
            minutes, seconds = divmod(max(self.break_left, 0), 60)
            self.btn_start_session.setText(f"☕ Перерыв {minutes:02d}:{seconds:02d}. Начать?")
            if self.break_left <= 0:
                self.break_timer.stop()
                self.btn_start_session.setText("▶ НАЧАТЬ СЕССИЮ")
                self.show_toast("Перерыв окончен. Пора за дело!", "#00adb5", 8000)

        def check_update(self):
            if self.locked():
                return
            try:
                data = requests.get(RELEASES, timeout=8).json()
                tag = data["tag_name"]
                asset_ = next(a for a in data["assets"] if a["name"].lower().endswith(".exe"))
            except Exception:
                QMessageBox.information(self, "Обновление", "Опубликованных обновлений нет или нет связи.")
                return
            if version_tuple(tag) <= version_tuple(APP_VERSION):
                QMessageBox.information(self, "Обновление", "У вас последняя версия.")
                return
            if QMessageBox.question(self, "Обновление", f"Установить версию {tag}? Данные сохранятся.") != QMessageBox.Yes:
                return
            try:
                path = os.path.join(tempfile.gettempdir(), "FocusGuardian-update.exe")
                reply = requests.get(asset_["browser_download_url"], timeout=60)
                reply.raise_for_status()
                with open(path, "wb") as f:
                    f.write(reply.content)
                subprocess.Popen([path, "/SILENT"])
            except Exception as error:
                QMessageBox.warning(self, "Обновление", f"Не удалось обновить: {error}")
                return
            self.blocker.stop()
            os._exit(0)

    return FocusV11


# ================= версия 13: робот-дроид в стиле «Звёздных войн» =================
# Корпус рисуется один раз в QPixmap (кэш на масштаб экрана); при каждом тике
# перерисовываются только облачко с текстом, глаз и лампочка-индикатор.
from PySide6.QtCore import QPointF
from PySide6.QtGui import QBrush, QLinearGradient, QPen, QPolygonF, QRadialGradient

_ROBOT_STATIC = {}      # масштаб экрана -> готовая картинка корпуса
_ROBOT_FONT = []


def _rgba(color, alpha):
    c = QColor(color)
    c.setAlpha(alpha)
    return c


def _linear(x1, y1, x2, y2, *stops):
    g = QLinearGradient(x1, y1, x2, y2)
    for pos, color in stops:
        g.setColorAt(pos, QColor(color))
    return QBrush(g)


def _radial(cx, cy, r, *stops):
    g = QRadialGradient(cx, cy, r)
    for pos, color in stops:
        g.setColorAt(pos, QColor(color))
    return QBrush(g)


def _poly(p, *points):
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))


def _draw_body(p):
    """Неподвижная часть: тень, опоры, корпус, купол. Без цвета состояния."""
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)

    p.setBrush(_rgba("#000000", 55))                        # тень на полу
    p.drawEllipse(QRectF(246, 138, 132, 11))

    # правая опора (за корпусом)
    p.setBrush(_linear(334, 0, 374, 0, (0, "#4a525a"), (1, "#7a848e")))
    _poly(p, (338, 139), (372, 147), (378, 142), (344, 134))
    p.drawRoundedRect(QRectF(342, 96, 24, 48), 10, 10)

    # корпус-цилиндр
    p.setBrush(_linear(270, 0, 366, 0, (0.0, "#838d97"), (0.22, "#f3f6f9"),
                       (0.55, "#c9d0d7"), (1.0, "#737d87")))
    p.drawRoundedRect(QRectF(270, 90, 96, 46), 7, 7)
    p.setBrush(_linear(0, 128, 0, 136, (0, "#9aa4ad"), (1, "#4b535b")))
    p.drawRoundedRect(QRectF(270, 128, 96, 8), 4, 4)        # нижний пояс

    p.setPen(QPen(QColor("#0f2238"), 1))                    # синяя панель
    p.setBrush(_linear(0, 100, 0, 124, (0, "#4f9be0"), (1, "#1c4d84")))
    p.drawRoundedRect(QRectF(293, 100, 54, 24), 4, 4)
    p.setPen(Qt.NoPen)
    for x, c in ((300, "#7ffcff"), (311, "#f5a623"), (322, "#ff6b6b")):
        p.setBrush(QColor(c))
        p.drawEllipse(QRectF(x, 108, 6, 6))
    p.setBrush(QColor("#0f2238"))
    for i in range(4):                                       # вентиляция
        p.drawRect(QRectF(332 + i * 3.5, 105, 1.6, 12))
    p.setPen(QPen(_rgba("#4b535b", 150), 1))                 # швы корпуса
    for x in (283, 353):
        p.drawLine(QPointF(x, 98), QPointF(x, 127))
    p.setPen(Qt.NoPen)

    # левая опора (спереди): ступня, нога, синяя полоса, болт
    p.setBrush(_linear(0, 133, 0, 148, (0, "#c4cbd2"), (1, "#68727b")))
    _poly(p, (246, 139), (290, 148), (297, 143), (252, 134))
    p.setBrush(_linear(256, 0, 284, 0, (0, "#f1f4f7"), (0.5, "#bcc4cc"), (1, "#7d8791")))
    p.drawRoundedRect(QRectF(258, 92, 26, 52), 11, 11)
    p.setBrush(_linear(0, 102, 0, 132, (0, "#4f9be0"), (1, "#1c4d84")))
    p.drawRoundedRect(QRectF(262, 102, 6, 30), 3, 3)
    p.setBrush(QColor("#3a424a"))
    p.drawEllipse(QRectF(270, 112, 9, 9))
    p.setBrush(QColor("#9aa4ad"))
    p.drawEllipse(QRectF(272.5, 114.5, 4, 4))

    # стержень антенны (под куполом)
    p.setBrush(_linear(300, 0, 303, 0, (0, "#c4cbd2"), (1, "#68727b")))
    p.drawRect(QRectF(300, 33, 3, 14))

    # купол
    p.setBrush(_radial(300, 60, 78, (0, "#ffffff"), (0.35, "#dfe4e9"),
                       (0.75, "#a9b3bd"), (1, "#6f7984")))
    p.drawChord(QRectF(272, 42, 92, 100), 0, 180 * 16)
    p.setPen(QPen(_rgba("#56606a", 170), 1.1))               # швы панелей купола
    p.setBrush(Qt.NoBrush)
    for w in (14, 32):
        p.drawArc(QRectF(318 - w, 42, 2 * w, 100), 0, 180 * 16)
    p.drawArc(QRectF(274, 66, 88, 22), 180 * 16, 180 * 16)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#1b232b"))                            # маленький дисплей
    p.drawRoundedRect(QRectF(291, 60, 17, 9), 2, 2)
    for i, c in enumerate(("#7ffcff", "#f5a623", "#7ffcff")):
        p.setBrush(QColor(c))
        p.drawEllipse(QRectF(293 + i * 5, 63, 3, 3))

    p.setBrush(_linear(0, 86, 0, 94, (0, "#7d8791"), (1, "#3d454d")))   # шея
    p.drawRoundedRect(QRectF(269, 86, 98, 8), 4, 4)
    p.setBrush(_rgba("#ffffff", 120))
    p.drawRect(QRectF(274, 87, 88, 1))


def _robot_static(widget):
    dpr = widget.devicePixelRatioF()
    pm = _ROBOT_STATIC.get(dpr)
    if pm is None:
        pm = QPixmap(round(widget.width() * dpr), round(widget.height() * dpr))
        pm.setDevicePixelRatio(dpr)
        pm.fill(QColor(0, 0, 0, 0))
        q = QPainter(pm)
        _draw_body(q)
        q.end()
        _ROBOT_STATIC[dpr] = pm
    return pm


def paint_model(widget, _event):
    p = QPainter(widget)
    p.setRenderHint(QPainter.Antialiasing)
    p.drawPixmap(0, 0, _robot_static(widget))
    p.setPen(Qt.NoPen)

    if widget.text:                                          # облачко с хвостиком
        p.setBrush(_rgba("#000000", 35))
        p.drawRoundedRect(QRectF(5, 8, 245, 115), 16, 16)
        p.setBrush(QColor("#f7f9fb"))
        p.drawRoundedRect(QRectF(5, 5, 245, 115), 16, 16)
        _poly(p, (248, 50), (263, 60), (248, 70))
        if not _ROBOT_FONT:
            _ROBOT_FONT.append(QFont("Segoe UI", 10))
        p.setFont(_ROBOT_FONT[0])
        p.setPen(QColor("#14213d"))
        p.drawText(QRectF(15, 10, 225, 105), Qt.TextWordWrap | Qt.AlignCenter,
                   widget.text[:widget.pos_])
        p.setPen(Qt.NoPen)

    talking = widget.timer.isActive() and widget.pos_ % 6 < 3
    base = QColor(widget.color)

    p.setBrush(_rgba(widget.color, 90 if talking else 40))   # лампочка на антенне
    p.drawEllipse(QRectF(295, 23, 13, 13))
    p.setBrush(_radial(300, 28, 5, (0, base.lighter(160)), (1, base)))
    p.drawEllipse(QRectF(297, 25, 9, 9))

    p.save()                                                 # глаз с камерой
    p.translate(343, 52)
    p.rotate(30)
    if talking:
        p.setBrush(_rgba(widget.color, 70))
        p.drawEllipse(QRectF(-31, -31, 62, 62))
    p.setBrush(_linear(-7, 0, 7, 0, (0, "#59636d"), (1, "#2f363d")))
    p.drawRoundedRect(QRectF(-7, 14, 14, 24), 3, 3)          # крепление
    p.setBrush(_linear(-22, -22, 22, 22, (0, "#cfd6dc"), (0.5, "#7d8791"), (1, "#3f474f")))
    p.drawEllipse(QRectF(-27, -27, 54, 54))
    p.setBrush(QColor("#222a31"))
    p.drawEllipse(QRectF(-22, -22, 44, 44))
    lens = base if talking else base.darker(160)
    p.setBrush(_radial(-4, -4, 24, (0, lens.lighter(150)), (0.55, lens),
                       (1, lens.darker(220))))
    p.drawEllipse(QRectF(-18, -18, 36, 36))
    p.setBrush(QColor("#08101a"))
    p.drawEllipse(QRectF(-6, -6, 12, 12))                    # зрачок
    p.restore()
    p.setBrush(_rgba("#ffffff", 120))                        # блик на линзе
    p.drawEllipse(QRectF(331, 40, 9, 5))
    p.end()


Robot.paintEvent = paint_model
