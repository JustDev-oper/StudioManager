import flet as ft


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
                ft.Text("Добро пожаловать в StudioManager!", size=24, weight=ft.FontWeight.BOLD),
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
    content_area = page.controls[0].controls[2]  # Ссылка на область контента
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
        content_area.content.controls = [
            ft.Text("Настройки приложения", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Здесь будут настройки приложения, включая пути к папкам")
        ]

    page.update()


def update_content(page: ft.Page, new_content: list):
    """Обновляет содержимое области контента"""
    main_row = page.controls[0]  # Основная строка разметки
    content_area = main_row.controls[2]  # Область контента
    content_area.content.controls = new_content
    page.update()
