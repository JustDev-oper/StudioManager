from pathlib import Path
import zipfile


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
