import flet as ft
import shutil
import os
import time
import random 
import traceback
from tinydb import TinyDB, Query
from models.media_item import MediaItem
from views.home_view import HomeView
from views.detail_view import push_detail_view
from components.media_dialog import MediaDialog

def main(page: ft.Page):
    page.title = "Media App"
    page.bgcolor = ft.Colors.BLUE_300 

    db = TinyDB('medien.json')
    MediaTable = Query()

    if not os.path.exists("assets"):
        os.makedirs("assets")

    # --- FILE PICKER ---
    def on_file_result(e: ft.FilePickerResultEvent):
        if dialog: dialog.handle_file_picked(e)

    file_picker = ft.FilePicker(on_result=on_file_result)
    page.overlay.append(file_picker)

    # --- DATEN LADEN ---
    def load_items_from_db():
        try:
            return [MediaItem.from_dict(d) for d in db.all()]
        except:
            return []

    items = load_items_from_db()

    # --- FRM3: LÖSCHEN (STABIL) ---
    def confirm_delete(item):
        
        def close_dlg(e):
            confirm_dialog.open = False
            page.update()

        def delete_confirmed(e):
            try:
                # 1. Aus der Liste entfernen
                if item in items: 
                    items.remove(item)
                
                # 2. Aus der Datenbank entfernen
                db.remove(MediaTable.id == item.id)
                
                # 3. Dialog schließen
                confirm_dialog.open = False
                
                # 4. UI aktualisieren
                home_view.render_list()
                page.snack_bar = ft.SnackBar(ft.Text("Erfolgreich gelöscht!"))
                page.snack_bar.open = True
                page.update()
                
            except Exception as ex:
                print("Fehler beim Löschen:", ex)

        # WICHTIG: Einheitlicher Name 'confirm_dialog'
        confirm_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Löschen bestätigen"),
            content=ft.Text(f"Möchten Sie '{item.title}' wirklich löschen?"),
            actions=[
                ft.TextButton("Abbrechen", on_click=close_dlg),
                ft.TextButton("Löschen", on_click=delete_confirmed, style=ft.ButtonStyle(color=ft.Colors.ERROR)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        # WICHTIG: page.dialog nutzen (Verhindert das Einfrieren)
        page.dialog = confirm_dialog
        confirm_dialog.open = True
        page.update()

    # --- SPEICHERN ---
    def on_save_item(item, title, path_input):
        try:
            final_src = path_input 

            # Prüfen ob lokale Datei kopiert werden muss
            if path_input and os.path.exists(path_input) and not path_input.startswith("http"):
                ext = os.path.splitext(path_input)[1]
                new_filename = f"img_{int(time.time())}{ext}"
                dest_path = os.path.join("assets", new_filename)
                
                shutil.copy(path_input, dest_path)
                
                time.sleep(0.1) 
                
                # Cache-Busting mit ?v=...
                final_src = f"/{new_filename}?v={random.randint(1, 10000)}"
            
            # DB Update
            if item:
                item.title = title
                # Nur Update wenn sich Pfad geändert hat
                if final_src != item.src:
                    item.src = final_src
                
                db.update({"title": title, "src": item.src}, MediaTable.id == item.id)
                msg = "Aktualisiert!"
            else:
                new_item = MediaItem(title, final_src)
                items.append(new_item)
                db.insert(new_item.to_dict())
                msg = "Erstellt!"
            
            home_view.render_list()
            page.snack_bar = ft.SnackBar(ft.Text(msg))
            page.snack_bar.open = True
            page.update()

        except Exception as e:
            print(f"Fehler beim Speichern: {e}")
            page.snack_bar = ft.SnackBar(ft.Text(f"Fehler: {e}"), bgcolor=ft.Colors.RED)
            page.snack_bar.open = True
            page.update()

    # --- COMPONENTS ---
    dialog = MediaDialog(page, on_save_item, confirm_delete, file_picker)

    def on_click_item(item):
        push_detail_view(page, item, confirm_delete)

    home_view = HomeView(
        page, items, on_click_item, 
        lambda item: dialog.open(item), 
        confirm_delete, 
        lambda: dialog.open(None)
    )

    def view_pop(view):
        page.views.pop()
        if len(page.views) > 0: page.go(page.views[-1].route)

    page.on_view_pop = view_pop
    page.views.append(home_view.view)
    
    home_view.render_list() 
    page.update()

if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")