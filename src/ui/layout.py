import flet as ft
from core.config import AppConfig
from core.file_manager import FileManager


class LayoutManager:
    """Класс-обёртка для создания и управления разметкой UI приложения."""

    def __init__(self):
        self.config = AppConfig()
        self.file_manager = FileManager()
        self.config.load_config()

    def create_main_layout(self, page: ft.Page) -> ft.Row:
        """Создаёт основную разметку интерфейса приложения"""
        sidebar = self._create_sidebar(page)
        content_area = self._create_content_area()
        main_layout = ft.Row(
            controls=[sidebar, ft.VerticalDivider(width=1), content_area],
            expand=True
        )
        return main_layout

    def _create_sidebar(self, page: ft.Page) -> ft.NavigationRail:
        """Создаёт навигационное меню (сайдбар)"""
        return ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=100,
            min_extended_width=200,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icons.HOME_OUTLINED,
                    selected_icon=ft.Icons.HOME,
                    label="Главная"
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.FOLDER_OUTLINED,
                    selected_icon=ft.Icons.FOLDER,
                    label="Проекты"
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.FOLDER_ZIP_OUTLINED,
                    selected_icon=ft.Icons.FOLDER_ZIP,
                    label="Драм-киты"
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.FOLDER_SPECIAL_OUTLINED,
                    selected_icon=ft.Icons.FOLDER_SPECIAL,
                    label="Плагины"
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.SETTINGS_OUTLINED,
                    selected_icon=ft.Icons.SETTINGS,
                    label="Настройки"
                )
            ],
            on_change=lambda e: self._handle_navigation(e, page)
        )

    def _create_content_area(self) -> ft.Container:
        """Создаёт область контента с приветственным сообщением"""
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Добро пожаловать в StudioManager!", size=24,
                            weight=ft.FontWeight.BOLD),
                    ft.Divider(),
                    ft.Text(
                        "Выберите раздел в меню слева для начала работы.",
                        size=16,
                        color=ft.Colors.GREY_600
                    )
                ],
                alignment=ft.MainAxisAlignment.START,
                spacing=20
            ),
            padding=20,
            expand=True
        )

    def _handle_navigation(self, e: ft.ControlEvent, page: ft.Page):
        """Обрабатывает выбор пункта меню и обновляет контент"""
        index = e.control.selected_index
        content_area = page.controls[0].controls[2]
        content_area.content.controls.clear()

        pages = {
            0: self._create_home_page,
            1: self._create_projects_page,
            2: self._create_drumkits_page,
            3: self._create_plugins_page,
            4: lambda: self._create_settings_page(page)  # Передаём page в функцию
        }

        if index in pages:
            new_content = pages[index]()
            content_area.content.controls = new_content
        page.update()

    def _create_home_page(self) -> list:
        """Содержимое главной страницы"""
        return [
            ft.Text("Главная страница", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Здесь будет сводка по проектам и недавней активности.")
        ]

    def _create_projects_page(self) -> list:
        """Содержимое страницы проектов"""
        return [
            ft.Text("Управление проектами", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Список всех музыкальных проектов с тегами и жанрами.")
        ]

    def _create_drumkits_page(self) -> list:
        """Содержимое страницы драм-китов"""
        return [
            ft.Text("Библиотека драм-китов", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Все ваши драм-киты в одном месте. Импорт из ZIP.")
        ]

    def _create_plugins_page(self) -> list:
        """Содержимое страницы плагинов"""
        return [
            ft.Text("Управление плагинами", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Каталог VST/AU плагинов и их настройки.")
        ]

    def _create_settings_page(self, page: ft.Page) -> list:
        """Содержимое страницы настроек"""
        paths = self.config.get_paths()
        default_projects = str(self.config.root_path / paths["projects"])
        default_drumkits = str(self.config.root_path / paths["drumkits"])
        default_plugins = str(self.config.root_path / paths["plugins"])

        projects_field = ft.TextField(
            label="Папка проектов",
            value=default_projects,
            expand=True
        )
        drumkits_field = ft.TextField(
            label="Папка драм-китов",
            value=default_drumkits,
            expand=True
        )
        plugins_field = ft.TextField(
            label="Папка плагинов",
            value=default_plugins,
            expand=True
        )

        def save_paths(e):
            if not projects_field.value or not drumkits_field.value or not plugins_field.value:
                self._show_error_dialog(page, "Поля не могут быть пустыми. Пожалуйста, укажите хотя бы один путь.")
                return

            new_paths = {
                "projects": projects_field.value,
                "drumkits": drumkits_field.value,
                "plugins": plugins_field.value
            }

            # Сохраняем новые пути и получаем старые
            old_paths = self.config.save_paths(new_paths)
            self.file_manager.setup_directories(new_paths)

            # Если были старые пути, переносим файлы
            if old_paths:
                try:
                    self.file_manager.migrate_files(old_paths, new_paths, self.config.root_path)
                except Exception as ex:
                    self._show_error_dialog(page, f"Ошибка при переносе файлов: {str(ex)}")
                    return

            self._show_success_dialog(page)

        return [
            ft.Text("Настройки приложения", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Пути"),
            ft.Column([
                ft.Row([projects_field]),
                ft.Row([drumkits_field]),
                ft.Row([plugins_field]),
            ]),
            ft.TextButton("Сохранить", on_click=save_paths)
        ]

    def _show_error_dialog(self, page: ft.Page, message: str):
        """Показывает диалог с ошибкой"""
        error_dialog = ft.AlertDialog(
            title=ft.Text("Ошибка инициализации"),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=lambda e: self._close_dialog(e, error_dialog))],
            open=True
        )
        page.overlay.append(error_dialog)
        page.update()

    def _show_success_dialog(self, page: ft.Page):
        """Показывает диалог об успешном сохранении"""
        success_dialog = ft.AlertDialog(
            title=ft.Text("Успех!"),
            content=ft.Text("Настройки сохранены успешно."),
            actions=[ft.TextButton("OK", on_click=lambda e: self._close_dialog(e, success_dialog))],
            open=True
        )
        page.overlay.append(success_dialog)
        page.update()

    def _close_dialog(self, e: ft.ControlEvent, dialog: ft.AlertDialog):
        """Закрывает указанный диалог"""
        dialog.open = False
        e.page.update()

    def update_content(self, page: ft.Page, new_content: list):
        """Обновляет содержимое области контента"""
        main_row = page.controls[0]
        content_area = main_row.controls[2]
        content_area.content.controls = new_content
        page.update()


# Удобная обёртка для совместимости с прежним модулем
def create_main_layout(page: ft.Page):
    manager = LayoutManager()
    return manager.create_main_layout(page)
