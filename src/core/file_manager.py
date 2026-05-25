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
    def import_drumkit_from_archive(archive_path: str, target_dir: str) -> bool:
        """
        Распаковывает архив (ZIP или RAR) с драм-китом
        
        Args:
            archive_path: путь до архива
            target_dir: целевая папка для распаковки
            
        Returns:
            True если успешно, False если ошибка
        """
        archive_path = Path(archive_path)
        target_dir = Path(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)

        try:
            if archive_path.suffix.lower() == '.zip':
                # Распаковка ZIP
                with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                    zip_ref.extractall(target_dir)
                return True
            elif archive_path.suffix.lower() == '.rar':
                # Распаковка RAR через patool (более универсальный способ)
                import subprocess
                try:
                    # Пытаемся использовать patool если установлен
                    subprocess.run(['patool', 'extract', str(archive_path), '-o', str(target_dir)],
                                   check=True, capture_output=True)
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    # Если patool не установлен, пытаемся через UnRAR напрямую
                    try:
                        subprocess.run(['unrar', 'x', str(archive_path), str(target_dir)],
                                       check=True, capture_output=True)
                        return True
                    except (subprocess.CalledProcessError, FileNotFoundError):
                        # Ошибка: ни patool ни unrar не установлены
                        raise RuntimeError(
                            "Для распаковки RAR-архивов необходимо установить 'unrar' или 'patool'. "
                            "Используйте: brew install unrar  (для macOS) или  pip install patool"
                        )
            else:
                raise ValueError(f"Неподдерживаемый формат архива: {archive_path.suffix}")
        except Exception as e:
            raise RuntimeError(f"Ошибка при распаковке архива: {str(e)}")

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

    @staticmethod
    def delete_drumkit(kit_path: str) -> bool:
        """
        Удаляет папку драм-кита со всем её содержимым

        Args:
            kit_path: путь до папки драм-кита

        Returns:
            True если успешно удалено, False если ошибка
        """
        try:
            kit_path = Path(kit_path)
            if kit_path.exists() and kit_path.is_dir():
                shutil.rmtree(kit_path)
                return True
            return False
        except Exception as e:
            raise RuntimeError(f"Ошибка при удалении драм-кита: {str(e)}")

    @staticmethod
    def get_drumkit_samples(kit_path: str) -> dict:
        """
        Получает структуру образцов в драм-ките

        Args:
            kit_path: путь до папки драм-кита

        Returns:
            Словарь с информацией об образцах по категориям
        """
        kit_path = Path(kit_path)
        samples = {}
        audio_extensions = {'.wav', '.mp3', '.flac', '.aif', '.aiff', '.ogg'}

        if not kit_path.exists():
            return samples

        for item in kit_path.rglob('*'):
            if item.is_file() and item.suffix.lower() in audio_extensions:
                # Определяем категорию по папке
                relative_path = item.relative_to(kit_path)
                category = str(relative_path.parent) if relative_path.parent != Path('.') else 'root'

                if category not in samples:
                    samples[category] = []
                samples[category].append({
                    'name': item.name,
                    'path': str(item),
                    'size': item.stat().st_size
                })

        return samples
