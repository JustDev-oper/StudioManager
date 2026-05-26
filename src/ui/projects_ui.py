import flet as ft
from pathlib import Path
from datetime import datetime
from core.project_manager import ProjectManager


class ProjectsUI:
    """Класс для управления UI проектов"""

    def __init__(self, page: ft.Page):
        self.page = page
        self.project_manager = ProjectManager()
        self.selected_tag_filter = None
        self.current_sort_by = "created_at"
        self.current_sort_order = "DESC"

    def create_page(self) -> ft.Column:
        """Создаёт страницу управления проектами"""
        return ft.Column([
            self._create_header(),
            ft.Divider(height=20),
            ft.Row([
                self._create_left_panel(),
                ft.VerticalDivider(width=1),
                self._create_main_content()
            ], expand=True, spacing=10)
        ], expand=True, spacing=10)

    def _create_header(self) -> ft.Row:
        """Создаёт заголовок с кнопками действий"""
        return ft.Row([
            ft.Text("Управление FL Studio проектами", size=24, weight=ft.FontWeight.BOLD),
            ft.Container(expand=True),
            ft.IconButton(ft.Icons.ADD, tooltip="Импортировать .flp проект",
                          on_click=self._on_import_project),
            ft.IconButton(ft.Icons.REFRESH, tooltip="Обновить список",
                          on_click=self._on_refresh),
        ], alignment=ft.MainAxisAlignment.CENTER)

    def _create_left_panel(self) -> ft.Column:
        """Создаёт левую панель с фильтрами и тегами"""
        self.tags_list = ft.ListView(expand=True, spacing=5)
        self._update_tags_list()

        return ft.Column([
            ft.Text("Жанры/Категории", size=14, weight=ft.FontWeight.BOLD),
            ft.Divider(height=10),
            self.tags_list,
            ft.Divider(height=10),
            ft.Row([
                ft.IconButton(ft.Icons.ADD, tooltip="Создать новый жанр",
                              on_click=self._on_create_tag, icon_size=18),
                ft.IconButton(ft.Icons.DELETE, tooltip="Удалить выбранный жанр",
                              on_click=self._on_delete_tag, icon_size=18),
            ], spacing=5),
        ], width=250, spacing=10)

    def _create_main_content(self) -> ft.Column:
        """Создаёт основную область содержимого"""
        # Строка с поиском и сортировкой
        self.search_field = ft.TextField(
            label="Поиск проекта",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self._on_search
        )

        sort_button = ft.PopupMenuButton(
            items=[
                ft.PopupMenuItem("Новые первыми", on_click=lambda e: self._on_sort("created_at", "DESC")),
                ft.PopupMenuItem("Старые первыми", on_click=lambda e: self._on_sort("created_at", "ASC")),
                ft.PopupMenuItem("По названию (А-Я)", on_click=lambda e: self._on_sort("name", "ASC")),
                ft.PopupMenuItem("По названию (Я-А)", on_click=lambda e: self._on_sort("name", "DESC")),
            ],
            tooltip="Сортировка"
        )

        self.projects_list = ft.Column(expand=True, spacing=5, auto_scroll=True)
        self._update_projects_list()

        return ft.Column([
            ft.Row([
                self.search_field,
                sort_button,
            ], spacing=10),
            ft.Divider(height=10),
            self.projects_list,
        ], expand=True, spacing=10)

    def _update_tags_list(self):
        """Обновляет список тегов"""
        self.tags_list.controls.clear()

        # Кнопка "Все проекты"
        all_projects_btn = ft.TextButton(
            "Все проекты",
            on_click=lambda e: self._on_tag_selected(None),
            style=ft.ButtonStyle(color=ft.Colors.BLUE if self.selected_tag_filter is None else ft.Colors.GREY)
        )
        self.tags_list.controls.append(all_projects_btn)

        tags = self.project_manager.get_all_tags()
        for tag in tags:
            color = tag.get('color', '#808080')
            btn = ft.Row([
                ft.Container(
                    width=10, height=10,
                    bgcolor=color,
                    border_radius=2
                ),
                ft.TextButton(
                    tag['name'],
                    on_click=lambda e, t_id=tag['id']: self._on_tag_selected(t_id),
                    style=ft.ButtonStyle(
                        color=ft.Colors.BLUE if self.selected_tag_filter == tag['id'] else ft.Colors.GREY
                    )
                )
            ], spacing=5)
            self.tags_list.controls.append(btn)

    def _update_projects_list(self, tag_filter=None, search_query=""):
        """Обновляет список проектов с фильтрацией и сортировкой"""
        self.projects_list.controls.clear()

        if tag_filter is None:
            projects = self.project_manager.get_all_projects(self.current_sort_by, self.current_sort_order)
        else:
            projects = self.project_manager.get_projects_by_tag(tag_filter, self.current_sort_by,
                                                                self.current_sort_order)

        # Фильтруем по поиску
        if search_query:
            query_lower = search_query.lower()
            projects = [p for p in projects if query_lower in p['name'].lower() or
                        query_lower in (p.get('description', '') or '').lower()]

        if not projects:
            self.projects_list.controls.append(
                ft.Container(
                    ft.Text("Проекты не найдены", color=ft.Colors.GREY_500),
                    padding=20,
                    alignment=ft.Alignment.CENTER
                )
            )
            return

        for project in projects:
            project_card = self._create_project_card(project)
            self.projects_list.controls.append(project_card)

    def _create_project_card(self, project: dict) -> ft.Card:
        """Создаёт карточку проекта"""
        tags_row = ft.Row(spacing=5, wrap=True)
        for tag in project.get('tags', []):
            tag_chip = ft.Chip(
                label=ft.Text(tag['name'], size=10),
                bgcolor=tag.get('color', '#808080'),
                disabled=True
            )
            tags_row.controls.append(tag_chip)

        # Форматируем дату
        created_date = project.get('created_at', '')
        if created_date:
            try:
                date_obj = datetime.fromisoformat(created_date)
                created_str = date_obj.strftime("%d.%m.%Y %H:%M")
            except:
                created_str = created_date
        else:
            created_str = "Неизвестно"

        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Column([
                            ft.Text(project['name'], size=14, weight=ft.FontWeight.BOLD),
                            ft.Text(project.get('description', ''), size=11, color=ft.Colors.GREY_600),
                            ft.Text(f"Создан: {created_str}", size=9, color=ft.Colors.GREY_500),
                        ], expand=True),
                        ft.Column([
                            ft.IconButton(ft.Icons.EDIT, icon_size=18,
                                          on_click=lambda e, p_id=project['id']: self._on_edit_project(p_id)),
                            ft.IconButton(ft.Icons.DELETE, icon_size=18,
                                          on_click=lambda e, p_id=project['id']: self._on_delete_project(p_id)),
                        ], spacing=5)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Divider(height=10),
                    ft.Text("Теги:", size=10, weight=ft.FontWeight.BOLD),
                    tags_row if tags_row.controls else ft.Text("Нет тегов", size=9, color=ft.Colors.GREY_500),
                ], spacing=8),
                padding=15
            )
        )

    def _on_create_project(self, e):
        """Обработчик импорта FL Studio проекта"""
        self.page.run_task(self._pick_and_import_project)

    async def _pick_and_import_project(self):
        """Асинхронно выбирает и импортирует проект"""
        file_picker = ft.FilePicker()
        files = await file_picker.pick_files(
            allowed_extensions=['flp'],
            dialog_title="Выберите FL Studio проект (.flp)"
        )
        if files:
            # Вызываем обработчик результата
            class FakeEvent:
                def __init__(self, files):
                    self.files = files

            self._on_file_picker_result(FakeEvent(files))

    def _unused_async_method(self):
        """Заглушка для совместимости"""
        pass

    def _on_file_picker_result(self, e: ft.FilePickerResultEvent):
        """Обработчик результата выбора файла"""
        if e.files:
            file_path = e.files[0].path
            self._show_import_dialog(file_path)

    def _on_import_project(self, e):
        """Обработчик импорта проекта - вызывает выбор файла"""
        self._on_create_project(e)

    def _show_import_dialog(self, flp_file_path: str):
        """Показывает диалог для импорта .flp файла"""
        description_field = ft.TextField(
            label="Описание проекта",
            multiline=True,
            min_lines=3,
            expand=True
        )

        def on_import(e):
            try:
                self.project_manager.import_project(
                    flp_file_path,
                    description_field.value
                )
                import_dialog.open = False
                self._on_refresh(None)
                self._show_success_dialog("Успешно", "Проект импортирован")
            except Exception as ex:
                self._show_error_dialog("Ошибка импорта", str(ex))

        import_dialog = ft.AlertDialog(
            title=ft.Text("Импорт FL Studio проекта"),
            content=ft.Column([
                ft.Text(f"Файл: {Path(flp_file_path).name}", size=11, color=ft.Colors.GREY_600),
                description_field,
            ], spacing=10),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: self._close_dialog(import_dialog)),
                ft.TextButton("Импортировать", on_click=on_import),
            ]
        )
        self.page.overlay.append(import_dialog)
        import_dialog.open = True
        self.page.update()

    def _on_edit_project(self, project_id: int):
        """Обработчик редактирования проекта"""
        project = self.project_manager.get_project(project_id)
        if not project:
            return

        # Получаем все теги
        all_tags = self.project_manager.get_all_tags()
        project_tags = self.project_manager.get_project_tags(project_id)
        project_tag_ids = {tag['id'] for tag in project_tags}

        # Создаём чекбоксы для тегов
        tags_column = ft.Column(spacing=5)
        for tag in all_tags:
            checkbox = ft.Checkbox(
                label=tag['name'],
                value=tag['id'] in project_tag_ids,
                data=tag['id']
            )
            tags_column.controls.append(checkbox)

        def on_save_tags(e):
            for checkbox in tags_column.controls:
                tag_id = checkbox.data
                is_checked = getattr(checkbox, 'value', False)
                current_tagged = tag_id in project_tag_ids

                if is_checked and not current_tagged:
                    self.project_manager.add_tag_to_project(project_id, tag_id)
                elif not is_checked and current_tagged:
                    self.project_manager.remove_tag_from_project(project_id, tag_id)

            edit_dialog.open = False
            self._on_refresh(None)
            self._show_success_dialog("Успешно", "Теги обновлены")

        edit_dialog = ft.AlertDialog(
            title=ft.Text(f"Редактирование: {project['name']}"),
            content=ft.Column([
                ft.Text("Выберите теги для этого проекта:", size=12),
                ft.Divider(height=10),
                tags_column,
            ], spacing=10, scroll=ft.ScrollMode.AUTO),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: self._close_dialog(edit_dialog)),
                ft.TextButton("Сохранить", on_click=on_save_tags),
            ]
        )
        self.page.overlay.append(edit_dialog)
        edit_dialog.open = True
        self.page.update()

    def _on_delete_project(self, project_id: int):
        """Обработчик удаления проекта"""

        def on_confirm_delete(e):
            try:
                self.project_manager.delete_project(project_id)
                confirm_dialog.open = False
                self._on_refresh(None)
                self._show_success_dialog("Успешно", "Проект удалён")
            except Exception as ex:
                self._show_error_dialog("Ошибка удаления", str(ex))

        confirm_dialog = ft.AlertDialog(
            title=ft.Text("Подтверждение удаления"),
            content=ft.Text("Вы уверены, что хотите удалить этот проект?\nЭто действие нельзя отменить."),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: self._close_dialog(confirm_dialog)),
                ft.TextButton("Удалить", on_click=on_confirm_delete, style=ft.ButtonStyle(color=ft.Colors.RED)),
            ]
        )
        self.page.overlay.append(confirm_dialog)
        confirm_dialog.open = True
        self.page.update()

    def _on_create_tag(self, e):
        """Обработчик создания новой категории/жанра"""
        tag_name_field = ft.TextField(label="Название жанра", expand=True)

        # Выбор цвета
        color_options = [
            ("#FF5252", "Красный"),
            ("#FF9100", "Оранжевый"),
            ("#FFD600", "Жёлтый"),
            ("#76FF03", "Зелёный"),
            ("#00E5FF", "Голубой"),
            ("#2979F3", "Синий"),
            ("#7C4DFF", "Фиолетовый"),
            ("#FF4081", "Розовый"),
        ]

        selected_color = "#2979F3"  # Синий по умолчанию

        def on_color_select(color):
            def handler(e):
                nonlocal selected_color
                selected_color = color

            return handler

        color_row = ft.Row([
            ft.Container(
                width=30, height=30,
                bgcolor=color,
                border_radius=4,
                on_click=on_color_select(color),
            )
            for color, _ in color_options
        ], spacing=5, wrap=True)

        def on_create(e):
            if not tag_name_field.value:
                self._show_error_dialog("Ошибка", "Название жанра не может быть пустым")
                return

            try:
                self.project_manager.create_tag(tag_name_field.value, selected_color)
                create_dialog.open = False
                self._update_tags_list()
                self.page.update()
                self._show_success_dialog("Успешно", "Жанр создан")
            except Exception as ex:
                self._show_error_dialog("Ошибка", str(ex))

        create_dialog = ft.AlertDialog(
            title=ft.Text("Создать новый жанр"),
            content=ft.Column([
                tag_name_field,
                ft.Text("Выберите цвет:", size=11),
                color_row,
            ], spacing=10),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: self._close_dialog(create_dialog)),
                ft.TextButton("Создать", on_click=on_create),
            ]
        )
        self.page.overlay.append(create_dialog)
        create_dialog.open = True
        self.page.update()

    def _on_delete_tag(self, e):
        """Обработчик удаления категории/жанра"""
        tags = self.project_manager.get_all_tags()
        if not tags:
            self._show_error_dialog("Ошибка", "Нет жанров для удаления")
            return

        tag_dropdown = ft.Dropdown(
            label="Выберите жанр для удаления",
            options=[ft.dropdown.Option(str(tag['id']), tag['name']) for tag in tags],
            expand=True
        )

        def on_delete(e):
            if not tag_dropdown.value:
                self._show_error_dialog("Ошибка", "Выберите жанр")
                return

            tag_id = int(tag_dropdown.value)
            try:
                self.project_manager.delete_tag(tag_id)
                delete_dialog.open = False
                self._update_tags_list()
                self.page.update()
                self._show_success_dialog("Успешно", "Жанр удалён")
            except Exception as ex:
                self._show_error_dialog("Ошибка", str(ex))

        delete_dialog = ft.AlertDialog(
            title=ft.Text("Удалить жанр"),
            content=ft.Column([
                tag_dropdown,
                ft.Text("Примечание: теги, привязанные к проектам, будут удалены", size=9, color=ft.Colors.GREY_600),
            ], spacing=10),
            actions=[
                ft.TextButton("Отмена", on_click=lambda e: self._close_dialog(delete_dialog)),
                ft.TextButton("Удалить", on_click=on_delete, style=ft.ButtonStyle(color=ft.Colors.RED)),
            ]
        )
        self.page.overlay.append(delete_dialog)
        delete_dialog.open = True
        self.page.update()

    def _on_tag_selected(self, tag_id):
        """Обработчик выбора фильтра по тегу"""
        self.selected_tag_filter = tag_id
        self._update_tags_list()
        self._update_projects_list(tag_filter=tag_id, search_query=self.search_field.value if self.search_field else "")
        self.page.update()

    def _on_search(self, e):
        """Обработчик поиска"""
        search_query = e.control.value
        self._update_projects_list(tag_filter=self.selected_tag_filter, search_query=search_query)
        self.page.update()

    def _on_sort(self, sort_by: str, order: str):
        """Обработчик сортировки"""
        self.current_sort_by = sort_by
        self.current_sort_order = order
        self._update_projects_list(
            tag_filter=self.selected_tag_filter,
            search_query=self.search_field.value if self.search_field else ""
        )
        self.page.update()

    def _on_refresh(self, e):
        """Обработчик обновления списка"""
        added_projects = self.project_manager.sync_projects_from_folder()
        self._update_tags_list()
        self._update_projects_list(
            tag_filter=self.selected_tag_filter,
            search_query=self.search_field.value if self.search_field else ""
        )
        self.page.update()

        if added_projects > 0:
            self._show_success_dialog("Обновление завершено", f"Добавлено новых проектов: {added_projects}")

    def _close_dialog(self, dialog: ft.AlertDialog):
        """Закрывает диалог"""
        dialog.open = False
        self.page.update()

    def _show_error_dialog(self, title: str, message: str):
        """Показывает диалог ошибки"""
        error_dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=lambda e: self._close_dialog(error_dialog))],
            open=True
        )
        self.page.overlay.append(error_dialog)
        self.page.update()

    def _show_success_dialog(self, title: str, message: str):
        """Показывает диалог успешного выполнения"""
        success_dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=lambda e: self._close_dialog(success_dialog))],
            open=True
        )
        self.page.overlay.append(success_dialog)
        self.page.update()
