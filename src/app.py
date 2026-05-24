import flet as ft
from pathlib import Path
from core.config import AppConfig
from core.file_manager import FileManager
from ui.layout import create_main_layout


class StudioManager:
    def __init__(self, page: ft.Page):
        self.page = page
        self.config = AppConfig()
        self.file_manager = FileManager()

        if self.config.is_configured():
            # Если уже настроено — сразу показываем основное приложение
            self._show_main_app()
        else:
            # Если первый запуск — показываем диалог настройки
            self._show_setup_dialog()

    def _show_setup_dialog(self):
        """Показывает диалог настройки при первом запуске"""
        # Заготовленные пути по умолчанию
        default_projects = str(self.config.root_path / "projects")
        default_drumkits = str(self.config.root_path / "drum_kits")
        default_plugins = str(self.config.root_path / "plugins")

        # Поля ввода для путей
        self.projects_field = ft.TextField(
            label="Папка проектов",
            value=default_projects,
            expand=True
        )
        self.drumkits_field = ft.TextField(
            label="Папка драм-китов",
            value=default_drumkits,
            expand=True
        )
        self.plugins_field = ft.TextField(
            label="Папка плагинов",
            value=default_plugins,
            expand=True
        )

        # Обработчик нажатия кнопки «Готово»
        def on_setup_complete(e):
            # Сохраняем выбранные пути

            if not self.projects_field.value or not self.drumkits_field.value or not self.plugins_field.value:
                error_dialog = ft.AlertDialog(
                    title=ft.Text("Ошибка инициализации"),
                    content=ft.Text("Поля не могут быть пустыми. Пожалуйста, укажите хотя бы один путь."),
                    actions=[
                        ft.TextButton("OK", on_click=lambda e: close_error_dialog(e, error_dialog))
                    ],
                    open=True,
                )
                self.page.overlay.append(error_dialog)
                self.page.update()
                return

            paths = {
                "projects": self.projects_field.value,
                "drumkits": self.drumkits_field.value,
                "plugins": self.plugins_field.value
            }
            self.config.save_paths(paths)

            # Создаём папки
            self.file_manager.setup_directories(paths)

            # Закрываем диалог и показываем основное приложение
            setup_dialog.open = False
            self._show_main_app()
            self.page.update()  # Обязательно обновляем страницу

        # Диалог настройки
        setup_dialog = ft.AlertDialog(
            title=ft.Text("Настройка приложения"),
            content=ft.Column([
                ft.Row([
                    ft.Text("Для начала укажите пути для хранения данных:"),
                ], alignment=ft.MainAxisAlignment.CENTER),
                ft.Divider(),
                ft.Column([
                    ft.Row([self.projects_field]),
                    ft.Row([self.drumkits_field]),
                    ft.Row([self.plugins_field]),
                ]),
            ], spacing=10),
            actions=[
                ft.TextButton("Готово", on_click=on_setup_complete),
            ]
        )

        # Добавляем диалог в overlay и открываем его (исправленная логика)
        self.page.overlay.append(setup_dialog)
        setup_dialog.open = True
        self.page.update()

        def close_error_dialog(e, dialog):
            """Закрывает диалог с ошибкой"""
            dialog.open = False
            self.page.update()

    def _on_setup_complete(self, e):
        """Обработчик нажатия кнопки «Готово»"""
        # Сохраняем выбранные пути
        paths = {
            "projects": self.projects_field.value,
            "drumkits": self.drumkits_field.value,
            "plugins": self.plugins_field.value
        }
        self.config.save_paths(paths)

        # Создаём папки
        self.file_manager.setup_directories(paths)

        # Закрываем диалог и показываем основное приложение
        self.page.dialog.open = False
        self._show_main_app()

    def _show_main_app(self):
        """Показывает основное приложение после настройки"""
        # Загружаем конфигурацию
        self.config.load_config()

        # Здесь можно добавить инициализацию других компонентов
        # (БД, загрузка проектов и т. д.)

        # Показываем основной интерфейс
        main_layout = create_main_layout(self.page)
        self.page.clean()
        self.page.add(main_layout)
