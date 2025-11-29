import flet as ft

class HomeView:
    def __init__(self, page: ft.Page, items, on_click_item, on_edit_item, on_delete_item, on_add_item):
        self.page = page
        self.items = items
        self.on_click_item = on_click_item
        self.on_edit_item = on_edit_item
        self.on_delete_item = on_delete_item
        self.on_add_item = on_add_item

        self.list_view = ft.ListView(expand=1, spacing=10, padding=20)
        
        self.footer = ft.BottomAppBar(
            bgcolor=ft.Colors.GREY_200,
            height=30,
            content=ft.Column(
                [ft.Icon(ft.Icons.REFRESH, size=15)],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )

        self.view = ft.View(
            route="/",
            bgcolor=ft.Colors.BLUE_300,
            controls=[self.list_view, self.footer],
            appbar=ft.AppBar(
                title=ft.Text("Medien"),
                center_title=True,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                toolbar_height=60,
                leading=ft.Icon(ft.Icons.HORIZONTAL_SPLIT), 
                actions=[
                    ft.IconButton(ft.Icons.ADD, on_click=lambda e: self.on_add_item()) 
                ],
            )
        )

        self.render_list()

    def render_list(self):
        self.list_view.controls.clear()
        for item in self.items:
            clickable_image = ft.Container(
                content=ft.Image(
                    src=item.src,
                    width=50, height=50, fit=ft.ImageFit.COVER, border_radius=5,
                    error_content=ft.Icon(ft.Icons.BROKEN_IMAGE) 
                ),
                on_click=lambda e, i=item: self.on_click_item(i),
                tooltip="Klicken zum Vergrößern"
            )

            self.list_view.controls.append(
                ft.ListTile(
                    leading=clickable_image,
                    title=ft.Text(item.title),
                    subtitle=ft.Text(item.added),
                    bgcolor=ft.Colors.WHITE,
                    trailing=ft.PopupMenuButton(
                        icon=ft.Icons.MORE_VERT,
                        items=[
                            ft.PopupMenuItem(text="Editieren", on_click=lambda e, i=item: self.on_edit_item(i)),
                            ft.PopupMenuItem(text="Löschen", on_click=lambda e, i=item: self.on_delete_item(i)),
                        ]
                    )
                )
            )
