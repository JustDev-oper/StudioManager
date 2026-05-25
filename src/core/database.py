import json
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from core.config import AppConfig


class Database:
    """Управление базой данных для приложения StudioManager"""

    def __init__(self):
        self.config = AppConfig()
        self.db_path = self.config.root_path / "studio_manager.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()

    def _init_database(self):
        """Инициализирует базу данных и создаёт таблицы"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Таблица драм-китов
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS drum_kits
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           path
                           TEXT
                           NOT
                           NULL,
                           description
                           TEXT,
                           created_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           updated_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP
                       )
                       """)

        # Таблица проектов
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS projects
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           path
                           TEXT
                           NOT
                           NULL,
                           description
                           TEXT,
                           created_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           updated_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP
                       )
                       """)

        # Таблица тегов (жанры/категории)
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS tags
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           name
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           color
                           TEXT,
                           created_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP
                       )
                       """)

        # Связь между драм-китами и тегами
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS kit_tags
                       (
                           kit_id
                           INTEGER
                           NOT
                           NULL,
                           tag_id
                           INTEGER
                           NOT
                           NULL,
                           PRIMARY
                           KEY
                       (
                           kit_id,
                           tag_id
                       ),
                           FOREIGN KEY
                       (
                           kit_id
                       ) REFERENCES drum_kits
                       (
                           id
                       ) ON DELETE CASCADE,
                           FOREIGN KEY
                       (
                           tag_id
                       ) REFERENCES tags
                       (
                           id
                       )
                         ON DELETE CASCADE
                           )
                       """)

        # Связь между проектами и тегами
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS project_tags
                       (
                           project_id
                           INTEGER
                           NOT
                           NULL,
                           tag_id
                           INTEGER
                           NOT
                           NULL,
                           PRIMARY
                           KEY
                       (
                           project_id,
                           tag_id
                       ),
                           FOREIGN KEY
                       (
                           project_id
                       ) REFERENCES projects
                       (
                           id
                       ) ON DELETE CASCADE,
                           FOREIGN KEY
                       (
                           tag_id
                       ) REFERENCES tags
                       (
                           id
                       )
                         ON DELETE CASCADE
                           )
                       """)

        conn.commit()
        conn.close()

    # Методы для работы с драм-китами
    def add_drum_kit(self, name: str, path: str, description: str = "") -> int:
        """Добавляет новый драм-кит в БД"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                           INSERT INTO drum_kits (name, path, description)
                           VALUES (?, ?, ?)
                           """, (name, path, description))
            conn.commit()
            kit_id = cursor.lastrowid
            conn.close()
            return kit_id
        except sqlite3.IntegrityError:
            conn.close()
            raise ValueError(f"Драм-кит с именем '{name}' уже существует")

    def get_all_drum_kits(self) -> List[Dict]:
        """Получает все драм-киты"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drum_kits ORDER BY name")
        kits = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return kits

    def get_drum_kit(self, kit_id: int) -> Optional[Dict]:
        """Получает драм-кит по ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drum_kits WHERE id = ?", (kit_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    def delete_drum_kit(self, kit_id: int) -> bool:
        """Удаляет драм-кит из БД"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM drum_kits WHERE id = ?", (kit_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    def get_drum_kits_by_tag(self, tag_id: int) -> List[Dict]:
        """Получает все драм-киты с определённым тегом"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
                       SELECT DISTINCT dk.*
                       FROM drum_kits dk
                                JOIN kit_tags kt ON dk.id = kt.kit_id
                       WHERE kt.tag_id = ?
                       ORDER BY dk.name
                       """, (tag_id,))
        kits = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return kits

    # Методы для работы с тегами
    def add_tag(self, name: str, color: str = "#808080") -> int:
        """Добавляет новый тег"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                           INSERT INTO tags (name, color)
                           VALUES (?, ?)
                           """, (name, color))
            conn.commit()
            tag_id = cursor.lastrowid
            conn.close()
            return tag_id
        except sqlite3.IntegrityError:
            conn.close()
            raise ValueError(f"Тег '{name}' уже существует")

    def get_all_tags(self) -> List[Dict]:
        """Получает все теги"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tags ORDER BY name")
        tags = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return tags

    def delete_tag(self, tag_id: int) -> bool:
        """Удаляет тег"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    def update_tag(self, tag_id: int, name: Optional[str] = None, color: Optional[str] = None) -> bool:
        """Обновляет параметры тега"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        updates = []
        params = []

        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if color is not None:
            updates.append("color = ?")
            params.append(color)

        if not updates:
            conn.close()
            return False

        params.append(tag_id)
        query = f"UPDATE tags SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, params)
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    # Методы для работы со связями тег-кит
    def add_tag_to_kit(self, kit_id: int, tag_id: int) -> bool:
        """Добавляет тег к драм-киту"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                           INSERT INTO kit_tags (kit_id, tag_id)
                           VALUES (?, ?)
                           """, (kit_id, tag_id))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False

    def remove_tag_from_kit(self, kit_id: int, tag_id: int) -> bool:
        """Удаляет тег из драм-кита"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
                       DELETE
                       FROM kit_tags
                       WHERE kit_id = ?
                         AND tag_id = ?
                       """, (kit_id, tag_id))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    def get_kit_tags(self, kit_id: int) -> List[Dict]:
        """Получает все теги драм-кита"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
                       SELECT t.*
                       FROM tags t
                                JOIN kit_tags kt ON t.id = kt.tag_id
                       WHERE kt.kit_id = ?
                       ORDER BY t.name
                       """, (kit_id,))
        tags = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return tags

    def clear_kit_tags(self, kit_id: int) -> bool:
        """Удаляет все теги из драм-кита"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM kit_tags WHERE kit_id = ?", (kit_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    # Методы для работы с проектами
    def add_project(self, name: str, path: str, description: str = "") -> int:
        """Добавляет новый проект в БД"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                           INSERT INTO projects (name, path, description)
                           VALUES (?, ?, ?)
                           """, (name, path, description))
            conn.commit()
            project_id = cursor.lastrowid
            conn.close()
            return project_id
        except sqlite3.IntegrityError:
            conn.close()
            raise ValueError(f"Проект с именем '{name}' уже существует")

    def get_all_projects(self, sort_by: str = "created_at", order: str = "DESC") -> List[Dict]:
        """Получает все проекты с сортировкой"""
        valid_sorts = ["name", "created_at", "updated_at"]
        valid_orders = ["DESC", "ASC"]

        sort_by = sort_by if sort_by in valid_sorts else "created_at"
        order = order if order in valid_orders else "DESC"

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        query = f"SELECT * FROM projects ORDER BY {sort_by} {order}"
        cursor.execute(query)
        projects = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return projects

    def get_project(self, project_id: int) -> Optional[Dict]:
        """Получает проект по ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    def delete_project(self, project_id: int) -> bool:
        """Удаляет проект из БД"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    def get_projects_by_tag(self, tag_id: int, sort_by: str = "created_at", order: str = "DESC") -> List[Dict]:
        """Получает все проекты с определённым тегом"""
        valid_sorts = ["name", "created_at", "updated_at"]
        valid_orders = ["DESC", "ASC"]

        sort_by = sort_by if sort_by in valid_sorts else "created_at"
        order = order if order in valid_orders else "DESC"

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        query = f"""
            SELECT DISTINCT p.* FROM projects p
            JOIN project_tags pt ON p.id = pt.project_id
            WHERE pt.tag_id = ?
            ORDER BY p.{sort_by} {order}
        """
        cursor.execute(query, (tag_id,))
        projects = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return projects

    # Методы для работы со связями тег-проект
    def add_tag_to_project(self, project_id: int, tag_id: int) -> bool:
        """Добавляет тег к проекту"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                           INSERT INTO project_tags (project_id, tag_id)
                           VALUES (?, ?)
                           """, (project_id, tag_id))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False

    def remove_tag_from_project(self, project_id: int, tag_id: int) -> bool:
        """Удаляет тег из проекта"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
                       DELETE
                       FROM project_tags
                       WHERE project_id = ?
                         AND tag_id = ?
                       """, (project_id, tag_id))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    def get_project_tags(self, project_id: int) -> List[Dict]:
        """Получает все теги проекта"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
                       SELECT t.*
                       FROM tags t
                                JOIN project_tags pt ON t.id = pt.tag_id
                       WHERE pt.project_id = ?
                       ORDER BY t.name
                       """, (project_id,))
        tags = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return tags

    def clear_project_tags(self, project_id: int) -> bool:
        """Удаляет все теги из проекта"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM project_tags WHERE project_id = ?", (project_id,))
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
