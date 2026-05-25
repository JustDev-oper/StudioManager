import json
import os
from pathlib import Path


class AppConfig:
    def __init__(self):
        self.root_path = Path.home() / "Documents" / "StudioManager"
        self.config_path = self.root_path / "config.json"
        self.paths = {}

    def is_configured(self):
        """Проверяет, была ли уже выполнена настройка"""
        if not self.config_path.exists():
            return False
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return 'projects' in config and 'drumkits' in config and 'plugins' in config
        except (json.JSONDecodeError, KeyError):
            return False

    def load_config(self):
        """Загружает конфигурацию из файла"""
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.paths = json.load(f)

    def save_paths(self, paths):
        """Сохраняет пути в конфигурацию и возвращает старые пути"""
        old_paths = self.paths.copy() if self.paths else {}
        self.paths = paths
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(paths, f, indent=2, ensure_ascii=False)
        return old_paths

    def get_paths(self):
        """Возвращает текущие пути"""
        return self.paths
