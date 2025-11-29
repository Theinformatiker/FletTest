import flet as ft

def push_detail_view(page: ft.Page, item, on_delete):
    """Öffnet das Bild in einer neuen Vollbild-Ansicht"""
    
    # UPDATE: Wir nutzen die Seitengröße, um das Bild zu zwingen, groß zu sein
    screen_width = page.width
    screen_height = page.height if page.height else 600 # Fallback

    def close_detail_view():
        """Schließt die oberste Ansicht"""
        if len(page.views) > 0:
            page.views.pop()
            page.update()

    def delete_item(e):
        on_delete(item)
        close_detail_view()

    # Das Layout für die Detail-Ansicht
    detail_view = ft.View(
        route="/detail",
        controls=[
            ft.Container(
                # InteractiveViewer ermöglicht Zoom (Scrollrad/Pinch) und Pan (Ziehen)
                content=ft.InteractiveViewer(
                    min_scale=0.5,      # Man kann etwas rauszoomen
                    max_scale=5.0,      # Bis zu 5-fach reinzoomen
                    content=ft.Image(
                        src=item.src, 
                        # WICHTIG: Wir zwingen das Bild auf Bildschirmgröße
                        # So werden auch kleine Bilder großgezogen (Pixelig, aber groß)
                        width=screen_width,
                        height=screen_height - 150, # Abzug für AppBar oben/unten
                        fit=ft.ImageFit.CONTAIN # Passt sich an, ohne verzerrt zu werden
                    ),
                ),
                expand=True,
                alignment=ft.alignment.center,
                bgcolor=ft.Colors.BLACK, 
            )
        ],
        padding=0,
        # OBEN: AppBar
        appbar=ft.AppBar(
            title=ft.Text(item.title),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            actions=[
                ft.IconButton(
                    ft.Icons.DELETE, 
                    icon_color=ft.Colors.ERROR, 
                    tooltip="Bild löschen",
                    on_click=delete_item
                ),
                ft.Container(width=10) 
            ]
        ),
        # UNTEN: Leiste
        bottom_appbar=ft.BottomAppBar(
            bgcolor=ft.Colors.BLACK,
            height=60,
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        ft.Icons.ARROW_BACK, 
                        icon_color=ft.Colors.WHITE, 
                        icon_size=30,
                        tooltip="Zurück",
                        on_click=lambda e: close_detail_view()
                    )
                ],
                alignment=ft.MainAxisAlignment.START 
            )
        )
    )
    
    page.views.append(detail_view)
    page.update()
