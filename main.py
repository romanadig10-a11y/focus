"""
███████╗ ██████╗  ██████╗██╗   ██╗███████╗    ██████╗  █████╗ ██╗   ██╗ █████╗ ██████╗ ██╗ █████╗ ███╗   ██╗
██╔════╝██╔═══██╗██╔════╝██║   ██║██╔════╝    ██╔══██╗██╔══██╗██║   ██║██╔══██╗██╔══██╗██║██╔══██╗████╗  ██║
█████╗  ██║   ██║██║     ██║   ██║███████╗    ██████╔╝███████║██║   ██║███████║██║  ██║██║███████║██╔██╗ ██║
██╔══╝  ██║   ██║██║     ██║   ██║╚════██║    ██╔══██╗██╔══██║╚██╗ ██╔╝██╔══██║██║  ██║██║██╔══██║██║╚██╗██║
██║     ╚██████╔╝╚██████╗╚██████╔║███████║    ██████╔╝██║  ██║ ╚████╔╝ ██║  ██║██████╔╝██║██║  ██║██║ ╚████║
╚═╝      ╚═════╝  ╚═════╝ ╚═════╝ ╚══════╝    ╚═════╝ ╚═╝  ╚═╝  ╚═══╝  ╚═╝  ╚═╝╚═════╝ ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝

Версия: 2.0.0 | Полная система прокторинга с реальной блокировкой | Автор: Focus Guardian Team
=============================================================================================================
"""

import sys
import os
import json
import time
import random
import threading
import csv
import ctypes
import traceback
import subprocess
import platform
import hashlib
import uuid
import socket
import psutil
import requests
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Callable

# PySide6: оставлены только реально используемые имена (часть прежних
# импортов, например QWizardButton, в PySide6 не существует и ломала запуск)
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QColorDialog, QComboBox, QDialog, QDialogButtonBox,
    QFileDialog, QFormLayout, QFrame, QGridLayout, QGroupBox, QHBoxLayout, QInputDialog,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QProgressBar, QPushButton,
    QScrollArea, QSpinBox, QStackedWidget, QStatusBar, QStyle, QTabWidget, QTableWidget,
    QTableWidgetItem, QTextBrowser, QTextEdit, QToolBar, QVBoxLayout, QWidget
)
from PySide6.QtCore import (
    QObject, QThread, QTimer, Qt, Signal
)
from PySide6.QtGui import (
    QAction, QColor, QFont, QIcon, QPainter, QPalette, QPixmap
)
# ============================================================
# КОНСТАНТЫ СИСТЕМЫ
# ============================================================

from focus_blocker import AppBlocker, SessionManager, UserProfileManager, DEFAULT_ALLOWED


class SystemConstants:
    """Глобальные константы системы"""

    # Версия
    VERSION = "2.0.0"
    BUILD = "2024.01.01"

    # Режимы работы
    MODE_AUTONOMOUS = "autonomous"
    MODE_ESP32_MASTER = "esp32_master"
    MODE_ESP32_CLIENT = "esp32_client"
    MODE_HYBRID = "hybrid"
    MODE_SERVER = "server"
    MODE_CLIENT = "client"

    # Типы устройств
    DEVICE_DESKTOP = "desktop"
    DEVICE_MOBILE = "mobile"
    DEVICE_WEB = "web"
    DEVICE_ESP32 = "esp32"
    DEVICE_RASPBERRY = "raspberry"

    # Порты
    DEFAULT_HTTP_PORT = 8080
    DEFAULT_WEBSOCKET_PORT = 8081
    DEFAULT_BROADCAST_PORT = 8082
    DEFAULT_API_PORT = 8083

    # Протоколы
    PROTOCOL_HTTP = "http"
    PROTOCOL_WEBSOCKET = "websocket"
    PROTOCOL_BROADCAST = "broadcast"
    PROTOCOL_MQTT = "mqtt"

    # Цвета системы
    COLORS = {
        'primary': '#00adb5',
        'secondary': '#393e46',
        'dark': '#222831',
        'light': '#eeeeee',
        'success': '#7ed321',
        'warning': '#f5a623',
        'danger': '#ff6b6b',
        'info': '#00adb5',
        'purple': '#9013fe',
        'cyan': '#00fff5',
        'pink': '#ff0080',
        'orange': '#ff5722',
        'green': '#4caf50',
        'yellow': '#ffeb3b'
    }

    # Пути
    PATHS = {
        'sessions': 'sessions',
        'logs': 'logs',
        'config': 'config',
        'data': 'data',
        'backups': 'backups',
        'exports': 'exports',
        'cache': 'cache',
        'temp': 'temp'
    }

    # Настройки по умолчанию
    DEFAULTS = {
        'session_duration': 25,
        'break_duration': 5,
        'max_warnings': 3,
        'block_durations': [10, 30, 60],
        'daily_goal': 120,
        'focus_threshold': 70,
        'fatigue_threshold': 5,
        'distraction_threshold': 10
    }

    # Коды ошибок
    ERROR_CODES = {
        'SUCCESS': 0,
        'GENERAL_ERROR': 1,
        'NETWORK_ERROR': 2,
        'DEVICE_ERROR': 3,
        'PERMISSION_ERROR': 4,
        'CONFIG_ERROR': 5,
        'SESSION_ERROR': 6,
        'BLOCK_ERROR': 7,
        'DATABASE_ERROR': 8,
        'API_ERROR': 9
    }

    # События
    EVENTS = {
        'SESSION_START': 'session_start',
        'SESSION_PAUSE': 'session_pause',
        'SESSION_RESUME': 'session_resume',
        'SESSION_STOP': 'session_stop',
        'WARNING': 'warning',
        'BLOCK': 'block',
        'FATIGUE': 'fatigue',
        'DISTRACTION': 'distraction',
        'DEVICE_CONNECT': 'device_connect',
        'DEVICE_DISCONNECT': 'device_disconnect',
        'SYSTEM_ALERT': 'system_alert',
        'ACHIEVEMENT': 'achievement',
        'LEVEL_UP': 'level_up'
    }

# ============================================================
# КЛАСС ДЛЯ ЛОГИРОВАНИЯ
# ============================================================

class Logger(QObject):
    """Системный логгер"""

    log_message = Signal(str, str, name="log_message")  # message, level

    LEVELS = {
        'DEBUG': '🔧',
        'INFO': 'ℹ️',
        'SUCCESS': '✅',
        'WARNING': '⚠️',
        'ERROR': '❌',
        'CRITICAL': '🚨'
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.log_file = "system.log"
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.enable_file_logging = True
        self.enable_console_logging = True

        # Создаем директории
        self.create_directories()

    def create_directories(self):
        """Создание необходимых директорий"""
        for path in SystemConstants.PATHS.values():
            if not os.path.exists(path):
                os.makedirs(path)
                self.log(f"Создана директория: {path}", "INFO")

    def log(self, message: str, level: str = "INFO"):
        """Запись лога"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            level_icon = self.LEVELS.get(level, '📝')
            log_entry = f"[{timestamp}] {level_icon} {message}"

            # Вывод в консоль
            if self.enable_console_logging:
                print(log_entry)

            # Запись в файл
            if self.enable_file_logging:
                self.write_to_file(log_entry)

            # Отправка сигнала
            self.log_message.emit(message, level)

        except Exception as e:
            print(f"❌ Ошибка логирования: {e}")

    def write_to_file(self, log_entry: str):
        """Запись в файл лога"""
        try:
            # Проверяем размер файла
            if os.path.exists(self.log_file):
                file_size = os.path.getsize(self.log_file)
                if file_size > self.max_file_size:
                    # Ротация логов
                    self.rotate_logs()

            # Записываем лог
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry + '\n')

        except Exception as e:
            print(f"❌ Ошибка записи в лог-файл: {e}")

    def rotate_logs(self):
        """Ротация лог-файлов"""
        try:
            # Ищем существующие лог-файлы
            log_files = []
            for i in range(10):
                log_file = f"system.log.{i}"
                if os.path.exists(log_file):
                    log_files.append((log_file, os.path.getsize(log_file)))

            # Удаляем самый старый если нужно
            if len(log_files) >= 5:
                oldest_log = sorted(log_files, key=lambda x: os.path.getctime(x[0]))[0]
                os.remove(oldest_log[0])

            # Переименовываем текущий лог
            if os.path.exists(self.log_file):
                for i in range(9, -1, -1):
                    old_name = f"system.log.{i}"
                    new_name = f"system.log.{i+1}"
                    if os.path.exists(old_name):
                        os.rename(old_name, new_name)

                os.rename(self.log_file, "system.log.0")

        except Exception as e:
            print(f"❌ Ошибка ротации логов: {e}")

    def debug(self, message: str):
        """Лог уровня DEBUG"""
        self.log(message, "DEBUG")

    def info(self, message: str):
        """Лог уровня INFO"""
        self.log(message, "INFO")

    def success(self, message: str):
        """Лог уровня SUCCESS"""
        self.log(message, "SUCCESS")

    def warning(self, message: str):
        """Лог уровня WARNING"""
        self.log(message, "WARNING")

    def error(self, message: str):
        """Лог уровня ERROR"""
        self.log(message, "ERROR")

    def critical(self, message: str):
        """Лог уровня CRITICAL"""
        self.log(message, "CRITICAL")

    def get_logs(self, limit: int = 100, level: Optional[str] = None):
        """Получение последних логов"""
        try:
            if not os.path.exists(self.log_file):
                return []

            with open(self.log_file, 'r', encoding='utf-8') as f:
                logs = f.readlines()

            # Фильтруем по уровню
            if level:
                logs = [log for log in logs if self.LEVELS.get(level, '') in log]

            # Берем последние limit записей
            return logs[-limit:] if logs else []

        except Exception as e:
            self.error(f"Ошибка получения логов: {e}")
            return []

# ============================================================
# СИСТЕМА КОНФИГУРАЦИИ
# ============================================================

class ConfigManager:
    """Менеджер конфигурации системы"""

    def __init__(self):
        self.config_file = "config/system.json"
        self.user_config_file = "config/user_settings.json"
        self.devices_config_file = "config/devices.json"
        self.default_config = self.get_default_config()
        self.config = {}
        self.user_settings = {}
        self.devices = {}

        self.load_all_configs()

    def get_default_config(self) -> Dict:
        """Получение конфигурации по умолчанию"""
        return {
            'system': {
                'version': SystemConstants.VERSION,
                'mode': SystemConstants.MODE_AUTONOMOUS,
                'language': 'ru',
                'theme': 'dark',
                'auto_start': False,
                'auto_update': True,
                'backup_interval': 3600,
                'log_level': 'INFO'
            },
            'network': {
                'http_port': SystemConstants.DEFAULT_HTTP_PORT,
                'websocket_port': SystemConstants.DEFAULT_WEBSOCKET_PORT,
                'broadcast_port': SystemConstants.DEFAULT_BROADCAST_PORT,
                'api_port': SystemConstants.DEFAULT_API_PORT,
                'enable_upnp': True,
                'allow_remote': False,
                'max_connections': 10
            },
            'sessions': {
                'default_duration': SystemConstants.DEFAULTS['session_duration'],
                'default_break': SystemConstants.DEFAULTS['break_duration'],
                'max_warnings': SystemConstants.DEFAULTS['max_warnings'],
                'block_durations': SystemConstants.DEFAULTS['block_durations'],
                'enable_notifications': True,
                'auto_pause_on_idle': True,
                'idle_threshold': 300,
                'focus_reminder_interval': 900
            },
            'monitoring': {
                'check_interval': 2,
                'enable_process_monitoring': True,
                'enable_esp32_monitoring': True,
                'enable_webcam_monitoring': False,
                'enable_keyboard_monitoring': False,
                'enable_mouse_monitoring': False,
                'fatigue_detection': True,
                'distraction_detection': True,
                'posture_detection': False
            },
            'security': {
                'require_admin': True,
                'encrypt_data': False,
                'enable_firewall': True,
                'max_login_attempts': 3,
                'session_timeout': 3600,
                'enable_audit_log': True
            },
            'performance': {
                'cpu_limit': 80,
                'memory_limit': 4096,
                'enable_cache': True,
                'cache_size': 100,
                'enable_compression': True,
                'thread_pool_size': 4
            }
        }

    def load_all_configs(self):
        """Загрузка всех конфигураций"""
        self.load_system_config()
        self.load_user_settings()
        self.load_devices_config()

    def load_system_config(self):
        """Загрузка системной конфигурации"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Объединяем с конфигурацией по умолчанию
                    self.config = self.deep_merge(self.default_config, loaded)
            else:
                self.config = self.default_config.copy()
                self.save_system_config()

            Logger().success(f"Конфигурация загружена: {self.config_file}")

        except Exception as e:
            Logger().error(f"Ошибка загрузки конфигурации: {e}")
            self.config = self.default_config.copy()

    def load_user_settings(self):
        """Загрузка пользовательских настроек"""
        try:
            if os.path.exists(self.user_config_file):
                with open(self.user_config_file, 'r', encoding='utf-8') as f:
                    self.user_settings = json.load(f)
            else:
                self.user_settings = {}

            Logger().success(f"Пользовательские настройки загружены")

        except Exception as e:
            Logger().error(f"Ошибка загрузки пользовательских настроек: {e}")
            self.user_settings = {}

    def load_devices_config(self):
        """Загрузка конфигурации устройств"""
        try:
            if os.path.exists(self.devices_config_file):
                with open(self.devices_config_file, 'r', encoding='utf-8') as f:
                    self.devices = json.load(f)
            else:
                self.devices = {}

            Logger().success(f"Конфигурация устройств загружена")

        except Exception as e:
            Logger().error(f"Ошибка загрузки конфигурации устройств: {e}")
            self.devices = {}

    def save_system_config(self):
        """Сохранение системной конфигурации"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)

            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)

            Logger().success(f"Конфигурация сохранена: {self.config_file}")

        except Exception as e:
            Logger().error(f"Ошибка сохранения конфигурации: {e}")

    def save_user_settings(self):
        """Сохранение пользовательских настроек"""
        try:
            os.makedirs(os.path.dirname(self.user_config_file), exist_ok=True)

            with open(self.user_config_file, 'w', encoding='utf-8') as f:
                json.dump(self.user_settings, f, ensure_ascii=False, indent=2)

            Logger().success(f"Пользовательские настройки сохранены")

        except Exception as e:
            Logger().error(f"Ошибка сохранения пользовательских настроек: {e}")

    def save_devices_config(self):
        """Сохранение конфигурации устройств"""
        try:
            os.makedirs(os.path.dirname(self.devices_config_file), exist_ok=True)

            with open(self.devices_config_file, 'w', encoding='utf-8') as f:
                json.dump(self.devices, f, ensure_ascii=False, indent=2)

            Logger().success(f"Конфигурация устройств сохранена")

        except Exception as e:
            Logger().error(f"Ошибка сохранения конфигурации устройств: {e}")

    def deep_merge(self, dict1: Dict, dict2: Dict) -> Dict:
        """Глубокое слияние словарей"""
        result = dict1.copy()

        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.deep_merge(result[key], value)
            else:
                result[key] = value

        return result

    def get(self, key: str, default: Any = None) -> Any:
        """Получение значения конфигурации"""
        keys = key.split('.')
        value = self.config

        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any, save: bool = True):
        """Установка значения конфигурации"""
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

        if save:
            self.save_system_config()

    def get_user_setting(self, key: str, default: Any = None) -> Any:
        """Получение пользовательской настройки"""
        return self.user_settings.get(key, default)

    def set_user_setting(self, key: str, value: Any, save: bool = True):
        """Установка пользовательской настройки"""
        self.user_settings[key] = value

        if save:
            self.save_user_settings()

    def get_device_config(self, device_id: str) -> Dict:
        """Получение конфигурации устройства"""
        return self.devices.get(device_id, {})

    def set_device_config(self, device_id: str, config: Dict, save: bool = True):
        """Установка конфигурации устройства"""
        self.devices[device_id] = config

        if save:
            self.save_devices_config()

    def reset_to_defaults(self):
        """Сброс к настройкам по умолчанию"""
        self.config = self.default_config.copy()
        self.save_system_config()
        Logger().info("Конфигурация сброшена к значениям по умолчанию")

# ============================================================
# СИСТЕМА БЕЗОПАСНОСТИ
# ============================================================

class SecurityManager(QObject):
    """Менеджер безопасности системы"""

    security_alert = Signal(str, str, name="security_alert")  # alert_type, message

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = Logger()
        self.config = ConfigManager()

        # Ключи шифрования
        self.encryption_key = None
        self.enable_encryption = self.config.get('security.encrypt_data', False)

        # Аудит
        self.audit_log_file = "logs/audit.log"
        self.audit_enabled = self.config.get('security.enable_audit_log', True)

        # Брандмауэр
        self.firewall_rules = []
        self.firewall_enabled = self.config.get('security.enable_firewall', True)

        # Аутентификация
        self.max_login_attempts = self.config.get('security.max_login_attempts', 3)
        self.login_attempts = {}
        self.locked_accounts = {}

        self.init_security()

    def init_security(self):
        """Инициализация системы безопасности"""
        try:
            # Генерация ключа шифрования если нужно
            if self.enable_encryption and not self.encryption_key:
                self.generate_encryption_key()

            # Загрузка правил брандмауэра
            self.load_firewall_rules()

            # Проверка прав администратора
            if self.config.get('security.require_admin', True):
                self.check_admin_privileges()

            self.logger.success("Система безопасности инициализирована")

        except Exception as e:
            self.logger.error(f"Ошибка инициализации безопасности: {e}")

    def check_admin_privileges(self):
        """Проверка прав администратора"""
        try:
            if platform.system() == "Windows":
                import ctypes
                is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0

                if not is_admin:
                    self.logger.warning("Требуются права администратора!")
                    self.security_alert.emit("privilege", "Требуются права администратора")
                    return False

            elif platform.system() == "Linux":
                is_admin = os.geteuid() == 0

                if not is_admin:
                    self.logger.warning("Требуются права root!")
                    self.security_alert.emit("privilege", "Требуются права root")
                    return False

            self.logger.success("Проверка прав администратора пройдена")
            return True

        except Exception as e:
            self.logger.error(f"Ошибка проверки прав: {e}")
            return False

    def generate_encryption_key(self):
        """Генерация ключа шифрования"""
        try:
            import secrets
            self.encryption_key = secrets.token_bytes(32)

            # Сохраняем ключ в защищенном месте
            key_file = "config/encryption.key"
            os.makedirs(os.path.dirname(key_file), exist_ok=True)

            with open(key_file, 'wb') as f:
                f.write(self.encryption_key)

            self.logger.success("Ключ шифрования сгенерирован")

        except Exception as e:
            self.logger.error(f"Ошибка генерации ключа шифрования: {e}")

    def encrypt_data(self, data: bytes) -> bytes:
        """Шифрование данных"""
        if not self.enable_encryption or not self.encryption_key:
            return data

        try:
            from cryptography.fernet import Fernet
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            import base64

            # Генерация ключа из пароля
            salt = b'focus_guardian_salt'
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.encryption_key))

            # Шифрование
            f = Fernet(key)
            encrypted = f.encrypt(data)

            return encrypted

        except Exception as e:
            self.logger.error(f"Ошибка шифрования: {e}")
            return data

    def decrypt_data(self, encrypted_data: bytes) -> bytes:
        """Расшифровка данных"""
        if not self.enable_encryption or not self.encryption_key:
            return encrypted_data

        try:
            from cryptography.fernet import Fernet
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            import base64

            # Генерация ключа из пароля
            salt = b'focus_guardian_salt'
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.encryption_key))

            # Расшифровка
            f = Fernet(key)
            decrypted = f.decrypt(encrypted_data)

            return decrypted

        except Exception as e:
            self.logger.error(f"Ошибка расшифровки: {e}")
            return encrypted_data

    def load_firewall_rules(self):
        """Загрузка правил брандмауэра"""
        try:
            firewall_file = "config/firewall.json"
            if os.path.exists(firewall_file):
                with open(firewall_file, 'r', encoding='utf-8') as f:
                    self.firewall_rules = json.load(f)
            else:
                # Правила по умолчанию
                self.firewall_rules = [
                    {
                        'name': 'allow_localhost',
                        'type': 'allow',
                        'ip': '127.0.0.1',
                        'port': '*',
                        'protocol': 'any'
                    },
                    {
                        'name': 'block_known_threats',
                        'type': 'block',
                        'ip': '0.0.0.0/8',
                        'port': '*',
                        'protocol': 'any'
                    }
                ]
                self.save_firewall_rules()

            self.logger.success(f"Загружено {len(self.firewall_rules)} правил брандмауэра")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки правил брандмауэра: {e}")
            self.firewall_rules = []

    def save_firewall_rules(self):
        """Сохранение правил брандмауэра"""
        try:
            firewall_file = "config/firewall.json"
            os.makedirs(os.path.dirname(firewall_file), exist_ok=True)

            with open(firewall_file, 'w', encoding='utf-8') as f:
                json.dump(self.firewall_rules, f, ensure_ascii=False, indent=2)

            self.logger.success("Правила брандмауэра сохранены")

        except Exception as e:
            self.logger.error(f"Ошибка сохранения правил брандмауэра: {e}")

    def check_connection(self, ip: str, port: int, protocol: str = 'tcp') -> bool:
        """Проверка подключения через брандмауэр"""
        if not self.firewall_enabled:
            return True

        try:
            for rule in self.firewall_rules:
                # Проверка соответствия IP
                if not self.match_ip(ip, rule.get('ip', '*')):
                    continue

                # Проверка порта
                if not self.match_port(port, rule.get('port', '*')):
                    continue

                # Проверка протокола
                if not self.match_protocol(protocol, rule.get('protocol', 'any')):
                    continue

                # Применение правила
                if rule.get('type') == 'allow':
                    return True
                elif rule.get('type') == 'block':
                    self.log_audit('firewall_block', f"Блокировка: {ip}:{port} ({protocol})")
                    return False

            # По умолчанию разрешаем
            return True

        except Exception as e:
            self.logger.error(f"Ошибка проверки подключения: {e}")
            return False

    def match_ip(self, ip: str, pattern: str) -> bool:
        """Сопоставление IP с шаблоном"""
        if pattern == '*':
            return True

        # CIDR нотация
        if '/' in pattern:
            try:
                import ipaddress
                network = ipaddress.ip_network(pattern, strict=False)
                return ipaddress.ip_address(ip) in network
            except:
                return False

        # Простое сравнение
        return ip == pattern

    def match_port(self, port: int, pattern: str) -> bool:
        """Сопоставление порта с шаблоном"""
        if pattern == '*':
            return True

        # Диапазон портов
        if '-' in pattern:
            try:
                start, end = map(int, pattern.split('-'))
                return start <= port <= end
            except:
                return False

        # Список портов
        if ',' in pattern:
            ports = [int(p.strip()) for p in pattern.split(',')]
            return port in ports

        # Одиночный порт
        try:
            return port == int(pattern)
        except:
            return False

    def match_protocol(self, protocol: str, pattern: str) -> bool:
        """Сопоставление протокола с шаблоном"""
        if pattern == 'any':
            return True

        return protocol.lower() == pattern.lower()

    def log_audit(self, event_type: str, message: str):
        """Запись в аудит-лог"""
        if not self.audit_enabled:
            return

        try:
            timestamp = datetime.now().isoformat()
            log_entry = f"{timestamp} | {event_type} | {message}\n"

            os.makedirs(os.path.dirname(self.audit_log_file), exist_ok=True)

            with open(self.audit_log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry)

        except Exception as e:
            self.logger.error(f"Ошибка записи в аудит-лог: {e}")

    def authenticate_user(self, username: str, password: str) -> bool:
        """Аутентификация пользователя"""
        try:
            # Проверка блокировки аккаунта
            if username in self.locked_accounts:
                lock_time = self.locked_accounts[username]
                if time.time() - lock_time < 3600:  # 1 час блокировки
                    self.logger.warning(f"Аккаунт {username} заблокирован")
                    return False
                else:
                    del self.locked_accounts[username]

            # Проверка пароля (здесь должна быть реальная проверка)
            # Для демо - фиксированный пароль
            if password == "admin123":
                # Сброс счетчика попыток
                if username in self.login_attempts:
                    del self.login_attempts[username]

                self.log_audit('login_success', f"Успешный вход: {username}")
                return True
            else:
                # Увеличение счетчика неудачных попыток
                self.login_attempts[username] = self.login_attempts.get(username, 0) + 1

                self.log_audit('login_failed', f"Неудачная попытка входа: {username}")

                # Блокировка при превышении лимита
                if self.login_attempts[username] >= self.max_login_attempts:
                    self.locked_accounts[username] = time.time()
                    self.logger.warning(f"Аккаунт {username} заблокирован на 1 час")
                    self.security_alert.emit("account_lock", f"Аккаунт {username} заблокирован")

                return False

        except Exception as e:
            self.logger.error(f"Ошибка аутентификации: {e}")
            return False

    def check_integrity(self) -> bool:
        """Проверка целостности системы"""
        try:
            critical_files = [
                'focus_guardian_pro_full.py',
                'config/system.json',
                'config/user_settings.json'
            ]

            for file in critical_files:
                if not os.path.exists(file):
                    self.logger.error(f"Критический файл отсутствует: {file}")
                    return False

            # Проверка цифровой подписи файлов (можно реализовать)

            self.logger.success("Проверка целостности пройдена")
            return True

        except Exception as e:
            self.logger.error(f"Ошибка проверки целостности: {e}")
            return False

    def scan_for_threats(self):
        """Сканирование на угрозы"""
        try:
            threats = []

            # Проверка подозрительных процессов
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                try:
                    proc_name = proc.info['name'].lower()

                    # Список подозрительных процессов
                    suspicious = [
                        'keylogger', 'rat', 'backdoor', 'trojan',
                        'miner', 'ransomware', 'spyware', 'adware'
                    ]

                    for threat in suspicious:
                        if threat in proc_name:
                            threats.append({
                                'type': 'suspicious_process',
                                'name': proc.info['name'],
                                'pid': proc.info['pid'],
                                'path': proc.info.get('exe', '')
                            })
                            break

                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Проверка сетевых подключений
            for conn in psutil.net_connections(kind='inet'):
                try:
                    if conn.status == 'ESTABLISHED':
                        # Проверка подозрительных портов
                        suspicious_ports = [4444, 31337, 6667, 12345, 27374]
                        if conn.laddr.port in suspicious_ports or conn.raddr.port in suspicious_ports:
                            threats.append({
                                'type': 'suspicious_connection',
                                'local': f"{conn.laddr.ip}:{conn.laddr.port}",
                                'remote': f"{conn.raddr.ip}:{conn.raddr.port}",
                                'status': conn.status
                            })
                except:
                    continue

            if threats:
                self.logger.warning(f"Обнаружено {len(threats)} угроз")
                for threat in threats:
                    self.security_alert.emit('threat_detected', str(threat))

            return threats

        except Exception as e:
            self.logger.error(f"Ошибка сканирования угроз: {e}")
            return []

# ============================================================
# СИСТЕМА СЕТИ И КОММУНИКАЦИЙ
# ============================================================

class NetworkManager(QThread):
    """Менеджер сетевых коммуникаций"""

    device_discovered = Signal(dict, name="device_discovered")
    device_connected = Signal(dict, name="device_connected")
    device_disconnected = Signal(str, name="device_disconnected")
    message_received = Signal(dict, name="message_received")
    connection_error = Signal(str, str, name="connection_error")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = Logger()
        self.config = ConfigManager()
        self.security = SecurityManager()

        # Настройки сети
        self.http_port = self.config.get('network.http_port', SystemConstants.DEFAULT_HTTP_PORT)
        self.websocket_port = self.config.get('network.websocket_port', SystemConstants.DEFAULT_WEBSOCKET_PORT)
        self.broadcast_port = self.config.get('network.broadcast_port', SystemConstants.DEFAULT_BROADCAST_PORT)
        self.api_port = self.config.get('network.api_port', SystemConstants.DEFAULT_API_PORT)

        # Состояние
        self.is_running = False
        self.devices = {}
        self.connections = {}

        # Серверы
        self.http_server = None
        self.websocket_server = None
        self.broadcast_server = None

        # Клиенты
        self.websocket_clients = {}

        # Таймеры
        self.discovery_timer = QTimer()
        self.heartbeat_timer = QTimer()
        self.cleanup_timer = QTimer()

        self.init_network()

    def init_network(self):
        """Инициализация сети"""
        try:
            # Получаем сетевые интерфейсы
            self.network_interfaces = self.get_network_interfaces()

            # Создаем серверы
            self.create_http_server()
            self.create_websocket_server()
            self.create_broadcast_server()

            # Настраиваем таймеры
            self.discovery_timer.timeout.connect(self.discover_devices)
            self.discovery_timer.start(5000)  # Каждые 5 секунд

            self.heartbeat_timer.timeout.connect(self.send_heartbeats)
            self.heartbeat_timer.start(30000)  # Каждые 30 секунд

            self.cleanup_timer.timeout.connect(self.cleanup_stale_devices)
            self.cleanup_timer.start(60000)  # Каждую минуту

            self.logger.success("Сетевой менеджер инициализирован")

        except Exception as e:
            self.logger.error(f"Ошибка инициализации сети: {e}")

    def get_network_interfaces(self) -> List[Dict]:
        """Получение сетевых интерфейсов"""
        interfaces = []

        try:
            for interface, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:
                        interfaces.append({
                            'name': interface,
                            'ip': addr.address,
                            'netmask': addr.netmask,
                            'broadcast': addr.broadcast
                        })

            return interfaces

        except Exception as e:
            self.logger.error(f"Ошибка получения сетевых интерфейсов: {e}")
            return []

    def create_http_server(self):
        """Создание HTTP сервера"""
        try:
            from http.server import ThreadingHTTPServer

            class HTTPHandler(BaseHTTPRequestHandler):
                def __init__(self, *args, **kwargs):
                    self.manager = self
                    super().__init__(*args, **kwargs)

                def do_GET(self):
                    try:
                        if self.path == '/api/status':
                            self.send_response(200)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()

                            response = {
                                'status': 'online',
                                'version': SystemConstants.VERSION,
                                'devices': len(self.manager.devices),
                                'timestamp': datetime.now().isoformat()
                            }

                            self.wfile.write(json.dumps(response).encode())

                        elif self.path == '/api/devices':
                            self.send_response(200)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()

                            self.wfile.write(json.dumps(list(self.manager.devices.values())).encode())

                        elif self.path == '/api/system':
                            self.send_response(200)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()

                            system_info = {
                                'platform': platform.system(),
                                'version': platform.version(),
                                'processor': platform.processor(),
                                'memory': psutil.virtual_memory().total,
                                'cpu_count': psutil.cpu_count()
                            }

                            self.wfile.write(json.dumps(system_info).encode())

                        else:
                            self.send_response(404)
                            self.end_headers()

                    except Exception as e:
                        self.send_response(500)
                        self.end_headers()
                        self.manager.logger.error(f"HTTP ошибка: {e}")

                def do_POST(self):
                    try:
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        data = json.loads(post_data.decode('utf-8'))

                        if self.path == '/api/register':
                            device_id = data.get('device_id')

                            if device_id:
                                device_info = {
                                    'id': device_id,
                                    'type': data.get('type', 'unknown'),
                                    'ip': self.client_address[0],
                                    'port': data.get('port', 0),
                                    'last_seen': datetime.now().isoformat(),
                                    'data': data
                                }

                                self.manager.devices[device_id] = device_info
                                self.manager.device_connected.emit(device_info)

                                self.send_response(200)
                                self.send_header('Content-type', 'application/json')
                                self.end_headers()

                                response = {'status': 'registered', 'device_id': device_id}
                                self.wfile.write(json.dumps(response).encode())

                            else:
                                self.send_response(400)
                                self.end_headers()

                        elif self.path == '/api/data':
                            device_id = data.get('device_id')

                            if device_id and device_id in self.manager.devices:
                                self.manager.devices[device_id]['last_seen'] = datetime.now().isoformat()
                                self.manager.devices[device_id]['data'] = data

                                # Отправляем событие
                                self.manager.message_received.emit(data)

                                self.send_response(200)
                                self.send_header('Content-type', 'application/json')
                                self.end_headers()

                                self.wfile.write(json.dumps({'status': 'received'}).encode())

                            else:
                                self.send_response(404)
                                self.end_headers()

                        else:
                            self.send_response(404)
                            self.end_headers()

                    except Exception as e:
                        self.send_response(500)
                        self.end_headers()
                        self.manager.logger.error(f"HTTP POST ошибка: {e}")

                def log_message(self, format, *args):
                    pass

            # Создаем сервер
            self.http_server = ThreadingHTTPServer(('0.0.0.0', self.http_port), HTTPHandler)
            self.http_server.manager = self

            # Запускаем в отдельном потоке
            server_thread = threading.Thread(target=self.http_server.serve_forever, daemon=True)
            server_thread.start()

            self.logger.success(f"HTTP сервер запущен на порту {self.http_port}")

        except Exception as e:
            self.logger.error(f"Ошибка создания HTTP сервера: {e}")

    def create_websocket_server(self):
        """Создание WebSocket сервера"""
        try:
            import websockets
            import asyncio

            async def websocket_handler(websocket, path):
                try:
                    # Регистрация клиента
                    client_id = str(uuid.uuid4())
                    self.websocket_clients[client_id] = {
                        'websocket': websocket,
                        'connected_at': datetime.now().isoformat(),
                        'last_active': datetime.now().isoformat()
                    }

                    self.logger.info(f"WebSocket клиент подключен: {client_id}")

                    # Прием сообщений
                    async for message in websocket:
                        try:
                            data = json.loads(message)
                            self.websocket_clients[client_id]['last_active'] = datetime.now().isoformat()

                            # Обработка сообщения
                            await self.handle_websocket_message(client_id, data, websocket)

                        except json.JSONDecodeError:
                            self.logger.warning(f"Некорректный JSON от клиента {client_id}")

                except websockets.exceptions.ConnectionClosed:
                    pass
                finally:
                    # Удаление клиента при отключении
                    if client_id in self.websocket_clients:
                        del self.websocket_clients[client_id]
                        self.logger.info(f"WebSocket клиент отключен: {client_id}")

            async def start_server():
                async with websockets.serve(websocket_handler, '0.0.0.0', self.websocket_port):
                    await asyncio.Future()  # Бесконечное ожидание

            # Запускаем сервер в отдельном потоке
            def run_server():
                asyncio.run(start_server())

            server_thread = threading.Thread(target=run_server, daemon=True)
            server_thread.start()

            self.logger.success(f"WebSocket сервер запущен на порту {self.websocket_port}")

        except Exception as e:
            self.logger.error(f"Ошибка создания WebSocket сервера: {e}")

    def create_broadcast_server(self):
        """Создание broadcast сервера"""
        try:
            self.broadcast_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.broadcast_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.broadcast_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.broadcast_socket.bind(('', self.broadcast_port))

            # Запускаем прием broadcast сообщений
            broadcast_thread = threading.Thread(target=self.receive_broadcasts, daemon=True)
            broadcast_thread.start()

            self.logger.success(f"Broadcast сервер запущен на порту {self.broadcast_port}")

        except Exception as e:
            self.logger.error(f"Ошибка создания broadcast сервера: {e}")

    def receive_broadcasts(self):
        """Прием broadcast сообщений"""
        while self.is_running:
            try:
                data, addr = self.broadcast_socket.recvfrom(1024)
                message = json.loads(data.decode('utf-8'))

                if message.get('type') == 'discovery':
                    # Отвечаем на запрос обнаружения
                    response = {
                        'type': 'discovery_response',
                        'device_id': self.get_device_id(),
                        'device_type': SystemConstants.DEVICE_DESKTOP,
                        'version': SystemConstants.VERSION,
                        'ip': self.get_local_ip(),
                        'ports': {
                            'http': self.http_port,
                            'websocket': self.websocket_port,
                            'api': self.api_port
                        }
                    }

                    self.send_broadcast(response, addr[0])

                elif message.get('type') == 'discovery_response':
                    # Обработка ответа на обнаружение
                    device_info = {
                        'id': message.get('device_id'),
                        'type': message.get('device_type'),
                        'ip': addr[0],
                        'ports': message.get('ports', {}),
                        'version': message.get('version'),
                        'last_seen': datetime.now().isoformat()
                    }

                    if device_info['id'] not in self.devices:
                        self.devices[device_info['id']] = device_info
                        self.device_discovered.emit(device_info)
                        self.logger.info(f"Обнаружено устройство: {device_info['id']}")

            except (socket.timeout, json.JSONDecodeError):
                continue
            except Exception as e:
                self.logger.error(f"Ошибка приема broadcast: {e}")

    def discover_devices(self):
        """Поиск устройств в сети"""
        try:
            discovery_message = {
                'type': 'discovery',
                'device_id': self.get_device_id(),
                'device_type': SystemConstants.DEVICE_DESKTOP,
                'version': SystemConstants.VERSION
            }

            self.send_broadcast(discovery_message)

        except Exception as e:
            self.logger.error(f"Ошибка поиска устройств: {e}")

    def send_broadcast(self, message: Dict, target_ip: str = '255.255.255.255'):
        """Отправка broadcast сообщения"""
        try:
            data = json.dumps(message).encode('utf-8')
            self.broadcast_socket.sendto(data, (target_ip, self.broadcast_port))

        except Exception as e:
            self.logger.error(f"Ошибка отправки broadcast: {e}")

    async def handle_websocket_message(self, client_id: str, message: Dict, websocket):
        """Обработка WebSocket сообщений"""
        try:
            message_type = message.get('type')

            if message_type == 'register':
                # Регистрация устройства
                device_id = message.get('device_id')
                if device_id:
                    self.devices[device_id] = {
                        'id': device_id,
                        'type': message.get('device_type'),
                        'websocket_client': client_id,
                        'connected_at': datetime.now().isoformat(),
                        'last_seen': datetime.now().isoformat()
                    }

                    # Отправляем подтверждение
                    response = {
                        'type': 'registration_confirmed',
                        'device_id': device_id,
                        'status': 'success'
                    }
                    await websocket.send(json.dumps(response))

                    self.device_connected.emit(self.devices[device_id])
                    self.logger.info(f"Устройство зарегистрировано через WebSocket: {device_id}")

            elif message_type == 'heartbeat':
                # Обновление времени активности
                device_id = message.get('device_id')
                if device_id and device_id in self.devices:
                    self.devices[device_id]['last_seen'] = datetime.now().isoformat()

            elif message_type == 'data':
                # Передача данных
                self.message_received.emit(message)

                # Рассылка другим клиентам если нужно
                if message.get('broadcast', False):
                    await self.broadcast_to_clients(message, exclude_client=client_id)

            elif message_type == 'command':
                # Выполнение команды
                command = message.get('command')
                if command == 'get_status':
                    response = {
                        'type': 'status',
                        'devices': len(self.devices),
                        'connections': len(self.websocket_clients),
                        'timestamp': datetime.now().isoformat()
                    }
                    await websocket.send(json.dumps(response))

        except Exception as e:
            self.logger.error(f"Ошибка обработки WebSocket сообщения: {e}")

    async def broadcast_to_clients(self, message: Dict, exclude_client: str = None):
        """Рассылка сообщения всем клиентам"""
        try:
            for client_id, client_info in self.websocket_clients.items():
                if client_id != exclude_client:
                    try:
                        await client_info['websocket'].send(json.dumps(message))
                    except:
                        # Удаляем отключенного клиента
                        del self.websocket_clients[client_id]

        except Exception as e:
            self.logger.error(f"Ошибка рассылки клиентам: {e}")

    def send_heartbeats(self):
        """Отправка heartbeat сообщений"""
        try:
            for device_id, device_info in list(self.devices.items()):
                if 'websocket_client' in device_info:
                    # Отправляем через WebSocket
                    message = {
                        'type': 'heartbeat',
                        'device_id': self.get_device_id(),
                        'timestamp': datetime.now().isoformat()
                    }

                    # Асинхронная отправка
                    asyncio.run(self.send_websocket_message(
                        device_info['websocket_client'],
                        message
                    ))

        except Exception as e:
            self.logger.error(f"Ошибка отправки heartbeat: {e}")

    async def send_websocket_message(self, client_id: str, message: Dict):
        """Отправка сообщения через WebSocket"""
        try:
            if client_id in self.websocket_clients:
                await self.websocket_clients[client_id]['websocket'].send(
                    json.dumps(message)
                )

        except Exception as e:
            self.logger.error(f"Ошибка отправки WebSocket сообщения: {e}")

    def cleanup_stale_devices(self):
        """Очистка устаревших устройств"""
        try:
            current_time = datetime.now()
            stale_devices = []

            for device_id, device_info in list(self.devices.items()):
                last_seen_str = device_info.get('last_seen')
                if last_seen_str:
                    try:
                        last_seen = datetime.fromisoformat(last_seen_str)
                        time_diff = (current_time - last_seen).total_seconds()

                        if time_diff > 120:  # 2 минуты без активности
                            stale_devices.append(device_id)
                    except:
                        stale_devices.append(device_id)

            for device_id in stale_devices:
                if device_id in self.devices:
                    del self.devices[device_id]
                    self.device_disconnected.emit(device_id)
                    self.logger.info(f"Удалено устаревшее устройство: {device_id}")

        except Exception as e:
            self.logger.error(f"Ошибка очистки устройств: {e}")

    def get_device_id(self) -> str:
        """Получение уникального ID устройства"""
        try:
            # Генерация на основе MAC адреса
            import uuid
            node = uuid.getnode()
            mac = ':'.join(['{:02x}'.format((node >> elements) & 0xff)
                           for elements in range(0,8*6,8)][::-1])

            # Создаем хэш
            device_id = hashlib.md5(mac.encode()).hexdigest()[:12]
            return f"FG_{device_id}"

        except:
            # Резервный вариант
            return f"FG_{uuid.uuid4().hex[:12]}"

    def get_local_ip(self) -> str:
        """Получение локального IP адреса"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"

    def connect_to_device(self, device_info: Dict) -> bool:
        """Подключение к устройству"""
        try:
            device_id = device_info['id']
            device_ip = device_info['ip']
            device_ports = device_info.get('ports', {})

            # Проверка через брандмауэр
            if not self.security.check_connection(device_ip, device_ports.get('http', 80)):
                self.logger.warning(f"Подключение заблокировано брандмауэром: {device_ip}")
                return False

            # Пробуем подключиться через HTTP
            try:
                response = requests.get(
                    f"http://{device_ip}:{device_ports.get('http', 80)}/api/status",
                    timeout=3
                )

                if response.status_code == 200:
                    # Успешное подключение
                    self.devices[device_id]['connected'] = True
                    self.devices[device_id]['connection_method'] = 'http'
                    self.device_connected.emit(self.devices[device_id])

                    self.logger.success(f"Подключено к устройству: {device_id}")
                    return True

            except requests.RequestException:
                pass

            # Пробуем WebSocket
            try:
                import websockets
                import asyncio

                websocket_port = device_ports.get('websocket', 8081)

                async def test_websocket():
                    try:
                        async with websockets.connect(f"ws://{device_ip}:{websocket_port}", timeout=3) as websocket:
                            return True
                    except:
                        return False

                # Запускаем тест
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                connected = loop.run_until_complete(test_websocket())
                loop.close()

                if connected:
                    self.devices[device_id]['connected'] = True
                    self.devices[device_id]['connection_method'] = 'websocket'
                    self.device_connected.emit(self.devices[device_id])

                    self.logger.success(f"Подключено к устройству через WebSocket: {device_id}")
                    return True

            except:
                pass

            self.logger.warning(f"Не удалось подключиться к устройству: {device_id}")
            return False

        except Exception as e:
            self.logger.error(f"Ошибка подключения к устройству: {e}")
            return False

    def send_command(self, device_id: str, command: str, data: Dict = None) -> bool:
        """Отправка команды устройству"""
        try:
            if device_id not in self.devices:
                self.logger.warning(f"Устройство не найдено: {device_id}")
                return False

            device_info = self.devices[device_id]

            if not device_info.get('connected', False):
                self.logger.warning(f"Устройство не подключено: {device_id}")
                return False

            command_data = {
                'type': 'command',
                'command': command,
                'data': data or {},
                'timestamp': datetime.now().isoformat(),
                'sender': self.get_device_id()
            }

            connection_method = device_info.get('connection_method')

            if connection_method == 'http':
                # Отправка через HTTP
                try:
                    response = requests.post(
                        f"http://{device_info['ip']}:{device_info['ports'].get('http', 80)}/api/command",
                        json=command_data,
                        timeout=5
                    )

                    return response.status_code == 200

                except requests.RequestException as e:
                    self.logger.error(f"Ошибка отправки HTTP команды: {e}")
                    return False

            elif connection_method == 'websocket':
                # Отправка через WebSocket
                if 'websocket_client' in device_info:
                    try:
                        import asyncio

                        async def send_ws():
                            await self.send_websocket_message(
                                device_info['websocket_client'],
                                command_data
                            )

                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        loop.run_until_complete(send_ws())
                        loop.close()

                        return True

                    except Exception as e:
                        self.logger.error(f"Ошибка отправки WebSocket команды: {e}")
                        return False

            return False

        except Exception as e:
            self.logger.error(f"Ошибка отправки команды: {e}")
            return False

    def get_connected_devices(self) -> List[Dict]:
        """Получение списка подключенных устройств"""
        return [device for device in self.devices.values()
                if device.get('connected', False)]

    def start(self):
        """Запуск сетевого менеджера"""
        self.is_running = True
        self.logger.info("Сетевой менеджер запущен")

    def stop(self):
        """Остановка сетевого менеджера"""
        self.is_running = False

        # Останавливаем серверы
        if self.http_server:
            self.http_server.shutdown()

        if self.broadcast_socket:
            self.broadcast_socket.close()

        # Останавливаем таймеры
        self.discovery_timer.stop()
        self.heartbeat_timer.stop()
        self.cleanup_timer.stop()

        self.logger.info("Сетевой менеджер остановлен")

# ============================================================
# СИСТЕМА БАЗЫ ДАННЫХ
# ============================================================

class DatabaseManager(QObject):
    """Менеджер базы данных"""

    database_updated = Signal(str, name="database_updated")  # table_name

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = Logger()
        self.config = ConfigManager()
        self.security = SecurityManager()

        # Настройки БД
        self.database_file = "data/focus_guardian.db"
        self.backup_dir = "backups/database"
        self.enable_encryption = self.config.get('security.encrypt_data', False)

        # Подключение к БД
        self.connection = None
        self.cursor = None

        # Кэш
        self.cache = {}
        self.cache_size = self.config.get('performance.cache_size', 100)
        self.enable_cache = self.config.get('performance.enable_cache', True)

        self.init_database()

    def init_database(self):
        """Инициализация базы данных"""
        try:
            import sqlite3

            # Создаем директории
            os.makedirs(os.path.dirname(self.database_file), exist_ok=True)
            os.makedirs(self.backup_dir, exist_ok=True)

            # Подключаемся к БД
            self.connection = sqlite3.connect(
                self.database_file,
                check_same_thread=False,
                timeout=30
            )
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()

            # Включаем foreign keys
            self.cursor.execute("PRAGMA foreign_keys = ON")

            # Включаем журнал WAL для лучшей производительности
            self.cursor.execute("PRAGMA journal_mode = WAL")

            # Создаем таблицы если их нет
            self.create_tables()

            # Создаем индексы
            self.create_indexes()

            # Запускаем очистку кэша
            self.cleanup_cache_timer = QTimer()
            self.cleanup_cache_timer.timeout.connect(self.cleanup_cache)
            self.cleanup_cache_timer.start(300000)  # Каждые 5 минут

            self.logger.success("База данных инициализирована")

        except Exception as e:
            self.logger.error(f"Ошибка инициализации БД: {e}")
            raise

    def create_tables(self):
        """Создание таблиц базы данных"""
        try:
            # Таблица пользователей
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    email TEXT,
                    full_name TEXT,
                    avatar_color TEXT DEFAULT '#00adb5',
                    level INTEGER DEFAULT 1,
                    experience INTEGER DEFAULT 0,
                    total_focus_time INTEGER DEFAULT 0,
                    total_sessions INTEGER DEFAULT 0,
                    streak_days INTEGER DEFAULT 0,
                    daily_goal INTEGER DEFAULT 120,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')

            # Таблица сессий
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    start_time TIMESTAMP NOT NULL,
                    end_time TIMESTAMP,
                    duration INTEGER,  -- в минутах
                    focus_score REAL DEFAULT 0,
                    productivity_score REAL DEFAULT 0,
                    warnings INTEGER DEFAULT 0,
                    blocks INTEGER DEFAULT 0,
                    distractions INTEGER DEFAULT 0,
                    goal TEXT,
                    session_type TEXT DEFAULT 'work',
                    notes TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')

            # Таблица процессов
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS processes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    process_name TEXT NOT NULL,
                    process_path TEXT,
                    pid INTEGER,
                    cpu_usage REAL,
                    memory_usage REAL,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    status TEXT,
                    warnings INTEGER DEFAULT 0,
                    is_blocked BOOLEAN DEFAULT 0,
                    is_exception BOOLEAN DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions (id)
                )
            ''')

            # Таблица событий
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    event_type TEXT NOT NULL,
                    event_data TEXT,
                    severity TEXT DEFAULT 'info',
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (id)
                )
            ''')

            # Таблица устройств
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id TEXT UNIQUE NOT NULL,
                    device_type TEXT NOT NULL,
                    device_name TEXT,
                    ip_address TEXT,
                    mac_address TEXT,
                    firmware_version TEXT,
                    last_seen TIMESTAMP,
                    is_connected BOOLEAN DEFAULT 0,
                    connection_type TEXT,
                    settings TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица достижений
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    achievement_id TEXT NOT NULL,
                    achievement_name TEXT NOT NULL,
                    achievement_description TEXT,
                    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    progress REAL DEFAULT 0,
                    is_unlocked BOOLEAN DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    UNIQUE(user_id, achievement_id)
                )
            ''')

            # Таблица статистики
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    date DATE NOT NULL,
                    total_sessions INTEGER DEFAULT 0,
                    total_focus_time INTEGER DEFAULT 0,
                    avg_focus_score REAL DEFAULT 0,
                    avg_productivity_score REAL DEFAULT 0,
                    total_warnings INTEGER DEFAULT 0,
                    total_blocks INTEGER DEFAULT 0,
                    total_distractions INTEGER DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    UNIQUE(user_id, date)
                )
            ''')

            # Таблица настроек
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key TEXT UNIQUE NOT NULL,
                    setting_value TEXT,
                    setting_type TEXT DEFAULT 'string',
                    category TEXT DEFAULT 'general',
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица логов
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    log_level TEXT NOT NULL,
                    log_message TEXT NOT NULL,
                    log_source TEXT,
                    user_id INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица резервных копий
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS backups (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    backup_name TEXT NOT NULL,
                    backup_path TEXT NOT NULL,
                    backup_size INTEGER,
                    backup_type TEXT DEFAULT 'full',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'completed',
                    notes TEXT
                )
            ''')

            self.connection.commit()
            self.logger.success("Таблицы базы данных созданы")

        except Exception as e:
            self.logger.error(f"Ошибка создания таблиц: {e}")
            raise

    def create_indexes(self):
        """Создание индексов для ускорения запросов"""
        try:
            # Индексы для сессий
            self.cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_sessions_user_id 
                ON sessions (user_id)
            ''')

            self.cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_sessions_start_time 
                ON sessions (start_time)
            ''')

            # Индексы для событий
            self.cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_events_session_id 
                ON events (session_id)
            ''')

            self.cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_events_timestamp 
                ON events (timestamp)
            ''')

            # Индексы для статистики
            self.cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_statistics_user_date 
                ON statistics (user_id, date)
            ''')

            # Индексы для процессов
            self.cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_processes_session_id 
                ON processes (session_id)
            ''')

            self.connection.commit()
            self.logger.success("Индексы базы данных созданы")

        except Exception as e:
            self.logger.error(f"Ошибка создания индексов: {e}")

    def execute_query(self, query: str, params: tuple = None,
                     fetch_one: bool = False, fetch_all: bool = False):
        """Выполнение SQL запроса"""
        try:
            if params is None:
                params = ()

            # Проверяем кэш для SELECT запросов
            cache_key = None
            if self.enable_cache and query.strip().upper().startswith('SELECT'):
                cache_key = f"{query}_{params}"
                if cache_key in self.cache:
                    return self.cache[cache_key]

            self.cursor.execute(query, params)

            if fetch_one:
                result = self.cursor.fetchone()
            elif fetch_all:
                result = self.cursor.fetchall()
            else:
                result = self.cursor.lastrowid

            # Кэшируем результат SELECT запросов
            if cache_key and fetch_all:
                self.cache[cache_key] = result

                # Ограничиваем размер кэша
                if len(self.cache) > self.cache_size:
                    oldest_key = next(iter(self.cache))
                    del self.cache[oldest_key]

            return result

        except Exception as e:
            self.logger.error(f"Ошибка выполнения запроса: {e}\nQuery: {query}\nParams: {params}")
            raise

    def commit(self):
        """Сохранение изменений"""
        try:
            self.connection.commit()
        except Exception as e:
            self.logger.error(f"Ошибка коммита: {e}")
            raise

    def rollback(self):
        """Откат изменений"""
        try:
            self.connection.rollback()
        except Exception as e:
            self.logger.error(f"Ошибка отката: {e}")

    def cleanup_cache(self):
        """Очистка кэша"""
        self.cache.clear()

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С ПОЛЬЗОВАТЕЛЯМИ ==========

    def create_user(self, username: str, password: str,
                   email: str = None, full_name: str = None) -> int:
        """Создание нового пользователя"""
        try:
            # Хэширование пароля
            password_hash = self.hash_password(password)

            query = '''
                INSERT INTO users (username, password_hash, email, full_name)
                VALUES (?, ?, ?, ?)
            '''

            user_id = self.execute_query(query, (username, password_hash, email, full_name))
            self.commit()

            self.logger.info(f"Создан пользователь: {username}")
            self.database_updated.emit('users')

            return user_id

        except Exception as e:
            self.logger.error(f"Ошибка создания пользователя: {e}")
            raise

    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Аутентификация пользователя"""
        try:
            query = '''
                SELECT * FROM users 
                WHERE username = ? AND is_active = 1
            '''

            user = self.execute_query(query, (username,), fetch_one=True)

            if user and self.verify_password(password, user['password_hash']):
                # Обновляем время последнего входа
                update_query = '''
                    UPDATE users 
                    SET last_login = CURRENT_TIMESTAMP 
                    WHERE id = ?
                '''
                self.execute_query(update_query, (user['id'],))
                self.commit()

                return dict(user)

            return None

        except Exception as e:
            self.logger.error(f"Ошибка аутентификации: {e}")
            return None

    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получение информации о пользователе"""
        try:
            query = '''
                SELECT * FROM users 
                WHERE id = ?
            '''

            user = self.execute_query(query, (user_id,), fetch_one=True)
            return dict(user) if user else None

        except Exception as e:
            self.logger.error(f"Ошибка получения пользователя: {e}")
            return None

    def update_user(self, user_id: int, **kwargs):
        """Обновление информации о пользователе"""
        try:
            valid_fields = ['username', 'email', 'full_name', 'avatar_color',
                          'level', 'experience', 'daily_goal', 'is_active']

            updates = []
            params = []

            for field, value in kwargs.items():
                if field in valid_fields:
                    updates.append(f"{field} = ?")
                    params.append(value)

            if not updates:
                return

            params.append(user_id)

            query = f'''
                UPDATE users 
                SET {', '.join(updates)}
                WHERE id = ?
            '''

            self.execute_query(query, tuple(params))
            self.commit()

            self.logger.info(f"Обновлен пользователь ID: {user_id}")
            self.database_updated.emit('users')

        except Exception as e:
            self.logger.error(f"Ошибка обновления пользователя: {e}")
            raise

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С СЕССИЯМИ ==========

    def create_session(self, user_id: int, goal: str = None,
                      session_type: str = 'work') -> int:
        """Создание новой сессии"""
        try:
            query = '''
                INSERT INTO sessions (user_id, start_time, goal, session_type)
                VALUES (?, CURRENT_TIMESTAMP, ?, ?)
            '''

            session_id = self.execute_query(query, (user_id, goal, session_type))
            self.commit()

            self.logger.info(f"Создана сессия ID: {session_id} для пользователя {user_id}")
            self.database_updated.emit('sessions')

            return session_id

        except Exception as e:
            self.logger.error(f"Ошибка создания сессии: {e}")
            raise

    def complete_session(self, session_id: int, **kwargs):
        """Завершение сессии"""
        try:
            valid_fields = ['end_time', 'duration', 'focus_score',
                          'productivity_score', 'warnings', 'blocks',
                          'distractions', 'notes']

            updates = []
            params = []

            for field, value in kwargs.items():
                if field in valid_fields:
                    updates.append(f"{field} = ?")
                    params.append(value)

            if not updates:
                return

            params.append(session_id)

            query = f'''
                UPDATE sessions 
                SET {', '.join(updates)}
                WHERE id = ?
            '''

            self.execute_query(query, tuple(params))
            self.commit()

            # Обновляем статистику пользователя
            session = self.get_session(session_id)
            if session:
                self.update_user_statistics(session['user_id'], session)

            self.logger.info(f"Завершена сессия ID: {session_id}")
            self.database_updated.emit('sessions')

        except Exception as e:
            self.logger.error(f"Ошибка завершения сессии: {e}")
            raise

    def get_session(self, session_id: int) -> Optional[Dict]:
        """Получение информации о сессии"""
        try:
            query = '''
                SELECT * FROM sessions 
                WHERE id = ?
            '''

            session = self.execute_query(query, (session_id,), fetch_one=True)
            return dict(session) if session else None

        except Exception as e:
            self.logger.error(f"Ошибка получения сессии: {e}")
            return None

    def get_user_sessions(self, user_id: int, limit: int = 100,
                         offset: int = 0) -> List[Dict]:
        """Получение сессий пользователя"""
        try:
            query = '''
                SELECT * FROM sessions 
                WHERE user_id = ?
                ORDER BY start_time DESC
                LIMIT ? OFFSET ?
            '''

            sessions = self.execute_query(query, (user_id, limit, offset), fetch_all=True)
            return [dict(session) for session in sessions]

        except Exception as e:
            self.logger.error(f"Ошибка получения сессий пользователя: {e}")
            return []

    def get_today_sessions(self, user_id: int) -> List[Dict]:
        """Получение сегодняшних сессий пользователя"""
        try:
            query = '''
                SELECT * FROM sessions 
                WHERE user_id = ? 
                AND DATE(start_time) = DATE('now')
                ORDER BY start_time DESC
            '''

            sessions = self.execute_query(query, (user_id,), fetch_all=True)
            return [dict(session) for session in sessions]

        except Exception as e:
            self.logger.error(f"Ошибка получения сегодняшних сессий: {e}")
            return []

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ СО СТАТИСТИКОЙ ==========

    def update_user_statistics(self, user_id: int, session_data: Dict):
        """Обновление статистики пользователя"""
        try:
            today = datetime.now().date().isoformat()

            # Проверяем существующую запись
            query = '''
                SELECT * FROM statistics 
                WHERE user_id = ? AND date = ?
            '''

            existing = self.execute_query(query, (user_id, today), fetch_one=True)

            if existing:
                # Обновляем существующую запись
                update_query = '''
                    UPDATE statistics 
                    SET total_sessions = total_sessions + 1,
                        total_focus_time = total_focus_time + ?,
                        total_warnings = total_warnings + ?,
                        total_blocks = total_blocks + ?,
                        total_distractions = total_distractions + ?,
                        avg_focus_score = (avg_focus_score * total_sessions + ?) / (total_sessions + 1),
                        avg_productivity_score = (avg_productivity_score * total_sessions + ?) / (total_sessions + 1)
                    WHERE user_id = ? AND date = ?
                '''

                self.execute_query(update_query, (
                    session_data.get('duration', 0),
                    session_data.get('warnings', 0),
                    session_data.get('blocks', 0),
                    session_data.get('distractions', 0),
                    session_data.get('focus_score', 0),
                    session_data.get('productivity_score', 0),
                    user_id, today
                ))

            else:
                # Создаем новую запись
                insert_query = '''
                    INSERT INTO statistics (
                        user_id, date, total_sessions, total_focus_time,
                        avg_focus_score, avg_productivity_score,
                        total_warnings, total_blocks, total_distractions
                    ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?)
                '''

                self.execute_query(insert_query, (
                    user_id, today,
                    session_data.get('duration', 0),
                    session_data.get('focus_score', 0),
                    session_data.get('productivity_score', 0),
                    session_data.get('warnings', 0),
                    session_data.get('blocks', 0),
                    session_data.get('distractions', 0)
                ))

            # Обновляем общую статистику пользователя
            user_update_query = '''
                UPDATE users 
                SET total_sessions = total_sessions + 1,
                    total_focus_time = total_focus_time + ?,
                    experience = experience + ?
                WHERE id = ?
            '''

            # Рассчитываем опыт
            exp_gained = self.calculate_experience(session_data)

            self.execute_query(user_update_query, (
                session_data.get('duration', 0),
                exp_gained,
                user_id
            ))

            self.commit()
            self.database_updated.emit('statistics')
            self.database_updated.emit('users')

            self.logger.info(f"Обновлена статистика для пользователя {user_id}")

        except Exception as e:
            self.logger.error(f"Ошибка обновления статистики: {e}")

    def calculate_experience(self, session_data: Dict) -> int:
        """Расчет опыта за сессию"""
        try:
            duration = session_data.get('duration', 0)
            focus_score = session_data.get('focus_score', 0)
            productivity_score = session_data.get('productivity_score', 0)
            warnings = session_data.get('warnings', 0)
            blocks = session_data.get('blocks', 0)

            # Базовый опыт
            exp = duration * 2

            # Бонусы
            if focus_score > 80:
                exp += focus_score * 0.5

            if productivity_score > 80:
                exp += productivity_score * 0.3

            if blocks == 0:
                exp += 50

            # Штрафы
            exp -= warnings * 10
            exp -= blocks * 20

            return max(10, int(exp))

        except Exception as e:
            self.logger.error(f"Ошибка расчета опыта: {e}")
            return 10

    def get_user_statistics(self, user_id: int, start_date: str = None,
                           end_date: str = None) -> Dict:
        """Получение статистики пользователя за период"""
        try:
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=30)).date().isoformat()
            if end_date is None:
                end_date = datetime.now().date().isoformat()

            query = '''
                SELECT 
                    SUM(total_sessions) as total_sessions,
                    SUM(total_focus_time) as total_focus_time,
                    AVG(avg_focus_score) as avg_focus_score,
                    AVG(avg_productivity_score) as avg_productivity_score,
                    SUM(total_warnings) as total_warnings,
                    SUM(total_blocks) as total_blocks,
                    SUM(total_distractions) as total_distractions
                FROM statistics 
                WHERE user_id = ? AND date BETWEEN ? AND ?
            '''

            stats = self.execute_query(query, (user_id, start_date, end_date), fetch_one=True)

            if stats:
                result = dict(stats)

                # Дополнительные расчеты
                result['avg_focus_score'] = round(result['avg_focus_score'] or 0, 1)
                result['avg_productivity_score'] = round(result['avg_productivity_score'] or 0, 1)

                # Рассчитываем продуктивность
                if result['total_focus_time'] > 0:
                    result['productivity_score'] = min(100,
                        (result['total_focus_time'] / (result['total_focus_time'] +
                         result['total_distractions'] * 5)) * 100)
                else:
                    result['productivity_score'] = 0

                return result

            return {
                'total_sessions': 0,
                'total_focus_time': 0,
                'avg_focus_score': 0,
                'avg_productivity_score': 0,
                'total_warnings': 0,
                'total_blocks': 0,
                'total_distractions': 0,
                'productivity_score': 0
            }

        except Exception as e:
            self.logger.error(f"Ошибка получения статистики: {e}")
            return {}

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С СОБЫТИЯМИ ==========

    def log_event(self, session_id: int, event_type: str,
                 event_data: Any = None, severity: str = 'info'):
        """Логирование события"""
        try:
            if event_data and not isinstance(event_data, str):
                event_data = json.dumps(event_data, ensure_ascii=False)

            query = '''
                INSERT INTO events (session_id, event_type, event_data, severity)
                VALUES (?, ?, ?, ?)
            '''

            self.execute_query(query, (session_id, event_type, event_data, severity))
            self.commit()

            self.database_updated.emit('events')

        except Exception as e:
            self.logger.error(f"Ошибка логирования события: {e}")

    def get_session_events(self, session_id: int,
                          event_type: str = None) -> List[Dict]:
        """Получение событий сессии"""
        try:
            if event_type:
                query = '''
                    SELECT * FROM events 
                    WHERE session_id = ? AND event_type = ?
                    ORDER BY timestamp DESC
                '''
                events = self.execute_query(query, (session_id, event_type), fetch_all=True)
            else:
                query = '''
                    SELECT * FROM events 
                    WHERE session_id = ?
                    ORDER BY timestamp DESC
                '''
                events = self.execute_query(query, (session_id,), fetch_all=True)

            return [dict(event) for event in events]

        except Exception as e:
            self.logger.error(f"Ошибка получения событий: {e}")
            return []

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С УСТРОЙСТВАМИ ==========

    def register_device(self, device_id: str, device_type: str,
                       device_name: str = None, ip_address: str = None,
                       mac_address: str = None) -> int:
        """Регистрация устройства"""
        try:
            query = '''
                INSERT OR REPLACE INTO devices 
                (device_id, device_type, device_name, ip_address, mac_address, last_seen)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            '''

            device_db_id = self.execute_query(query, (
                device_id, device_type, device_name, ip_address, mac_address
            ))

            self.commit()
            self.database_updated.emit('devices')

            self.logger.info(f"Зарегистрировано устройство: {device_id}")

            return device_db_id

        except Exception as e:
            self.logger.error(f"Ошибка регистрации устройства: {e}")
            raise

    def update_device_status(self, device_id: str, is_connected: bool,
                           connection_type: str = None):
        """Обновление статуса устройства"""
        try:
            query = '''
                UPDATE devices 
                SET is_connected = ?, 
                    connection_type = ?,
                    last_seen = CURRENT_TIMESTAMP
                WHERE device_id = ?
            '''

            self.execute_query(query, (is_connected, connection_type, device_id))
            self.commit()

            self.database_updated.emit('devices')

        except Exception as e:
            self.logger.error(f"Ошибка обновления статуса устройства: {e}")

    def get_connected_devices(self) -> List[Dict]:
        """Получение подключенных устройств"""
        try:
            query = '''
                SELECT * FROM devices 
                WHERE is_connected = 1
                ORDER BY last_seen DESC
            '''

            devices = self.execute_query(query, fetch_all=True)
            return [dict(device) for device in devices]

        except Exception as e:
            self.logger.error(f"Ошибка получения устройств: {e}")
            return []

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С ДОСТИЖЕНИЯМИ ==========

    def unlock_achievement(self, user_id: int, achievement_id: str,
                          achievement_name: str,
                          achievement_description: str = None):
        """Разблокировка достижения"""
        try:
            query = '''
                INSERT OR REPLACE INTO achievements 
                (user_id, achievement_id, achievement_name, 
                 achievement_description, is_unlocked, unlocked_at)
                VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
            '''

            self.execute_query(query, (
                user_id, achievement_id, achievement_name,
                achievement_description
            ))

            self.commit()
            self.database_updated.emit('achievements')

            self.logger.info(f"Разблокировано достижение: {achievement_name} для пользователя {user_id}")

        except Exception as e:
            self.logger.error(f"Ошибка разблокировки достижения: {e}")

    def get_user_achievements(self, user_id: int) -> List[Dict]:
        """Получение достижений пользователя"""
        try:
            query = '''
                SELECT * FROM achievements 
                WHERE user_id = ? AND is_unlocked = 1
                ORDER BY unlocked_at DESC
            '''

            achievements = self.execute_query(query, (user_id,), fetch_all=True)
            return [dict(achievement) for achievement in achievements]

        except Exception as e:
            self.logger.error(f"Ошибка получения достижений: {e}")
            return []

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С НАСТРОЙКАМИ ==========

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Получение настройки"""
        try:
            query = '''
                SELECT setting_value, setting_type 
                FROM settings 
                WHERE setting_key = ?
            '''

            setting = self.execute_query(query, (key,), fetch_one=True)

            if setting:
                value = setting['setting_value']
                type_ = setting['setting_type']

                # Преобразование типа
                if type_ == 'integer':
                    return int(value) if value else default
                elif type_ == 'float':
                    return float(value) if value else default
                elif type_ == 'boolean':
                    return value.lower() == 'true' if value else default
                elif type_ == 'json':
                    return json.loads(value) if value else default
                else:
                    return value if value else default

            return default

        except Exception as e:
            self.logger.error(f"Ошибка получения настройки: {e}")
            return default

    def set_setting(self, key: str, value: Any, type_: str = 'string',
                   category: str = 'general', description: str = None):
        """Установка настройки"""
        try:
            # Преобразование значения в строку
            if type_ == 'integer':
                str_value = str(int(value))
            elif type_ == 'float':
                str_value = str(float(value))
            elif type_ == 'boolean':
                str_value = 'true' if value else 'false'
            elif type_ == 'json':
                str_value = json.dumps(value, ensure_ascii=False)
            else:
                str_value = str(value) if value is not None else ''

            query = '''
                INSERT OR REPLACE INTO settings 
                (setting_key, setting_value, setting_type, category, description, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            '''

            self.execute_query(query, (key, str_value, type_, category, description))
            self.commit()

            self.database_updated.emit('settings')

        except Exception as e:
            self.logger.error(f"Ошибка установки настройки: {e}")
            raise

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С ЛОГАМИ ==========

    def log_to_database(self, level: str, message: str,
                       source: str = None, user_id: int = None):
        """Логирование в базу данных"""
        try:
            query = '''
                INSERT INTO logs (log_level, log_message, log_source, user_id)
                VALUES (?, ?, ?, ?)
            '''

            self.execute_query(query, (level, message, source, user_id))
            self.commit()

            # Очищаем старые логи (храним только последние 10000 записей)
            cleanup_query = '''
                DELETE FROM logs 
                WHERE id NOT IN (
                    SELECT id FROM logs 
                    ORDER BY timestamp DESC 
                    LIMIT 10000
                )
            '''

            self.execute_query(cleanup_query)
            self.commit()

        except Exception as e:
            self.logger.error(f"Ошибка логирования в БД: {e}")

    # ========== МЕТОДЫ ДЛЯ РЕЗЕРВНОГО КОПИРОВАНИЯ ==========

    def create_backup(self, backup_name: str = None,
                     backup_type: str = 'full') -> str:
        """Создание резервной копии базы данных"""
        try:
            if backup_name is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_name = f"backup_{timestamp}.db"

            backup_path = os.path.join(self.backup_dir, backup_name)

            # Создаем копию базы данных
            if os.path.exists(self.database_file):
                import shutil
                shutil.copy2(self.database_file, backup_path)

                # Шифруем если включено
                if self.enable_encryption:
                    with open(backup_path, 'rb') as f:
                        data = f.read()

                    encrypted = self.security.encrypt_data(data)

                    with open(backup_path, 'wb') as f:
                        f.write(encrypted)

                # Записываем информацию о бэкапе
                backup_size = os.path.getsize(backup_path)

                query = '''
                    INSERT INTO backups (backup_name, backup_path, backup_size, backup_type)
                    VALUES (?, ?, ?, ?)
                '''

                self.execute_query(query, (backup_name, backup_path, backup_size, backup_type))
                self.commit()

                self.logger.success(f"Создана резервная копия: {backup_path}")

                return backup_path

            return None

        except Exception as e:
            self.logger.error(f"Ошибка создания резервной копии: {e}")
            return None

    def restore_backup(self, backup_path: str) -> bool:
        """Восстановление из резервной копии"""
        try:
            if not os.path.exists(backup_path):
                self.logger.error(f"Файл резервной копии не найден: {backup_path}")
                return False

            # Создаем резервную копию текущей БД
            self.create_backup(backup_type='pre_restore')

            # Закрываем текущее соединение
            self.close()

            # Восстанавливаем из резервной копии
            if self.enable_encryption:
                # Расшифровываем
                with open(backup_path, 'rb') as f:
                    encrypted = f.read()

                decrypted = self.security.decrypt_data(encrypted)

                with open(self.database_file, 'wb') as f:
                    f.write(decrypted)
            else:
                import shutil
                shutil.copy2(backup_path, self.database_file)

            # Переоткрываем соединение
            self.init_database()

            self.logger.success(f"Восстановлено из резервной копии: {backup_path}")
            return True

        except Exception as e:
            self.logger.error(f"Ошибка восстановления из резервной копии: {e}")

            # Пробуем переоткрыть соединение
            try:
                self.init_database()
            except:
                pass

            return False

    # ========== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ==========

    def hash_password(self, password: str) -> str:
        """Хэширование пароля"""
        try:
            import hashlib
            import secrets

            # Генерируем соль
            salt = secrets.token_bytes(16)

            # Хэшируем пароль с солью
            password_hash = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt,
                100000
            )

            # Сохраняем соль и хэш
            return salt.hex() + password_hash.hex()

        except Exception as e:
            self.logger.error(f"Ошибка хэширования пароля: {e}")
            raise

    def verify_password(self, password: str, stored_hash: str) -> bool:
        """Проверка пароля"""
        try:
            import hashlib

            # Извлекаем соль и хэш
            salt = bytes.fromhex(stored_hash[:32])
            stored_password_hash = bytes.fromhex(stored_hash[32:])

            # Хэшируем введенный пароль с той же солью
            password_hash = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt,
                100000
            )

            return password_hash == stored_password_hash

        except Exception as e:
            self.logger.error(f"Ошибка проверки пароля: {e}")
            return False

    def optimize_database(self):
        """Оптимизация базы данных"""
        try:
            # Выполняем VACUUM для освобождения пространства
            self.cursor.execute("VACUUM")

            # Анализируем базу для оптимизации запросов
            self.cursor.execute("ANALYZE")

            self.connection.commit()

            self.logger.success("База данных оптимизирована")

        except Exception as e:
            self.logger.error(f"Ошибка оптимизации БД: {e}")

    def get_database_info(self) -> Dict:
        """Получение информации о базе данных"""
        try:
            info = {}

            # Размер файла
            if os.path.exists(self.database_file):
                info['file_size'] = os.path.getsize(self.database_file)

            # Количество записей в таблицах
            tables = ['users', 'sessions', 'events', 'devices',
                     'achievements', 'statistics', 'settings', 'logs']

            for table in tables:
                query = f"SELECT COUNT(*) as count FROM {table}"
                result = self.execute_query(query, fetch_one=True)
                info[f'{table}_count'] = result['count'] if result else 0

            # Версия SQLite
            result = self.execute_query("SELECT sqlite_version() as version", fetch_one=True)
            info['sqlite_version'] = result['version'] if result else 'unknown'

            return info

        except Exception as e:
            self.logger.error(f"Ошибка получения информации о БД: {e}")
            return {}

    def close(self):
        """Закрытие соединения с БД"""
        try:
            if self.connection:
                self.optimize_database()
                self.connection.close()
                self.logger.info("Соединение с БД закрыто")
        except Exception as e:
            self.logger.error(f"Ошибка закрытия БД: {e}")

# ============================================================
# СИСТЕМА ИСКУССТВЕННОГО ИНТЕЛЛЕКТА
# ============================================================

class AIManager(QObject):
    """Менеджер искусственного интеллекта"""

    ai_prediction = Signal(str, dict, name="ai_prediction")  # prediction_type, data
    ai_alert = Signal(str, str, name="ai_alert")  # alert_type, message

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = Logger()
        self.config = ConfigManager()

        # Модели ИИ
        self.models = {}
        self.model_path = "models"

        # Данные для обучения
        self.training_data = []
        self.prediction_history = []

        # Настройки ИИ
        self.enable_fatigue_detection = self.config.get('monitoring.fatigue_detection', True)
        self.enable_distraction_detection = self.config.get('monitoring.distraction_detection', True)
        self.enable_productivity_prediction = True
        self.enable_behavior_analysis = True

        # Пороги
        self.fatigue_threshold = self.config.get('DEFAULTS.fatigue_threshold', 5)
        self.distraction_threshold = self.config.get('DEFAULTS.distraction_threshold', 10)
        self.focus_threshold = self.config.get('DEFAULTS.focus_threshold', 70)

        self.init_ai_system()

    def init_ai_system(self):
        """Инициализация системы ИИ"""
        try:
            # Создаем директории для моделей
            os.makedirs(self.model_path, exist_ok=True)

            # Загружаем или создаем модели
            self.load_or_create_models()

            # Инициализируем сбор данных
            self.data_collection_timer = QTimer()
            self.data_collection_timer.timeout.connect(self.collect_training_data)
            self.data_collection_timer.start(60000)  # Каждую минуту

            # Таймер для предсказаний
            self.prediction_timer = QTimer()
            self.prediction_timer.timeout.connect(self.run_predictions)
            self.prediction_timer.start(30000)  # Каждые 30 секунд

            self.logger.success("Система ИИ инициализирована")

        except Exception as e:
            self.logger.error(f"Ошибка инициализации ИИ: {e}")

    def load_or_create_models(self):
        """Загрузка или создание моделей ИИ"""
        try:
            # Проверяем наличие библиотек машинного обучения
            try:
                import numpy as np
                from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
                from sklearn.preprocessing import StandardScaler
                import joblib

                self.ml_available = True

            except ImportError:
                self.logger.warning("Библиотеки машинного обучения не установлены")
                self.ml_available = False
                return

            # Модель для предсказания усталости
            fatigue_model_path = os.path.join(self.model_path, 'fatigue_model.joblib')
            if os.path.exists(fatigue_model_path):
                self.models['fatigue'] = joblib.load(fatigue_model_path)
                self.logger.info("Модель усталости загружена")
            else:
                # Создаем простую модель
                from sklearn.ensemble import RandomForestClassifier
                self.models['fatigue'] = RandomForestClassifier(n_estimators=10)
                self.logger.info("Создана новая модель усталости")

            # Модель для предсказания продуктивности
            productivity_model_path = os.path.join(self.model_path, 'productivity_model.joblib')
            if os.path.exists(productivity_model_path):
                self.models['productivity'] = joblib.load(productivity_model_path)
                self.logger.info("Модель продуктивности загружена")
            else:
                from sklearn.ensemble import RandomForestRegressor
                self.models['productivity'] = RandomForestRegressor(n_estimators=10)
                self.logger.info("Создана новая модель продуктивности")

            # Модель для анализа поведения
            behavior_model_path = os.path.join(self.model_path, 'behavior_model.joblib')
            if os.path.exists(behavior_model_path):
                self.models['behavior'] = joblib.load(behavior_model_path)
                self.logger.info("Модель поведения загружена")
            else:
                from sklearn.cluster import KMeans
                self.models['behavior'] = KMeans(n_clusters=3)
                self.logger.info("Создана новая модель поведения")

            # Scaler для нормализации данных
            scaler_path = os.path.join(self.model_path, 'scaler.joblib')
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
                self.logger.info("Scaler загружен")
            else:
                self.scaler = StandardScaler()
                self.logger.info("Создан новый scaler")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки моделей: {e}")
            self.ml_available = False

    def collect_training_data(self):
        """Сбор данных для обучения"""
        if not self.ml_available:
            return

        try:
            import numpy as np

            # Собираем системные данные
            data_point = {
                'timestamp': datetime.now().isoformat(),
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory_percent': psutil.virtual_memory().percent,
                'process_count': len(psutil.pids()),
                'user_active': self.is_user_active(),
                'time_of_day': datetime.now().hour,
                'day_of_week': datetime.now().weekday(),
                'session_duration': self.get_current_session_duration()
            }

            # Добавляем в историю
            self.training_data.append(data_point)

            # Ограничиваем размер истории
            if len(self.training_data) > 1000:
                self.training_data = self.training_data[-1000:]

            self.logger.debug(f"Собраны данные для обучения: {len(self.training_data)} точек")

        except Exception as e:
            self.logger.error(f"Ошибка сбора данных: {e}")

    def is_user_active(self) -> bool:
        """Проверка активности пользователя"""
        try:
            # Пользователь активен, если последний ввод (мышь/клавиатура) был меньше минуты назад
            if sys.platform != "win32":
                return True

            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

            info = LASTINPUTINFO()
            info.cbSize = ctypes.sizeof(LASTINPUTINFO)
            if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
                return True
            idle_ms = (ctypes.windll.kernel32.GetTickCount() - info.dwTime) & 0xFFFFFFFF
            return idle_ms < 60000

        except Exception as e:
            self.logger.error(f"Ошибка проверки активности: {e}")
            return True

    def get_current_session_duration(self) -> int:
        """Получение длительности текущей сессии"""
        # В реальной системе здесь была бы логика получения
        # длительности из менеджера сессий
        return 0

    def run_predictions(self):
        """Запуск предсказаний"""
        if not self.ml_available or len(self.training_data) < 10:
            return

        try:
            # Анализ усталости
            if self.enable_fatigue_detection:
                fatigue_prediction = self.predict_fatigue()
                if fatigue_prediction:
                    self.ai_prediction.emit('fatigue', fatigue_prediction)

            # Анализ продуктивности
            if self.enable_productivity_prediction:
                productivity_prediction = self.predict_productivity()
                if productivity_prediction:
                    self.ai_prediction.emit('productivity', productivity_prediction)

            # Анализ поведения
            if self.enable_behavior_analysis:
                behavior_analysis = self.analyze_behavior()
                if behavior_analysis:
                    self.ai_prediction.emit('behavior', behavior_analysis)

            # Анализ отвлечений
            if self.enable_distraction_detection:
                distraction_prediction = self.predict_distractions()
                if distraction_prediction:
                    self.ai_prediction.emit('distraction', distraction_prediction)

        except Exception as e:
            self.logger.error(f"Ошибка выполнения предсказаний: {e}")

    def predict_fatigue(self) -> Optional[Dict]:
        """Предсказание усталости"""
        try:
            import numpy as np

            # Используем последние 10 точек данных
            recent_data = self.training_data[-10:] if len(self.training_data) >= 10 else self.training_data

            # Извлекаем признаки
            features = []
            for data_point in recent_data:
                features.extend([
                    data_point['cpu_percent'],
                    data_point['memory_percent'],
                    data_point['process_count'],
                    1 if data_point['user_active'] else 0,
                    data_point['time_of_day'],
                    data_point['day_of_week'],
                    data_point['session_duration']
                ])

            # Дополняем до фиксированного размера
            expected_size = 10 * 7  # 10 точек * 7 признаков
            if len(features) < expected_size:
                features.extend([0] * (expected_size - len(features)))
            elif len(features) > expected_size:
                features = features[:expected_size]

            features_array = np.array(features).reshape(1, -1)

            # Масштабирование
            if hasattr(self, 'scaler'):
                features_scaled = self.scaler.transform(features_array)
            else:
                features_scaled = features_array

            # Предсказание
            if 'fatigue' in self.models:
                prediction = self.models['fatigue'].predict(features_scaled)
                probability = self.models['fatigue'].predict_proba(features_scaled)

                fatigue_level = float(prediction[0])
                confidence = float(np.max(probability[0]))

                result = {
                    'fatigue_level': fatigue_level,
                    'confidence': confidence,
                    'threshold': self.fatigue_threshold,
                    'is_fatigued': fatigue_level > self.fatigue_threshold,
                    'timestamp': datetime.now().isoformat()
                }

                if result['is_fatigued']:
                    self.ai_alert.emit('fatigue',
                        f"Обнаружена усталость (уровень: {fatigue_level:.2f})")

                return result

            return None

        except Exception as e:
            self.logger.error(f"Ошибка предсказания усталости: {e}")
            return None

    def predict_productivity(self) -> Optional[Dict]:
        """Предсказание продуктивности"""
        try:
            import numpy as np

            # Используем последние 5 точек данных
            recent_data = self.training_data[-5:] if len(self.training_data) >= 5 else self.training_data

            # Извлекаем признаки
            features = []
            for data_point in recent_data:
                features.extend([
                    data_point['cpu_percent'],
                    data_point['memory_percent'],
                    data_point['process_count'],
                    1 if data_point['user_active'] else 0,
                    data_point['time_of_day']
                ])

            # Дополняем до фиксированного размера
            expected_size = 5 * 5  # 5 точек * 5 признаков
            if len(features) < expected_size:
                features.extend([0] * (expected_size - len(features)))
            elif len(features) > expected_size:
                features = features[:expected_size]

            features_array = np.array(features).reshape(1, -1)

            # Масштабирование
            if hasattr(self, 'scaler'):
                features_scaled = self.scaler.transform(features_array)
            else:
                features_scaled = features_array

            # Предсказание
            if 'productivity' in self.models:
                prediction = self.models['productivity'].predict(features_scaled)

                productivity_score = float(prediction[0])

                # Нормализуем до 0-100
                productivity_normalized = max(0, min(100, productivity_score * 10))

                result = {
                    'productivity_score': productivity_normalized,
                    'predicted_score': productivity_score,
                    'threshold': self.focus_threshold,
                    'is_productive': productivity_normalized > self.focus_threshold,
                    'timestamp': datetime.now().isoformat()
                }

                if not result['is_productive']:
                    self.ai_alert.emit('productivity',
                        f"Низкая продуктивность (оценка: {productivity_normalized:.1f}%)")

                return result

            return None

        except Exception as e:
            self.logger.error(f"Ошибка предсказания продуктивности: {e}")
            return None

    def analyze_behavior(self) -> Optional[Dict]:
        """Анализ поведения пользователя"""
        try:
            import numpy as np

            if len(self.training_data) < 20:
                return None

            # Используем последние 20 точек для кластеризации
            features = []
            for data_point in self.training_data[-20:]:
                features.append([
                    data_point['cpu_percent'],
                    data_point['memory_percent'],
                    data_point['user_active'],
                    data_point['time_of_day']
                ])

            features_array = np.array(features)

            # Масштабирование
            if hasattr(self, 'scaler'):
                features_scaled = self.scaler.transform(features_array)
            else:
                features_scaled = features_array

            # Кластеризация
            if 'behavior' in self.models:
                # Обучение модели если нужно
                if not hasattr(self.models['behavior'], 'cluster_centers_'):
                    self.models['behavior'].fit(features_scaled)

                # Предсказание кластера для последней точки
                last_point = features_scaled[-1].reshape(1, -1)
                cluster = self.models['behavior'].predict(last_point)[0]

                # Анализ паттернов
                pattern = self.identify_behavior_pattern(cluster, features_scaled)

                result = {
                    'behavior_cluster': int(cluster),
                    'behavior_pattern': pattern,
                    'cluster_centers': self.models['behavior'].cluster_centers_.tolist()
                        if hasattr(self.models['behavior'], 'cluster_centers_') else [],
                    'timestamp': datetime.now().isoformat()
                }

                return result

            return None

        except Exception as e:
            self.logger.error(f"Ошибка анализа поведения: {e}")
            return None

    def identify_behavior_pattern(self, cluster: int, features: np.ndarray) -> str:
        """Идентификация паттерна поведения"""
        try:
            patterns = {
                0: 'normal_work',
                1: 'intensive_work',
                2: 'distracted',
                3: 'idle'
            }

            if cluster in patterns:
                return patterns[cluster]

            # Анализ особенностей кластера
            cluster_points = features[self.models['behavior'].labels_ == cluster]

            if len(cluster_points) > 0:
                mean_features = np.mean(cluster_points, axis=0)

                # Определяем паттерн по средним значениям
                if mean_features[2] > 0.8:  # Высокая активность
                    if mean_features[0] > 0.7:  # Высокая загрузка CPU
                        return 'intensive_work'
                    else:
                        return 'normal_work'
                elif mean_features[2] < 0.3:  # Низкая активность
                    return 'idle'
                else:
                    return 'distracted'

            return 'unknown'

        except Exception as e:
            self.logger.error(f"Ошибка идентификации паттерна: {e}")
            return 'unknown'

    def predict_distractions(self) -> Optional[Dict]:
        """Предсказание отвлечений"""
        try:
            import numpy as np

            # Анализ паттернов поведения
            behavior_result = self.analyze_behavior()

            if behavior_result and behavior_result['behavior_pattern'] == 'distracted':
                # Собираем дополнительные данные
                distraction_data = {
                    'distraction_level': 75.0,  # Уровень отвлечения
                    'confidence': 0.8,
                    'pattern': behavior_result['behavior_pattern'],
                    'suggested_actions': [
                        'Сделать перерыв',
                        'Вернуться к задаче',
                        'Исключить мешающие приложения'
                    ],
                    'timestamp': datetime.now().isoformat()
                }

                if distraction_data['distraction_level'] > self.distraction_threshold:
                    self.ai_alert.emit('distraction',
                        f"Обнаружено отвлечение (уровень: {distraction_data['distraction_level']:.1f}%)")

                return distraction_data

            return None

        except Exception as e:
            self.logger.error(f"Ошибка предсказания отвлечений: {e}")
            return None

    def train_models(self):
        """Обучение моделей на собранных данных"""
        if not self.ml_available or len(self.training_data) < 50:
            return

        try:
            import numpy as np
            import joblib

            # Подготовка данных для обучения модели усталости
            X_fatigue = []
            y_fatigue = []

            for i, data_point in enumerate(self.training_data[:-1]):
                # Создаем признаки из текущей точки
                features = [
                    data_point['cpu_percent'],
                    data_point['memory_percent'],
                    data_point['process_count'],
                    1 if data_point['user_active'] else 0,
                    data_point['time_of_day'],
                    data_point['day_of_week']
                ]

                # Метка усталости (простая эвристика)
                next_point = self.training_data[i + 1]
                is_fatigued = (
                    next_point['user_active'] and
                    data_point['session_duration'] > 30 and
                    data_point['time_of_day'] > 14  # После 14:00
                )

                X_fatigue.append(features)
                y_fatigue.append(1 if is_fatigued else 0)

            if len(X_fatigue) > 10:
                X_fatigue_array = np.array(X_fatigue)
                y_fatigue_array = np.array(y_fatigue)

                # Обучение модели усталости
                if 'fatigue' in self.models:
                    self.models['fatigue'].fit(X_fatigue_array, y_fatigue_array)

                    # Сохраняем модель
                    joblib.dump(self.models['fatigue'],
                              os.path.join(self.model_path, 'fatigue_model.joblib'))

                    self.logger.info("Модель усталости переобучена")

            # Подготовка данных для обучения модели продуктивности
            X_productivity = []
            y_productivity = []

            for i, data_point in enumerate(self.training_data[:-1]):
                features = [
                    data_point['cpu_percent'],
                    data_point['memory_percent'],
                    1 if data_point['user_active'] else 0,
                    data_point['time_of_day']
                ]

                # Метка продуктивности
                next_point = self.training_data[i + 1]
                productivity_score = (
                    (1 if next_point['user_active'] else 0) * 0.7 +
                    (1 - next_point['cpu_percent'] / 100) * 0.3
                )

                X_productivity.append(features)
                y_productivity.append(productivity_score)

            if len(X_productivity) > 10:
                X_productivity_array = np.array(X_productivity)
                y_productivity_array = np.array(y_productivity)

                # Обучение модели продуктивности
                if 'productivity' in self.models:
                    self.models['productivity'].fit(X_productivity_array, y_productivity_array)

                    # Сохраняем модель
                    joblib.dump(self.models['productivity'],
                              os.path.join(self.model_path, 'productivity_model.joblib'))

                    self.logger.info("Модель продуктивности переобучена")

            # Обучение scaler
            all_features = []
            for data_point in self.training_data:
                all_features.append([
                    data_point['cpu_percent'],
                    data_point['memory_percent'],
                    data_point['process_count'],
                    1 if data_point['user_active'] else 0,
                    data_point['time_of_day'],
                    data_point['day_of_week']
                ])

            if len(all_features) > 10:
                all_features_array = np.array(all_features)
                self.scaler.fit(all_features_array)

                # Сохраняем scaler
                joblib.dump(self.scaler,
                          os.path.join(self.model_path, 'scaler.joblib'))

                self.logger.info("Scaler переобучен")

            self.logger.success("Модели ИИ успешно обучены")

        except Exception as e:
            self.logger.error(f"Ошибка обучения моделей: {e}")

    def save_models(self):
        """Сохранение моделей"""
        try:
            import joblib

            for model_name, model in self.models.items():
                model_path = os.path.join(self.model_path, f'{model_name}_model.joblib')
                joblib.dump(model, model_path)

            # Сохраняем scaler
            scaler_path = os.path.join(self.model_path, 'scaler.joblib')
            joblib.dump(self.scaler, scaler_path)

            self.logger.info("Модели ИИ сохранены")

        except Exception as e:
            self.logger.error(f"Ошибка сохранения моделей: {e}")

    def get_ai_insights(self) -> Dict:
        """Получение аналитических данных от ИИ"""
        try:
            insights = {
                'system_status': 'analyzing',
                'predictions': [],
                'recommendations': [],
                'statistics': {}
            }

            # Анализ усталости
            fatigue_result = self.predict_fatigue()
            if fatigue_result:
                insights['predictions'].append({
                    'type': 'fatigue',
                    'value': fatigue_result['fatigue_level'],
                    'is_alert': fatigue_result['is_fatigued']
                })

                if fatigue_result['is_fatigued']:
                    insights['recommendations'].append(
                        "Сделайте перерыв на 5-10 минут"
                    )

            # Анализ продуктивности
            productivity_result = self.predict_productivity()
            if productivity_result:
                insights['predictions'].append({
                    'type': 'productivity',
                    'value': productivity_result['productivity_score'],
                    'is_alert': not productivity_result['is_productive']
                })

                if not productivity_result['is_productive']:
                    insights['recommendations'].append(
                        "Устраните отвлекающие факторы"
                    )

            # Анализ поведения
            behavior_result = self.analyze_behavior()
            if behavior_result:
                insights['predictions'].append({
                    'type': 'behavior',
                    'value': behavior_result['behavior_pattern'],
                    'is_alert': behavior_result['behavior_pattern'] == 'distracted'
                })

            # Статистика
            insights['statistics'] = {
                'training_data_points': len(self.training_data),
                'prediction_history': len(self.prediction_history),
                'models_trained': len(self.models),
                'ai_enabled': self.ml_available
            }

            # Общая оценка
            if insights['predictions']:
                alert_count = sum(1 for p in insights['predictions'] if p.get('is_alert', False))

                if alert_count == 0:
                    insights['system_status'] = 'optimal'
                elif alert_count == 1:
                    insights['system_status'] = 'warning'
                else:
                    insights['system_status'] = 'critical'

            return insights

        except Exception as e:
            self.logger.error(f"Ошибка получения аналитики ИИ: {e}")
            return {
                'system_status': 'error',
                'predictions': [],
                'recommendations': [],
                'statistics': {}
            }

# ============================================================
# СИСТЕМА ГЕЙМИФИКАЦИИ
# ============================================================

class GamificationManager(QObject):
    """Менеджер геймификации"""

    achievement_unlocked = Signal(dict, name="achievement_unlocked")
    level_up = Signal(dict, name="level_up")
    reward_earned = Signal(dict, name="reward_earned")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = Logger()
        self.database = DatabaseManager()

        # Система достижений
        self.achievements = self.load_achievements()

        # Система уровней
        self.level_thresholds = self.calculate_level_thresholds()

        # Награды
        self.rewards = self.load_rewards()

        # Задания
        self.quests = self.load_quests()

        # Статистика
        self.user_stats = {}

        # Таймеры
        self.quest_check_timer = QTimer()
        self.quest_check_timer.timeout.connect(self.check_quests)
        self.quest_check_timer.start(60000)  # Каждую минуту

        self.logger.success("Система геймификации инициализирована")

    def load_achievements(self) -> Dict:
        """Загрузка системы достижений"""
        achievements = {
            'first_session': {
                'id': 'first_session',
                'name': 'Первая сессия',
                'description': 'Завершите первую сессию фокуса',
                'icon': '🎯',
                'points': 100,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('total_sessions', 0) >= 1
            },
            'focus_master': {
                'id': 'focus_master',
                'name': 'Мастер фокуса',
                'description': 'Достигните 95% фокуса в сессии',
                'icon': '🧠',
                'points': 250,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('best_focus_score', 0) >= 95
            },
            'marathon_runner': {
                'id': 'marathon_runner',
                'name': 'Марафонец',
                'description': 'Проведите сессию длительностью 2+ часа',
                'icon': '🏃',
                'points': 300,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('longest_session', 0) >= 120
            },
            'perfect_session': {
                'id': 'perfect_session',
                'name': 'Идеальная сессия',
                'description': 'Сессия с фокусом >90% без предупреждений',
                'icon': '⭐',
                'points': 500,
                'secret': False,
                'unlock_condition': lambda stats: (
                    stats.get('perfect_sessions', 0) >= 1
                )
            },
            'streak_7': {
                'id': 'streak_7',
                'name': 'Неделя фокуса',
                'description': '7 дней подряд с сессиями',
                'icon': '🔥',
                'points': 200,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('streak_days', 0) >= 7
            },
            'streak_30': {
                'id': 'streak_30',
                'name': 'Месяц фокуса',
                'description': '30 дней подряд с сессиями',
                'icon': '🌟',
                'points': 1000,
                'secret': True,
                'unlock_condition': lambda stats: stats.get('streak_days', 0) >= 30
            },
            'no_blocks': {
                'id': 'no_blocks',
                'name': 'Чистая работа',
                'description': '5 сессий без блокировок',
                'icon': '✅',
                'points': 150,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('sessions_without_blocks', 0) >= 5
            },
            'early_bird': {
                'id': 'early_bird',
                'name': 'Жаворонок',
                'description': 'Завершите сессию до 8 утра',
                'icon': '🐦',
                'points': 100,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('early_sessions', 0) >= 1
            },
            'night_owl': {
                'id': 'night_owl',
                'name': 'Сова',
                'description': 'Завершите сессию после 10 вечера',
                'icon': '🦉',
                'points': 100,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('late_sessions', 0) >= 1
            },
            'session_master': {
                'id': 'session_master',
                'name': 'Мастер сессий',
                'description': 'Завершите 50 сессий',
                'icon': '🏆',
                'points': 750,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('total_sessions', 0) >= 50
            },
            'time_lord': {
                'id': 'time_lord',
                'name': 'Повелитель времени',
                'description': 'Накопите 1000 минут фокуса',
                'icon': '⏰',
                'points': 1000,
                'secret': True,
                'unlock_condition': lambda stats: stats.get('total_focus_time', 0) >= 1000
            },
            'focus_pro': {
                'id': 'focus_pro',
                'name': 'Профи фокуса',
                'description': 'Достигните 98% фокуса',
                'icon': '🎖️',
                'points': 800,
                'secret': True,
                'unlock_condition': lambda stats: stats.get('best_focus_score', 0) >= 98
            },
            'productivity_guru': {
                'id': 'productivity_guru',
                'name': 'Гуру продуктивности',
                'description': 'Достигните 95% продуктивности',
                'icon': '📈',
                'points': 600,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('best_productivity_score', 0) >= 95
            },
            'weekend_warrior': {
                'id': 'weekend_warrior',
                'name': 'Воитель выходного дня',
                'description': 'Завершите сессию в выходной день',
                'icon': '🗡️',
                'points': 150,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('weekend_sessions', 0) >= 1
            },
            'multitasker': {
                'id': 'multitasker',
                'name': 'Мультизадачник',
                'description': 'Завершите 3 сессии за день',
                'icon': '🔄',
                'points': 200,
                'secret': False,
                'unlock_condition': lambda stats: stats.get('sessions_per_day_max', 0) >= 3
            }
        }

        return achievements

    def load_rewards(self) -> Dict:
        """Загрузка системы наград"""
        rewards = {
            'level_up': {
                'type': 'level',
                'name': 'Повышение уровня',
                'description': 'Вы достигли нового уровня!',
                'icon': '⬆️',
                'rewards': {
                    'experience': 100,
                    'badge': True
                }
            },
            'achievement': {
                'type': 'achievement',
                'name': 'Новое достижение',
                'description': 'Вы разблокировали достижение!',
                'icon': '🏅',
                'rewards': {
                    'experience': 50,
                    'points': 'achievement_points'
                }
            },
            'daily_streak': {
                'type': 'streak',
                'name': 'Ежедневная серия',
                'description': 'Поддерживайте серию дней!',
                'icon': '🔥',
                'rewards': {
                    'experience': 25,
                    'multiplier': 1.1
                }
            },
            'perfect_day': {
                'type': 'perfect',
                'name': 'Идеальный день',
                'description': 'Выполнены все дневные цели!',
                'icon': '⭐',
                'rewards': {
                    'experience': 200,
                    'badge': True
                }
            },
            'weekly_challenge': {
                'type': 'weekly',
                'name': 'Недельное испытание',
                'description': 'Завершено недельное испытание!',
                'icon': '📅',
                'rewards': {
                    'experience': 500,
                    'special_badge': True
                }
            }
        }

        return rewards

    def load_quests(self) -> Dict:
        """Загрузка системы заданий"""
        quests = {
            'daily': [
                {
                    'id': 'daily_session',
                    'name': 'Дневная сессия',
                    'description': 'Завершите хотя бы одну сессию сегодня',
                    'goal': 1,
                    'progress': 0,
                    'reward': 50,
                    'icon': '🎯',
                    'active': True
                },
                {
                    'id': 'daily_focus',
                    'name': 'Дневной фокус',
                    'description': 'Достигните 80%+ фокуса в сессии',
                    'goal': 1,
                    'progress': 0,
                    'reward': 75,
                    'icon': '🧠',
                    'active': True
                },
                {
                    'id': 'daily_time',
                    'name': 'Время фокуса',
                    'description': 'Накопите 60+ минут фокуса',
                    'goal': 60,
                    'progress': 0,
                    'reward': 100,
                    'icon': '⏱️',
                    'active': True
                },
                {
                    'id': 'daily_no_blocks',
                    'name': 'Чистый день',
                    'description': 'Завершите день без блокировок',
                    'goal': 1,
                    'progress': 0,
                    'reward': 150,
                    'icon': '✅',
                    'active': True
                }
            ],
            'weekly': [
                {
                    'id': 'weekly_sessions',
                    'name': 'Недельные сессии',
                    'description': 'Завершите 5 сессий за неделю',
                    'goal': 5,
                    'progress': 0,
                    'reward': 500,
                    'icon': '📅',
                    'active': True
                },
                {
                    'id': 'weekly_time',
                    'name': 'Недельное время',
                    'description': 'Накопите 300+ минут фокуса за неделю',
                    'goal': 300,
                    'progress': 0,
                    'reward': 750,
                    'icon': '⏰',
                    'active': True
                },
                {
                    'id': 'weekly_streak',
                    'name': 'Недельная серия',
                    'description': 'Поддерживайте серию 7 дней',
                    'goal': 7,
                    'progress': 0,
                    'reward': 1000,
                    'icon': '🔥',
                    'active': True
                }
            ],
            'special': [
                {
                    'id': 'special_marathon',
                    'name': 'Марафон',
                    'description': 'Завершите сессию 120+ минут',
                    'goal': 1,
                    'progress': 0,
                    'reward': 300,
                    'icon': '🏃',
                    'active': True
                },
                {
                    'id': 'special_perfect',
                    'name': 'Совершенство',
                    'description': 'Сессия с 100% фокусом',
                    'goal': 1,
                    'progress': 0,
                    'reward': 1000,
                    'icon': '💯',
                    'active': True
                }
            ]
        }

        return quests

    def calculate_level_thresholds(self) -> Dict[int, int]:
        """Расчет порогов для уровней"""
        thresholds = {}

        # Экспоненциальное увеличение опыта для уровней
        base_exp = 100

        for level in range(1, 101):
            if level == 1:
                thresholds[level] = 0
            else:
                # Формула: предыдущий порог + base_exp * (уровень - 1) * 1.5
                prev_threshold = thresholds[level - 1]
                thresholds[level] = prev_threshold + int(base_exp * (level - 1) * 1.5)

        return thresholds

    def update_user_stats(self, user_id: int, session_data: Dict = None):
        """Обновление статистики пользователя"""
        try:
            if user_id not in self.user_stats:
                self.user_stats[user_id] = {
                    'total_sessions': 0,
                    'total_focus_time': 0,
                    'best_focus_score': 0,
                    'best_productivity_score': 0,
                    'longest_session': 0,
                    'perfect_sessions': 0,
                    'sessions_without_blocks': 0,
                    'early_sessions': 0,
                    'late_sessions': 0,
                    'weekend_sessions': 0,
                    'sessions_per_day': {},
                    'current_streak': 0,
                    'best_streak': 0,
                    'last_session_date': None,
                    'achievements_unlocked': set(),
                    'total_experience': 0,
                    'level': 1,
                    'quests_completed': []
                }

            stats = self.user_stats[user_id]

            if session_data:
                # Обновление статистики на основе данных сессии
                stats['total_sessions'] += 1
                stats['total_focus_time'] += session_data.get('duration', 0)

                focus_score = session_data.get('focus_score', 0)
                if focus_score > stats['best_focus_score']:
                    stats['best_focus_score'] = focus_score

                productivity_score = session_data.get('productivity_score', 0)
                if productivity_score > stats['best_productivity_score']:
                    stats['best_productivity_score'] = productivity_score

                duration = session_data.get('duration', 0)
                if duration > stats['longest_session']:
                    stats['longest_session'] = duration

                # Проверка идеальной сессии
                if (focus_score >= 90 and
                    session_data.get('warnings', 0) == 0 and
                    session_data.get('blocks', 0) == 0):
                    stats['perfect_sessions'] += 1

                # Проверка сессий без блокировок
                if session_data.get('blocks', 0) == 0:
                    stats['sessions_without_blocks'] += 1
                else:
                    stats['sessions_without_blocks'] = 0

                # Проверка времени суток
                session_time = datetime.now()
                hour = session_time.hour

                if hour < 8:  # До 8 утра
                    stats['early_sessions'] += 1
                elif hour >= 22:  # После 10 вечера
                    stats['late_sessions'] += 1

                # Проверка выходных
                if session_time.weekday() >= 5:  # Суббота или воскресенье
                    stats['weekend_sessions'] += 1

                # Обновление серии дней
                today = session_time.date()
                last_date = stats['last_session_date']

                if last_date:
                    if today == last_date:
                        # Уже была сессия сегодня
                        pass
                    elif (today - last_date).days == 1:
                        # Последовательные дни
                        stats['current_streak'] += 1
                        if stats['current_streak'] > stats['best_streak']:
                            stats['best_streak'] = stats['current_streak']
                    else:
                        # Разрыв в серии
                        stats['current_streak'] = 1
                else:
                    # Первая сессия
                    stats['current_streak'] = 1

                stats['last_session_date'] = today

                # Сессии по дням
                date_str = today.isoformat()
                if date_str not in stats['sessions_per_day']:
                    stats['sessions_per_day'][date_str] = 0
                stats['sessions_per_day'][date_str] += 1

                # Максимальное количество сессий в день
                max_sessions = max(stats['sessions_per_day'].values())
                stats['sessions_per_day_max'] = max_sessions

            # Проверка достижений
            self.check_achievements(user_id, stats)

            # Проверка повышения уровня
            self.check_level_up(user_id, stats)

            # Проверка заданий
            self.check_quests_progress(user_id, stats)

        except Exception as e:
            self.logger.error(f"Ошибка обновления статистики: {e}")

    def check_achievements(self, user_id: int, stats: Dict):
        """Проверка достижений пользователя"""
        try:
            unlocked_achievements = []

            for achievement_id, achievement in self.achievements.items():
                if achievement_id not in stats['achievements_unlocked']:
                    if achievement['unlock_condition'](stats):
                        # Разблокировка достижения
                        stats['achievements_unlocked'].add(achievement_id)
                        unlocked_achievements.append(achievement)

                        # Сохраняем в базу данных
                        self.database.unlock_achievement(
                            user_id,
                            achievement_id,
                            achievement['name'],
                            achievement['description']
                        )

                        # Начисляем награды
                        reward_data = {
                            'type': 'achievement',
                            'achievement': achievement,
                            'user_id': user_id,
                            'timestamp': datetime.now().isoformat(),
                            'rewards': {
                                'experience': achievement['points'],
                                'points': achievement['points']
                            }
                        }

                        self.reward_earned.emit(reward_data)

                        # Отправляем событие
                        achievement_event = {
                            'id': achievement_id,
                            'name': achievement['name'],
                            'description': achievement['description'],
                            'icon': achievement['icon'],
                            'points': achievement['points'],
                            'timestamp': datetime.now().isoformat(),
                            'user_id': user_id
                        }

                        self.achievement_unlocked.emit(achievement_event)
                        self.logger.info(f"Разблокировано достижение: {achievement['name']}")

            return unlocked_achievements

        except Exception as e:
            self.logger.error(f"Ошибка проверки достижений: {e}")
            return []

    def check_level_up(self, user_id: int, stats: Dict):
        """Проверка повышения уровня"""
        try:
            current_level = stats['level']
            current_exp = stats['total_experience']

            # Проверяем следующий уровень
            next_level = current_level + 1

            if next_level in self.level_thresholds:
                next_level_threshold = self.level_thresholds[next_level]

                if current_exp >= next_level_threshold:
                    # Повышение уровня
                    stats['level'] = next_level

                    # Начисляем награды
                    reward_data = {
                        'type': 'level_up',
                        'level': next_level,
                        'user_id': user_id,
                        'timestamp': datetime.now().isoformat(),
                        'rewards': {
                            'experience': 100 * next_level,
                            'badge': f"level_{next_level}"
                        }
                    }

                    self.reward_earned.emit(reward_data)

                    # Отправляем событие
                    level_event = {
                        'old_level': current_level,
                        'new_level': next_level,
                        'experience': current_exp,
                        'next_level_threshold': self.level_thresholds.get(next_level + 1, 0),
                        'timestamp': datetime.now().isoformat(),
                        'user_id': user_id
                    }

                    self.level_up.emit(level_event)
                    self.logger.info(f"Повышение уровня: {current_level} -> {next_level}")

                    # Рекурсивно проверяем возможность дальнейшего повышения
                    self.check_level_up(user_id, stats)

        except Exception as e:
            self.logger.error(f"Ошибка проверки уровня: {e}")

    def check_quests(self):
        """Проверка заданий"""
        try:
            # Этот метод вызывается по таймеру
            # В реальной системе здесь бы проверялись задания для всех пользователей
            pass

        except Exception as e:
            self.logger.error(f"Ошибка проверки заданий: {e}")

    def check_quests_progress(self, user_id: int, stats: Dict):
        """Проверка прогресса заданий"""
        try:
            # Проверка ежедневных заданий
            today = datetime.now().date().isoformat()

            for quest in self.quests['daily']:
                quest_id = quest['id']

                # Проверяем выполнено ли уже задание сегодня
                if f"{quest_id}_{today}" in stats['quests_completed']:
                    continue

                # Проверяем прогресс
                progress = 0

                if quest_id == 'daily_session':
                    progress = 1 if stats.get('total_sessions_today', 0) >= 1 else 0
                elif quest_id == 'daily_focus':
                    # Здесь нужна логика проверки фокуса за сегодня
                    progress = 0
                elif quest_id == 'daily_time':
                    progress = stats.get('focus_time_today', 0)
                elif quest_id == 'daily_no_blocks':
                    progress = 1 if stats.get('blocks_today', 0) == 0 else 0

                # Проверяем выполнено ли задание
                if progress >= quest['goal']:
                    # Отмечаем как выполненное
                    stats['quests_completed'].append(f"{quest_id}_{today}")

                    # Начисляем награду
                    reward_data = {
                        'type': 'quest_complete',
                        'quest': quest,
                        'user_id': user_id,
                        'timestamp': datetime.now().isoformat(),
                        'rewards': {
                            'experience': quest['reward'],
                            'points': quest['reward'] // 2
                        }
                    }

                    self.reward_earned.emit(reward_data)
                    self.logger.info(f"Задание выполнено: {quest['name']}")

        except Exception as e:
            self.logger.error(f"Ошибка проверки заданий: {e}")

    def add_experience(self, user_id: int, amount: int, source: str = 'session'):
        """Добавление опыта пользователю"""
        try:
            if user_id not in self.user_stats:
                self.user_stats[user_id] = self.get_default_stats()

            stats = self.user_stats[user_id]
            stats['total_experience'] += amount

            # Проверяем повышение уровня
            self.check_level_up(user_id, stats)

            # Сохраняем в базу данных
            self.database.set_user_setting(f"user_{user_id}_experience",
                                         stats['total_experience'])

            self.logger.info(f"Добавлено {amount} опыта пользователю {user_id} ({source})")

        except Exception as e:
            self.logger.error(f"Ошибка добавления опыта: {e}")

    def get_default_stats(self) -> Dict:
        """Получение статистики по умолчанию"""
        return {
            'total_sessions': 0,
            'total_focus_time': 0,
            'best_focus_score': 0,
            'best_productivity_score': 0,
            'longest_session': 0,
            'perfect_sessions': 0,
            'sessions_without_blocks': 0,
            'early_sessions': 0,
            'late_sessions': 0,
            'weekend_sessions': 0,
            'sessions_per_day': {},
            'current_streak': 0,
            'best_streak': 0,
            'last_session_date': None,
            'achievements_unlocked': set(),
            'total_experience': 0,
            'level': 1,
            'quests_completed': []
        }

    def get_user_progress(self, user_id: int) -> Dict:
        """Получение прогресса пользователя"""
        try:
            if user_id not in self.user_stats:
                return self.get_default_stats()

            stats = self.user_stats[user_id].copy()

            # Рассчитываем прогресс до следующего уровня
            current_level = stats['level']
            current_exp = stats['total_experience']

            if current_level + 1 in self.level_thresholds:
                next_level_threshold = self.level_thresholds[current_level + 1]
                prev_level_threshold = self.level_thresholds[current_level]

                level_range = next_level_threshold - prev_level_threshold
                exp_in_level = current_exp - prev_level_threshold

                stats['level_progress_percent'] = (exp_in_level / level_range) * 100 if level_range > 0 else 100
                stats['exp_to_next_level'] = max(0, next_level_threshold - current_exp)
            else:
                stats['level_progress_percent'] = 100
                stats['exp_to_next_level'] = 0

            # Рассчитываем прогресс достижений
            total_achievements = len(self.achievements)
            unlocked_achievements = len(stats['achievements_unlocked'])

            stats['achievement_progress_percent'] = (unlocked_achievements / total_achievements) * 100 if total_achievements > 0 else 0

            # Рассчитываем рейтинг продуктивности
            if stats['total_sessions'] > 0:
                avg_focus = stats.get('avg_focus_score', 0)
                avg_productivity = stats.get('avg_productivity_score', 0)
                stats['productivity_rating'] = (avg_focus + avg_productivity) / 2
            else:
                stats['productivity_rating'] = 0

            # Текущие активные задания
            stats['active_quests'] = []
            for quest_type in ['daily', 'weekly', 'special']:
                for quest in self.quests[quest_type]:
                    if quest['active']:
                        quest_copy = quest.copy()
                        quest_copy['type'] = quest_type
                        stats['active_quests'].append(quest_copy)

            return stats

        except Exception as e:
            self.logger.error(f"Ошибка получения прогресса: {e}")
            return self.get_default_stats()

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Таблица лидеров. Сервера с рейтингом нет, поэтому список пуст (данные не выдумываем)."""
        return []

    def reset_daily_quests(self):
        """Сброс ежедневных заданий"""
        try:
            for quest in self.quests['daily']:
                quest['progress'] = 0

            self.logger.info("Ежедневные задания сброшены")

        except Exception as e:
            self.logger.error(f"Ошибка сброса заданий: {e}")

    def reset_weekly_quests(self):
        """Сброс еженедельных заданий"""
        try:
            for quest in self.quests['weekly']:
                quest['progress'] = 0

            self.logger.info("Еженедельные задания сброшены")

        except Exception as e:
            self.logger.error(f"Ошибка сброса заданий: {e}")

# ============================================================
# ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ
# ============================================================

class FocusGuardianPro(QMainWindow):
    """Главное окно приложения Focus Guardian Pro"""

    def __init__(self):
        super().__init__()

        # Инициализация системы
        self.init_system()

        # Инициализация UI
        self.init_ui()

        # Инициализация таймеров
        self.init_timers()

        # Профиль и статистика из сохранённых данных
        self._apply_profile()
        self.refresh_statistics()

        # Показать окно
        self.show()
        self.logger.success("Приложение Focus Guardian Pro запущено")

    def init_system(self):
        """Инициализация системных компонентов"""
        try:
            # Логгер
            self.logger = Logger()

            # Конфигурация
            self.config = ConfigManager()

            # Безопасность
            self.security = SecurityManager()

            # База данных
            self.database = DatabaseManager()

            # Сеть
            self.network = NetworkManager()
            self.network.device_connected.connect(self.on_device_connected)
            self.network.device_disconnected.connect(self.on_device_disconnected)
            self.network.message_received.connect(self.on_message_received)
            self.network.start()

            # Искусственный интеллект
            self.ai = AIManager()
            self.ai.ai_prediction.connect(self.on_ai_prediction)
            self.ai.ai_alert.connect(self.on_ai_alert)

            # Геймификация
            self.gamification = GamificationManager()
            self.gamification.achievement_unlocked.connect(self.on_achievement_unlocked)
            self.gamification.level_up.connect(self.on_level_up)
            self.gamification.reward_earned.connect(self.on_reward_earned)

            # Менеджер сессий
            self.session_manager = SessionManager(self)

            # Менеджер блокировки
            self.blocker = AppBlocker(self)
            self.blocker.warning_issued.connect(self.on_blocker_warning)
            self.blocker.app_blocked.connect(self.on_blocker_blocked)
            self.blocker.block_failed.connect(self.on_blocker_failed)
            self.blocker.app_closed.connect(self.on_app_closed)
            self.blocker.attempt_blocked.connect(self.on_attempt_blocked)

            # Применяем сохранённые настройки сразу при запуске (а не только после «Сохранить»)
            saved_apps = self.config.get_user_setting("allowed_apps")
            if saved_apps:
                self.blocker.load_settings(saved_apps)
            try:
                self.blocker.max_warnings = int(self.config.get_user_setting("max_warnings", 3) or 3)
            except (TypeError, ValueError):
                self.blocker.max_warnings = 3

            # Профиль пользователя
            self.user_profile = UserProfileManager(self)

            # Переменные состояния
            self.current_session = None
            self.session_active = False
            self.session_paused = False

            self.logger.success("Все системные компоненты инициализированы")

        except Exception as e:
            self.logger.critical(f"Ошибка инициализации системы: {e}")
            traceback.print_exc()
            QMessageBox.critical(None, "Критическая ошибка",
                               f"Не удалось инициализировать систему:\n{str(e)}")
            sys.exit(1)

    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        try:
            # Настройки окна
            self.setWindowTitle(f"Focus Guardian Pro v{SystemConstants.VERSION}")
            self.setGeometry(100, 100, 1400, 900)

            # Устанавливаем иконку
            self.setWindowIcon(self.create_icon())

            # Устанавливаем темную тему
            self.set_dark_theme()

            # Создаем центральный виджет
            central_widget = QWidget()
            self.setCentralWidget(central_widget)

            # Основной макет
            main_layout = QHBoxLayout(central_widget)
            main_layout.setContentsMargins(5, 5, 5, 5)
            main_layout.setSpacing(5)

            # Создаем панели
            self.create_left_panel(main_layout)
            self.create_center_panel(main_layout)
            self.create_right_panel(main_layout)

            # Создаем строку состояния
            self.create_status_bar()

            # Создаем меню
            self.create_menu_bar()

            # Создаем тулбар
            self.create_toolbar()

            # Показываем стартовое сообщение
            self.show_welcome_message()

            self.logger.success("Пользовательский интерфейс инициализирован")

        except Exception as e:
            self.logger.error(f"Ошибка инициализации UI: {e}")
            traceback.print_exc()

    def create_icon(self):
        """Создание иконки приложения"""
        try:
            # Создаем простую иконку програмmatically
            pixmap = QPixmap(64, 64)
            pixmap.fill(Qt.transparent)

            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.Antialiasing)

            # Рисуем круг
            painter.setBrush(QColor(SystemConstants.COLORS['primary']))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(8, 8, 48, 48)

            # Рисуем букву F
            painter.setPen(QColor(SystemConstants.COLORS['light']))
            font = QFont("Arial", 24, QFont.Bold)
            painter.setFont(font)
            painter.drawText(pixmap.rect(), Qt.AlignCenter, "F")

            painter.end()

            return QIcon(pixmap)

        except:
            # Возвращаем стандартную иконку при ошибке
            return self.style().standardIcon(QStyle.SP_ComputerIcon)

    def set_dark_theme(self):
        """Установка темной темы"""
        try:
            # Создаем темную палитру
            palette = QPalette()

            # Базовые цвета
            palette.setColor(QPalette.Window, QColor(30, 30, 46))
            palette.setColor(QPalette.WindowText, QColor(220, 220, 220))
            palette.setColor(QPalette.Base, QColor(26, 26, 38))
            palette.setColor(QPalette.AlternateBase, QColor(35, 35, 50))
            palette.setColor(QPalette.ToolTipBase, QColor(40, 40, 60))
            palette.setColor(QPalette.ToolTipText, Qt.white)
            palette.setColor(QPalette.Text, QColor(220, 220, 220))
            palette.setColor(QPalette.Button, QColor(40, 40, 60))
            palette.setColor(QPalette.ButtonText, QColor(220, 220, 220))
            palette.setColor(QPalette.BrightText, Qt.red)
            palette.setColor(QPalette.Link, QColor(0, 173, 181))
            palette.setColor(QPalette.Highlight, QColor(0, 173, 181))
            palette.setColor(QPalette.HighlightedText, QColor(26, 26, 38))

            QApplication.instance().setPalette(palette)
            self.setPalette(palette)

            # Устанавливаем стиль Fusion
            QApplication.setStyle("Fusion")

            # Дополнительные стили
            style = """
            QMainWindow {
                background-color: #1a1a2e;
            }
            
            QScrollArea, QScrollArea > QWidget > QWidget {
                background-color: #16213e;
                border: none;
            }

            QWidget {
                color: #eeeeee;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            
            QPushButton {
                background-color: #00adb5;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            
            QPushButton:hover {
                background-color: #00969c;
            }
            
            QPushButton:pressed {
                background-color: #00858c;
            }
            
            QPushButton:disabled {
                background-color: #555555;
                color: #888888;
            }
            
            QLineEdit, QTextEdit, QPlainTextEdit {
                background-color: #1a1a2e;
                border: 1px solid #0f3460;
                border-radius: 4px;
                padding: 5px;
                selection-background-color: #00adb5;
            }
            
            QLabel {
                color: #eeeeee;
            }
            
            QMessageBox, QDialog {
                background-color: #1a1a2e;
            }
            
            QMessageBox QLabel, QDialog QLabel {
                color: #eeeeee;
            }
            
            QMenuBar, QToolBar, QStatusBar {
                background-color: #16213e;
                color: #eeeeee;
            }
            
            QMenuBar::item {
                background: transparent;
                color: #eeeeee;
                padding: 4px 10px;
            }
            
            QMenuBar::item:selected {
                background-color: #0f3460;
            }
            
            QMenu {
                background-color: #1a1a2e;
                color: #eeeeee;
                border: 1px solid #0f3460;
            }
            
            QMenu::item:selected {
                background-color: #00adb5;
                color: white;
            }
            
            QToolBar QToolButton {
                color: #eeeeee;
                background: transparent;
                padding: 4px 8px;
            }
            
            QToolBar QToolButton:hover {
                background-color: #0f3460;
            }
            
            QProgressBar {
                border: 1px solid #0f3460;
                border-radius: 4px;
                text-align: center;
                color: white;
            }
            
            QProgressBar::chunk {
                background-color: #00adb5;
                border-radius: 3px;
            }
            
            QGroupBox {
                font-weight: bold;
                border: 2px solid #0f3460;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
            
            QTabWidget::pane {
                border: 1px solid #0f3460;
                background-color: #16213e;
            }
            
            QTabBar::tab {
                background-color: #1a1a2e;
                color: #aaaaaa;
                padding: 8px 15px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            
            QTabBar::tab:selected {
                background-color: #00adb5;
                color: white;
            }
            
            QTabBar::tab:hover:!selected {
                background-color: #16213e;
            }
            
            QTableWidget {
                background-color: #16213e;
                border: 1px solid #0f3460;
                gridline-color: #0f3460;
                color: #eeeeee;
            }
            
            QHeaderView::section {
                background-color: #1a1a2e;
                color: #00adb5;
                padding: 5px;
                border: 1px solid #0f3460;
            }
            
            QScrollBar:vertical {
                border: none;
                background-color: #1a1a2e;
                width: 10px;
                margin: 0px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #00adb5;
                border-radius: 5px;
                min-height: 20px;
            }
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
            """

            self.setStyleSheet(style)

        except Exception as e:
            self.logger.error(f"Ошибка установки темы: {e}")

    def create_left_panel(self, main_layout):
        """Создание левой панели"""
        try:
            # Контейнер для левой панели
            left_panel = QFrame()
            left_panel.setObjectName("left_panel")
            left_panel.setFixedWidth(250)
            left_panel.setStyleSheet("""
                QFrame#left_panel {
                    background-color: #1a1a2e;
                    border-radius: 10px;
                    border: 2px solid #16213e;
                }
            """)

            # Вертикальный макет
            left_layout = QVBoxLayout(left_panel)
            left_layout.setContentsMargins(15, 15, 15, 15)
            left_layout.setSpacing(10)

            # Заголовок
            title_label = QLabel("🎯 FOCUS GUARDIAN")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 18px;
                    font-weight: bold;
                    color: #00adb5;
                    text-align: center;
                    padding: 10px;
                    border-bottom: 2px solid #0f3460;
                }
            """)
            left_layout.addWidget(title_label)

            # Профиль пользователя
            self.create_user_profile_section(left_layout)

            # Навигация
            self.create_navigation_section(left_layout)

            # Быстрые действия
            self.create_quick_actions_section(left_layout)

            # Системная информация
            self.create_system_info_section(left_layout)

            left_layout.addStretch()

            # Добавляем в основной макет
            main_layout.addWidget(left_panel)

        except Exception as e:
            self.logger.error(f"Ошибка создания левой панели: {e}")

    def create_user_profile_section(self, parent_layout):
        """Создание секции профиля пользователя"""
        try:
            # Контейнер профиля
            profile_widget = QWidget()
            profile_layout = QVBoxLayout(profile_widget)
            profile_layout.setSpacing(5)

            # Аватар
            self.avatar_widget = AvatarWidget()
            self.avatar_widget.setFixedSize(80, 80)
            profile_layout.addWidget(self.avatar_widget, 0, Qt.AlignCenter)

            # Имя пользователя
            self.username_label = QLabel("Гость")
            self.username_label.setStyleSheet("""
                QLabel {
                    font-size: 16px;
                    font-weight: bold;
                    color: #00adb5;
                    text-align: center;
                }
            """)
            profile_layout.addWidget(self.username_label)

            # Уровень
            self.level_label = QLabel("Уровень: 1")
            self.level_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    color: #f5a623;
                    text-align: center;
                }
            """)
            profile_layout.addWidget(self.level_label)

            # Прогресс уровня
            self.level_progress = QProgressBar()
            self.level_progress.setRange(0, 100)
            self.level_progress.setValue(0)
            self.level_progress.setTextVisible(False)
            self.level_progress.setFixedHeight(6)
            profile_layout.addWidget(self.level_progress)

            # Кнопка редактирования профиля
            btn_edit_profile = QPushButton("✏️ Редактировать профиль")
            btn_edit_profile.setStyleSheet("""
                QPushButton {
                    background-color: #393e46;
                    font-size: 11px;
                    padding: 5px;
                    margin-top: 5px;
                }
            """)
            btn_edit_profile.clicked.connect(self.edit_profile)
            profile_layout.addWidget(btn_edit_profile)

            parent_layout.addWidget(profile_widget)

        except Exception as e:
            self.logger.error(f"Ошибка создания секции профиля: {e}")

    def create_navigation_section(self, parent_layout):
        """Создание секции навигации"""
        try:
            # Группа навигации
            nav_group = QGroupBox("НАВИГАЦИЯ")
            nav_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 14px;
                    color: #eeeeee;
                    border: 2px solid #16213e;
                    border-radius: 8px;
                    padding-top: 15px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 10px 0 10px;
                }
            """)

            # Макет навигации
            nav_layout = QVBoxLayout()
            nav_layout.setSpacing(5)

            # Кнопки навигации
            self.nav_buttons = {}

            nav_items = [
                ("📊", "Главная", "dashboard", "#00adb5"),
                ("👁️", "Мониторинг", "monitoring", "#7ed321"),
                ("⏰", "Сессии", "sessions", "#f5a623"),
                ("📈", "Статистика", "statistics", "#9013fe"),
                ("🤖", "ESP32", "esp32", "#00adb5"),
                ("🎮", "Игровой режим", "gaming", "#ff6b6b"),
                ("🔧", "Настройки", "settings", "#393e46"),
                ("📚", "Все сессии", "all_sessions", "#f5a623"),
                ("🔍", "Аналитика", "analytics", "#00fff5"),
                ("🛡️", "Безопасность", "security", "#ff5722")
            ]

            for icon, text, page_id, color in nav_items:
                btn = self.create_nav_button(icon, text, color)
                btn.setProperty("page_id", page_id)
                btn.clicked.connect(lambda checked=False, pid=page_id: self.show_page(pid))

                nav_layout.addWidget(btn)
                self.nav_buttons[page_id] = btn

            nav_layout.addStretch()
            nav_group.setLayout(nav_layout)

            parent_layout.addWidget(nav_group)

        except Exception as e:
            self.logger.error(f"Ошибка создания секции навигации: {e}")

    def create_nav_button(self, icon: str, text: str, color: str) -> QPushButton:
        """Создание кнопки навигации"""
        btn = QPushButton(f"{icon} {text}")
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #16213e;
                color: #aaaaaa;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                text-align: left;
                padding-left: 20px;
            }}
            QPushButton:hover {{
                background-color: #1a1a2e;
                border-color: {color};
                color: white;
            }}
        """)
        return btn

    def create_quick_actions_section(self, parent_layout):
        """Создание секции быстрых действий"""
        try:
            # Группа быстрых действий
            actions_group = QGroupBox("БЫСТРЫЕ ДЕЙСТВИЯ")
            actions_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 14px;
                    color: #eeeeee;
                    border: 2px solid #16213e;
                    border-radius: 8px;
                    padding-top: 15px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 10px 0 10px;
                }
            """)

            # Макет действий
            actions_layout = QVBoxLayout()
            actions_layout.setSpacing(5)

            # Кнопка начала сессии
            self.btn_start_session = QPushButton("▶ НАЧАТЬ СЕССИЮ")
            self.btn_start_session.setStyleSheet("""
                QPushButton {
                    background-color: #00adb5;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 12px;
                    font-weight: bold;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #00969c;
                }
            """)
            self.btn_start_session.clicked.connect(self.start_session)
            actions_layout.addWidget(self.btn_start_session)

            # Кнопка паузы
            self.btn_pause_session = QPushButton("⏸ ПАУЗА")
            self.btn_pause_session.setStyleSheet("""
                QPushButton {
                    background-color: #f5a623;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 12px;
                    font-weight: bold;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #e09b1f;
                }
                QPushButton:disabled {
                    background-color: #555555;
                    color: #888888;
                }
            """)
            self.btn_pause_session.clicked.connect(self.pause_session)
            self.btn_pause_session.setEnabled(False)
            actions_layout.addWidget(self.btn_pause_session)

            # Кнопка завершения
            self.btn_stop_session = QPushButton("⏹ ЗАВЕРШИТЬ")
            self.btn_stop_session.setStyleSheet("""
                QPushButton {
                    background-color: #ff6b6b;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 12px;
                    font-weight: bold;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #e55a5a;
                }
                QPushButton:disabled {
                    background-color: #555555;
                    color: #888888;
                }
            """)
            self.btn_stop_session.clicked.connect(self.stop_session)
            self.btn_stop_session.setEnabled(False)
            actions_layout.addWidget(self.btn_stop_session)

            # Кнопка блокировки
            self.btn_toggle_blocking = QPushButton("🚫 ВКЛЮЧИТЬ БЛОКИРОВКУ")
            self.btn_toggle_blocking.setCheckable(True)
            self.btn_toggle_blocking.setStyleSheet("""
                QPushButton {
                    background-color: #7ed321;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 12px;
                    font-weight: bold;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #68b11c;
                }
                QPushButton:checked {
                    background-color: #ff6b6b;
                }
            """)
            self.btn_toggle_blocking.clicked.connect(self.toggle_blocking)
            actions_layout.addWidget(self.btn_toggle_blocking)

            actions_layout.addStretch()
            actions_group.setLayout(actions_layout)

            parent_layout.addWidget(actions_group)

        except Exception as e:
            self.logger.error(f"Ошибка создания секции действий: {e}")

    def create_system_info_section(self, parent_layout):
        """Создание секции системной информации"""
        try:
            # Группа системной информации
            sys_group = QGroupBox("СИСТЕМА")
            sys_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 12px;
                    color: #aaaaaa;
                    border: 1px solid #16213e;
                    border-radius: 6px;
                    padding-top: 12px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px 0 5px;
                }
            """)

            # Макет системной информации
            sys_layout = QVBoxLayout()
            sys_layout.setSpacing(3)

            # Статус ESP32
            self.esp32_status_label = QLabel("ESP32: ❌ Не подключен")
            self.esp32_status_label.setStyleSheet("font-size: 11px; color: #ff6b6b;")
            sys_layout.addWidget(self.esp32_status_label)

            # Статус ИИ
            self.ai_status_label = QLabel("ИИ: 🔧 Инициализация")
            self.ai_status_label.setStyleSheet("font-size: 11px; color: #f5a623;")
            sys_layout.addWidget(self.ai_status_label)

            # Статус безопасности
            self.security_status_label = QLabel("Безопасность: ✅ Активна")
            self.security_status_label.setStyleSheet("font-size: 11px; color: #7ed321;")
            sys_layout.addWidget(self.security_status_label)

            # Загрузка CPU
            self.cpu_label = QLabel("CPU: 0%")
            self.cpu_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
            sys_layout.addWidget(self.cpu_label)

            # Память
            self.memory_label = QLabel("Память: 0%")
            self.memory_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
            sys_layout.addWidget(self.memory_label)

            # Версия
            version_label = QLabel(f"Версия: {SystemConstants.VERSION}")
            version_label.setStyleSheet("font-size: 10px; color: #888888;")
            sys_layout.addWidget(version_label)

            sys_layout.addStretch()
            sys_group.setLayout(sys_layout)

            parent_layout.addWidget(sys_group)

        except Exception as e:
            self.logger.error(f"Ошибка создания секции системной информации: {e}")

    def create_center_panel(self, main_layout):
        """Создание центральной панели"""
        try:
            # Контейнер для центральной панели
            center_panel = QFrame()
            center_panel.setObjectName("center_panel")
            center_panel.setStyleSheet("""
                QFrame#center_panel {
                    background-color: #16213e;
                    border-radius: 10px;
                    border: 2px solid #0f3460;
                }
            """)

            # Вертикальный макет
            center_layout = QVBoxLayout(center_panel)
            center_layout.setContentsMargins(20, 20, 20, 20)
            center_layout.setSpacing(10)

            # Заголовок страницы
            self.page_title = QLabel("📊 ГЛАВНАЯ")
            self.page_title.setStyleSheet("""
                QLabel {
                    font-size: 24px;
                    font-weight: bold;
                    color: #00adb5;
                    padding-bottom: 10px;
                    border-bottom: 2px solid #0f3460;
                    margin-bottom: 20px;
                }
            """)
            center_layout.addWidget(self.page_title)

            # Stacked widget для страниц
            self.stacked_widget = QStackedWidget()

            # Создаем все страницы
            self.create_dashboard_page()
            self.create_monitoring_page()
            self.create_sessions_page()
            self.create_statistics_page()
            self.create_esp32_page()
            self.create_gaming_page()
            self.create_settings_page()
            self.create_all_sessions_page()
            self.create_analytics_page()
            self.create_security_page()

            center_layout.addWidget(self.stacked_widget)

            # Добавляем в основной макет
            main_layout.addWidget(center_panel, 1)  # 1 - коэффициент растяжения

        except Exception as e:
            self.logger.error(f"Ошибка создания центральной панели: {e}")

    def create_dashboard_page(self):
        """Создание страницы дашборда"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Область с прокруткой
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("""
                QScrollArea {
                    border: none;
                    background-color: transparent;
                }
            """)

            # Контент
            content = QWidget()
            content_layout = QVBoxLayout(content)
            content_layout.setSpacing(15)

            # Секция 1: Текущая сессия
            session_group = QGroupBox("⏰ ТЕКУЩАЯ СЕССИЯ")
            session_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 16px;
                    color: #00adb5;
                    border: 2px solid #0f3460;
                    border-radius: 10px;
                    padding-top: 20px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 15px;
                    padding: 0 10px 0 10px;
                }
            """)

            session_layout = QVBoxLayout()

            # Таймер
            self.session_timer_display = QLabel("25:00")
            self.session_timer_display.setStyleSheet("""
                QLabel {
                    font-size: 64px;
                    font-weight: bold;
                    color: #00adb5;
                    text-align: center;
                    padding: 20px;
                }
            """)
            self.session_timer_display.setAlignment(Qt.AlignCenter)
            session_layout.addWidget(self.session_timer_display)

            # Прогресс-бар
            self.session_progress_bar = QProgressBar()
            self.session_progress_bar.setRange(0, 100)
            self.session_progress_bar.setValue(0)
            self.session_progress_bar.setTextVisible(False)
            self.session_progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 2px solid #0f3460;
                    border-radius: 5px;
                    height: 12px;
                }
                QProgressBar::chunk {
                    background-color: #00adb5;
                    border-radius: 4px;
                }
            """)
            session_layout.addWidget(self.session_progress_bar)

            # Цель сессии
            self.session_goal_label = QLabel("Цель: не установлена")
            self.session_goal_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #aaaaaa;
                    text-align: center;
                    font-style: italic;
                    padding: 10px;
                }
            """)
            session_layout.addWidget(self.session_goal_label)

            session_group.setLayout(session_layout)
            content_layout.addWidget(session_group)

            # Секция 2: Ключевые показатели
            metrics_group = QGroupBox("📊 КЛЮЧЕВЫЕ ПОКАЗАТЕЛИ")
            metrics_group.setStyleSheet(session_group.styleSheet())

            metrics_layout = QGridLayout()
            metrics_layout.setSpacing(15)

            # Создаем виджеты показателей
            self.metric_widgets = {}

            metrics = [
                ("🎯", "Фокус", "focus", "—", "#00adb5"),
                ("📈", "Продуктивность", "productivity", "—", "#7ed321"),
                ("⏱️", "Время", "time", "0 мин", "#f5a623"),
                ("⚠️", "Предупреждения", "warnings", "0", "#ff6b6b"),
                ("🚫", "Блокировки", "blocks", "0", "#9013fe"),
                ("😴", "Усталость", "fatigue", "Нет", "#00adb5")
            ]

            for i, (icon, name, key, default_value, color) in enumerate(metrics):
                metric_widget = self.create_metric_widget(icon, name, default_value, color)
                metrics_layout.addWidget(metric_widget, i // 3, i % 3)
                self.metric_widgets[key] = metric_widget

            metrics_group.setLayout(metrics_layout)
            content_layout.addWidget(metrics_group)

            # Секция 3: Мотивация
            motivation_group = QGroupBox("💭 МОТИВАЦИЯ")
            motivation_group.setStyleSheet(session_group.styleSheet())

            motivation_layout = QVBoxLayout()

            self.motivation_label = QLabel()
            self.motivation_label.setWordWrap(True)
            self.motivation_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #f5a623;
                    font-style: italic;
                    padding: 15px;
                    text-align: center;
                    line-height: 1.5;
                }
            """)
            self.motivation_label.setAlignment(Qt.AlignCenter)

            # Устанавливаем случайную мотивационную цитату
            quotes = [
                "🎯 Сосредоточься на цели, а не на препятствиях!",
                "💪 Каждая минута концентрации приближает к успеху!",
                "🚀 Великие дела требуют великой концентрации!",
                "🧠 Твой фокус - твоя сверхсила!",
                "✨ Сегодняшние усилия - завтрашние результаты!",
                "🔥 Не отвлекайся - твой успех зависит от концентрации!",
                "🌟 Каждая завершенная задача - шаг к мечте!",
                "⚡ Сохраняй фокус, достигай большего!",
                "📚 Учись контролировать внимание - это ключ к успеху!",
                "🏆 Победи прокрастинацию силой концентрации!"
            ]

            self.motivation_label.setText(random.choice(quotes))
            motivation_layout.addWidget(self.motivation_label)

            motivation_group.setLayout(motivation_layout)
            content_layout.addWidget(motivation_group)

            content_layout.addStretch()

            # Устанавливаем контент в scroll area
            scroll.setWidget(content)

            # Добавляем scroll area в макет страницы
            layout.addWidget(scroll)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница дашборда")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы дашборда: {e}")

    def create_metric_widget(self, icon: str, name: str, value: str, color: str) -> QWidget:
        """Создание виджета метрики"""
        widget = QWidget()
        widget.setObjectName("card")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        # Иконка и название
        title_label = QLabel(f"{icon} {name}")
        title_label.setStyleSheet(f"""
            QLabel {{
                font-size: 14px;
                font-weight: bold;
                color: {color};
                text-align: center;
            }}
        """)
        layout.addWidget(title_label)

        # Значение
        value_label = QLabel(value)
        value_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: white;
                text-align: center;
            }
        """)
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)

        # Прогресс-бар (для некоторых метрик)
        if name in ["Фокус", "Продуктивность", "Усталость"]:
            progress_bar = QProgressBar()
            progress_bar.setRange(0, 100)
            progress_bar.setValue(0)
            progress_bar.setTextVisible(False)
            progress_bar.setFixedHeight(6)
            progress_bar.setStyleSheet(f"""
                QProgressBar {{
                    border: 1px solid #0f3460;
                    border-radius: 3px;
                }}
                QProgressBar::chunk {{
                    background-color: {color};
                    border-radius: 2px;
                }}
            """)
            layout.addWidget(progress_bar)

            # Сохраняем ссылку на прогресс-бар
            setattr(widget, 'progress_bar', progress_bar)

        # Фон виджета
        widget.setStyleSheet("""
            QWidget#card {
                background-color: #1a1a2e;
                border-radius: 8px;
                border: 1px solid #0f3460;
            }
        """)

        # Сохраняем ссылку на label значения
        setattr(widget, 'value_label', value_label)

        return widget

    def create_monitoring_page(self):
        """Создание страницы мониторинга"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Вкладки мониторинга
            self.monitoring_tabs = QTabWidget()
            self.monitoring_tabs.setStyleSheet("""
                QTabWidget::pane {
                    border: 1px solid #0f3460;
                    background-color: #16213e;
                }
                QTabBar::tab {
                    background-color: #1a1a2e;
                    color: #aaaaaa;
                    padding: 8px 15px;
                    margin-right: 2px;
                    border-top-left-radius: 4px;
                    border-top-right-radius: 4px;
                }
                QTabBar::tab:selected {
                    background-color: #00adb5;
                    color: white;
                }
                QTabBar::tab:hover:!selected {
                    background-color: #16213e;
                }
            """)

            # Вкладка процессов
            processes_tab = self.create_processes_tab()
            self.monitoring_tabs.addTab(processes_tab, "🔄 Процессы")

            # Вкладка сети
            network_tab = self.create_network_tab()
            self.monitoring_tabs.addTab(network_tab, "🌐 Сеть")

            # Вкладка системы
            system_tab = self.create_system_tab()
            self.monitoring_tabs.addTab(system_tab, "⚙️ Система")

            layout.addWidget(self.monitoring_tabs)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница мониторинга")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы мониторинга: {e}")

    def create_processes_tab(self) -> QWidget:
        """Создание вкладки процессов"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Панель управления
        control_panel = QWidget()
        control_layout = QHBoxLayout(control_panel)
        control_layout.setContentsMargins(0, 0, 0, 10)

        # Кнопка обновления
        btn_refresh = QPushButton("🔄 Обновить")
        btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #00adb5;
                padding: 8px 15px;
                font-size: 12px;
            }
        """)
        btn_refresh.clicked.connect(self.refresh_processes_table)
        control_layout.addWidget(btn_refresh)

        # Кнопка экспорта
        btn_export = QPushButton("💾 Экспорт")
        btn_export.setStyleSheet("""
            QPushButton {
                background-color: #7ed321;
                padding: 8px 15px;
                font-size: 12px;
            }
        """)
        btn_export.clicked.connect(self.export_processes)
        control_layout.addWidget(btn_export)

        # Кнопка принудительной блокировки
        btn_force_block = QPushButton("🚫 Принудительная блокировка")
        btn_force_block.setStyleSheet("""
            QPushButton {
                background-color: #ff6b6b;
                padding: 8px 15px;
                font-size: 12px;
            }
        """)
        btn_force_block.clicked.connect(self.force_block_process)
        control_layout.addWidget(btn_force_block)

        control_layout.addStretch()
        layout.addWidget(control_panel)

        # Таблица процессов
        self.processes_table = QTableWidget()
        self.processes_table.setColumnCount(9)
        self.processes_table.setHorizontalHeaderLabels([
            "Процесс", "PID", "CPU%", "Память%", "Статус",
            "Предупреждений", "Статус", "Исключение", "Действия"
        ])

        # Настройка таблицы
        self.processes_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.processes_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.processes_table.setSelectionMode(QTableWidget.SingleSelection)
        self.processes_table.horizontalHeader().setStretchLastSection(True)
        self.processes_table.verticalHeader().setVisible(False)

        # Устанавливаем выравнивание для колонок
        for i in range(self.processes_table.columnCount()):
            if i in [1, 2, 3, 5]:  # PID, CPU%, Память%, Предупреждений
                self.processes_table.horizontalHeaderItem(i).setTextAlignment(Qt.AlignCenter)

        layout.addWidget(self.processes_table)

        # Обновляем таблицу
        self.refresh_processes_table()

        return tab

    def create_network_tab(self) -> QWidget:
        """Создание вкладки сети"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Панель управления сетью
        network_control = QWidget()
        network_control_layout = QHBoxLayout(network_control)

        # Кнопка сканирования сети
        btn_scan_network = QPushButton("🔍 Сканировать сеть")
        btn_scan_network.setStyleSheet("""
            QPushButton {
                background-color: #00adb5;
                padding: 8px 15px;
                font-size: 12px;
            }
        """)
        btn_scan_network.clicked.connect(self.scan_network)
        network_control_layout.addWidget(btn_scan_network)

        # Кнопка подключения к ESP32
        btn_connect_esp32 = QPushButton("🤖 Подключить ESP32")
        btn_connect_esp32.setStyleSheet("""
            QPushButton {
                background-color: #f5a623;
                padding: 8px 15px;
                font-size: 12px;
            }
        """)
        btn_connect_esp32.clicked.connect(self.connect_to_esp32)
        network_control_layout.addWidget(btn_connect_esp32)

        network_control_layout.addStretch()
        layout.addWidget(network_control)

        # Список устройств
        self.network_devices_list = QListWidget()
        self.network_devices_list.setStyleSheet("""
            QListWidget {
                background-color: #1a1a2e;
                border: 1px solid #0f3460;
                border-radius: 5px;
                font-size: 12px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #0f3460;
            }
            QListWidget::item:selected {
                background-color: #00adb5;
                color: white;
            }
        """)
        layout.addWidget(self.network_devices_list)

        # Информация о выбранном устройстве
        self.device_info_label = QLabel("Выберите устройство для просмотра информации")
        self.device_info_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #aaaaaa;
                padding: 10px;
                background-color: #1a1a2e;
                border-radius: 5px;
                border: 1px solid #0f3460;
            }
        """)
        self.device_info_label.setWordWrap(True)
        layout.addWidget(self.device_info_label)

        return tab

    def create_system_tab(self) -> QWidget:
        """Создание вкладки системы"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Графики системных ресурсов
        system_widget = QWidget()
        system_layout = QGridLayout(system_widget)

        # CPU
        cpu_group = QGroupBox("💻 ЦЕНТРАЛЬНЫЙ ПРОЦЕССОР")
        cpu_layout = QVBoxLayout()

        self.cpu_progress = QProgressBar()
        self.cpu_progress.setRange(0, 100)
        self.cpu_progress.setValue(0)
        self.cpu_progress.setFormat("%p%")
        cpu_layout.addWidget(self.cpu_progress)

        self.cpu_detail_label = QLabel("Ядра: 0 | Температура: N/A")
        self.cpu_detail_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
        cpu_layout.addWidget(self.cpu_detail_label)

        cpu_group.setLayout(cpu_layout)
        system_layout.addWidget(cpu_group, 0, 0)

        # Память
        memory_group = QGroupBox("🧠 ПАМЯТЬ")
        memory_layout = QVBoxLayout()

        self.memory_progress = QProgressBar()
        self.memory_progress.setRange(0, 100)
        self.memory_progress.setValue(0)
        self.memory_progress.setFormat("%p%")
        memory_layout.addWidget(self.memory_progress)

        self.memory_detail_label = QLabel("Использовано: 0 MB | Всего: 0 MB")
        self.memory_detail_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
        memory_layout.addWidget(self.memory_detail_label)

        memory_group.setLayout(memory_layout)
        system_layout.addWidget(memory_group, 0, 1)

        # Диск
        disk_group = QGroupBox("💾 ДИСК")
        disk_layout = QVBoxLayout()

        self.disk_progress = QProgressBar()
        self.disk_progress.setRange(0, 100)
        self.disk_progress.setValue(0)
        self.disk_progress.setFormat("%p%")
        disk_layout.addWidget(self.disk_progress)

        self.disk_detail_label = QLabel("Свободно: 0 GB | Всего: 0 GB")
        self.disk_detail_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
        disk_layout.addWidget(self.disk_detail_label)

        disk_group.setLayout(disk_layout)
        system_layout.addWidget(disk_group, 1, 0)

        # Сеть
        network_group = QGroupBox("🌐 СЕТЬ")
        network_layout = QVBoxLayout()

        network_detail_label = QLabel("Отправлено: 0 KB | Получено: 0 KB")
        network_detail_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
        network_layout.addWidget(network_detail_label)

        self.network_status_label = QLabel("Статус: Не активна")
        self.network_status_label.setStyleSheet("font-size: 11px; color: #aaaaaa;")
        network_layout.addWidget(self.network_status_label)

        network_group.setLayout(network_layout)
        system_layout.addWidget(network_group, 1, 1)

        layout.addWidget(system_widget)

        # Кнопка системной информации
        btn_system_info = QPushButton("📋 Подробная системная информация")
        btn_system_info.setStyleSheet("""
            QPushButton {
                background-color: #9013fe;
                padding: 10px;
                font-size: 12px;
                margin-top: 10px;
            }
        """)
        btn_system_info.clicked.connect(self.show_system_info)
        layout.addWidget(btn_system_info)

        return tab

    def create_sessions_page(self):
        """Создание страницы сессий"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Верхняя панель с настройками
            settings_panel = QWidget()
            settings_layout = QGridLayout(settings_panel)
            settings_layout.setSpacing(10)

            # Настройки сессии
            settings_layout.addWidget(QLabel("⏱️ Длительность работы:"), 0, 0)
            self.session_duration_spin = QSpinBox()
            self.session_duration_spin.setRange(5, 180)
            self.session_duration_spin.setValue(25)
            self.session_duration_spin.setSuffix(" мин")
            settings_layout.addWidget(self.session_duration_spin, 0, 1)

            settings_layout.addWidget(QLabel("☕ Длительность перерыва:"), 1, 0)
            self.break_duration_spin = QSpinBox()
            self.break_duration_spin.setRange(1, 60)
            self.break_duration_spin.setValue(5)
            self.break_duration_spin.setSuffix(" мин")
            settings_layout.addWidget(self.break_duration_spin, 1, 1)

            settings_layout.addWidget(QLabel("🎯 Цель сессии:"), 2, 0)
            self.session_goal_edit = QLineEdit()
            self.session_goal_edit.setPlaceholderText("Например: Закончить проект, изучить тему...")
            settings_layout.addWidget(self.session_goal_edit, 2, 1)

            settings_layout.addWidget(QLabel("🚫 Макс предупреждений:"), 3, 0)
            self.max_warnings_spin = QSpinBox()
            self.max_warnings_spin.setRange(1, 10)
            self.max_warnings_spin.setValue(3)
            settings_layout.addWidget(self.max_warnings_spin, 3, 1)

            # Кнопка применения настроек
            btn_apply_settings = QPushButton("💾 Применить настройки")
            btn_apply_settings.setStyleSheet("""
                QPushButton {
                    background-color: #00adb5;
                    padding: 10px;
                    font-weight: bold;
                }
            """)
            btn_apply_settings.clicked.connect(self.apply_session_settings)
            settings_layout.addWidget(btn_apply_settings, 4, 0, 1, 2)

            layout.addWidget(settings_panel)

            # Разделитель
            separator = QFrame()
            separator.setFrameShape(QFrame.HLine)
            separator.setStyleSheet("background-color: #0f3460;")
            layout.addWidget(separator)

            # Таймер сессии
            timer_group = QGroupBox("⏰ ТАЙМЕР СЕССИИ")
            timer_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 16px;
                    color: #00adb5;
                    border: 2px solid #0f3460;
                    border-radius: 10px;
                    padding-top: 20px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 15px;
                    padding: 0 10px 0 10px;
                }
            """)

            timer_layout = QVBoxLayout()

            # Таймер
            self.session_timer_label = QLabel("25:00")
            self.session_timer_label.setStyleSheet("""
                QLabel {
                    font-size: 72px;
                    font-weight: bold;
                    color: #00adb5;
                    text-align: center;
                    padding: 20px;
                }
            """)
            self.session_timer_label.setAlignment(Qt.AlignCenter)
            timer_layout.addWidget(self.session_timer_label)

            # Прогресс-бар
            self.session_progress = QProgressBar()
            self.session_progress.setRange(0, 100)
            self.session_progress.setValue(0)
            self.session_progress.setTextVisible(False)
            self.session_progress.setStyleSheet("""
                QProgressBar {
                    border: 2px solid #0f3460;
                    border-radius: 5px;
                    height: 15px;
                }
                QProgressBar::chunk {
                    background-color: #00adb5;
                    border-radius: 4px;
                }
            """)
            timer_layout.addWidget(self.session_progress)

            timer_group.setLayout(timer_layout)
            layout.addWidget(timer_group)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница сессий")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы сессий: {e}")

    def create_statistics_page(self):
        """Создание страницы статистики"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Вкладки статистики
            stats_tabs = QTabWidget()
            stats_tabs.setStyleSheet(self.monitoring_tabs.styleSheet())

            # Вкладка общей статистики
            overall_tab = self.create_overall_stats_tab()
            stats_tabs.addTab(overall_tab, "📊 Общая статистика")

            # Вкладка дневной статистики
            daily_tab = self.create_daily_stats_tab()
            stats_tabs.addTab(daily_tab, "📅 Дневная статистика")

            # Вкладка недельной статистики
            weekly_tab = self.create_weekly_stats_tab()
            stats_tabs.addTab(weekly_tab, "📈 Недельная статистика")

            # Вкладка месячной статистики
            monthly_tab = self.create_monthly_stats_tab()
            stats_tabs.addTab(monthly_tab, "🗓️ Месячная статистика")

            layout.addWidget(stats_tabs)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница статистики")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы статистики: {e}")

    def create_overall_stats_tab(self) -> QWidget:
        """Создание вкладки общей статистики"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Заголовок
        title_label = QLabel("📊 ОБЩАЯ СТАТИСТИКА")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #00adb5;
                padding: 10px;
                text-align: center;
            }
        """)
        layout.addWidget(title_label)

        # Сетка статистики
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)

        self.overall_stat_labels = {}

        # Показатели статистики
        stats_items = [
            ("Всего сессий", "—", "#00adb5"),
            ("Общее время", "—", "#7ed321"),
            ("Средний фокус", "—", "#f5a623"),
            ("Всего отвлечений", "—", "#9013fe"),
            ("Лучший фокус", "—", "#ff6b6b"),
            ("Попыток после блокировки", "—", "#00adb5"),
            ("Самая длинная сессия", "—", "#f5a623"),
            ("Всего предупреждений", "—", "#ff6b6b"),
            ("Всего блокировок", "—", "#9013fe"),
            ("Текущая серия", "—", "#00fff5"),
            ("Лучшая серия", "—", "#ff5722"),
            ("Достижений", "—", "#4caf50")
        ]

        for i, (name, value, color) in enumerate(stats_items):
            # Контейнер для показателя
            stat_widget = QWidget()
            stat_widget.setObjectName("card")
            stat_layout = QVBoxLayout(stat_widget)
            stat_layout.setContentsMargins(10, 10, 10, 10)

            # Название
            name_label = QLabel(name)
            name_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 12px;
                    color: {color};
                    text-align: center;
                }}
            """)
            stat_layout.addWidget(name_label)

            # Значение
            value_label = QLabel(value)
            value_label.setStyleSheet("""
                QLabel {
                    font-size: 20px;
                    font-weight: bold;
                    color: white;
                    text-align: center;
                }
            """)
            stat_layout.addWidget(value_label)
            self.overall_stat_labels[name] = value_label

            # Стиль контейнера
            stat_widget.setStyleSheet("""
                QWidget#card {
                    background-color: #1a1a2e;
                    border-radius: 8px;
                    border: 1px solid #0f3460;
                }
            """)

            # Добавляем в сетку
            stats_grid.addWidget(stat_widget, i // 3, i % 3)

        layout.addLayout(stats_grid)

        # Кнопка обновления
        btn_refresh_stats = QPushButton("🔄 Обновить статистику")
        btn_refresh_stats.setStyleSheet("""
            QPushButton {
                background-color: #00adb5;
                padding: 10px;
                font-weight: bold;
                margin-top: 15px;
            }
        """)
        btn_refresh_stats.clicked.connect(lambda: self.refresh_statistics())
        layout.addWidget(btn_refresh_stats)

        return tab

    def _create_period_stats_tab(self, key: str) -> QWidget:
        """Вкладка статистики за период; текст заполняет refresh_statistics"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        label = QLabel("—")
        label.setStyleSheet("font-size: 16px; padding: 15px;")
        label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        layout.addWidget(label)
        if not hasattr(self, 'period_stat_labels'):
            self.period_stat_labels = {}
        self.period_stat_labels[key] = label
        return tab

    def create_daily_stats_tab(self) -> QWidget:
        """Создание вкладки дневной статистики"""
        return self._create_period_stats_tab('day')

    def create_weekly_stats_tab(self) -> QWidget:
        """Создание вкладки недельной статистики"""
        return self._create_period_stats_tab('week')

    def create_monthly_stats_tab(self) -> QWidget:
        """Создание вкладки месячной статистики"""
        return self._create_period_stats_tab('month')

    def create_esp32_page(self):
        """Создание страницы ESP32"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Заголовок
            title_label = QLabel("🤖 УПРАВЛЕНИЕ ESP32")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 24px;
                    font-weight: bold;
                    color: #00adb5;
                    padding: 20px;
                    text-align: center;
                }
            """)
            layout.addWidget(title_label)

            # Основной контейнер
            container = QWidget()
            container_layout = QHBoxLayout(container)
            container_layout.setSpacing(20)

            # Левая панель - подключение
            left_panel = QWidget()
            left_layout = QVBoxLayout(left_panel)

            # Группа подключения
            connect_group = QGroupBox("🌐 ПОДКЛЮЧЕНИЕ")
            connect_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 16px;
                    color: #00adb5;
                    border: 2px solid #0f3460;
                    border-radius: 10px;
                    padding-top: 20px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 15px;
                    padding: 0 10px 0 10px;
                }
            """)

            connect_layout = QVBoxLayout()

            # Поле для IP адреса
            connect_layout.addWidget(QLabel("IP адрес ESP32:"))
            self.esp32_ip_edit = QLineEdit("192.168.4.1")
            connect_layout.addWidget(self.esp32_ip_edit)

            # Поле для порта
            connect_layout.addWidget(QLabel("Порт:"))
            self.esp32_port_edit = QLineEdit("80")
            connect_layout.addWidget(self.esp32_port_edit)

            # Кнопка подключения
            self.btn_connect_esp32_main = QPushButton("🔗 Подключиться")
            self.btn_connect_esp32_main.setStyleSheet("""
                QPushButton {
                    background-color: #00adb5;
                    padding: 12px;
                    font-weight: bold;
                    font-size: 14px;
                    margin-top: 10px;
                }
            """)
            self.btn_connect_esp32_main.clicked.connect(self.connect_to_esp32)
            connect_layout.addWidget(self.btn_connect_esp32_main)

            # Статус подключения
            self.esp32_connection_status = QLabel("Статус: ❌ Не подключен")
            self.esp32_connection_status.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    padding: 10px;
                    background-color: #1a1a2e;
                    border-radius: 5px;
                    border: 1px solid #0f3460;
                    margin-top: 10px;
                }
            """)
            connect_layout.addWidget(self.esp32_connection_status)

            connect_group.setLayout(connect_layout)
            left_layout.addWidget(connect_group)

            # Группа управления
            control_group = QGroupBox("🎮 УПРАВЛЕНИЕ")
            control_group.setStyleSheet(connect_group.styleSheet())

            control_layout = QVBoxLayout()

            # Кнопки управления камерой
            camera_control = QWidget()
            camera_layout = QGridLayout(camera_control)

            btn_calibrate = QPushButton("🎯 Калибровать")
            btn_calibrate.setStyleSheet("""
                QPushButton {
                    background-color: #f5a623;
                    padding: 10px;
                }
            """)
            camera_layout.addWidget(btn_calibrate, 0, 0, 1, 2)

            btn_left = QPushButton("⬅️")
            btn_left.setFixedSize(50, 50)
            camera_layout.addWidget(btn_left, 1, 0)

            btn_center = QPushButton("🎯")
            btn_center.setFixedSize(50, 50)
            camera_layout.addWidget(btn_center, 1, 1)

            btn_right = QPushButton("➡️")
            btn_right.setFixedSize(50, 50)
            camera_layout.addWidget(btn_right, 1, 2)

            btn_up = QPushButton("⬆️")
            btn_up.setFixedSize(50, 50)
            camera_layout.addWidget(btn_up, 2, 1)

            btn_down = QPushButton("⬇️")
            btn_down.setFixedSize(50, 50)
            camera_layout.addWidget(btn_down, 3, 1)

            control_layout.addWidget(camera_control)

            # Кнопка перезагрузки
            btn_reboot = QPushButton("🔄 Перезагрузить ESP32")
            btn_reboot.setStyleSheet("""
                QPushButton {
                    background-color: #ff6b6b;
                    padding: 10px;
                    margin-top: 10px;
                }
            """)
            control_layout.addWidget(btn_reboot)

            control_group.setLayout(control_layout)
            left_layout.addWidget(control_group)

            left_layout.addStretch()
            container_layout.addWidget(left_panel)

            # Правая панель - данные
            right_panel = QWidget()
            right_layout = QVBoxLayout(right_panel)

            # Группа данных
            data_group = QGroupBox("📊 ДАННЫЕ С ESP32")
            data_group.setStyleSheet(connect_group.styleSheet())

            data_layout = QVBoxLayout()

            # Список данных
            self.esp32_data_list = QListWidget()
            self.esp32_data_list.setStyleSheet("""
                QListWidget {
                    background-color: #1a1a2e;
                    border: 1px solid #0f3460;
                    border-radius: 5px;
                    font-size: 12px;
                    min-height: 200px;
                }
            """)
            data_layout.addWidget(self.esp32_data_list)

            # Кнопка обновления данных
            btn_refresh_data = QPushButton("🔄 Обновить данные")
            btn_refresh_data.setStyleSheet("""
                QPushButton {
                    background-color: #00adb5;
                    padding: 10px;
                    margin-top: 10px;
                }
            """)
            btn_refresh_data.clicked.connect(self.refresh_esp32_data)
            data_layout.addWidget(btn_refresh_data)

            data_group.setLayout(data_layout)
            right_layout.addWidget(data_group)

            # Группа событий
            events_group = QGroupBox("📋 СОБЫТИЯ")
            events_group.setStyleSheet(connect_group.styleSheet())

            events_layout = QVBoxLayout()

            self.esp32_events_display = QTextEdit()
            self.esp32_events_display.setReadOnly(True)
            self.esp32_events_display.setStyleSheet("""
                QTextEdit {
                    background-color: #1a1a2e;
                    border: 1px solid #0f3460;
                    border-radius: 5px;
                    color: #aaaaaa;
                    font-size: 11px;
                    min-height: 150px;
                }
            """)
            events_layout.addWidget(self.esp32_events_display)

            events_group.setLayout(events_layout)
            right_layout.addWidget(events_group)

            right_layout.addStretch()
            container_layout.addWidget(right_panel, 1)

            layout.addWidget(container)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница ESP32")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы ESP32: {e}")

    def create_gaming_page(self):
        """Создание страницы игрового режима"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Область с прокруткой
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)

            # Контент
            content = QWidget()
            content_layout = QVBoxLayout(content)
            content_layout.setSpacing(20)

            # Заголовок
            title_label = QLabel("🎮 ИГРОВОЙ РЕЖИМ")
            title_label.setStyleSheet(
                "font-size: 28px; font-weight: bold; color: white; padding: 16px;"
                " background-color: #0f3460; border-radius: 8px;")
            content_layout.addWidget(title_label)

            # Профиль игрока
            profile_group = QGroupBox("👤 ПРОФИЛЬ ИГРОКА")
            profile_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 18px;
                    color: #00adb5;
                    border: 3px solid #0f3460;
                    border-radius: 15px;
                    padding-top: 25px;
                    background-color: #1a1a2e;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 20px;
                    padding: 0 15px 0 15px;
                }
            """)

            profile_layout = QGridLayout()
            profile_layout.setSpacing(15)

            # Аватар
            self.gaming_avatar = AvatarWidget()
            self.gaming_avatar.setFixedSize(100, 100)
            profile_layout.addWidget(self.gaming_avatar, 0, 0, 2, 1)

            # Основная информация
            self.gaming_username = QLabel("Стратег Фокуса")
            self.gaming_username.setStyleSheet("""
                QLabel {
                    font-size: 24px;
                    font-weight: bold;
                    color: #00adb5;
                }
            """)
            profile_layout.addWidget(self.gaming_username, 0, 1)

            self.gaming_level = QLabel("Уровень: 1")
            self.gaming_level.setStyleSheet("""
                QLabel {
                    font-size: 18px;
                    color: #f5a623;
                }
            """)
            profile_layout.addWidget(self.gaming_level, 1, 1)

            # Прогресс уровня
            level_progress = QWidget()
            level_layout = QVBoxLayout(level_progress)

            level_label = QLabel("Прогресс до следующего уровня:")
            level_label.setStyleSheet("font-size: 12px; color: #aaaaaa;")
            level_layout.addWidget(level_label)

            self.gaming_level_progress = QProgressBar()
            self.gaming_level_progress.setRange(0, 100)
            self.gaming_level_progress.setValue(0)
            self.gaming_level_progress.setTextVisible(True)
            self.gaming_level_progress.setFormat("%p%")
            self.gaming_level_progress.setStyleSheet("""
                QProgressBar {
                    border: 2px solid #0f3460;
                    border-radius: 8px;
                    height: 20px;
                    font-weight: bold;
                }
                QProgressBar::chunk {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #ff0080, stop:0.5 #00adb5, stop:1 #9013fe);
                    border-radius: 6px;
                }
            """)
            level_layout.addWidget(self.gaming_level_progress)

            profile_layout.addWidget(level_progress, 2, 0, 1, 2)

            # Достижения
            achievements_label = QLabel("🏆 Достижения: не отслеживаются")
            achievements_label.setStyleSheet("""
                QLabel {
                    font-size: 16px;
                    color: #ffeb3b;
                    font-weight: bold;
                }
            """)
            profile_layout.addWidget(achievements_label, 0, 2)

            # Серия дней
            streak_label = QLabel("🔥 Серия дней: 0")
            self.gaming_streak = streak_label
            streak_label.setStyleSheet("""
                QLabel {
                    font-size: 16px;
                    color: #ff5722;
                    font-weight: bold;
                }
            """)
            profile_layout.addWidget(streak_label, 1, 2)

            # Опыт
            exp_label = QLabel("⭐ Опыт: 0")
            self.gaming_exp = exp_label
            exp_label.setStyleSheet("""
                QLabel {
                    font-size: 16px;
                    color: #4caf50;
                    font-weight: bold;
                }
            """)
            profile_layout.addWidget(exp_label, 2, 2)

            profile_group.setLayout(profile_layout)
            content_layout.addWidget(profile_group)

            # Таблица лидеров
            leaderboard_group = QGroupBox("🏆 ТАБЛИЦА ЛИДЕРОВ (общий рейтинг пока недоступен)")
            leaderboard_group.setStyleSheet(profile_group.styleSheet())

            leaderboard_layout = QVBoxLayout()

            self.leaderboard_table = QTableWidget()
            self.leaderboard_table.setColumnCount(6)
            self.leaderboard_table.setHorizontalHeaderLabels([
                "🏅", "Игрок", "Уровень", "Опыт", "Сессий", "Серия"
            ])
            self.leaderboard_table.setEditTriggers(QTableWidget.NoEditTriggers)
            self.leaderboard_table.setStyleSheet("""
                QTableWidget {
                    background-color: #1a1a2e;
                    border: 1px solid #0f3460;
                    font-size: 12px;
                }
                QHeaderView::section {
                    background-color: #00adb5;
                    color: white;
                    padding: 8px;
                    font-weight: bold;
                }
            """)

            # Общего рейтинга нет (нет сервера), таблица остаётся пустой
            self.leaderboard_table.setRowCount(0)

            self.leaderboard_table.resizeColumnsToContents()
            leaderboard_layout.addWidget(self.leaderboard_table)

            leaderboard_group.setLayout(leaderboard_layout)
            content_layout.addWidget(leaderboard_group)

            # Задания
            quests_group = QGroupBox("📝 ЗАДАНИЯ")
            quests_group.setStyleSheet(profile_group.styleSheet())

            quests_layout = QVBoxLayout()

            # Ежедневные задания
            daily_quests = [
                ("☐ Провести 1 сессию", "10 опыта", "не отслеживается"),
                ("☐ Работать 60+ минут", "25 опыта", "не отслеживается"),
                ("☐ Достичь 90%+ фокуса", "15 опыта", "не отслеживается"),
                ("☐ Без блокировок", "20 опыта", "не отслеживается")
            ]

            for quest, reward, progress in daily_quests:
                quest_widget = QWidget()
                quest_widget_layout = QHBoxLayout(quest_widget)
                quest_widget_layout.setContentsMargins(0, 0, 0, 0)

                quest_label = QLabel(quest)
                quest_label.setStyleSheet("font-size: 14px; color: #eeeeee;")
                quest_widget_layout.addWidget(quest_label)

                quest_widget_layout.addStretch()

                reward_label = QLabel(reward)
                reward_label.setStyleSheet("font-size: 14px; color: #f5a623; font-weight: bold;")
                quest_widget_layout.addWidget(reward_label)

                progress_label = QLabel(progress)
                progress_label.setStyleSheet("font-size: 14px; color: #7ed321; font-weight: bold;")
                quest_widget_layout.addWidget(progress_label)

                quests_layout.addWidget(quest_widget)

            quests_group.setLayout(quests_layout)
            content_layout.addWidget(quests_group)

            content_layout.addStretch()

            scroll.setWidget(content)
            layout.addWidget(scroll)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница игрового режима")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы игрового режима: {e}")

    def create_settings_page(self):
        """Создание страницы настроек"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Вкладки настроек
            settings_tabs = QTabWidget()
            settings_tabs.setStyleSheet(self.monitoring_tabs.styleSheet())

            # Вкладка основных настроек
            general_tab = self.create_general_settings_tab()
            settings_tabs.addTab(general_tab, "⚙️ Основные")

            # Вкладка приложений
            apps_tab = self.create_apps_settings_tab()
            settings_tabs.addTab(apps_tab, "✅ Приложения")

            # Вкладка блокировки
            blocking_tab = self.create_blocking_settings_tab()
            settings_tabs.addTab(blocking_tab, "🚫 Блокировка")

            # Вкладка уведомлений
            notifications_tab = self.create_notifications_settings_tab()
            settings_tabs.addTab(notifications_tab, "🔔 Уведомления")

            # Вкладка внешнего вида
            appearance_tab = self.create_appearance_settings_tab()
            settings_tabs.addTab(appearance_tab, "🎨 Внешний вид")

            # Вкладка сети
            network_tab = self.create_network_settings_tab()
            settings_tabs.addTab(network_tab, "🌐 Сеть")

            layout.addWidget(settings_tabs)

            # Панель кнопок
            buttons_panel = QWidget()
            buttons_layout = QHBoxLayout(buttons_panel)
            buttons_layout.setContentsMargins(0, 10, 0, 0)

            # Кнопка сохранения
            btn_save = QPushButton("💾 Сохранить настройки")
            btn_save.setStyleSheet("""
                QPushButton {
                    background-color: #00adb5;
                    padding: 12px 25px;
                    font-weight: bold;
                    font-size: 14px;
                }
            """)
            btn_save.clicked.connect(self.save_settings)
            buttons_layout.addWidget(btn_save)

            # Кнопка сброса
            btn_reset = QPushButton("🔄 Сбросить настройки")
            btn_reset.setStyleSheet("""
                QPushButton {
                    background-color: #f5a623;
                    padding: 12px 25px;
                    font-weight: bold;
                    font-size: 14px;
                }
            """)
            btn_reset.clicked.connect(self.reset_settings)
            buttons_layout.addWidget(btn_reset)

            buttons_layout.addStretch()
            layout.addWidget(buttons_panel)

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница настроек")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы настроек: {e}")

    def create_general_settings_tab(self) -> QWidget:
        """Создание вкладки основных настроек"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Область с прокруткой
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(15)

        # Настройки сессии
        session_group = QGroupBox("⏰ НАСТРОЙКИ СЕССИЙ")
        session_group.setStyleSheet("""
            QGroupBox {
                margin-top: 16px;
                font-size: 14px;
                color: #00adb5;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)

        session_layout = QFormLayout()
        session_layout.setSpacing(10)

        # Длительность сессии по умолчанию
        self.settings_session_duration = QSpinBox()
        self.settings_session_duration.setRange(5, 180)
        self.settings_session_duration.setValue(25)
        self.settings_session_duration.setSuffix(" мин")
        session_layout.addRow("Длительность сессии:", self.settings_session_duration)

        # Длительность перерыва
        self.settings_break_duration = QSpinBox()
        self.settings_break_duration.setRange(1, 60)
        self.settings_break_duration.setValue(5)
        self.settings_break_duration.setSuffix(" мин")
        session_layout.addRow("Длительность перерыва:", self.settings_break_duration)

        # Максимальное количество предупреждений
        self.settings_max_warnings = QSpinBox()
        self.settings_max_warnings.setRange(1, 10)
        self.settings_max_warnings.setValue(3)
        session_layout.addRow("Макс предупреждений:", self.settings_max_warnings)

        # Дневная цель
        self.settings_daily_goal = QSpinBox()
        self.settings_daily_goal.setRange(10, 480)
        self.settings_daily_goal.setValue(120)
        self.settings_daily_goal.setSuffix(" мин")
        session_layout.addRow("Дневная цель:", self.settings_daily_goal)

        session_group.setLayout(session_layout)
        content_layout.addWidget(session_group)

        # Настройки системы
        system_group = QGroupBox("⚙️ НАСТРОЙКИ СИСТЕМЫ")
        system_group.setStyleSheet(session_group.styleSheet())

        system_layout = QFormLayout()
        system_layout.setSpacing(10)

        # Автозапуск
        self.settings_auto_start = QCheckBox("Запускать при старте системы")
        system_layout.addRow(self.settings_auto_start)

        # Автообновление
        self.settings_auto_update = QCheckBox("Проверять обновления автоматически")
        system_layout.addRow(self.settings_auto_update)

        # Резервное копирование
        self.settings_auto_backup = QCheckBox("Создавать резервные копии автоматически")
        system_layout.addRow(self.settings_auto_backup)

        # Интервал резервного копирования
        self.settings_backup_interval = QComboBox()
        self.settings_backup_interval.addItems(["Каждый час", "Каждый день", "Каждую неделю"])
        system_layout.addRow("Интервал резервного копирования:", self.settings_backup_interval)

        system_group.setLayout(system_layout)
        content_layout.addWidget(system_group)

        # Настройки безопасности
        security_group = QGroupBox("🛡️ НАСТРОЙКИ БЕЗОПАСНОСТИ")
        security_group.setStyleSheet(session_group.styleSheet())

        security_layout = QFormLayout()
        security_layout.setSpacing(10)

        # Требовать права администратора
        self.settings_require_admin = QCheckBox("Требовать права администратора")
        self.settings_require_admin.setChecked(True)
        security_layout.addRow(self.settings_require_admin)

        # Шифрование данных
        self.settings_encrypt_data = QCheckBox("Шифровать данные")
        security_layout.addRow(self.settings_encrypt_data)

        # Включить брандмауэр
        self.settings_enable_firewall = QCheckBox("Включить встроенный брандмауэр")
        self.settings_enable_firewall.setChecked(True)
        security_layout.addRow(self.settings_enable_firewall)

        # Максимальное количество попыток входа
        self.settings_max_login_attempts = QSpinBox()
        self.settings_max_login_attempts.setRange(1, 10)
        self.settings_max_login_attempts.setValue(3)
        security_layout.addRow("Макс попыток входа:", self.settings_max_login_attempts)

        security_group.setLayout(security_layout)
        content_layout.addWidget(security_group)

        content_layout.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll)

        return tab

    def create_apps_settings_tab(self) -> QWidget:
        """Создание вкладки настроек приложений"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Область с прокруткой
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(15)

        # Разрешенные приложения
        allowed_group = QGroupBox("✅ РАЗРЕШЕННЫЕ ПРИЛОЖЕНИЯ")
        allowed_group.setStyleSheet("""
            QGroupBox {
                margin-top: 16px;
                font-size: 14px;
                color: #00adb5;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)

        allowed_layout = QVBoxLayout()

        # Описание
        description = QLabel(
            "Добавьте названия процессов, которые разрешены во время работы.\n"
            "Все остальные приложения будут блокироваться.\n"
            "Системные приложения НЕ блокируются никогда.\n"
            "Пример: chrome.exe, notepad.exe, code.exe"
        )
        description.setStyleSheet("font-size: 11px; color: #888; margin-bottom: 10px;")
        allowed_layout.addWidget(description)

        # Поле для ввода приложений
        self.settings_allowed_apps = QTextEdit()
        self.settings_allowed_apps.setPlainText(
            "\n".join(self.config.get_user_setting("allowed_apps") or sorted(DEFAULT_ALLOWED)) + "\n")
        self.settings_allowed_apps.setMaximumHeight(200)
        self.settings_allowed_apps.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a2e;
                border: 1px solid #0f3460;
                border-radius: 6px;
                color: #eeeeee;
                font-family: monospace;
                font-size: 11px;
                padding: 8px;
            }
        """)
        allowed_layout.addWidget(self.settings_allowed_apps)

        # Кнопка загрузки из файла
        btn_load_apps = QPushButton("📂 Загрузить из файла")
        btn_load_apps.setStyleSheet("""
            QPushButton {
                background-color: #393e46;
                padding: 8px;
                font-size: 12px;
                margin-top: 5px;
            }
        """)
        btn_load_apps.clicked.connect(self.load_allowed_apps_from_file)
        allowed_layout.addWidget(btn_load_apps)

        allowed_group.setLayout(allowed_layout)
        content_layout.addWidget(allowed_group)

        # Исключения
        exceptions_group = QGroupBox("✅ ПОСТОЯННЫЕ ИСКЛЮЧЕНИЯ")
        exceptions_group.setStyleSheet(allowed_group.styleSheet())

        exceptions_layout = QVBoxLayout()

        # Список исключений
        self.settings_exceptions_list = QListWidget()
        self.settings_exceptions_list.setMaximumHeight(150)
        self.settings_exceptions_list.setStyleSheet("""
            QListWidget {
                background-color: #1a1a2e;
                border: 1px solid #0f3460;
                border-radius: 6px;
                color: #eeeeee;
                font-family: monospace;
                font-size: 11px;
            }
        """)

        # Загружаем исключения
        self.load_exceptions_to_list()

        exceptions_layout.addWidget(self.settings_exceptions_list)

        # Кнопки управления исключениями
        exceptions_buttons = QHBoxLayout()

        btn_from_running = QPushButton("📋 Выбрать из запущенных")
        btn_from_running.clicked.connect(self.add_exceptions_from_running)
        exceptions_buttons.addWidget(btn_from_running)

        btn_add_exception = QPushButton("✏️ Вручную")
        btn_add_exception.setStyleSheet("""
            QPushButton {
                background-color: #7ed321;
                padding: 8px;
                font-size: 12px;
            }
        """)
        btn_add_exception.clicked.connect(self.add_exception_manually)
        exceptions_buttons.addWidget(btn_add_exception)

        btn_remove_exception = QPushButton("🗑️ Удалить")
        btn_remove_exception.setStyleSheet("""
            QPushButton {
                background-color: #ff6b6b;
                padding: 8px;
                font-size: 12px;
            }
        """)
        btn_remove_exception.clicked.connect(self.remove_exception)
        exceptions_buttons.addWidget(btn_remove_exception)

        exceptions_buttons.addStretch()
        exceptions_layout.addLayout(exceptions_buttons)

        exceptions_group.setLayout(exceptions_layout)
        content_layout.addWidget(exceptions_group)

        content_layout.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll)

        return tab

    def create_blocking_settings_tab(self) -> QWidget:
        """Создание вкладки настроек блокировки"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Область с прокруткой
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(15)

        # Настройки блокировки
        blocking_group = QGroupBox("🚫 НАСТРОЙКИ БЛОКИРОВКИ")
        blocking_group.setStyleSheet("""
            QGroupBox {
                margin-top: 16px;
                font-size: 14px;
                color: #00adb5;
                border: 2px solid #0f3460;
                border-radius: 8px;
                padding-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)

        blocking_layout = QFormLayout()
        blocking_layout.setSpacing(10)

        # Длительность первой блокировки
        self.settings_block_duration1 = QSpinBox()
        self.settings_block_duration1.setRange(1, 300)
        self.settings_block_duration1.setValue(10)
        self.settings_block_duration1.setSuffix(" сек")
        blocking_layout.addRow("Блокировка 1:", self.settings_block_duration1)

        # Длительность второй блокировки
        self.settings_block_duration2 = QSpinBox()
        self.settings_block_duration2.setRange(1, 300)
        self.settings_block_duration2.setValue(30)
        self.settings_block_duration2.setSuffix(" сек")
        blocking_layout.addRow("Блокировка 2:", self.settings_block_duration2)

        # Длительность третьей блокировки
        self.settings_block_duration3 = QSpinBox()
        self.settings_block_duration3.setRange(1, 300)
        self.settings_block_duration3.setValue(60)
        self.settings_block_duration3.setSuffix(" сек")
        blocking_layout.addRow("Блокировка 3:", self.settings_block_duration3)

        # Режим блокировки
        self.settings_blocking_mode = QComboBox()
        self.settings_blocking_mode.addItems([
            "Только предупреждения",
            "Мягкая блокировка",
            "Полная блокировка",
            "Агрессивная блокировка"
        ])
        self.settings_blocking_mode.setCurrentIndex(2)
        blocking_layout.addRow("Режим блокировки:", self.settings_blocking_mode)

        # Включить мониторинг процессов
        self.settings_enable_process_monitoring = QCheckBox("Включить мониторинг процессов")
        self.settings_enable_process_monitoring.setChecked(True)
        blocking_layout.addRow(self.settings_enable_process_monitoring)

        # Интервал проверки
        self.settings_check_interval = QSpinBox()
        self.settings_check_interval.setRange(1, 60)
        self.settings_check_interval.setValue(2)
        self.settings_check_interval.setSuffix(" сек")
        blocking_layout.addRow("Интервал проверки:", self.settings_check_interval)

        blocking_group.setLayout(blocking_layout)
        content_layout.addWidget(blocking_group)

        # Настройки усталости
        fatigue_group = QGroupBox("😴 ДЕТЕКЦИЯ УСТАЛОСТИ")
        fatigue_group.setStyleSheet(blocking_group.styleSheet())

        fatigue_layout = QFormLayout()
        fatigue_layout.setSpacing(10)

        # Включить детекцию усталости
        self.settings_enable_fatigue_detection = QCheckBox("Включить детекцию усталости")
        self.settings_enable_fatigue_detection.setChecked(True)
        fatigue_layout.addRow(self.settings_enable_fatigue_detection)

        # Порог усталости
        self.settings_fatigue_threshold = QSpinBox()
        self.settings_fatigue_threshold.setRange(1, 10)
        self.settings_fatigue_threshold.setValue(5)
        fatigue_layout.addRow("Порог усталости:", self.settings_fatigue_threshold)

        # Включить детекцию отвлечений
        self.settings_enable_distraction_detection = QCheckBox("Включить детекцию отвлечений")
        self.settings_enable_distraction_detection.setChecked(True)
        fatigue_layout.addRow(self.settings_enable_distraction_detection)

        # Порог отвлечений
        self.settings_distraction_threshold = QSpinBox()
        self.settings_distraction_threshold.setRange(1, 20)
        self.settings_distraction_threshold.setValue(10)
        fatigue_layout.addRow("Порог отвлечений:", self.settings_distraction_threshold)

        fatigue_group.setLayout(fatigue_layout)
        content_layout.addWidget(fatigue_group)

        content_layout.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll)

        return tab

    def create_notifications_settings_tab(self) -> QWidget:
        """Создание вкладки настроек уведомлений"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        layout.addWidget(QLabel("🔔 Настройки уведомлений будут здесь..."))

        return tab

    def create_appearance_settings_tab(self) -> QWidget:
        """Создание вкладки настроек внешнего вида"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        layout.addWidget(QLabel("🎨 Настройки внешнего вида будут здесь..."))

        return tab

    def create_network_settings_tab(self) -> QWidget:
        """Создание вкладки настроек сети"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        layout.addWidget(QLabel("🌐 Настройки сети будут здесь..."))

        return tab

    def create_all_sessions_page(self):
        """Создание страницы всех сессий"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            # Заголовок
            title_label = QLabel("📚 ВСЕ СЕССИИ")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 24px;
                    font-weight: bold;
                    color: #00adb5;
                    padding: 20px;
                    text-align: center;
                }
            """)
            layout.addWidget(title_label)

            # Панель управления
            control_panel = QWidget()
            control_layout = QHBoxLayout(control_panel)

            # Фильтры
            filter_label = QLabel("Фильтр:")
            control_layout.addWidget(filter_label)

            self.sessions_filter = QComboBox()
            self.sessions_filter.addItems([
                "Все сессии",
                "Сегодня",
                "Эта неделя",
                "Этот месяц",
                "Успешные",
                "С предупреждениями"
            ])
            control_layout.addWidget(self.sessions_filter)

            # Поиск
            search_label = QLabel("Поиск:")
            control_layout.addWidget(search_label)

            self.sessions_search = QLineEdit()
            self.sessions_search.setPlaceholderText("Поиск по цели...")
            control_layout.addWidget(self.sessions_search)

            control_layout.addStretch()

            # Кнопки
            btn_refresh = QPushButton("🔄 Обновить")
            btn_refresh.setStyleSheet("""
                QPushButton {
                    background-color: #00adb5;
                    padding: 8px 15px;
                    font-size: 12px;
                }
            """)
            btn_refresh.clicked.connect(self.refresh_sessions_table)
            control_layout.addWidget(btn_refresh)

            btn_export = QPushButton("💾 Экспорт")
            btn_export.setStyleSheet("""
                QPushButton {
                    background-color: #7ed321;
                    padding: 8px 15px;
                    font-size: 12px;
                }
            """)
            btn_export.clicked.connect(self.export_sessions)
            control_layout.addWidget(btn_export)

            layout.addWidget(control_panel)

            # Таблица сессий
            self.sessions_table = QTableWidget()
            self.sessions_table.setColumnCount(8)
            self.sessions_table.setHorizontalHeaderLabels([
                "ID", "Дата", "Время", "Длительность",
                "Фокус", "Продуктивность", "Предупреждений", "Цель"
            ])

            # Настройка таблицы
            self.sessions_table.setEditTriggers(QTableWidget.NoEditTriggers)
            self.sessions_table.setSelectionBehavior(QTableWidget.SelectRows)
            self.sessions_table.setSelectionMode(QTableWidget.SingleSelection)
            self.sessions_table.horizontalHeader().setStretchLastSection(True)
            self.sessions_table.verticalHeader().setVisible(False)

            layout.addWidget(self.sessions_table)

            # Кнопка просмотра деталей
            btn_view_details = QPushButton("👁️ Просмотреть детали сессии")
            btn_view_details.setStyleSheet("""
                QPushButton {
                    background-color: #f5a623;
                    padding: 10px;
                    font-weight: bold;
                    margin-top: 10px;
                }
            """)
            btn_view_details.clicked.connect(self.view_session_details)
            layout.addWidget(btn_view_details)

            # Загружаем данные
            self.refresh_sessions_table()

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница всех сессий")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы всех сессий: {e}")

    def create_analytics_page(self):
        """Создание страницы аналитики"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            layout.addWidget(QLabel("🔍 Аналитика: раздел в разработке"))

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница аналитики")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы аналитики: {e}")

    def create_security_page(self):
        """Создание страницы безопасности"""
        try:
            page = QWidget()
            layout = QVBoxLayout(page)

            layout.addWidget(QLabel("🛡️ Безопасность: раздел в разработке"))

            # Добавляем страницу в stacked widget
            self.stacked_widget.addWidget(page)

            self.logger.debug("Создана страница безопасности")

        except Exception as e:
            self.logger.error(f"Ошибка создания страницы безопасности: {e}")

    def create_right_panel(self, main_layout):
        """Создание правой панели"""
        try:
            # Контейнер для правой панели
            right_panel = QFrame()
            right_panel.setObjectName("right_panel")
            right_panel.setFixedWidth(300)
            right_panel.setStyleSheet("""
                QFrame#right_panel {
                    background-color: #1a1a2e;
                    border-radius: 10px;
                    border: 2px solid #16213e;
                }
            """)

            # Вертикальный макет
            right_layout = QVBoxLayout(right_panel)
            right_layout.setContentsMargins(15, 15, 15, 15)
            right_layout.setSpacing(15)

            # Помощник
            assistant_group = QGroupBox("🤖 ПОМОЩНИК")
            assistant_group.setStyleSheet("""
                QGroupBox {
                    margin-top: 16px;
                    font-size: 16px;
                    font-weight: bold;
                    color: #00adb5;
                    border: 2px solid #16213e;
                    border-radius: 8px;
                    padding-top: 15px;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 10px 0 10px;
                }
            """)

            assistant_layout = QVBoxLayout()

            # Статус помощника
            assistant_status = QLabel("Focus Guardian AI")
            assistant_status.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    font-weight: bold;
                    color: #f5a623;
                    text-align: center;
                    padding: 5px;
                    background-color: #16213e;
                    border-radius: 6px;
                    margin-bottom: 10px;
                }
            """)
            assistant_layout.addWidget(assistant_status)

            # Индикаторы
            indicators = QWidget()
            indicators_layout = QVBoxLayout(indicators)

            # Фокус
            focus_widget = QWidget()
            focus_layout = QHBoxLayout(focus_widget)

            focus_label = QLabel("🎯 Фокус:")
            focus_label.setStyleSheet("font-size: 12px; color: #aaaaaa;")
            focus_layout.addWidget(focus_label)

            self.focus_value_label = QLabel("—")
            self.focus_value_label.setStyleSheet("font-size: 14px; font-weight: bold; color: white;")
            focus_layout.addWidget(self.focus_value_label)

            focus_layout.addStretch()
            indicators_layout.addWidget(focus_widget)

            # Продуктивность
            productivity_widget = QWidget()
            productivity_layout = QHBoxLayout(productivity_widget)

            productivity_label = QLabel("📊 Продуктивность:")
            productivity_label.setStyleSheet("font-size: 12px; color: #aaaaaa;")
            productivity_layout.addWidget(productivity_label)

            self.productivity_value_label = QLabel("—")
            self.productivity_value_label.setStyleSheet("font-size: 14px; font-weight: bold; color: white;")
            productivity_layout.addWidget(self.productivity_value_label)

            productivity_layout.addStretch()
            indicators_layout.addWidget(productivity_widget)

            assistant_layout.addWidget(indicators)

            assistant_group.setLayout(assistant_layout)
            right_layout.addWidget(assistant_group)

            # События
            events_group = QGroupBox("📋 СОБЫТИЯ")
            events_group.setStyleSheet(assistant_group.styleSheet())

            events_layout = QVBoxLayout()

            self.events_display = QTextEdit()
            self.events_display.setReadOnly(True)
            self.events_display.setMaximumHeight(150)
            self.events_display.setStyleSheet("""
                QTextEdit {
                    background-color: #16213e;
                    border: 1px solid #0f3460;
                    border-radius: 6px;
                    color: #aaaaaa;
                    font-size: 10px;
                    padding: 8px;
                }
            """)

            events_layout.addWidget(self.events_display)
            events_group.setLayout(events_layout)
            right_layout.addWidget(events_group)

            # Информация
            info_group = QGroupBox("ℹ️ ИНФОРМАЦИЯ")
            info_group.setStyleSheet(assistant_group.styleSheet())

            info_layout = QVBoxLayout()

            info_text = QLabel(
                f"🎯 FOCUS GUARDIAN PRO\n"
                f"Версия: {SystemConstants.VERSION}\n\n"
                "Включено:\n"
                "• Блокировка приложений\n"
                "• Мониторинг процессов\n"
                "• История сессий\n"
                "• ESP32 / ИИ: в разработке"
            )
            info_text.setStyleSheet("font-size: 11px; color: #888888; padding: 10px;")
            info_text.setWordWrap(True)

            info_layout.addWidget(info_text)

            self.today_stats_label = QLabel("")
            self.today_stats_label.setStyleSheet("font-size: 11px; color: #888888; padding: 10px;")
            info_layout.addWidget(self.today_stats_label)
            info_group.setLayout(info_layout)
            right_layout.addWidget(info_group)

            right_layout.addStretch()

            # Добавляем в основной макет
            main_layout.addWidget(right_panel)

        except Exception as e:
            self.logger.error(f"Ошибка создания правой панели: {e}")

    def create_status_bar(self):
        """Создание строки состояния"""
        try:
            status_bar = QStatusBar()
            self.setStatusBar(status_bar)

            # Левая часть
            self.status_label = QLabel("Готов к работе")
            status_bar.addWidget(self.status_label, 1)

            # Правая часть
            self.session_time_label = QLabel("Сессия: не активна")
            status_bar.addPermanentWidget(self.session_time_label)

            self.connected_devices_label = QLabel("Устройства: 0")
            status_bar.addPermanentWidget(self.connected_devices_label)

            self.cpu_status_label = QLabel("CPU: 0%")
            status_bar.addPermanentWidget(self.cpu_status_label)

        except Exception as e:
            self.logger.error(f"Ошибка создания строки состояния: {e}")

    def create_menu_bar(self):
        """Создание меню"""
        try:
            menu_bar = self.menuBar()

            # Меню Файл
            file_menu = menu_bar.addMenu("📁 Файл")

            new_session_action = QAction("🆕 Новая сессия", self)  # QAction теперь из QtGui
            new_session_action.triggered.connect(self.start_session)
            file_menu.addAction(new_session_action)

            file_menu.addSeparator()

            save_action = QAction("💾 Сохранить", self)
            save_action.triggered.connect(self.save_settings)
            file_menu.addAction(save_action)

            export_action = QAction("📤 Экспорт данных", self)
            export_action.triggered.connect(self.export_data)
            file_menu.addAction(export_action)

            file_menu.addSeparator()

            exit_action = QAction("🚪 Выход", self)
            exit_action.triggered.connect(self.close)
            file_menu.addAction(exit_action)

            # Меню Вид
            view_menu = menu_bar.addMenu("👁️ Вид")

            dashboard_action = QAction("📊 Главная", self)
            dashboard_action.triggered.connect(lambda: self.show_page("dashboard"))
            view_menu.addAction(dashboard_action)

            monitoring_action = QAction("👁️ Мониторинг", self)
            monitoring_action.triggered.connect(lambda: self.show_page("monitoring"))
            view_menu.addAction(monitoring_action)

            sessions_action = QAction("⏰ Сессии", self)
            sessions_action.triggered.connect(lambda: self.show_page("sessions"))
            view_menu.addAction(sessions_action)

            view_menu.addSeparator()

            fullscreen_action = QAction("🖥️ Полный экран", self)
            fullscreen_action.setCheckable(True)
            fullscreen_action.triggered.connect(self.toggle_fullscreen)
            view_menu.addAction(fullscreen_action)

            # Меню Инструменты
            tools_menu = menu_bar.addMenu("🔧 Инструменты")

            settings_action = QAction("⚙️ Настройки", self)
            settings_action.triggered.connect(lambda: self.show_page("settings"))
            tools_menu.addAction(settings_action)

            tools_menu.addSeparator()

            system_info_action = QAction("📋 Системная информация", self)
            system_info_action.triggered.connect(self.show_system_info)
            tools_menu.addAction(system_info_action)

            process_manager_action = QAction("🔄 Менеджер процессов", self)
            process_manager_action.triggered.connect(self.show_process_manager)
            tools_menu.addAction(process_manager_action)

            # Меню Помощь
            help_menu = menu_bar.addMenu("❓ Помощь")

            help_action = QAction("📚 Справка", self)
            help_action.triggered.connect(self.show_help)
            help_menu.addAction(help_action)

            about_action = QAction("ℹ️ О программе", self)
            about_action.triggered.connect(self.show_about)
            help_menu.addAction(about_action)

        except Exception as e:
            self.logger.error(f"Ошибка создания меню: {e}")

    def create_toolbar(self):
        """Создание панели инструментов"""
        try:
            toolbar = QToolBar("Панель инструментов")
            self.addToolBar(toolbar)

            # Кнопка начала сессии
            self.toolbar_start_btn = QAction("▶", self)  # QAction теперь из QtGui
            self.toolbar_start_btn.setToolTip("Начать сессию")
            self.toolbar_start_btn.triggered.connect(self.start_session)
            toolbar.addAction(self.toolbar_start_btn)


            # Кнопка паузы
            self.toolbar_pause_btn = QAction("⏸", self)
            self.toolbar_pause_btn.setToolTip("Пауза")
            self.toolbar_pause_btn.setEnabled(False)
            self.toolbar_pause_btn.triggered.connect(self.pause_session)
            toolbar.addAction(self.toolbar_pause_btn)

            # Кнопка остановки
            self.toolbar_stop_btn = QAction("⏹", self)
            self.toolbar_stop_btn.setToolTip("Завершить сессию")
            self.toolbar_stop_btn.setEnabled(False)
            self.toolbar_stop_btn.triggered.connect(self.stop_session)
            toolbar.addAction(self.toolbar_stop_btn)

            toolbar.addSeparator()

            # Кнопка блокировки
            self.toolbar_block_btn = QAction("🚫", self)
            self.toolbar_block_btn.setToolTip("Включить/выключить блокировку")
            self.toolbar_block_btn.setCheckable(True)
            self.toolbar_block_btn.triggered.connect(self.toggle_blocking)
            toolbar.addAction(self.toolbar_block_btn)

            toolbar.addSeparator()

            # Кнопка обновления
            refresh_action = QAction("🔄", self)
            refresh_action.setToolTip("Обновить")
            refresh_action.triggered.connect(self.refresh_all)
            toolbar.addAction(refresh_action)

            # Кнопка настроек
            settings_action = QAction("⚙️", self)
            settings_action.setToolTip("Настройки")
            settings_action.triggered.connect(lambda: self.show_page("settings"))
            toolbar.addAction(settings_action)

        except Exception as e:
            self.logger.error(f"Ошибка создания панели инструментов: {e}")

    def init_timers(self):
        """Инициализация таймеров"""
        try:
            # Таймер сессии
            self.session_timer = QTimer()
            self.session_timer.timeout.connect(self.update_session_timer)

            # Таймер обновления UI
            self.ui_update_timer = QTimer()
            self.ui_update_timer.timeout.connect(self.update_ui)
            self.ui_update_timer.start(1000)  # Каждую секунду

            # Таймер обновления системной информации
            self.system_update_timer = QTimer()
            self.system_update_timer.timeout.connect(self.update_system_info)
            self.system_update_timer.start(5000)  # Каждые 5 секунд

            # Таймер обновления ESP32 данных
            self.esp32_update_timer = QTimer()
            self.esp32_update_timer.timeout.connect(self.update_esp32_data)
            self.esp32_update_timer.start(3000)  # Каждые 3 секунды

            self.logger.debug("Таймеры инициализированы")

        except Exception as e:
            self.logger.error(f"Ошибка инициализации таймеров: {e}")

    def show_welcome_message(self):
        """Показ приветственного сообщения"""
        try:
            # Показываем информационное сообщение при первом запуске
            if not self.config.get_user_setting("welcome_shown", False):
                QMessageBox.information(
                    self,
                    "Добро пожаловать в Focus Guardian Pro!",
                    "🎯 Добро пожаловать в Focus Guardian Pro - вашу личную систему "
                    "для повышения концентрации и продуктивности!\n\n"
                    "🌟 Возможности системы:\n"
                    "• Блокировка отвлекающих приложений: три предупреждения, "
                    "затем окно сворачивается и не раскрывается\n"
                    "• Мониторинг процессов\n"
                    "• История сессий и показатель «фокус по приложениям»\n"
                    "• Игровая система с уровнями (заготовка)\n"
                    "• ESP32 и анализ усталости: в разработке\n\n"
                    "💡 Совет: Начните с настройки разрешенных приложений "
                    "и попробуйте начать свою первую сессию!"
                )

                # Отмечаем что сообщение показано
                self.config.set_user_setting("welcome_shown", True)

        except Exception as e:
            self.logger.error(f"Ошибка показа приветственного сообщения: {e}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С СЕССИЯМИ ==========

    def start_session(self):
        """Начало сессии"""
        try:
            if self.session_active:
                QMessageBox.warning(self, "Сессия уже активна",
                                  "Пожалуйста, завершите текущую сессию перед началом новой.")
                return

            # Получаем настройки
            duration = self.session_duration_spin.value()
            goal = self.session_goal_edit.text().strip()

            if not goal:
                goal = "Сессия фокуса"

            # Создаем новую сессию
            self.current_session = {
                'id': int(time.time()),
                'start_time': datetime.now(),
                'duration': duration,
                'goal': goal,
                'warnings': 0,
                'blocks': 0,
                'distractions': 0,
                'focus_score': None,          # считается по реальному времени в приложениях
                'productivity_score': None,   # пока не измеряется
                'status': 'active'
            }
            self.current_session['db_id'] = self._db_create_session(goal)

            # Устанавливаем таймер
            self.session_time_remaining = duration * 60  # в секундах
            self.session_timer.start(1000)

            # Обновляем UI
            self.session_active = True
            self.update_session_ui()

            # Блокировщик всегда знает, что сессия идёт; блокировка включается кнопкой
            self.blocker.reset_blocked_apps()
            self.blocker.reset_session_stats()
            self.blocker.session_paused = False
            self.blocker.snapshot_running()
            self.blocker.session_active = True
            self.blocker.max_warnings = self.max_warnings_spin.value()
            self.blocker.is_blocking = self.btn_toggle_blocking.isChecked()
            if self.blocker.is_blocking:
                self.add_event("Сессия начата с блокировкой")
            else:
                self.add_event("Сессия начата без блокировки (фокус всё равно измеряется)")
            self.update_live_metrics()

            # Обновляем статус
            self.status_label.setText(f"Сессия активна: {goal}")
            self.session_time_label.setText(f"Сессия: {duration}:00")

            # Показываем уведомление
            connections = self._connection_summary()
            self.add_event(connections.replace("\n", "; "))
            QMessageBox.information(self, "Сессия начата",
                                  f"🎯 Сессия начата!\nЦель: {goal}\nДлительность: {duration} минут"
                                  f"\n\nПодключения:\n{connections}")

            self.logger.info(f"Сессия начата: {goal} ({duration} минут)")

        except Exception as e:
            self.logger.error(f"Ошибка начала сессии: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось начать сессию: {str(e)}")

    def _connection_summary(self) -> str:
        """Что реально подключено прямо сейчас: ПК, телефон, аппаратная часть."""
        lines = [f"💻 ПК: подключён ({platform.node() or 'этот компьютер'})"]
        phone = any(d.get('type') in ('mobile', 'android') for d in list(self.network.devices.values()))
        lines.append("📱 Телефон: подключён" if phone else "📱 Телефон: не подключён")
        hardware = False
        try:
            url = f"http://{self.esp32_ip_edit.text().strip()}:{self.esp32_port_edit.text().strip()}/api/status"
            hardware = requests.get(url, timeout=1).status_code == 200
        except Exception:
            pass
        lines.append("🔌 Аппаратная часть (ESP32): подключена" if hardware
                     else "🔌 Аппаратная часть (ESP32): не подключена")
        return "\n".join(lines)

    def pause_session(self):
        """Пауза сессии"""
        try:
            if not self.session_active:
                return

            if self.session_paused:
                # Возобновление сессии
                self.session_paused = False
                self.session_timer.start()
                self.btn_pause_session.setText("⏸ ПАУЗА")
                self.toolbar_pause_btn.setText("⏸")
                self.add_event("Сессия продолжена")
                self.status_label.setText("Сессия продолжена")

                # Возобновляем блокировку
                self.blocker.session_paused = False

                self.logger.info("Сессия продолжена")
            else:
                # Пауза сессии
                self.session_paused = True
                self.session_timer.stop()
                self.btn_pause_session.setText("▶ ПРОДОЛЖИТЬ")
                self.toolbar_pause_btn.setText("▶")
                self.add_event("Сессия на паузе")
                self.status_label.setText("Сессия на паузе")

                # Приостанавливаем блокировку
                self.blocker.session_paused = True

                self.logger.info("Сессия поставлена на паузу")

        except Exception as e:
            self.logger.error(f"Ошибка паузы сессии: {e}")

    def stop_session(self):
        """Завершение сессии"""
        try:
            if not self.session_active:
                return

            # Останавливаем таймер
            self.session_timer.stop()

            # Завершаем сессию
            end_time = datetime.now()
            duration = round((end_time - self.current_session['start_time']).total_seconds() / 60)

            # Обновляем данные сессии
            self.current_session['end_time'] = end_time
            self.current_session['duration'] = duration
            self.current_session['status'] = 'completed'
            self.current_session['focus_score'] = self.blocker.focus_percent()

            # Сохраняем сессию
            self.save_session()

            # Обновляем UI
            self.session_active = False
            self.session_paused = False
            self.update_session_ui()

            # Отключаем блокировку
            self.blocker.is_blocking = False
            self.blocker.session_active = False
            self.blocker.reset_blocked_apps()

            # Обновляем статус
            self.status_label.setText("Сессия завершена")
            self.session_time_label.setText("Сессия: не активна")

            # Показываем результаты
            self.show_session_results()

            # Очищаем текущую сессию
            self.current_session = None
            self.update_live_metrics()

            self.logger.info(f"Сессия завершена, длительность: {duration} минут")

        except Exception as e:
            self.logger.error(f"Ошибка завершения сессии: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось завершить сессию: {str(e)}")

    def update_session_timer(self):
        """Обновление таймера сессии"""
        try:
            if self.session_active and not self.session_paused:
                self.session_time_remaining -= 1

                # Обновляем отображение таймера
                minutes = self.session_time_remaining // 60
                seconds = self.session_time_remaining % 60

                # Обновляем таймер на странице сессий
                self.session_timer_label.setText(f"{minutes:02d}:{seconds:02d}")

                # Обновляем таймер на дашборде
                self.session_timer_display.setText(f"{minutes:02d}:{seconds:02d}")

                # Обновляем прогресс-бар
                total_time = self.current_session['duration'] * 60
                progress = ((total_time - self.session_time_remaining) / total_time) * 100
                self.session_progress.setValue(int(progress))
                self.session_progress_bar.setValue(int(progress))

                # Обновляем статус в строке состояния
                self.session_time_label.setText(f"Сессия: {minutes:02d}:{seconds:02d}")
                self.update_live_metrics()
                if self.session_time_remaining % 10 == 0:
                    self.autosave_session()

                # Проверяем завершение времени
                if self.session_time_remaining <= 0:
                    self.stop_session()
                    self.show_timer_complete()

        except Exception as e:
            self.logger.error(f"Ошибка обновления таймера сессии: {e}")

    def update_session_ui(self):
        """Обновление UI связанного с сессией"""
        try:
            # Кнопки
            self.btn_start_session.setEnabled(not self.session_active)
            self.btn_pause_session.setEnabled(self.session_active)
            self.btn_stop_session.setEnabled(self.session_active)

            self.toolbar_start_btn.setEnabled(not self.session_active)
            self.toolbar_pause_btn.setEnabled(self.session_active)
            self.toolbar_stop_btn.setEnabled(self.session_active)

            # Текст кнопки паузы
            if self.session_paused:
                self.btn_pause_session.setText("▶ ПРОДОЛЖИТЬ")
                self.toolbar_pause_btn.setText("▶")
            else:
                self.btn_pause_session.setText("⏸ ПАУЗА")
                self.toolbar_pause_btn.setText("⏸")

            # Цель сессии
            if self.current_session:
                goal = self.current_session.get('goal', 'Не установлена')
                self.session_goal_label.setText(f"Цель: {goal}")

        except Exception as e:
            self.logger.error(f"Ошибка обновления UI сессии: {e}")

    def _local_user_id(self) -> int:
        """Id локального пользователя в БД (создаётся при первом обращении)."""
        if getattr(self, '_local_user_id_cache', None):
            return self._local_user_id_cache
        row = self.database.execute_query(
            "SELECT id FROM users WHERE username = ?", ("local",), fetch_one=True)
        if row:
            uid = row['id']
        else:
            uid = self.database.create_user("local", uuid.uuid4().hex, None, "Локальный пользователь")
        self._local_user_id_cache = uid
        return uid

    def _db_create_session(self, goal: str):
        """Создаёт запись о сессии в БД (время локальное). Возвращает id или None."""
        try:
            sid = self.database.execute_query(
                "INSERT INTO sessions (user_id, start_time, goal, session_type) VALUES (?, ?, ?, 'work')",
                (self._local_user_id(), datetime.now().strftime("%Y-%m-%d %H:%M:%S"), goal))
            self.database.commit()
            return sid
        except Exception as e:
            self.logger.error(f"Не удалось создать запись о сессии в БД: {e}")
            return None

    def autosave_session(self):
        """Промежуточная запись идущей сессии: данные не пропадут, если программу закроют."""
        try:
            cs = self.current_session
            if not cs or not cs.get('db_id'):
                return
            now = datetime.now()
            focus = self.blocker.focus_percent()
            self.database.execute_query(
                "UPDATE sessions SET end_time=?, duration=?, focus_score=?, warnings=?, blocks=?,"
                " distractions=?, notes=? WHERE id=?",
                (now.strftime("%Y-%m-%d %H:%M:%S"),
                 round((now - cs['start_time']).total_seconds() / 60),
                 focus or 0, cs['warnings'], cs['blocks'], cs['distractions'],
                 None if focus is not None else "focus_not_measured", cs['db_id']))
            self.database.commit()
            self.refresh_statistics()
        except Exception as e:
            self.logger.error(f"Ошибка автосохранения сессии: {e}")

    def save_session(self):
        """Сохранение завершённой сессии в БД"""
        try:
            if not self.current_session:
                return
            cs = self.current_session
            sid = cs.get('db_id')
            if not sid:
                return
            measured = cs.get('focus_score') is not None
            fields = dict(
                end_time=cs['end_time'].strftime("%Y-%m-%d %H:%M:%S"),
                duration=cs['duration'],
                focus_score=cs['focus_score'] if measured else 0,
                productivity_score=0,   # не измеряется; в таблицах показывается как «—»
                warnings=cs.get('warnings', 0),
                blocks=cs.get('blocks', 0),
                distractions=cs.get('distractions', 0),
                notes="focus_not_measured" if not measured else None,
            )
            try:
                self.database.complete_session(sid, **fields)
            except Exception as e:
                # статистика пользователя могла не обновиться, сама сессия записана
                self.logger.error(f"Ошибка обновления статистики после сессии: {e}")
            self.database.cache.clear()
            self.refresh_statistics()
            self.logger.info(f"Сессия {sid} сохранена в БД")
        except Exception as e:
            self.logger.error(f"Ошибка сохранения сессии: {e}")

    def update_live_metrics(self):
        """Показатели в правой панели и на главной: только реальные значения, иначе «—»."""
        try:
            cs = self.current_session if self.session_active else None
            focus = self.blocker.focus_percent() if cs else None
            focus_txt = f"{focus:.0f}%" if focus is not None else "—"
            self.focus_value_label.setText(focus_txt)
            self.productivity_value_label.setText("—")
            mw = self.metric_widgets
            if 'focus' in mw:
                mw['focus'].value_label.setText(focus_txt)
                if hasattr(mw['focus'], 'progress_bar'):
                    mw['focus'].progress_bar.setValue(int(focus or 0))
            if 'productivity' in mw:
                mw['productivity'].value_label.setText("—")
                if hasattr(mw['productivity'], 'progress_bar'):
                    mw['productivity'].progress_bar.setValue(0)
            if 'warnings' in mw:
                mw['warnings'].value_label.setText(str(cs['warnings']) if cs else "0")
            if 'blocks' in mw:
                mw['blocks'].value_label.setText(str(cs['blocks']) if cs else "0")
            if 'time' in mw:
                minutes = int((datetime.now() - cs['start_time']).total_seconds() // 60) if cs else 0
                mw['time'].value_label.setText(f"{minutes} мин")
        except Exception as e:
            self.logger.debug(f"Не удалось обновить показатели: {e}")

    def show_toast(self, text: str, color: str = "#f5a623", msec: int = 5000):
        """Небольшое уведомление поверх окон (не забирает фокус)."""
        try:
            toast = QLabel(text)
            toast.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
            toast.setAttribute(Qt.WA_ShowWithoutActivating, True)
            toast.setStyleSheet(
                f"QLabel {{ background-color: #1a1a2e; color: white; border: 2px solid {color};"
                f" border-radius: 8px; padding: 12px 16px; font-size: 15px; font-weight: bold; }}")
            toast.adjustSize()
            screen = QApplication.primaryScreen().availableGeometry()
            toast.move(screen.right() - toast.width() - 20, screen.bottom() - toast.height() - 20)
            toast.show()
            self._toasts = getattr(self, '_toasts', [])
            self._toasts.append(toast)
            QTimer.singleShot(msec, lambda t=toast: (t.close(), self._toasts.remove(t) if t in self._toasts else None))
        except Exception as e:
            self.logger.debug(f"Не удалось показать уведомление: {e}")

    def show_session_results(self):
        """Показ результатов сессии"""
        try:
            if not self.current_session:
                return

            duration = self.current_session['duration']
            focus_score = self.current_session['focus_score']
            productivity_score = self.current_session['productivity_score']
            focus_txt = f"{focus_score:.1f}%" if focus_score is not None else "не измерен"
            focus_cls = ('good' if focus_score >= 90 else 'average' if focus_score >= 70 else 'bad') \
                if focus_score is not None else 'average'
            prod_txt = "не измеряется"
            prod_cls = 'average'
            warnings = self.current_session['warnings']
            blocks = self.current_session['blocks']
            goal = self.current_session['goal']

            # Создаем HTML для красивого отображения
            html = f"""
            <html>
            <head>
            <style>
                body {{
                    background-color: #1a1a2e;
                    color: #eeeeee;
                    font-family: 'Segoe UI', Arial, sans-serif;
                }}
                .header {{
                    color: #00adb5;
                    font-size: 24px;
                    font-weight: bold;
                    text-align: center;
                    margin-bottom: 20px;
                }}
                .stats {{
                    background-color: #16213e;
                    border: 2px solid #0f3460;
                    border-radius: 10px;
                    padding: 20px;
                    margin: 10px 0;
                }}
                .stat-row {{
                    display: flex;
                    justify-content: space-between;
                    margin: 8px 0;
                }}
                .stat-label {{
                    color: #aaaaaa;
                    font-size: 16px;
                }}
                .stat-value {{
                    color: white;
                    font-size: 18px;
                    font-weight: bold;
                }}
                .good {{
                    color: #7ed321 !important;
                }}
                .average {{
                    color: #f5a623 !important;
                }}
                .bad {{
                    color: #ff6b6b !important;
                }}
                .goal {{
                    background-color: #0f3460;
                    padding: 15px;
                    border-radius: 8px;
                    margin-top: 20px;
                    text-align: center;
                }}
            </style>
            </head>
            <body>
                <div class="header">🎉 СЕССИЯ ЗАВЕРШЕНА!</div>
                
                <div class="stats">
                    <div class="stat-row">
                        <span class="stat-label">⏱️ Длительность:</span>
                        <span class="stat-value">{duration} минут</span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">🎯 Уровень фокуса:</span>
                        <span class="stat-value {focus_cls}">
                            {focus_txt}
                        </span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">📊 Продуктивность:</span>
                        <span class="stat-value {prod_cls}">
                            {prod_txt}
                        </span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">⚠️ Предупреждений:</span>
                        <span class="stat-value {'good' if warnings == 0 else 'average' if warnings <= 3 else 'bad'}">
                            {warnings}
                        </span>
                    </div>
                    <div class="stat-row">
                        <span class="stat-label">🚫 Блокировок:</span>
                        <span class="stat-value {'good' if blocks == 0 else 'bad'}">
                            {blocks}
                        </span>
                    </div>
                </div>
                
                <div class="goal">
                    <div style="color: #00adb5; font-weight: bold; margin-bottom: 5px;">Цель сессии:</div>
                    <div style="color: white; font-size: 16px;">{goal}</div>
                </div>
                
                <div style="margin-top: 20px; text-align: center; color: #888; font-size: 12px;">
                    Результаты сохранены в истории сессий
                </div>
            </body>
            </html>
            """

            # Создаем диалоговое окно
            dialog = QDialog(self)
            dialog.setWindowTitle("📊 Результаты сессии")
            dialog.setFixedSize(400, 350)

            layout = QVBoxLayout(dialog)

            text_browser = QTextBrowser()
            text_browser.setHtml(html)
            text_browser.setOpenExternalLinks(True)
            layout.addWidget(text_browser)

            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            buttons.accepted.connect(dialog.accept)
            layout.addWidget(buttons)

            dialog.exec()

        except Exception as e:
            self.logger.error(f"Ошибка показа результатов сессии: {e}")

    def show_timer_complete(self):
        """Показ уведомления о завершении времени"""
        try:
            QMessageBox.information(self, "⏰ Время вышло!",
                                  "Сессия завершена!\n\nВремя работы истекло. Рекомендуется сделать перерыв.")

        except Exception as e:
            self.logger.error(f"Ошибка показа уведомления: {e}")

    def apply_session_settings(self):
        """Применение настроек сессии"""
        try:
            # Обновляем настройки
            duration = self.settings_session_duration.value()
            break_duration = self.settings_break_duration.value()
            max_warnings = self.settings_max_warnings.value()
            daily_goal = self.settings_daily_goal.value()

            # Обновляем UI
            self.session_duration_spin.setValue(duration)
            self.break_duration_spin.setValue(break_duration)
            self.max_warnings_spin.setValue(max_warnings)

            # Обновляем блокировщик
            self.blocker.max_warnings = max_warnings

            # Сохраняем настройки
            self.config.set_user_setting("session_duration", duration)
            self.config.set_user_setting("break_duration", break_duration)
            self.config.set_user_setting("max_warnings", max_warnings)
            self.config.set_user_setting("daily_goal", daily_goal)

            # Показываем уведомление
            QMessageBox.information(self, "Настройки применены",
                                  "Настройки сессии успешно применены!")

            self.add_event("Настройки сессии применены")
            self.logger.info("Настройки сессии применены")

        except Exception as e:
            self.logger.error(f"Ошибка применения настроек сессии: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось применить настройки: {str(e)}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С БЛОКИРОВКОЙ ==========

    def toggle_blocking(self):
        """Включение/выключение блокировки"""
        try:
            if self.btn_toggle_blocking.isChecked():
                # Включение блокировки
                self.blocker.is_blocking = True
                self.btn_toggle_blocking.setText("✅ БЛОКИРОВКА ВКЛЮЧЕНА")
                self.toolbar_block_btn.setChecked(True)

                # Обновляем настройки блокировщика
                self.blocker.max_warnings = self.max_warnings_spin.value()

                if self.session_active:
                    self.add_event("Блокировка включена")
                else:
                    self.add_event("Блокировка включена: заработает, когда начнётся сессия")
                self.logger.info("Блокировка включена")
            else:
                # Выключение блокировки
                self.blocker.is_blocking = False
                self.blocker.reset_blocked_apps()
                self.btn_toggle_blocking.setText("🚫 ВКЛЮЧИТЬ БЛОКИРОВКУ")
                self.toolbar_block_btn.setChecked(False)

                self.add_event("Блокировка выключена")
                self.logger.info("Блокировка выключена")

        except Exception as e:
            self.logger.error(f"Ошибка переключения блокировки: {e}")

    def refresh_processes_table(self):
        """Обновление таблицы процессов"""
        try:
            # Получаем список процессов
            processes = self.blocker.get_process_list()

            # Очищаем таблицу
            self.processes_table.setRowCount(0)

            # Заполняем таблицу
            for i, proc in enumerate(processes):
                self.processes_table.insertRow(i)

                # Процесс
                self.processes_table.setItem(i, 0, QTableWidgetItem(proc['name']))

                # PID
                pid_item = QTableWidgetItem(str(proc['pid']))
                pid_item.setTextAlignment(Qt.AlignCenter)
                self.processes_table.setItem(i, 1, pid_item)

                # CPU
                cpu_item = QTableWidgetItem(f"{proc['cpu_percent']:.1f}%")
                cpu_item.setTextAlignment(Qt.AlignCenter)
                self.processes_table.setItem(i, 2, cpu_item)

                # Память
                mem_item = QTableWidgetItem(f"{proc['memory_percent']:.1f}%")
                mem_item.setTextAlignment(Qt.AlignCenter)
                self.processes_table.setItem(i, 3, mem_item)

                # Статус
                status_item = QTableWidgetItem(proc['status'])
                self.processes_table.setItem(i, 4, status_item)

                # Предупреждения
                warn_item = QTableWidgetItem(str(proc['warnings']))
                warn_item.setTextAlignment(Qt.AlignCenter)
                self.processes_table.setItem(i, 5, warn_item)

                # Статус
                if proc['blocked']:
                    block_item = QTableWidgetItem("🚫 Скрыто")
                    block_item.setForeground(QColor("#ff6b6b"))
                elif proc.get('protected'):
                    block_item = QTableWidgetItem("🛡️ Системный")
                    block_item.setForeground(QColor("#aaaaaa"))
                elif proc['allowed']:
                    block_item = QTableWidgetItem("✅ Разрешено")
                    block_item.setForeground(QColor("#7ed321"))
                elif proc['warnings'] > 0:
                    block_item = QTableWidgetItem(f"⚠️ Предупреждений: {proc['warnings']}")
                    block_item.setForeground(QColor("#f5a623"))
                else:
                    block_item = QTableWidgetItem("не в списке")
                    block_item.setForeground(QColor("#aaaaaa"))
                self.processes_table.setItem(i, 6, block_item)

                # Исключение
                if proc['exception']:
                    exc_item = QTableWidgetItem("✅ Исключение")
                    exc_item.setForeground(QColor("#f5a623"))
                else:
                    exc_item = QTableWidgetItem("❌ Нет")
                    exc_item.setForeground(QColor("#aaaaaa"))
                self.processes_table.setItem(i, 7, exc_item)

                # Действия
                action_widget = QWidget()
                action_layout = QHBoxLayout(action_widget)
                action_layout.setContentsMargins(0, 0, 0, 0)

                if not proc['allowed'] and not proc['exception']:
                    btn_add_exception = QPushButton("➕")
                    btn_add_exception.setFixedSize(25, 25)
                    btn_add_exception.setStyleSheet("""
                        QPushButton {
                            background-color: #7ed321;
                            color: white;
                            border: none;
                            border-radius: 3px;
                            font-weight: bold;
                        }
                        QPushButton:hover {
                            background-color: #68b11c;
                        }
                    """)
                    btn_add_exception.clicked.connect(
                        lambda checked=False, p=proc['name']: self.add_exception_from_table(p)
                    )
                    action_layout.addWidget(btn_add_exception)

                if not proc['allowed']:
                    btn_force_block = QPushButton("🚫")
                    btn_force_block.setFixedSize(25, 25)
                    btn_force_block.setStyleSheet("""
                        QPushButton {
                            background-color: #ff6b6b;
                            color: white;
                            border: none;
                            border-radius: 3px;
                            font-weight: bold;
                        }
                        QPushButton:hover {
                            background-color: #e55a5a;
                        }
                    """)
                    btn_force_block.clicked.connect(
                        lambda checked=False, p=proc['name']: self.force_block_from_table(p)
                    )
                    action_layout.addWidget(btn_force_block)

                action_layout.addStretch()
                self.processes_table.setCellWidget(i, 8, action_widget)

            # Автоматически подгоняем ширину столбцов
            self.processes_table.resizeColumnsToContents()

            self.logger.debug(f"Таблица процессов обновлена: {len(processes)} процессов")

        except Exception as e:
            self.logger.error(f"Ошибка обновления таблицы процессов: {e}")

    def add_exception_from_table(self, process_name: str):
        """Добавление исключения из таблицы"""
        try:
            self.blocker.add_permanent_exception(process_name)
            self.load_exceptions_to_list()
            self.refresh_processes_table()
            self.add_event(f"Добавлено исключение: {process_name}")

            QMessageBox.information(self, "Исключение добавлено",
                                  f"Процесс {process_name} добавлен в список исключений.")

        except Exception as e:
            self.logger.error(f"Ошибка добавления исключения: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить исключение: {str(e)}")

    def force_block_from_table(self, process_name: str):
        """Принудительная блокировка из таблицы"""
        try:
            reply = QMessageBox.question(
                self,
                "Принудительная блокировка",
                f"Вы уверены, что хотите принудительно заблокировать процесс {process_name}?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # Ищем процесс для блокировки
                for proc in psutil.process_iter(['name', 'pid']):
                    try:
                        if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                            pid = proc.pid
                            # Устанавливаем максимальное количество предупреждений
                            self.blocker.blocked_apps[process_name.lower()] = self.blocker.max_warnings
                            self.blocker.block_process(process_name.lower(), pid, self.blocker.max_warnings)
                            break
                    except:
                        continue

                self.refresh_processes_table()
                self.add_event(f"Принудительно заблокирован: {process_name}")

                QMessageBox.information(self, "Процесс заблокирован",
                                      f"Процесс {process_name} принудительно заблокирован.")

        except Exception as e:
            self.logger.error(f"Ошибка принудительной блокировки: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось заблокировать процесс: {str(e)}")

    def export_processes(self):
        """Экспорт списка процессов"""
        try:
            filename, _ = QFileDialog.getSaveFileName(
                self, "Экспорт процессов",
                "processes.csv", "CSV Files (*.csv)"
            )

            if filename:
                processes = self.blocker.get_process_list()

                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        'Process', 'PID', 'CPU%', 'Memory%', 'Status',
                        'Warnings', 'Blocked', 'Exception', 'Allowed'
                    ])

                    for proc in processes:
                        writer.writerow([
                            proc['name'], proc['pid'],
                            f"{proc['cpu_percent']:.1f}",
                            f"{proc['memory_percent']:.1f}",
                            proc['status'], proc['warnings'],
                            proc['blocked'], proc['exception'],
                            proc['allowed']
                        ])

                QMessageBox.information(self, "Экспорт", "Процессы успешно экспортированы!")
                self.add_event(f"Процессы экспортированы в {filename}")
                self.logger.info(f"Процессы экспортированы в {filename}")

        except Exception as e:
            self.logger.error(f"Ошибка экспорта процессов: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка экспорта: {str(e)}")

    def force_block_process(self):
        """Принудительная блокировка процесса"""
        try:
            process_name, ok = QInputDialog.getText(
                self, "🚫 Принудительная блокировка",
                "Введите название процесса для блокировки (например: chrome.exe):"
            )

            if ok and process_name:
                # Добавляем в заблокированные
                for proc in psutil.process_iter(['pid', 'name']):
                    try:
                        if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                            pid = proc.pid
                            # Устанавливаем максимальное количество предупреждений
                            self.blocker.blocked_apps[process_name.lower()] = self.blocker.max_warnings
                            self.blocker.block_process(process_name.lower(), pid, self.blocker.max_warnings)
                            break
                    except:
                        continue

                self.refresh_processes_table()
                self.add_event(f"Принудительно заблокирован: {process_name}")

                QMessageBox.information(self, "Процесс заблокирован",
                                      f"Процесс {process_name} принудительно заблокирован.")

        except Exception as e:
            self.logger.error(f"Ошибка принудительной блокировки: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось заблокировать процесс: {str(e)}")

    def load_exceptions_to_list(self):
        """Загрузка исключений в список"""
        try:
            if hasattr(self, 'settings_exceptions_list'):
                self.settings_exceptions_list.clear()
                for exception in self.blocker.permanent_exceptions:
                    self.settings_exceptions_list.addItem(exception)

                self.logger.debug(f"Загружено {len(self.blocker.permanent_exceptions)} исключений")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки исключений: {e}")

    def add_exceptions_from_running(self):
        """Галочками выбрать открытые программы, которые не нужно блокировать"""
        apps = self.blocker.get_window_apps()
        if not apps:
            QMessageBox.information(self, "Запущенные программы",
                                    "Открытых программ не найдено. Откройте нужную и повторите.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Разрешить программы")
        dialog.resize(520, 420)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Отметьте программы, которые можно использовать во время сессии:"))
        listing = QListWidget()
        for name, title in apps:
            short = title if len(title) <= 45 else title[:45] + "…"
            item = QListWidgetItem(f"{short}   ({name})")
            item.setData(Qt.UserRole, name)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if name in self.blocker.permanent_exceptions else Qt.Unchecked)
            listing.addItem(item)
        layout.addWidget(listing)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() != QDialog.Accepted:
            return
        for i in range(listing.count()):
            item = listing.item(i)
            name = item.data(Qt.UserRole)
            if item.checkState() == Qt.Checked:
                self.blocker.add_permanent_exception(name)
            else:
                self.blocker.permanent_exceptions.discard(name)
        self.blocker.save_exceptions()
        self.load_exceptions_to_list()
        self.add_event("Список исключений обновлён")

    def add_exception_manually(self):
        """Добавление исключения вручную"""
        try:
            process_name, ok = QInputDialog.getText(
                self, "➕ Добавление исключения",
                "Введите название процесса (например: chrome.exe):"
            )

            if ok and process_name:
                self.blocker.add_permanent_exception(process_name.lower())
                self.load_exceptions_to_list()
                self.add_event(f"Добавлено исключение: {process_name}")

                QMessageBox.information(self, "Исключение добавлено",
                                      f"Процесс {process_name} добавлен в список исключений.")

        except Exception as e:
            self.logger.error(f"Ошибка добавления исключения: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось добавить исключение: {str(e)}")

    def remove_exception(self):
        """Удаление исключения"""
        try:
            selected_items = self.settings_exceptions_list.selectedItems()

            if not selected_items:
                QMessageBox.warning(self, "Выбор", "Выберите исключение для удаления")
                return

            process_name = selected_items[0].text()

            reply = QMessageBox.question(
                self,
                "Удаление исключения",
                f"Вы уверены, что хотите удалить исключение для процесса {process_name}?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                if process_name in self.blocker.permanent_exceptions:
                    self.blocker.permanent_exceptions.remove(process_name)
                    self.blocker.save_exceptions()
                    self.load_exceptions_to_list()
                    self.add_event(f"Удалено исключение: {process_name}")

                    QMessageBox.information(self, "Исключение удалено",
                                          f"Исключение для процесса {process_name} удалено.")

        except Exception as e:
            self.logger.error(f"Ошибка удаления исключения: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить исключение: {str(e)}")

    def load_allowed_apps_from_file(self):
        """Загрузка разрешенных приложений из файла"""
        try:
            filename, _ = QFileDialog.getOpenFileName(
                self, "Загрузка разрешенных приложений",
                "", "Text Files (*.txt);;All Files (*)"
            )

            if filename:
                with open(filename, 'r', encoding='utf-8') as f:
                    apps = f.read().splitlines()

                # Фильтруем пустые строки
                apps = [app.strip() for app in apps if app.strip()]

                # Устанавливаем в текстовое поле
                self.settings_allowed_apps.setPlainText("\n".join(apps))

                QMessageBox.information(self, "Загрузка",
                                      f"Загружено {len(apps)} приложений из файла.")
                self.add_event(f"Разрешенные приложения загружены из {filename}")
                self.logger.info(f"Разрешенные приложения загружены из {filename}")

        except Exception as e:
            self.logger.error(f"Ошибка загрузки приложений: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки: {str(e)}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С ESP32 ==========

    def connect_to_esp32(self):
        """Подключение к ESP32"""
        try:
            ip = self.esp32_ip_edit.text().strip()
            port = self.esp32_port_edit.text().strip()

            if not ip:
                QMessageBox.warning(self, "Ошибка", "Введите IP адрес ESP32")
                return

            # Формируем URL
            url = f"http://{ip}:{port}/api/status"

            # Пробуем подключиться
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                data = response.json()

                # Обновляем статус
                self.esp32_connection_status.setText(f"Статус: ✅ Подключен ({data.get('device_id', 'Unknown')})")
                self.esp32_connection_status.setStyleSheet("color: #7ed321;")
                self.btn_connect_esp32_main.setText("🔗 Переподключиться")

                # Обновляем данные
                self.update_esp32_data_display(data)

                # Добавляем событие
                self.add_event(f"Подключено к ESP32: {ip}:{port}")
                self.logger.info(f"Подключено к ESP32: {ip}:{port}")

                QMessageBox.information(self, "Успех", "Успешно подключено к ESP32!")
            else:
                self.esp32_connection_status.setText(f"Статус: ❌ Ошибка подключения ({response.status_code})")
                self.esp32_connection_status.setStyleSheet("color: #ff6b6b;")

                QMessageBox.warning(self, "Ошибка", f"Не удалось подключиться к ESP32. Код: {response.status_code}")

        except requests.exceptions.RequestException as e:
            self.esp32_connection_status.setText("Статус: ❌ Ошибка сети")
            self.esp32_connection_status.setStyleSheet("color: #ff6b6b;")

            QMessageBox.critical(self, "Ошибка сети", f"Не удалось подключиться к ESP32: {str(e)}")
            self.logger.error(f"Ошибка подключения к ESP32: {e}")

        except Exception as e:
            self.logger.error(f"Ошибка подключения к ESP32: {e}")
            QMessageBox.critical(self, "Ошибка", f"Неожиданная ошибка: {str(e)}")

    def update_esp32_data(self):
        """Обновление данных ESP32"""
        try:
            # Этот метод вызывается по таймеру
            # В реальной системе здесь бы обновлялись данные с подключенного ESP32

            # Для демо просто обновляем время
            current_time = datetime.now().strftime("%H:%M:%S")
            self.add_esp32_event(f"Обновление: {current_time}")

        except Exception as e:
            self.logger.error(f"Ошибка обновления данных ESP32: {e}")

    def update_esp32_data_display(self, data: Dict):
        """Обновление отображения данных ESP32"""
        try:
            # Очищаем список
            self.esp32_data_list.clear()

            # Добавляем данные
            items = [
                f"📱 Устройство: {data.get('device_id', 'Unknown')}",
                f"🌐 IP: {data.get('ip', 'Unknown')}",
                f"📡 Статус: {data.get('status', 'Unknown')}",
                f"🎯 Лицо обнаружено: {'✅ Да' if data.get('face_detected') else '❌ Нет'}",
                f"😴 Усталость: {'⚠️ Да' if data.get('fatigue_detected') else '✅ Нет'}",
                f"👁️ Глаза: {'Закрыты' if data.get('eyes_closed') else 'Открыты'}",
                f"👄 Рот: {'Открыт' if data.get('mouth_open') else 'Закрыт'}",
                f"🎮 Сервоприводы: X={data.get('servo_x', 0)}°, Y={data.get('servo_y', 0)}°"
            ]

            for item in items:
                self.esp32_data_list.addItem(item)

        except Exception as e:
            self.logger.error(f"Ошибка обновления отображения ESP32: {e}")

    def refresh_esp32_data(self):
        """Обновление данных ESP32 вручную"""
        try:
            self.add_esp32_event("Ручное обновление данных...")

            # Здесь должна быть логика запроса данных с ESP32
            # Пока просто обновляем время
            current_time = datetime.now().strftime("%H:%M:%S")
            self.add_esp32_event(f"Данные обновлены: {current_time}")

        except Exception as e:
            self.logger.error(f"Ошибка обновления данных ESP32: {e}")

    def add_esp32_event(self, event: str):
        """Добавление события ESP32"""
        try:
            timestamp = datetime.now().strftime("%H:%M:%S")
            event_text = f"[{timestamp}] {event}"

            current_text = self.esp32_events_display.toPlainText()

            if current_text:
                new_text = event_text + "\n" + current_text
            else:
                new_text = event_text

            # Ограничиваем количество событий
            events = new_text.split("\n")
            if len(events) > 20:
                events = events[:20]

            self.esp32_events_display.setText("\n".join(events))

        except Exception as e:
            self.logger.error(f"Ошибка добавления события ESP32: {e}")

    def scan_network(self):
        """Сканирование сети на наличие устройств"""
        try:
            self.add_event("Сканирование сети...")
            self.network_devices_list.clear()

            # Реальные данные: устройства из ARP-таблицы компьютера (те, с кем он недавно общался)
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            out = subprocess.run(["arp", "-a"], capture_output=True, text=True,
                                 timeout=10, creationflags=flags).stdout
            devices = []
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 3 and parts[0].count('.') == 3 and '-' in parts[1]:
                    ip, mac = parts[0], parts[1].lower()
                    first = int(ip.split('.')[0]) if ip.split('.')[0].isdigit() else 0
                    if first >= 224 or ip.endswith('.255'):
                        continue   # multicast и broadcast
                    devices.append(f"🖥️ {ip} — MAC {mac}")

            for device in devices:
                self.network_devices_list.addItem(device)

            self.device_info_label.setText(f"Найдено устройств: {len(devices)} (по ARP-таблице).")
            self.add_event(f"Сканирование сети завершено: устройств {len(devices)}")

            if not devices:
                QMessageBox.information(self, "Сканирование завершено",
                                        "Устройств в ARP-таблице не найдено. ESP32 можно подключить вручную по IP.")

        except Exception as e:
            self.logger.error(f"Ошибка сканирования сети: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка сканирования сети: {str(e)}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ СО СТАТИСТИКОЙ ==========

    @staticmethod
    def _summarize_sessions(sessions: List[Dict]) -> Dict:
        """Сводка по списку сессий. focus_avg/focus_best равны None, если фокус не измерялся."""
        focus = [s['focus'] for s in sessions if s['focus'] is not None]
        return {
            'count': len(sessions),
            'minutes': sum(s['duration'] for s in sessions),
            'longest': max((s['duration'] for s in sessions), default=0),
            'focus_avg': sum(focus) / len(focus) if focus else None,
            'focus_best': max(focus) if focus else None,
            'warnings': sum(s['warnings'] for s in sessions),
            'blocks': sum(s['blocks'] for s in sessions),
            'distractions': sum(s['distractions'] for s in sessions),
            'after_block': sum(max(0, s['distractions'] - s['warnings']) for s in sessions),
        }

    @staticmethod
    def _streaks(dates, today):
        """(текущая серия, лучшая серия) в днях по датам сессий вида ГГГГ-ММ-ДД."""
        days = sorted({datetime.strptime(d, "%Y-%m-%d").date() for d in dates})
        best = run = 0
        prev = None
        for day in days:
            run = run + 1 if prev and (day - prev).days == 1 else 1
            best = max(best, run)
            prev = day
        current = run if prev and (today - prev).days <= 1 else 0
        return current, best

    def refresh_statistics(self):
        """Заполняет статистику и счётчик «Сегодня» из базы данных"""
        try:
            sessions = self._load_sessions_for_ui()
            today = datetime.now().date()
            since = {
                'day': today,
                'week': today - timedelta(days=today.weekday()),
                'month': today.replace(day=1),
            }

            def pct(value):
                return "—" if value is None else f"{value:.0f}%"

            total = self._summarize_sessions(sessions)
            current, best = self._streaks([s['date'] for s in sessions], today)
            values = {
                "Всего сессий": str(total['count']),
                "Общее время": f"{total['minutes']} мин",
                "Средний фокус": pct(total['focus_avg']),
                "Лучший фокус": pct(total['focus_best']),
                "Самая длинная сессия": f"{total['longest']} мин",
                "Всего предупреждений": str(total['warnings']),
                "Всего блокировок": str(total['blocks']),
                "Всего отвлечений": str(total['distractions']),
                "Попыток после блокировки": str(total['after_block']),
                "Текущая серия": f"{current} дн.",
                "Лучшая серия": f"{best} дн.",
            }
            # достижения не измеряются: там остаётся «—»
            for name, text in values.items():
                if name in self.overall_stat_labels:
                    self.overall_stat_labels[name].setText(text)

            for key, start in since.items():
                part = self._summarize_sessions(
                    [s for s in sessions if s['date'] >= start.isoformat()])
                self.period_stat_labels[key].setText(
                    f"Сессий: {part['count']}\n"
                    f"Время: {part['minutes']} мин\n"
                    f"Средний фокус: {pct(part['focus_avg'])}\n"
                    f"Предупреждений: {part['warnings']}\n"
                    f"Блокировок: {part['blocks']}\n"
                    f"Отвлечений: {part['distractions']}\n"
                    f"Из них после блокировки: {part['after_block']}")
                if key == 'day':
                    self.today_stats_label.setText(
                        f"📊 Сегодня: сессий {part['count']}\n"
                        f"⏱️ Время: {part['minutes']} мин\n"
                        f"🎯 Средний фокус: {pct(part['focus_avg'])}")

            self._update_level(total['minutes'], current)

        except Exception as e:
            self.logger.error(f"Ошибка обновления статистики: {e}")

    def _update_level(self, minutes: int, streak: int):
        """Уровень считается только из сохранённой истории: 2 очка опыта за минуту сессии."""
        exp = minutes * 2
        thresholds = self.gamification.level_thresholds
        level = max(lv for lv, need in thresholds.items() if exp >= need)
        next_need = thresholds.get(level + 1)
        progress = 100 if next_need is None else int(
            100 * (exp - thresholds[level]) / (next_need - thresholds[level]))
        for label in (self.level_label, self.gaming_level):
            label.setText(f"Уровень: {level}")
        self.level_progress.setValue(progress)
        self.gaming_level_progress.setValue(progress)
        self.gaming_exp.setText(f"⭐ Опыт: {exp}")
        self.gaming_streak.setText(f"🔥 Серия дней: {streak}")

    def _apply_profile(self):
        """Имя, цвет аватара и дневная цель из сохранённого профиля."""
        name = self.user_profile.get("name") or "Гость"
        self.username_label.setText(name)
        self.gaming_username.setText(name)
        color = self.user_profile.get("color")
        if color:
            self.avatar_widget.set_color(QColor(color))
            self.gaming_avatar.set_color(QColor(color))
        self.settings_daily_goal.setValue(int(self.user_profile.get("daily_goal", 120)))

    def _load_sessions_for_ui(self) -> List[Dict]:
        """Сессии из БД в удобном для таблицы виде. Пустая история даёт пустой список."""
        try:
            self.database.cache.clear()
            rows = self.database.get_user_sessions(self._local_user_id(), limit=100000)
        except Exception as e:
            self.logger.error(f"Не удалось прочитать сессии из БД: {e}")
            return []
        result = []
        for r in rows:
            if not r.get('end_time'):
                continue   # незавершённые (например, программу закрыли посреди сессии)
            try:
                st = datetime.strptime(str(r['start_time'])[:19], "%Y-%m-%d %H:%M:%S")
                en = datetime.strptime(str(r['end_time'])[:19], "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
            measured = (r.get('notes') != "focus_not_measured")
            result.append({
                'id': r['id'],
                'date': st.strftime("%Y-%m-%d"),
                'time': f"{st.strftime('%H:%M')} - {en.strftime('%H:%M')}",
                'duration': r.get('duration') or 0,
                'focus': r.get('focus_score') if measured else None,
                'warnings': r.get('warnings') or 0,
                'blocks': r.get('blocks') or 0,
                'distractions': r.get('distractions') or 0,
                'goal': r.get('goal') or '',
            })
        return result

    def refresh_sessions_table(self):
        """Обновление таблицы сессий: только реальные записи из базы данных"""
        try:
            self.sessions_table.setRowCount(0)
            sessions = self._load_sessions_for_ui()

            for i, session in enumerate(sessions):
                self.sessions_table.insertRow(i)

                id_item = QTableWidgetItem(str(session['id']))
                id_item.setTextAlignment(Qt.AlignCenter)
                self.sessions_table.setItem(i, 0, id_item)
                self.sessions_table.setItem(i, 1, QTableWidgetItem(session['date']))
                self.sessions_table.setItem(i, 2, QTableWidgetItem(session['time']))

                duration_item = QTableWidgetItem(f"{session['duration']} мин")
                duration_item.setTextAlignment(Qt.AlignCenter)
                self.sessions_table.setItem(i, 3, duration_item)

                if session['focus'] is None:
                    focus_item = QTableWidgetItem("—")
                else:
                    focus_item = QTableWidgetItem(f"{session['focus']:.0f}%")
                    if session['focus'] >= 90:
                        focus_item.setForeground(QColor("#7ed321"))
                    elif session['focus'] >= 70:
                        focus_item.setForeground(QColor("#f5a623"))
                    else:
                        focus_item.setForeground(QColor("#ff6b6b"))
                focus_item.setTextAlignment(Qt.AlignCenter)
                self.sessions_table.setItem(i, 4, focus_item)

                prod_item = QTableWidgetItem("—")   # продуктивность не измеряется
                prod_item.setTextAlignment(Qt.AlignCenter)
                self.sessions_table.setItem(i, 5, prod_item)

                warn_item = QTableWidgetItem(str(session['warnings']))
                warn_item.setTextAlignment(Qt.AlignCenter)
                if session['warnings'] == 0:
                    warn_item.setForeground(QColor("#7ed321"))
                elif session['warnings'] <= 3:
                    warn_item.setForeground(QColor("#f5a623"))
                else:
                    warn_item.setForeground(QColor("#ff6b6b"))
                self.sessions_table.setItem(i, 6, warn_item)

                self.sessions_table.setItem(i, 7, QTableWidgetItem(session['goal']))

            self.sessions_table.resizeColumnsToContents()
            self.logger.debug(f"Таблица сессий обновлена: {len(sessions)} записей")

        except Exception as e:
            self.logger.error(f"Ошибка обновления таблицы сессий: {e}")

    def export_sessions(self):
        """Экспорт реальных сессий из базы данных в CSV"""
        try:
            sessions = self._load_sessions_for_ui()
            if not sessions:
                QMessageBox.information(self, "Экспорт", "Нет завершённых сессий для экспорта.")
                return

            filename, _ = QFileDialog.getSaveFileName(
                self, "Экспорт сессий",
                "sessions.csv", "CSV Files (*.csv)"
            )

            if filename:
                with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f, delimiter=';')
                    writer.writerow([
                        'ID', 'Дата', 'Время', 'Длительность (мин)', 'Фокус по приложениям (%)',
                        'Предупреждений', 'Скрытий приложений', 'Цель сессии'
                    ])
                    for r in sessions:
                        writer.writerow([
                            r['id'], r['date'], r['time'], r['duration'],
                            '' if r['focus'] is None else f"{r['focus']:.1f}",
                            r['warnings'], r['blocks'], r['goal']
                        ])

                QMessageBox.information(self, "Экспорт", f"Экспортировано сессий: {len(sessions)}")
                self.add_event(f"Сессии экспортированы в {filename}")
                self.logger.info(f"Сессии экспортированы в {filename}")

        except Exception as e:
            self.logger.error(f"Ошибка экспорта сессий: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка экспорта: {str(e)}")

    def view_session_details(self):
        """Просмотр деталей сессии (данные из таблицы, то есть из БД)"""
        try:
            selected_items = self.sessions_table.selectedItems()

            if not selected_items:
                QMessageBox.warning(self, "Выбор", "Выберите сессию для просмотра")
                return

            row = selected_items[0].row()
            session_id = self.sessions_table.item(row, 0).text()
            rec = next((r for r in self._load_sessions_for_ui() if str(r['id']) == session_id), None)
            blocks = rec['blocks'] if rec else "—"

            details = (
                f"Сессия #{session_id}\n\n"
                f"Дата: {self.sessions_table.item(row, 1).text()}\n"
                f"Время: {self.sessions_table.item(row, 2).text()}\n"
                f"Длительность: {self.sessions_table.item(row, 3).text()}\n\n"
                f"Фокус по приложениям: {self.sessions_table.item(row, 4).text()}\n"
                f"Предупреждений: {self.sessions_table.item(row, 6).text()}\n"
                f"Приложений скрыто или закрыто: {blocks}\n"
                f"Отвлечений всего: {rec['distractions'] if rec else '—'}\n\n"
                f"Цель: {self.sessions_table.item(row, 7).text()}\n\n"
                "Фокус по приложениям: доля времени сессии, когда активным было приложение из "
                "списка разрешённых. Продуктивность пока не измеряется."
            )
            QMessageBox.information(self, f"Детали сессии #{session_id}", details)

        except Exception as e:
            self.logger.error(f"Ошибка просмотра деталей сессии: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка просмотра деталей: {str(e)}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С НАСТРОЙКАМИ ==========

    def save_settings(self):
        """Сохранение настроек"""
        try:
            # Сохранение основных настроек
            self.config.set_user_setting("session_duration", self.settings_session_duration.value())
            self.config.set_user_setting("break_duration", self.settings_break_duration.value())
            self.config.set_user_setting("max_warnings", self.settings_max_warnings.value())
            self.config.set_user_setting("daily_goal", self.settings_daily_goal.value())

            # Сохранение настроек системы
            self.config.set_user_setting("auto_start", self.settings_auto_start.isChecked())
            self.config.set_user_setting("auto_update", self.settings_auto_update.isChecked())
            self.config.set_user_setting("auto_backup", self.settings_auto_backup.isChecked())

            # Сохранение настроек безопасности
            self.config.set_user_setting("require_admin", self.settings_require_admin.isChecked())
            self.config.set_user_setting("encrypt_data", self.settings_encrypt_data.isChecked())
            self.config.set_user_setting("enable_firewall", self.settings_enable_firewall.isChecked())
            self.config.set_user_setting("max_login_attempts", self.settings_max_login_attempts.value())

            # Сохранение разрешенных приложений
            apps_text = self.settings_allowed_apps.toPlainText()
            apps = [app.strip() for app in apps_text.split('\n') if app.strip()]
            self.config.set_user_setting("allowed_apps", apps)

            # Обновляем блокировщик
            self.blocker.load_settings(apps)
            self.blocker.max_warnings = self.settings_max_warnings.value()

            # Сохранение настроек блокировки
            self.config.set_user_setting("block_duration1", self.settings_block_duration1.value())
            self.config.set_user_setting("block_duration2", self.settings_block_duration2.value())
            self.config.set_user_setting("block_duration3", self.settings_block_duration3.value())
            self.config.set_user_setting("blocking_mode", self.settings_blocking_mode.currentText())
            self.config.set_user_setting("enable_process_monitoring", self.settings_enable_process_monitoring.isChecked())
            self.config.set_user_setting("check_interval", self.settings_check_interval.value())

            # Сохранение настроек усталости
            self.config.set_user_setting("enable_fatigue_detection", self.settings_enable_fatigue_detection.isChecked())
            self.config.set_user_setting("fatigue_threshold", self.settings_fatigue_threshold.value())
            self.config.set_user_setting("enable_distraction_detection", self.settings_enable_distraction_detection.isChecked())
            self.config.set_user_setting("distraction_threshold", self.settings_distraction_threshold.value())

            # Обновляем ИИ
            self.ai.enable_fatigue_detection = self.settings_enable_fatigue_detection.isChecked()
            self.ai.enable_distraction_detection = self.settings_enable_distraction_detection.isChecked()
            self.ai.fatigue_threshold = self.settings_fatigue_threshold.value()
            self.ai.distraction_threshold = self.settings_distraction_threshold.value()

            QMessageBox.information(self, "Сохранение", "Настройки успешно сохранены!")
            self.add_event("Настройки сохранены")
            self.logger.info("Настройки сохранены")

        except Exception as e:
            self.logger.error(f"Ошибка сохранения настроек: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка сохранения: {str(e)}")

    def reset_settings(self):
        """Сброс настроек"""
        try:
            reply = QMessageBox.question(
                self, "Сброс настроек",
                "Вы уверены, что хотите сбросить все настройки к значениям по умолчанию?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # Сброс настроек сессии
                self.settings_session_duration.setValue(25)
                self.settings_break_duration.setValue(5)
                self.settings_max_warnings.setValue(3)
                self.settings_daily_goal.setValue(120)

                # Сброс настроек системы
                self.settings_auto_start.setChecked(False)
                self.settings_auto_update.setChecked(True)
                self.settings_auto_backup.setChecked(True)

                # Сброс настроек безопасности
                self.settings_require_admin.setChecked(True)
                self.settings_encrypt_data.setChecked(False)
                self.settings_enable_firewall.setChecked(True)
                self.settings_max_login_attempts.setValue(3)

                # Сброс разрешенных приложений
                default_apps = [
                    'chrome.exe', 'firefox.exe', 'msedge.exe',
                    'code.exe', 'pycharm.exe', 'notepad.exe',
                    'explorer.exe', 'taskmgr.exe', 'powershell.exe'
                ]
                self.settings_allowed_apps.setPlainText('\n'.join(default_apps))

                # Сброс настроек блокировки
                self.settings_block_duration1.setValue(10)
                self.settings_block_duration2.setValue(30)
                self.settings_block_duration3.setValue(60)
                self.settings_blocking_mode.setCurrentIndex(2)
                self.settings_enable_process_monitoring.setChecked(True)
                self.settings_check_interval.setValue(2)

                # Сброс настроек усталости
                self.settings_enable_fatigue_detection.setChecked(True)
                self.settings_fatigue_threshold.setValue(5)
                self.settings_enable_distraction_detection.setChecked(True)
                self.settings_distraction_threshold.setValue(10)

                # Обновление UI
                self.session_duration_spin.setValue(25)
                self.break_duration_spin.setValue(5)
                self.max_warnings_spin.setValue(3)

                QMessageBox.information(self, "Сброс настроек",
                                        "Настройки сброшены к значениям по умолчанию!")
                self.add_event("Настройки сброшены к значениям по умолчанию")
                self.logger.info("Настройки сброшены")

        except Exception as e:
            self.logger.error(f"Ошибка сброса настроек: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка сброса: {str(e)}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С СОБЫТИЯМИ И УВЕДОМЛЕНИЯМИ ==========

    def on_blocker_warning(self, app: str, count: int, limit: int):
        self.add_event(f"⚠️ Предупреждение {count}/{limit}: {app}")
        if self.current_session:
            self.current_session['warnings'] += 1
            self.current_session['distractions'] += 1
        tail = "Следующее нарушение: окно будет свёрнуто." if count >= limit else "Вернитесь к работе."
        self.show_toast(f"⚠️ {app}: предупреждение {count}/{limit}\n{tail}")
        self.update_live_metrics()

    def on_blocker_blocked(self, app: str, pid: int):
        self.add_event(f"🚫 Скрыто: {app} (окна свёрнуты, процесс не закрыт)")
        if self.current_session:
            self.current_session['blocks'] += 1
        self.show_toast(f"🚫 {app} скрыто до конца сессии", color="#ff6b6b")
        self.update_live_metrics()

    def on_app_closed(self, app: str, pid: int):
        self.add_event(f"⛔ Закрыто: {app} (открыто после начала сессии)")
        if self.current_session:
            self.current_session['blocks'] += 1
            self.current_session['distractions'] += 1
        self.show_toast(f"⛔ {app} закрыто: идёт сессия\nНужна программа? Добавьте в исключения.",
                        color="#ff6b6b")
        self.update_live_metrics()

    def on_attempt_blocked(self, app: str):
        if self.current_session:
            self.current_session['distractions'] += 1
        self.add_event(f"🔁 Попытка открыть скрытое: {app}")
        self.update_live_metrics()

    def on_blocker_failed(self, app: str, reason: str):
        self.add_event(f"❌ Не удалось скрыть {app}: {reason}")

    def add_event(self, event: str):
        """Добавление события в журнал"""
        try:
            timestamp = datetime.now().strftime("%H:%M:%S")
            event_text = f"[{timestamp}] {event}"

            # Обновляем отображение событий
            current_text = self.events_display.toPlainText()
            if current_text:
                new_text = event_text + "\n" + current_text
            else:
                new_text = event_text

            # Ограничиваем количество событий
            events = new_text.split("\n")
            if len(events) > 10:
                events = events[:10]

            self.events_display.setText("\n".join(events))

            # Логируем событие
            self.logger.info(f"Событие: {event}")

        except Exception as e:
            self.logger.error(f"Ошибка добавления события: {e}")

    def on_ai_prediction(self, prediction_type: str, data: Dict):
        """Обработка предсказаний ИИ"""
        try:
            if prediction_type == 'fatigue':
                fatigue_level = data.get('fatigue_level', 0)
                is_fatigued = data.get('is_fatigued', False)

                if is_fatigued:
                    self.add_event(f"⚠️ Обнаружена усталость: уровень {fatigue_level:.1f}")

                    # Обновляем метрику усталости
                    if 'fatigue' in self.metric_widgets:
                        widget = self.metric_widgets['fatigue']
                        if hasattr(widget, 'value_label'):
                            widget.value_label.setText(f"{fatigue_level:.1f}")
                        if hasattr(widget, 'progress_bar'):
                            widget.progress_bar.setValue(min(100, int(fatigue_level * 10)))

            elif prediction_type == 'productivity':
                productivity_score = data.get('productivity_score', 0)
                is_productive = data.get('is_productive', False)

                # Обновляем метрику продуктивности
                if 'productivity' in self.metric_widgets:
                    widget = self.metric_widgets['productivity']
                    if hasattr(widget, 'value_label'):
                        widget.value_label.setText(f"{productivity_score:.1f}%")
                    if hasattr(widget, 'progress_bar'):
                        widget.progress_bar.setValue(int(productivity_score))

                if not is_productive:
                    self.add_event(f"📉 Низкая продуктивность: {productivity_score:.1f}%")

            elif prediction_type == 'distraction':
                distraction_level = data.get('distraction_level', 0)

                if distraction_level > 70:
                    self.add_event(f"🎯 Высокий уровень отвлечения: {distraction_level:.1f}%")

        except Exception as e:
            self.logger.error(f"Ошибка обработки предсказания ИИ: {e}")

    def on_ai_alert(self, alert_type: str, message: str):
        """Обработка предупреждений ИИ"""
        try:
            self.add_event(f"🤖 ИИ: {message}")

            # Показываем уведомление для критических предупреждений
            if "критический" in message.lower() or "опасность" in message.lower():
                QMessageBox.warning(self, "Предупреждение ИИ", message)

        except Exception as e:
            self.logger.error(f"Ошибка обработки предупреждения ИИ: {e}")

    def on_achievement_unlocked(self, achievement_data: Dict):
        """Обработка разблокировки достижения"""
        try:
            achievement_name = achievement_data.get('name', 'Неизвестно')
            points = achievement_data.get('points', 0)

            # Создаем красивое уведомление
            dialog = QDialog(self)
            dialog.setWindowTitle("🏆 Новое достижение!")
            dialog.setFixedSize(400, 250)

            layout = QVBoxLayout(dialog)

            # Заголовок
            title_label = QLabel("🏆 ДОСТИЖЕНИЕ РАЗБЛОКИРОВАНО!")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 20px;
                    font-weight: bold;
                    color: #f5a623;
                    text-align: center;
                    padding: 15px;
                }
            """)
            layout.addWidget(title_label)

            # Название достижения
            name_label = QLabel(achievement_name)
            name_label.setStyleSheet("""
                QLabel {
                    font-size: 24px;
                    font-weight: bold;
                    color: #00adb5;
                    text-align: center;
                    padding: 10px;
                }
            """)
            layout.addWidget(name_label)

            # Очки
            points_label = QLabel(f"+{points} очков")
            points_label.setStyleSheet("""
                QLabel {
                    font-size: 18px;
                    color: #7ed321;
                    text-align: center;
                    padding: 10px;
                }
            """)
            layout.addWidget(points_label)

            # Описание
            description = achievement_data.get('description', '')
            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #aaaaaa;
                    text-align: center;
                    padding: 10px;
                    font-style: italic;
                }
            """)
            layout.addWidget(desc_label)

            # Кнопка OK
            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            buttons.accepted.connect(dialog.accept)
            layout.addWidget(buttons)

            dialog.exec()

            # Добавляем в события
            self.add_event(f"🏆 Разблокировано достижение: {achievement_name}")

        except Exception as e:
            self.logger.error(f"Ошибка обработки достижения: {e}")

    def on_level_up(self, level_data: Dict):
        """Обработка повышения уровня"""
        try:
            old_level = level_data.get('old_level', 0)
            new_level = level_data.get('new_level', 0)

            # Создаем красивое уведомление
            dialog = QDialog(self)
            dialog.setWindowTitle("⬆️ Новый уровень!")
            dialog.setFixedSize(400, 250)

            layout = QVBoxLayout(dialog)

            # Заголовок
            title_label = QLabel("⬆️ УРОВЕНЬ ПОВЫШЕН!")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 20px;
                    font-weight: bold;
                    color: #00adb5;
                    text-align: center;
                    padding: 15px;
                }
            """)
            layout.addWidget(title_label)

            # Уровни
            levels_label = QLabel(f"{old_level} → {new_level}")
            levels_label.setStyleSheet("""
                QLabel {
                    font-size: 48px;
                    font-weight: bold;
                    color: #f5a623;
                    text-align: center;
                    padding: 20px;
                }
            """)
            layout.addWidget(levels_label)

            # Сообщение
            message_label = QLabel("Поздравляем! Вы достигли нового уровня!\n"
                                   "Продолжайте совершенствовать свою концентрацию.")
            message_label.setWordWrap(True)
            message_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    color: #aaaaaa;
                    text-align: center;
                    padding: 10px;
                }
            """)
            layout.addWidget(message_label)

            # Кнопка OK
            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            buttons.accepted.connect(dialog.accept)
            layout.addWidget(buttons)

            dialog.exec()

            # Обновляем UI
            self.level_label.setText(f"Уровень: {new_level}")
            self.gaming_level.setText(f"Уровень: {new_level}")

            # Добавляем в события
            self.add_event(f"⬆️ Повышение уровня: {old_level} → {new_level}")

        except Exception as e:
            self.logger.error(f"Ошибка обработки повышения уровня: {e}")

    def on_reward_earned(self, reward_data: Dict):
        """Обработка получения награды"""
        try:
            reward_type = reward_data.get('type', 'unknown')

            if reward_type == 'achievement':
                # Уже обработано в on_achievement_unlocked
                pass
            elif reward_type == 'level_up':
                # Уже обработано в on_level_up
                pass
            elif reward_type == 'quest_complete':
                quest = reward_data.get('quest', {})
                quest_name = quest.get('name', 'Неизвестное задание')
                experience = reward_data['rewards'].get('experience', 0)

                self.add_event(f"✅ Задание выполнено: {quest_name} (+{experience} опыта)")

        except Exception as e:
            self.logger.error(f"Ошибка обработки награды: {e}")

    # ========== МЕТОДЫ ДЛЯ РАБОТЫ С СЕТЬЮ ==========

    def on_device_connected(self, device_info: Dict):
        """Обработка подключения устройства"""
        try:
            device_id = device_info.get('id', 'unknown')
            device_type = device_info.get('type', 'unknown')

            self.add_event(f"🤖 Устройство подключено: {device_id} ({device_type})")
            self.update_connected_devices_count()

            # Если это ESP32, обновляем статус
            if device_type == SystemConstants.DEVICE_ESP32:
                self.esp32_status_label.setText("ESP32: ✅ Подключен")
                self.esp32_status_label.setStyleSheet("color: #7ed321;")

        except Exception as e:
            self.logger.error(f"Ошибка обработки подключения устройства: {e}")

    def on_device_disconnected(self, device_id: str):
        """Обработка отключения устройства"""
        try:
            self.add_event(f"🤖 Устройство отключено: {device_id}")
            self.update_connected_devices_count()

        except Exception as e:
            self.logger.error(f"Ошибка обработки отключения устройства: {e}")

    def on_message_received(self, message: Dict):
        """Обработка полученных сообщений"""
        try:
            message_type = message.get('type', 'unknown')

            if message_type == 'device_data':
                # Данные от устройства
                device_id = message.get('device_id')
                data = message.get('data', {})

                self.add_event(f"📡 Данные от {device_id}: {len(data)} параметров")

            elif message_type == 'alert':
                # Предупреждение от устройства
                alert_type = message.get('alert_type')
                alert_message = message.get('message', '')

                self.add_event(f"⚠️ Предупреждение от устройства: {alert_message}")

        except Exception as e:
            self.logger.error(f"Ошибка обработки сообщения: {e}")

    def update_connected_devices_count(self):
        """Обновление счетчика подключенных устройств"""
        try:
            connected_count = len(self.network.get_connected_devices())
            self.connected_devices_label.setText(f"Устройства: {connected_count}")

        except Exception as e:
            self.logger.error(f"Ошибка обновления счетчика устройств: {e}")

    # ========== МЕТОДЫ ОБНОВЛЕНИЯ UI ==========

    def update_ui(self):
        """Обновление пользовательского интерфейса"""
        try:
            # Обновляем мотивационную цитату каждые 30 секунд
            current_time = datetime.now()
            if hasattr(self, 'last_motivation_update'):
                if (current_time - self.last_motivation_update).seconds >= 30:
                    self.update_motivation_quote()
                    self.last_motivation_update = current_time
            else:
                self.last_motivation_update = current_time
                self.update_motivation_quote()

        except Exception as e:
            self.logger.error(f"Ошибка обновления UI: {e}")

    def update_motivation_quote(self):
        """Обновление мотивационной цитаты"""
        try:
            quotes = [
                "🎯 Сосредоточься на цели, а не на препятствиях!",
                "💪 Каждая минута концентрации приближает к успеху!",
                "🚀 Великие дела требуют великой концентрации!",
                "🧠 Твой фокус - твоя сверхсила!",
                "✨ Сегодняшние усилия - завтрашние результаты!",
                "🔥 Не отвлекайся - твой успех зависит от концентрации!",
                "🌟 Каждая завершенная задача - шаг к мечте!",
                "⚡ Сохраняй фокус, достигай большего!",
                "📚 Учись контролировать внимание - это ключ к успеху!",
                "🏆 Победи прокрастинацию силой концентрации!"
            ]

            new_quote = random.choice(quotes)
            if hasattr(self, 'motivation_label'):
                self.motivation_label.setText(new_quote)

        except Exception as e:
            self.logger.error(f"Ошибка обновления мотивационной цитаты: {e}")

    def update_system_info(self):
        """Обновление системной информации"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.cpu_label.setText(f"CPU: {cpu_percent:.1f}%")
            self.cpu_status_label.setText(f"CPU: {cpu_percent:.0f}%")

            # Память
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            self.memory_label.setText(f"Память: {memory_percent:.1f}%")

            # Обновляем прогресс-бары
            if hasattr(self, 'cpu_progress'):
                self.cpu_progress.setValue(int(cpu_percent))

            if hasattr(self, 'memory_progress'):
                self.memory_progress.setValue(int(memory_percent))

            if hasattr(self, 'disk_progress'):
                disk = psutil.disk_usage('/')
                self.disk_progress.setValue(int(disk.percent))

                # Обновляем детальную информацию
                if hasattr(self, 'disk_detail_label'):
                    free_gb = disk.free / (1024 ** 3)
                    total_gb = disk.total / (1024 ** 3)
                    self.disk_detail_label.setText(
                        f"Свободно: {free_gb:.1f} GB | Всего: {total_gb:.1f} GB"
                    )

            # Обновляем детальную информацию о CPU
            if hasattr(self, 'cpu_detail_label'):
                cpu_count = psutil.cpu_count()

                # Пробуем получить температуру (работает не на всех системах)
                try:
                    import platform
                    if platform.system() == "Linux":
                        temps = psutil.sensors_temperatures()
                        if 'coretemp' in temps:
                            temp = temps['coretemp'][0].current
                            temp_text = f"Температура: {temp:.1f}°C"
                        else:
                            temp_text = "Температура: N/A"
                    else:
                        temp_text = "Температура: N/A"
                except:
                    temp_text = "Температура: N/A"

                self.cpu_detail_label.setText(f"Ядра: {cpu_count} | {temp_text}")

            # Обновляем детальную информацию о памяти
            if hasattr(self, 'memory_detail_label'):
                used_mb = memory.used / (1024 ** 2)
                total_mb = memory.total / (1024 ** 2)
                self.memory_detail_label.setText(
                    f"Использовано: {used_mb:.0f} MB | Всего: {total_mb:.0f} MB"
                )

            # Сеть
            try:
                net_io = psutil.net_io_counters()
                sent_mb = net_io.bytes_sent / (1024 ** 2)
                recv_mb = net_io.bytes_recv / (1024 ** 2)

                if hasattr(self, 'network_detail_label'):
                    self.network_detail_label.setText(
                        f"Отправлено: {sent_mb:.1f} MB | Получено: {recv_mb:.1f} MB"
                    )

                # Проверяем активность сети
                connections = psutil.net_connections(kind='inet')
                active_connections = sum(1 for conn in connections if conn.status == 'ESTABLISHED')

                if hasattr(self, 'network_status_label'):
                    self.network_status_label.setText(f"Статус: {active_connections} активных соединений")

            except:
                pass

        except Exception as e:
            self.logger.error(f"Ошибка обновления системной информации: {e}")

    # ========== МЕТОДЫ ДЛЯ НАВИГАЦИИ ==========

    def show_page(self, page_id: str):
        """Показать указанную страницу"""
        try:
            # Обновляем заголовок страницы
            page_titles = {
                'dashboard': '📊 ГЛАВНАЯ',
                'monitoring': '👁️ МОНИТОРИНГ',
                'sessions': '⏰ СЕССИИ',
                'statistics': '📈 СТАТИСТИКА',
                'esp32': '🤖 ESP32',
                'gaming': '🎮 ИГРОВОЙ РЕЖИМ',
                'settings': '🔧 НАСТРОЙКИ',
                'all_sessions': '📚 ВСЕ СЕССИИ',
                'analytics': '🔍 АНАЛИТИКА',
                'security': '🛡️ БЕЗОПАСНОСТЬ'
            }

            if page_id in page_titles:
                self.page_title.setText(page_titles[page_id])

            if page_id == 'statistics':
                self.refresh_statistics()

            # Находим индекс страницы
            page_indices = {
                'dashboard': 0,
                'monitoring': 1,
                'sessions': 2,
                'statistics': 3,
                'esp32': 4,
                'gaming': 5,
                'settings': 6,
                'all_sessions': 7,
                'analytics': 8,
                'security': 9
            }

            if page_id in page_indices:
                index = page_indices[page_id]
                self.stacked_widget.setCurrentIndex(index)

                # Подсвечиваем активную кнопку навигации
                for nav_id, button in self.nav_buttons.items():
                    if nav_id == page_id:
                        button.setStyleSheet(f"""
                            QPushButton {{
                                background-color: #00adb5;
                                color: white;
                                border: 2px solid #00adb5;
                                border-radius: 8px;
                                padding: 12px;
                                font-size: 14px;
                                font-weight: bold;
                                text-align: left;
                                padding-left: 20px;
                            }}
                        """)
                    else:
                        button.setStyleSheet(f"""
                            QPushButton {{
                                background-color: #16213e;
                                color: #aaaaaa;
                                border: 2px solid #0f3460;
                                border-radius: 8px;
                                padding: 12px;
                                font-size: 14px;
                                font-weight: bold;
                                text-align: left;
                                padding-left: 20px;
                            }}
                            QPushButton:hover {{
                                background-color: #1a1a2e;
                                border-color: #00adb5;
                                color: white;
                            }}
                        """)

                # Добавляем событие
                self.add_event(f"Переход на страницу: {page_id}")

        except Exception as e:
            self.logger.error(f"Ошибка переключения страницы: {e}")

    def edit_profile(self):
        """Редактирование профиля пользователя"""
        try:
            dialog = QDialog(self)
            dialog.setWindowTitle("✏️ Редактирование профиля")
            dialog.setFixedSize(400, 300)

            layout = QVBoxLayout(dialog)

            # Поля формы
            form_layout = QFormLayout()

            # Имя пользователя
            username_edit = QLineEdit(self.user_profile.get("name") or "")
            form_layout.addRow("Имя пользователя:", username_edit)

            # Цвет аватара
            color_button = QPushButton("Выбрать цвет")
            color_button.clicked.connect(lambda: self.choose_avatar_color())
            form_layout.addRow("Цвет аватара:", color_button)

            # Дневная цель
            daily_goal_spin = QSpinBox()
            daily_goal_spin.setRange(10, 480)
            daily_goal_spin.setValue(int(self.user_profile.get("daily_goal", 120)))
            daily_goal_spin.setSuffix(" мин")
            form_layout.addRow("Дневная цель:", daily_goal_spin)

            layout.addLayout(form_layout)

            # Кнопки
            buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            buttons.accepted.connect(dialog.accept)
            buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons)

            if dialog.exec() == QDialog.Accepted:
                # Обновляем профиль
                new_username = username_edit.text()
                new_daily_goal = daily_goal_spin.value()

                self.user_profile.set("name", new_username.strip())
                self.user_profile.set("daily_goal", new_daily_goal)
                self._apply_profile()

                QMessageBox.information(self, "Профиль обновлен",
                                        "Настройки профиля успешно обновлены!")
                self.add_event("Профиль пользователя обновлен")

        except Exception as e:
            self.logger.error(f"Ошибка редактирования профиля: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка обновления профиля: {str(e)}")

    def choose_avatar_color(self):
        """Выбор цвета аватара"""
        try:
            color = QColorDialog.getColor()
            if color.isValid():
                # Обновляем аватар
                self.avatar_widget.set_color(color)
                self.gaming_avatar.set_color(color)
                self.user_profile.set("color", color.name())

                # Сохраняем цвет
                self.config.set_user_setting("avatar_color", color.name())

        except Exception as e:
            self.logger.error(f"Ошибка выбора цвета: {e}")

    def toggle_fullscreen(self):
        """Переключение полноэкранного режима"""
        try:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.showFullScreen()

            self.add_event(f"Полноэкранный режим: {'включен' if self.isFullScreen() else 'выключен'}")

        except Exception as e:
            self.logger.error(f"Ошибка переключения полноэкранного режима: {e}")

    def refresh_all(self):
        """Обновление всех данных"""
        try:
            self.add_event("Обновление всех данных...")

            # Обновляем таблицу процессов
            self.refresh_processes_table()

            # Обновляем таблицу сессий
            self.refresh_sessions_table()

            # Обновляем системную информацию
            self.update_system_info()

            # Обновляем данные ESP32
            self.refresh_esp32_data()

            self.add_event("Все данные обновлены")

            QMessageBox.information(self, "Обновление", "Все данные успешно обновлены!")

        except Exception as e:
            self.logger.error(f"Ошибка обновления данных: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка обновления: {str(e)}")

    def show_system_info(self):
        """Показ системной информации"""
        try:
            # Собираем информацию о системе
            system_info = {
                "💻 Платформа": platform.platform(),
                "🐍 Версия Python": platform.python_version(),
                "🎯 Версия Focus Guardian": SystemConstants.VERSION,
                "🧠 Процессор": platform.processor(),
                "⚡ Ядер CPU": psutil.cpu_count(logical=False),
                "🧵 Потоков CPU": psutil.cpu_count(logical=True),
                "🧠 Оперативная память": f"{psutil.virtual_memory().total / (1024 ** 3):.1f} GB",
                "💾 Свободно на диске": f"{psutil.disk_usage('/').free / (1024 ** 3):.1f} GB",
                "🌐 IP адрес": self.network.get_local_ip(),
                "⏰ Время работы": str(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            }

            # Создаем HTML для отображения
            html = """
            <html>
            <head>
            <style>
                body {
                    background-color: #1a1a2e;
                    color: #eeeeee;
                    font-family: 'Segoe UI', Arial, sans-serif;
                    padding: 20px;
                }
                .header {
                    color: #00adb5;
                    font-size: 24px;
                    font-weight: bold;
                    text-align: center;
                    margin-bottom: 20px;
                    padding-bottom: 10px;
                    border-bottom: 2px solid #0f3460;
                }
                .info-table {
                    width: 100%;
                    border-collapse: collapse;
                }
                .info-table td {
                    padding: 10px;
                    border-bottom: 1px solid #0f3460;
                }
                .label {
                    color: #aaaaaa;
                    font-weight: bold;
                    width: 200px;
                }
                .value {
                    color: white;
                }
                .section {
                    margin-top: 20px;
                    padding: 15px;
                    background-color: #16213e;
                    border-radius: 8px;
                    border: 1px solid #0f3460;
                }
            </style>
            </head>
            <body>
                <div class="header">📋 СИСТЕМНАЯ ИНФОРМАЦИЯ</div>

                <div class="section">
                    <table class="info-table">
            """

            for label, value in system_info.items():
                html += f"""
                        <tr>
                            <td class="label">{label}:</td>
                            <td class="value">{value}</td>
                        </tr>
                """

            html += """
                    </table>
                </div>

                <div class="section">
                    <div style="color: #f5a623; font-weight: bold; margin-bottom: 10px;">
                        🔧 КОМПОНЕНТЫ СИСТЕМЫ:
                    </div>
                    <table class="info-table">
            """

            # Информация о компонентах
            components = [
                ("📊 База данных", "✅ Активна" if self.database.connection else "❌ Неактивна"),
                ("🌐 Сеть", "✅ Активна" if self.network.is_running else "❌ Неактивна"),
                ("🤖 Искусственный интеллект", "✅ Активен" if self.ai.ml_available else "❌ Недоступен"),
                ("🎮 Геймификация", "✅ Активна"),
                ("🛡️ Безопасность", "✅ Активна"),
                ("🚫 Блокировка", "✅ Готова" if self.blocker.is_blocking else "⚠️ Выключена")
            ]

            for label, value in components:
                html += f"""
                        <tr>
                            <td class="label">{label}:</td>
                            <td class="value">{value}</td>
                        </tr>
                """

            html += """
                    </table>
                </div>
            </body>
            </html>
            """

            # Создаем диалоговое окно
            dialog = QDialog(self)
            dialog.setWindowTitle("📋 Системная информация")
            dialog.setFixedSize(600, 500)

            layout = QVBoxLayout(dialog)

            text_browser = QTextBrowser()
            text_browser.setHtml(html)
            layout.addWidget(text_browser)

            buttons = QDialogButtonBox(QDialogButtonBox.Ok)
            buttons.accepted.connect(dialog.accept)
            layout.addWidget(buttons)

            dialog.exec()

            self.add_event("Просмотр системной информации")

        except Exception as e:
            self.logger.error(f"Ошибка показа системной информации: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка получения системной информации: {str(e)}")

    def show_process_manager(self):
        """Показ менеджера процессов"""
        try:
            # Создаем диалоговое окно с расширенной информацией о процессах
            dialog = QDialog(self)
            dialog.setWindowTitle("🔄 Менеджер процессов")
            dialog.setFixedSize(800, 600)

            layout = QVBoxLayout(dialog)

            # Таблица процессов
            table = QTableWidget()
            table.setColumnCount(8)
            table.setHorizontalHeaderLabels([
                "Процесс", "PID", "CPU%", "Память%", "Статус",
                "Пользователь", "Путь", "Действия"
            ])

            # Получаем расширенную информацию о процессах
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent',
                                             'status', 'username', 'exe']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Заполняем таблицу
            table.setRowCount(len(processes))
            for i, proc in enumerate(processes):
                table.setItem(i, 0, QTableWidgetItem(proc['name'] or 'Unknown'))
                table.setItem(i, 1, QTableWidgetItem(str(proc['pid'])))
                table.setItem(i, 2, QTableWidgetItem(f"{proc['cpu_percent'] or 0:.1f}"))
                table.setItem(i, 3, QTableWidgetItem(f"{proc['memory_percent'] or 0:.1f}"))
                table.setItem(i, 4, QTableWidgetItem(proc['status'] or 'Unknown'))
                table.setItem(i, 5, QTableWidgetItem(proc['username'] or 'Unknown'))
                table.setItem(i, 6, QTableWidgetItem(proc['exe'] or 'Unknown'))

                # Кнопка завершения процесса
                kill_widget = QWidget()
                kill_layout = QHBoxLayout(kill_widget)
                kill_layout.setContentsMargins(0, 0, 0, 0)

                kill_button = QPushButton("🚫")
                kill_button.setFixedSize(30, 30)
                kill_button.setStyleSheet("""
                    QPushButton {
                        background-color: #ff6b6b;
                        color: white;
                        border: none;
                        border-radius: 3px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #e55a5a;
                    }
                """)

                pid = proc['pid']
                kill_button.clicked.connect(lambda checked=False, p=pid: self.kill_process(p))
                kill_layout.addWidget(kill_button)
                kill_layout.addStretch()

                table.setCellWidget(i, 7, kill_widget)

            table.resizeColumnsToContents()
            layout.addWidget(table)

            # Кнопки
            buttons = QDialogButtonBox(QDialogButtonBox.Close)
            buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons)

            dialog.exec()

            self.add_event("Просмотр менеджера процессов")

        except Exception as e:
            self.logger.error(f"Ошибка показа менеджера процессов: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки процессов: {str(e)}")

    def kill_process(self, pid: int):
        """Завершение процесса"""
        try:
            reply = QMessageBox.question(
                self,
                "Завершение процесса",
                f"Вы уверены, что хотите завершить процесс с PID {pid}?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                try:
                    process = psutil.Process(pid)
                    process.terminate()

                    QMessageBox.information(self, "Процесс завершен",
                                            f"Процесс {pid} успешно завершен.")
                    self.add_event(f"Процесс завершен: PID {pid}")

                except psutil.NoSuchProcess:
                    QMessageBox.warning(self, "Ошибка", "Процесс не найден.")
                except psutil.AccessDenied:
                    QMessageBox.warning(self, "Ошибка", "Недостаточно прав для завершения процесса.")

        except Exception as e:
            self.logger.error(f"Ошибка завершения процесса: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка завершения процесса: {str(e)}")

    def export_data(self):
        """Экспорт всех данных"""
        try:
            # Выбор типа экспорта
            export_type, ok = QInputDialog.getItem(
                self, "Экспорт данных",
                "Выберите тип экспорта:",
                ["Все данные", "Сессии", "Процессы", "Статистика", "Настройки"],
                0, False
            )

            if ok and export_type:
                # Выбор файла
                filename, _ = QFileDialog.getSaveFileName(
                    self, "Экспорт данных",
                    f"focus_guardian_{export_type.lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    "JSON Files (*.json)"
                )

                if filename:
                    data_to_export = {}

                    if export_type == "Все данные":
                        # Собираем все данные
                        data_to_export = {
                            'version': SystemConstants.VERSION,
                            'export_date': datetime.now().isoformat(),
                            'sessions': [],
                            'settings': self.config.user_settings,
                            'statistics': {}
                        }
                    elif export_type == "Сессии":
                        # Экспорт сессий
                        data_to_export = {
                            'sessions': []
                        }
                    elif export_type == "Статистика":
                        # Экспорт статистики
                        data_to_export = {
                            'statistics': {}
                        }
                    elif export_type == "Настройки":
                        # Экспорт настроек
                        data_to_export = {
                            'settings': self.config.user_settings
                        }

                    # Сохраняем в файл
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data_to_export, f, ensure_ascii=False, indent=2)

                    QMessageBox.information(self, "Экспорт",
                                            f"Данные успешно экспортированы в файл:\n{filename}")
                    self.add_event(f"Экспортированы данные: {export_type}")
                    self.logger.info(f"Экспортированы данные: {export_type}")

        except Exception as e:
            self.logger.error(f"Ошибка экспорта данных: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка экспорта: {str(e)}")

    def show_help(self):
        """Показ справки"""
        try:
            help_text = """
            <html>
            <head>
            <style>
                body {
                    background-color: #1a1a2e;
                    color: #eeeeee;
                    font-family: 'Segoe UI', Arial, sans-serif;
                    padding: 20px;
                    line-height: 1.6;
                }
                h1 {
                    color: #00adb5;
                    border-bottom: 2px solid #0f3460;
                    padding-bottom: 10px;
                }
                h2 {
                    color: #f5a623;
                    margin-top: 20px;
                }
                .section {
                    background-color: #16213e;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 10px 0;
                    border: 1px solid #0f3460;
                }
                .key {
                    background-color: #0f3460;
                    padding: 2px 6px;
                    border-radius: 4px;
                    font-family: monospace;
                }
            </style>
            </head>
            <body>
                <h1>🎯 Focus Guardian Pro - Справка</h1>

                <div class="section">
                    <h2>Быстрый старт</h2>
                    <p>1. <strong>Настройте разрешенные приложения</strong> в разделе Настройки → Приложения</p>
                    <p>2. <strong>Установите параметры сессии</strong> на странице Сессии</p>
                    <p>3. <strong>Начните сессию</strong> с помощью кнопки "НАЧАТЬ СЕССИЮ"</p>
                    <p>4. <strong>Следите за своей концентрацией</strong> через показатели и рекомендации ИИ</p>
                </div>

                <div class="section">
                    <h2>Основные функции</h2>
                    <p><strong>🎯 Мониторинг процессов:</strong> Отслеживание запущенных приложений в реальном времени</p>
                    <p><strong>🚫 Блокировка приложений:</strong> Автоматическая блокировка отвлекающих программ</p>
                    <p><strong>🤖 Искусственный интеллект:</strong> Анализ усталости, продуктивности и поведения</p>
                    <p><strong>🎮 Геймификация:</strong> Уровни, достижения и таблица лидеров</p>
                    <p><strong>📊 Статистика:</strong> Подробная аналитика вашей продуктивности</p>
                    <p><strong>🌐 Сетевая интеграция:</strong> Поддержка устройств ESP32 для детекции усталости</p>
                </div>

                <div class="section">
                    <h2>Советы по использованию</h2>
                    <p>• Начните с коротких сессий (25 минут) и постепенно увеличивайте время</p>
                    <p>• Регулярно проверяйте статистику для отслеживания прогресса</p>
                    <p>• Используйте рекомендации ИИ для улучшения концентрации</p>
                    <p>• Подключите ESP32 для более точного определения усталости</p>
                    <p>• Участвуйте в игровом режиме для мотивации</p>
                </div>

                <div class="section">
                    <h2>Поддержка</h2>
                    <p>Для получения дополнительной помощи:</p>
                    <p>• Обратитесь к документации в папке docs/</p>
                    <p>• Посетите наш веб-сайт: https://focusguardian.pro</p>
                    <p>• Напишите на support@focusguardian.pro</p>
                </div>
            </body>
            </html>
            """

            dialog = QDialog(self)
            dialog.setWindowTitle("📚 Справка")
            dialog.setFixedSize(600, 500)

            layout = QVBoxLayout(dialog)

            text_browser = QTextBrowser()
            text_browser.setHtml(help_text)
            layout.addWidget(text_browser)

            buttons = QDialogButtonBox(QDialogButtonBox.Close)
            buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons)

            dialog.exec()

            self.add_event("Просмотр справки")

        except Exception as e:
            self.logger.error(f"Ошибка показа справки: {e}")

    def show_about(self):
        """Показ информации о программе"""
        try:
            about_text = f"""
            <html>
            <head>
            <style>
                body {{
                    background-color: #1a1a2e;
                    color: #eeeeee;
                    font-family: 'Segoe UI', Arial, sans-serif;
                    padding: 20px;
                    line-height: 1.6;
                }}
                .header {{
                    color: #00adb5;
                    font-size: 28px;
                    font-weight: bold;
                    text-align: center;
                    margin-bottom: 20px;
                }}
                .version {{
                    color: #f5a623;
                    text-align: center;
                    font-size: 18px;
                    margin-bottom: 30px;
                }}
                .features {{
                    background-color: #16213e;
                    padding: 20px;
                    border-radius: 10px;
                    margin: 20px 0;
                    border: 2px solid #0f3460;
                }}
                .feature-item {{
                    margin: 10px 0;
                    padding-left: 10px;
                    border-left: 3px solid #00adb5;
                }}
                .footer {{
                    text-align: center;
                    color: #888888;
                    margin-top: 30px;
                    font-size: 12px;
                }}
            </style>
            </head>
            <body>
                <div class="header">🎯 FOCUS GUARDIAN PRO</div>
                <div class="version">Версия {SystemConstants.VERSION}</div>

                <p style="text-align: center; color: #aaaaaa;">
                    Ваша личная система для повышения концентрации и продуктивности
                </p>

                <div class="features">
                    <div class="feature-item">🎯 <strong>Блокировка</strong> - предупреждения, затем окно отвлекающего приложения сворачивается</div>
                    <div class="feature-item">🤖 <strong>Искусственный интеллект</strong> - в разработке</div>
                    <div class="feature-item">🌐 <strong>ESP32</strong> - подключение в разработке</div>
                    <div class="feature-item">🎮 <strong>Геймификация</strong> - Уровни, достижения и мотивация</div>
                    <div class="feature-item">📊 <strong>Аналитика</strong> - Подробная статистика продуктивности</div>
                    <div class="feature-item">🛡️ <strong>Безопасность</strong> - Защита данных и шифрование</div>
                </div>

                <p style="text-align: center;">
                    <strong>Разработано командой Focus Guardian</strong><br>
                    © 2024 Все права защищены
                </p>

                <div class="footer">
                    Лицензия: MIT License<br>
                    GitHub: https://github.com/focusguardian<br>
                    Контакты: contact@focusguardian.pro
                </div>
            </body>
            </html>
            """

            dialog = QDialog(self)
            dialog.setWindowTitle("ℹ️ О программе")
            dialog.setFixedSize(500, 450)

            layout = QVBoxLayout(dialog)

            text_browser = QTextBrowser()
            text_browser.setHtml(about_text)
            layout.addWidget(text_browser)

            buttons = QDialogButtonBox(QDialogButtonBox.Close)
            buttons.rejected.connect(dialog.reject)
            layout.addWidget(buttons)

            dialog.exec()

            self.add_event("Просмотр информации о программе")

        except Exception as e:
            self.logger.error(f"Ошибка показа информации о программе: {e}")

    def closeEvent(self, event):
        """Обработка закрытия окна"""
        try:
            reply = QMessageBox.question(
                self, "Выход",
                "Вы уверены, что хотите выйти?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # Останавливаем все компоненты
                self.logger.info("Завершение работы приложения...")

                if self.session_active:
                    self.session_timer.stop()
                    self.autosave_session()
                    self.current_session['end_time'] = datetime.now()
                    self.current_session['duration'] = round(
                        (datetime.now() - self.current_session['start_time']).total_seconds() / 60)
                    self.current_session['focus_score'] = self.blocker.focus_percent()
                    self.save_session()
                    self.session_active = False

                if hasattr(self, 'network') and self.network:
                    self.network.stop()

                if hasattr(self, 'database') and self.database:
                    self.database.close()

                # Останавливаем таймеры
                if hasattr(self, 'session_timer'):
                    self.session_timer.stop()

                if hasattr(self, 'ui_update_timer'):
                    self.ui_update_timer.stop()

                if hasattr(self, 'system_update_timer'):
                    self.system_update_timer.stop()

                if hasattr(self, 'esp32_update_timer'):
                    self.esp32_update_timer.stop()

                # Завершаем сессию если активна
                if self.session_active:
                    self.stop_session()

                self.logger.success("Приложение завершило работу")
                event.accept()
            else:
                event.ignore()

        except Exception as e:
            self.logger.error(f"Ошибка при завершении работы: {e}")
            event.accept()


# ============================================================
# ДОПОЛНИТЕЛЬНЫЕ КЛАССЫ ВИДЖЕТОВ
# ============================================================

class AvatarWidget(QWidget):
    """Виджет аватара пользователя"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.color = QColor(SystemConstants.COLORS['primary'])
        self.text = "F"
        self.setFixedSize(80, 80)

    def set_color(self, color: QColor):
        """Установка цвета аватара"""
        self.color = color
        self.update()

    def set_text(self, text: str):
        """Установка текста аватара"""
        self.text = text
        self.update()

    def paintEvent(self, event):
        """Отрисовка виджета"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Рисуем круг
        painter.setBrush(self.color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(5, 5, 70, 70)

        # Рисуем букву
        painter.setPen(QColor(SystemConstants.COLORS['light']))
        font = QFont("Arial", 32, QFont.Bold)
        painter.setFont(font)

        # Центрируем текст
        text_rect = painter.boundingRect(self.rect(), Qt.AlignCenter, self.text)
        painter.drawText(text_rect, Qt.AlignCenter, self.text)

        painter.end()


# ============================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================

def use_data_dir():
    """История, настройки и профиль лежат в одной папке пользователя и переживают обновления."""
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        return
    target = os.path.join(base, "FocusGuardian")
    try:
        import shutil
        os.makedirs(target, exist_ok=True)
        for folder in ("data", "config"):
            for old in (os.getcwd(), os.path.dirname(os.path.abspath(__file__))):
                source, dest = os.path.join(old, folder), os.path.join(target, folder)
                if os.path.isdir(source) and not os.path.exists(dest):
                    shutil.copytree(source, dest)
        os.chdir(target)
    except OSError as e:
        print(f"Не удалось открыть папку данных: {e}")


if __name__ == "__main__":
    try:
        use_data_dir()
        # Проверяем наличие необходимых библиотек
        required_libraries = [
            'PySide6',
            'psutil',
            'requests',
            'numpy'
        ]

        missing_libraries = []

        for lib in required_libraries:
            try:
                __import__(lib)
            except ImportError:
                missing_libraries.append(lib)

        if missing_libraries:
            print("❌ Отсутствуют необходимые библиотеки:")
            for lib in missing_libraries:
                print(f"   - {lib}")

            print("\n📦 Установите их с помощью команды:")
            print(f"   pip install {' '.join(missing_libraries)}")
            sys.exit(1)

        # Создаем приложение
        app = QApplication(sys.argv)
        app.setApplicationName("Focus Guardian Pro")
        app.setApplicationVersion(SystemConstants.VERSION)

        # Создаем и показываем главное окно
        import focus_v8
        window = focus_v8.upgrade(FocusGuardianPro, sys.modules[__name__])()

        # Запускаем главный цикл приложения
        sys.exit(app.exec())

    except Exception as e:
        # В собранном окне (--windowed) консоли нет, поэтому пишем ошибку в файл
        try:
            with open("crash.log", "a", encoding="utf-8") as _f:
                _f.write(f"[{datetime.now()}] {e}\n{traceback.format_exc()}\n")
        except Exception:
            pass
        try:
            print(f"❌ Критическая ошибка при запуске: {e}")
            traceback.print_exc()
        except Exception:
            pass
        sys.exit(1)
