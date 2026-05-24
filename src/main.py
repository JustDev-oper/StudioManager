import flet as ft
from app import StudioManager


def main(page: ft.Page):
    # Базовая настройка страницы
    page.title = "StudioManager"
    page.theme_mode = ft.ThemeMode.SYSTEM
    page.padding = 20

    # Создаём и запускаем приложение
    app = StudioManager(page)


if __name__ == "__main__":
    ft.run(main=main)
