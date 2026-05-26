from pathlib import Path
from typing import List, Dict, Optional
import shutil
from core.database import Database
from core.file_manager import FileManager
from core.config import AppConfig


class ProjectManager:
    """Менеджер для управления FL Studio проектами (.flp файлами)"""

    def __init__(self):
        self.db = Database()
        self.file_manager = FileManager()
        self.config = AppConfig()
        self.config.load_config()
        self.projects_path = Path(self.config.get_paths()['projects'])

    def import_project(self, flp_file_path: str, description: str = "") -> int:
        """
        Импортирует FL Studio проект (.flp файл)

        Args:
            flp_file_path: путь до .flp файла
            description: описание проекта

        Returns:
            ID импортированного проекта в БД
        """
        flp_path = Path(flp_file_path)

        if not flp_path.exists():
            raise ValueError(f"Файл не найден: {flp_file_path}")

        if flp_path.suffix.lower() != '.flp':
            raise ValueError(f"Файл должен быть .flp, получен: {flp_path.suffix}")

        # Копируем файл в папку проектов
        self.projects_path.mkdir(parents=True, exist_ok=True)
        destination = self.projects_path / flp_path.name

        # Если файл с таким именем уже существует, добавляем номер
        counter = 1
        while destination.exists():
            name = flp_path.stem + f"_{counter}" + flp_path.suffix
            destination = self.projects_path / name
            counter += 1

        # Копируем файл
        shutil.copy2(flp_path, destination)

        # Добавляем в БД (используем имя файла без расширения как проект)
        project_id = self.db.add_project(destination.stem, str(destination), description)
        return project_id

    def get_all_projects(self, sort_by: str = "created_at", order: str = "DESC") -> List[Dict]:
        """
        Получает все проекты с сортировкой

        Args:
            sort_by: поле для сортировки (name, created_at, updated_at)
            order: порядок сортировки (DESC - новые первыми, ASC - старые первыми)
        """
        projects = self.db.get_all_projects(sort_by, order)
        for project in projects:
            project['tags'] = self.db.get_project_tags(project['id'])
        return projects

    def get_project(self, project_id: int) -> Optional[Dict]:
        """Получает информацию о конкретном проекте"""
        project = self.db.get_project(project_id)
        if project:
            project['tags'] = self.db.get_project_tags(project_id)
        return project

    def delete_project(self, project_id: int) -> bool:
        """
        Удаляет FL Studio проект (.flp файл)

        Args:
            project_id: ID проекта

        Returns:
            True если успешно удалено
        """
        project = self.db.get_project(project_id)
        if not project:
            return False

        # Удаляем файл
        try:
            project_file = Path(project['path'])
            if project_file.exists():
                project_file.unlink()  # Удаляем файл
        except Exception as e:
            raise RuntimeError(f"Ошибка при удалении файла: {str(e)}")

        # Удаляем из БД
        return self.db.delete_project(project_id)

    def add_tag_to_project(self, project_id: int, tag_id: int) -> bool:
        """Добавляет тег к проекту"""
        return self.db.add_tag_to_project(project_id, tag_id)

    def remove_tag_from_project(self, project_id: int, tag_id: int) -> bool:
        """Удаляет тег из проекта"""
        return self.db.remove_tag_from_project(project_id, tag_id)

    def get_project_tags(self, project_id: int) -> List[Dict]:
        """Получает все теги проекта"""
        return self.db.get_project_tags(project_id)

    def get_projects_by_tag(self, tag_id: int, sort_by: str = "created_at", order: str = "DESC") -> List[Dict]:
        """
        Получает все проекты с определённым тегом

        Args:
            tag_id: ID тега
            sort_by: поле для сортировки
            order: порядок сортировки
        """
        projects = self.db.get_projects_by_tag(tag_id, sort_by, order)
        for project in projects:
            project['tags'] = self.db.get_project_tags(project['id'])
        return projects

    # Методы работы с тегами (используются и проектами и китами)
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

    def sync_projects_from_folder(self) -> int:
        """Сканирует папку проектов и добавляет в БД отсутствующие .flp файлы."""
        self.projects_path.mkdir(parents=True, exist_ok=True)

        existing_projects = self.db.get_all_projects(sort_by="name", order="ASC")
        existing_paths = {Path(project["path"]).resolve() for project in existing_projects}
        existing_names = {project["name"] for project in existing_projects}

        added_count = 0
        for flp_file in self.projects_path.glob("*.flp"):
            resolved_path = flp_file.resolve()
            if resolved_path in existing_paths:
                continue

            base_name = flp_file.stem
            project_name = base_name
            counter = 1
            while project_name in existing_names:
                project_name = f"{base_name}_{counter}"
                counter += 1

            self.db.add_project(project_name, str(flp_file), "")
            existing_paths.add(resolved_path)
            existing_names.add(project_name)
            added_count += 1

        return added_count

    def search_projects(self, query: str) -> List[Dict]:
        """
        Ищет проекты по названию или описанию

        Args:
            query: строка поиска

        Returns:
            Список найденных проектов
        """
        all_projects = self.get_all_projects()
        query_lower = query.lower()

        results = [
            p for p in all_projects
            if query_lower in p['name'].lower() or
               query_lower in (p.get('description', '') or '').lower()
        ]
        return results
