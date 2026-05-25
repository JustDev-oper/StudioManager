from pathlib import Path
import zipfile
import shutil


class FileManager:
    @staticmethod
    def setup_directories(paths):
        """Создаёт все необходимые директории"""
        for path_type, path in paths.items():
            Path(path).mkdir(parents=True, exist_ok=True)

    @staticmethod
    def import_drumkit_from_zip(zip_path, target_dir):
        """Распаковывает ZIP-архив с драм-китом"""
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(target_dir)

    @staticmethod
    def migrate_files(old_paths: dict, new_paths: dict, root_path: Path):
        """
        Переносит файлы из старых путей в новые и удаляет старые папки

        Args:
            old_paths: словарь со старыми путями (projects, drumkits, plugins)
            new_paths: словарь с новыми путями
            root_path: корневая папка StudioManager (не будет удаляться)
        """
        path_mapping = {
            'projects': 'projects',
            'drumkits': 'drumkits',
            'plugins': 'plugins'
        }

        for key, folder_name in path_mapping.items():
            if key not in old_paths or key not in new_paths:
                continue

            old_path = Path(old_paths[key])
            new_path = Path(new_paths[key])

            # Если пути одинаковые, пропускаем
            if old_path == new_path:
                continue

            # Если старая папка существует
            if old_path.exists() and old_path.is_dir():
                # Создаём новую папку если её нет
                new_path.mkdir(parents=True, exist_ok=True)

                # Переносим все файлы и папки
                for item in old_path.iterdir():
                    dest = new_path / item.name
                    if item.is_dir():
                        if dest.exists():
                            shutil.rmtree(dest)
                        shutil.copytree(item, dest)
                    else:
                        shutil.copy2(item, dest)

                # Удаляем старую папку только если она не является корневой StudioManager
                if not FileManager._is_root_folder(old_path, root_path):
                    shutil.rmtree(old_path)

    @staticmethod
    def _is_root_folder(path: Path, root_path: Path) -> bool:
        """Проверяет, является ли папка корневой StudioManager"""
        return path == root_path
