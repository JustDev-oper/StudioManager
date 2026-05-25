import flet as ft
from core.config import AppConfig
from core.file_manager import FileManager

config = AppConfig()
file_manager = FileManager()


def create_main_layout(page: ft.Page):
    """Создаёт основную разметку интерфейса приложения"""

    # --- НАВИГАЦИОННОЕ МЕНЮ (Сайдбар) ---
    sidebar = ft.NavigationRail(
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
        on_change=lambda e: _handle_navigation(e, page)
    )

    # --- ОБЛАСТЬ КОНТЕНТА ---
    content_area = ft.Container(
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

    # --- ОСНОВНАЯ РАЗМЕТКА: Сайдбар + Контент ---
    main_layout = ft.Row(
        controls=[
            sidebar,
            ft.VerticalDivider(width=1),
            content_area
        ],
        expand=True
    )

    return main_layout


def _handle_navigation(e: ft.ControlEvent, page: ft.Page):
    """Обрабатывает выбор пункта меню и обновляет контент"""
    index = e.control.selected_index
    content_area = page.controls[0].controls[2]
    content_area.content.controls.clear()

    if index == 0:  # Главная
        content_area.content.controls = [
            ft.Text("Главная страница", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Здесь будет сводка по проектам и недавней активности.")
        ]
    elif index == 1:  # Проекты
        content_area.content.controls = [
            ft.Text("Управление проектами", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Список всех музыкальных проектов с тегами и жанрами.")
        ]
    elif index == 2:  # Драм-киты
        content_area.content.controls = [
            ft.Text("Библиотека драм-китов", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Все ваши драм-киты в одном месте. Импорт из ZIP.")
        ]
    elif index == 3:  # Плагины
        content_area.content.controls = [
            ft.Text("Управление плагинами", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Каталог VST/AU плагинов и их настройки.")
        ]

    elif index == 4:

        def save_paths(e):
            if not projects_field.value or not drumkits_field.value or not plugins_field.value:
                error_dialog = ft.AlertDialog(
                    title=ft.Text("Ошибка инициализации"),
                    content=ft.Text(
                        "Поля не могут быть пустыми. Пожалуйста, укажите хотя бы один путь."),
                    actions=[
                        ft.TextButton("OK", on_click=lambda e: close_error_dialog(e,
                                                                                  error_dialog))
                    ],
                    open=True,
                )
                page.overlay.append(error_dialog)
                page.update()
                return

            paths = {
                "projects": projects_field.value,
                "drumkits": drumkits_field.value,
                "plugins": plugins_field.value
            }
            config.save_paths(paths)

            # Создаём папки
            file_manager.setup_directories(paths)

            # Закрываем диалог и показываем основное приложение

            page.update()

        def close_error_dialog(e, dialog):
            """Закрывает диалог с ошибкой"""
            dialog.open = False
            page.update()

        default_projects = str(config.root_path / "projects")
        default_drumkits = str(config.root_path / "drum_kits")
        default_plugins = str(config.root_path / "plugins")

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

        content_area.content.controls = [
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

    page.update()


def update_content(page: ft.Page, new_content: list):
    """Обновляет содержимое области контента"""
    main_row = page.controls[0]  # Основная строка разметки
    content_area = main_row.controls[2]  # Область контента
    content_area.content.controls = new_content
    page.update()
