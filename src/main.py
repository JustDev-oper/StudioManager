import flet as ft
from app import MusicProjectManagerApp


def main(page: ft.Page):
    """Основная функция запуска приложения Flet"""
    page.title = "StudioManager"
    # page.theme_mode = "dark"  # Можно сделать настраиваемым
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.START
    page.vertical_alignment = ft.MainAxisAlignment.START

    # Создаём экземпляр приложения и запускаем
    app = MusicProjectManagerApp(page)
    page.add(app.get_main_view())


if __name__ == "__main__":
    ft.app(target=main)
