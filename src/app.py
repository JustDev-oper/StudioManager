import flet as ft
import json
import os
from pathlib import Path


# from core.config import AppConfig
# from core.file_manager import FileManager
# from core.database import DatabaseManager
# from ui.layout import create_main_layout
# from ui.pages.home_page import HomePage
# from ui.pages.projects_page import ProjectsPage
# from ui.pages.drumkits_page import DrumKitsPage
# from ui.pages.plugins_page import PluginsPage


class MusicProjectManagerApp:
    def __init__(self, page: ft.Page):
        self.page = page
        # self.config = AppConfig()
        # self.file_manager = FileManager()
        # self.db = DatabaseManager()

        # Инициализация данных при первом запуске
        self._initialize_app()

        # Страницы приложения
        # self.pages = {
        #     "home": HomePage(self),
        #     "projects": ProjectsPage(self),
        #     "drumkits": DrumKitsPage(self),
        #     "plugins": PluginsPage(self)
        # }

        # Текущая активная страница
        self.current_page = "home"

    def _initialize_app(self):
        """Инициализация приложения при первом запуске"""
        if not self.config.is_configured():
            self._show_setup_dialog()
        else:
            # Загружаем конфигурацию
            self.config.load_config()
            # Инициализируем файловую структуру
            self.file_manager.setup_directories(self.config.get_paths())
            # Инициализируем базу данных
            self.db.initialize_database()

    def _show_setup_dialog(self):
        """Показываем диалог настройки при первом запуске"""

        def on_setup_complete(e):
            # Сохраняем пути и инициализируем структуру
            self.config.save_paths({
                "projects": projects_path.value,
                "drumkits": drumkits_path.value,
                "plugins": plugins_path.value
            })
            self.file_manager.setup_directories(self.config.get_paths())
            self.db.initialize_database()
            setup_dialog.open = False
            self.page.update()

        projects_path = ft.TextField(
            label="Папка проектов",
            value=str(Path.home() / "MusicProjects")
        )
        drumkits_path = ft.TextField(
            label="Папка драм-китов",
            value=str(Path.home() / "DrumKits")
        )
        plugins_path = ft.TextField(
            label="Папка плагинов",
            value=str(Path.home() / "AudioPlugins")
        )

        setup_dialog = ft.AlertDialog(
            title=ft.Text("Настройка приложения"),
            content=ft.Column([
                projects_path,
                drumkits_path,
                plugins_path
            ]),
            actions=[
                ft.TextButton("Готово", on_click=on_setup_complete)
            ]
        )

        self.page.dialog = setup_dialog
        self.page.open(setup_dialog)

    def navigate_to(self, page_name: str):
        """Навигация между страницами"""
        if page_name in self.pages:
            self.current_page = page_name
            self._update_main_view()

    def _update_main_view(self):
        """Обновляет основной вид с текущей страницей"""
        current_page_content = self.pages[self.current_page].get_content()
        # main_layout = create_main_layout(
        #     self.page,
        #     current_page_content,
        #     self.navigate_to
        # )
        self.page.clean()
        # self.page.add(main_layout)

    def get_main_view(self):
        """Возвращает основной вид приложения"""
        # return create_main_layout(
        #     self.page,
        #     self.pages[self.current_page].get_content(),
        #     self.navigate_to
        # )
        ...

    def refresh_current_page(self):
        """Обновляет текущую страницу"""
        self._update_main_view()
