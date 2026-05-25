from pathlib import Path
from typing import List, Dict, Optional
from core.database import Database
from core.file_manager import FileManager
from core.config import AppConfig


class DrumKitManager:
    """Менеджер для управления драм-китами"""

    def __init__(self):
        self.db = Database()
        self.file_manager = FileManager()
        self.config = AppConfig()
        self.config.load_config()
        self.drumkits_path = Path(self.config.get_paths()['drumkits'])

    def import_drumkit(self, archive_path: str, kit_name: str, description: str = "") -> int:
        """
        Импортирует драм-кит из архива (ZIP/RAR)

        Args:
            archive_path: путь до архива
            kit_name: имя драм-кита
            description: описание драм-кита

        Returns:
            ID добавленного драм-кита в БД
        """
        kit_path = self.drumkits_path / kit_name

        # Распаковываем архив
        self.file_manager.import_drumkit_from_archive(archive_path, str(kit_path))

        # Добавляем в БД
        kit_id = self.db.add_drum_kit(kit_name, str(kit_path), description)
        return kit_id

    def get_all_kits(self) -> List[Dict]:
        """Получает все драм-киты с их метаданными"""
        kits = self.db.get_all_drum_kits()
        for kit in kits:
            kit['tags'] = self.db.get_kit_tags(kit['id'])
            kit['samples_count'] = len(self.file_manager.get_drumkit_samples(kit['path']))
        return kits

    def get_kit(self, kit_id: int) -> Optional[Dict]:
        """Получает информацию о конкретном драм-ките"""
        kit = self.db.get_drum_kit(kit_id)
        if kit:
            kit['tags'] = self.db.get_kit_tags(kit_id)
            kit['samples'] = self.file_manager.get_drumkit_samples(kit['path'])
        return kit

    def delete_kit(self, kit_id: int) -> bool:
        """
        Удаляет драм-кит (из файловой системы и БД)

        Args:
            kit_id: ID драм-кита

        Returns:
            True если успешно удалено
        """
        kit = self.db.get_drum_kit(kit_id)
        if not kit:
            return False

        # Удаляем файлы
        try:
            self.file_manager.delete_drumkit(kit['path'])
        except Exception as e:
            raise RuntimeError(f"Ошибка при удалении файлов: {str(e)}")

        # Удаляем из БД
        return self.db.delete_drum_kit(kit_id)

    def add_tag_to_kit(self, kit_id: int, tag_id: int) -> bool:
        """Добавляет тег к драм-киту"""
        return self.db.add_tag_to_kit(kit_id, tag_id)

    def remove_tag_from_kit(self, kit_id: int, tag_id: int) -> bool:
        """Удаляет тег из драм-кита"""
        return self.db.remove_tag_from_kit(kit_id, tag_id)

    def get_kit_tags(self, kit_id: int) -> List[Dict]:
        """Получает все теги драм-кита"""
        return self.db.get_kit_tags(kit_id)

    def get_kits_by_tag(self, tag_id: int) -> List[Dict]:
        """Получает все драм-киты с определённым тегом"""
        kits = self.db.get_drum_kits_by_tag(tag_id)
        for kit in kits:
            kit['tags'] = self.db.get_kit_tags(kit['id'])
        return kits

    # Методы работы с тегами
    def create_tag(self, tag_name: str, color: str = "#808080") -> int:
        """Создаёт новый тег"""
        return self.db.add_tag(tag_name, color)

    def get_all_tags(self) -> List[Dict]:
        """Получает все теги"""
        return self.db.get_all_tags()

    def delete_tag(self, tag_id: int) -> bool:
        """Удаляет тег"""
        return self.db.delete_tag(tag_id)

    def update_tag(self, tag_id: int, name: Optional[str] = None, color: Optional[str] = None) -> bool:
        """Обновляет параметры тега"""
        return self.db.update_tag(tag_id, name, color)

    def search_kits(self, query: str) -> List[Dict]:
        """
        Ищет драм-киты по названию или описанию

        Args:
            query: строка поиска

        Returns:
            Список найденных драм-китов
        """
        all_kits = self.get_all_kits()
        query_lower = query.lower()

        results = [
            kit for kit in all_kits
            if query_lower in kit['name'].lower() or
               query_lower in (kit.get('description', '') or '').lower()
        ]
        return results
