import flet as ft
import os

class MediaDialog:
    def __init__(self, page: ft.Page, on_save, on_delete, file_picker: ft.FilePicker):
        self.page = page
        self.on_save = on_save
        self.on_delete = on_delete
        self.file_picker = file_picker 
        self.current_editing_item = None
        
        # --- UI ELEMENTE ---
        self.title_field = ft.TextField(label="Titel", autofocus=True)
        
        self.src_field = ft.TextField(
            label="Bild-Pfad oder URL", 
            hint_text="https://... oder Datei auswählen",
            expand=True,
            on_change=self.on_src_change 
        )
        
        self.preview_image = ft.Image(
            src="", width=300, height=200, 
            fit=ft.ImageFit.CONTAIN, visible=False, border_radius=10,
            error_content=ft.Icon(ft.Icons.BROKEN_IMAGE, size=50)
        )
        
        self.pick_button = ft.IconButton(
            icon=ft.Icons.FOLDER_OPEN, 
            tooltip="Lokale Datei suchen",
            on_click=lambda _: self.file_picker.pick_files(
                allow_multiple=False, 
                file_type=ft.FilePickerFileType.IMAGE
            )
        )

        self.save_btn = ft.ElevatedButton("Speichern", on_click=self._save_item)
        self.delete_btn = ft.TextButton("Löschen", style=ft.ButtonStyle(color=ft.Colors.ERROR), visible=False, on_click=lambda e: self._delete_item())
        self.dialog_title = ft.Text("Neues Medium", size=20, weight=ft.FontWeight.BOLD)

        self.dialog_content = ft.Container(
            width=450,
            bgcolor=ft.Colors.BLUE_50,
            border_radius=10,
            padding=20,
            on_click=lambda e: None,
            content=ft.Column([
                self.dialog_title,
                ft.Divider(),
                self.title_field,
                
                ft.Row([
                    self.src_field,
                    self.pick_button
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),

                ft.Container(
                    content=self.preview_image,
                    alignment=ft.alignment.center,
                    padding=10,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=5
                ),

                ft.Row([
                    self.delete_btn,
                    ft.Container(expand=True),
                    ft.TextButton("Abbrechen", on_click=lambda e: self.close()),
                    self.save_btn,
                ], alignment=ft.MainAxisAlignment.END)
            ], tight=True, spacing=15)
        )

        self.dialog_container = ft.Container(
            visible=False,
            bgcolor=ft.Colors.with_opacity(0.5, ft.Colors.BLACK),
            alignment=ft.alignment.center,
            on_click=lambda e: self.close(), 
            content=self.dialog_content
        )
        
        self.page.overlay.append(self.dialog_container)

    def on_src_change(self, e):
        new_val = self.src_field.value
        if new_val and len(new_val) > 5:
            self.preview_image.src = new_val
            self.preview_image.visible = True
        else:
            self.preview_image.visible = False
        self.page.update()

    def handle_file_picked(self, e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            file_path = e.files[0].path
            filename = e.files[0].name
            self.src_field.value = file_path
            self.on_src_change(None)
            if not self.title_field.value:
                self.title_field.value = os.path.splitext(filename)[0]
            self.title_field.error_text = ""
            self.page.update()

    def open(self, item=None):
        self.current_editing_item = item
        self.title_field.error_text = ""
        self.src_field.error_text = ""
        
        if item:
            self.dialog_title.value = "Medium editieren"
            self.title_field.value = item.title
            self.src_field.value = item.src
            self.preview_image.src = item.src
            self.preview_image.visible = True
            self.save_btn.text = "Ändern"
            self.delete_btn.visible = True
        else:
            self.dialog_title.value = "Neues Medium"
            self.title_field.value = ""
            self.src_field.value = ""
            self.preview_image.visible = False 
            self.preview_image.src = ""
            self.save_btn.text = "Hinzufügen"
            self.delete_btn.visible = False

        self.dialog_container.visible = True
        self.page.update()

    # --- REPARATUR 1: Update entfernen ---
    def close(self):
        self.dialog_container.visible = False
        self.current_editing_item = None
        # self.page.update()  <-- WICHTIG: Diese Zeile muss weg, sonst Crash!

    def _save_item(self, e):
        title = self.title_field.value
        path_input = self.src_field.value

        if not title:
            self.title_field.error_text = "Pflichtfeld"
            self.page.update()
            return
        if not path_input:
            self.src_field.error_text = "Pflichtfeld"
            self.page.update()
            return

        # --- REPARATUR 2: Variable retten ---
        # Wir müssen das Item in einer lokalen Variable speichern,
        # BEVOR wir close() aufrufen. Denn close() setzt self.current_editing_item auf None.
        item_to_save = self.current_editing_item 
        
        self.close()
        
        # Jetzt übergeben wir das gerettete Item an Main
        self.on_save(item_to_save, title, path_input)

    def _delete_item(self):
        if self.current_editing_item:
            # Auch hier: Erst Variable retten, dann close, dann delete
            item_to_delete = self.current_editing_item
            self.close()
            self.on_delete(item_to_delete)
        else:
            self.close()