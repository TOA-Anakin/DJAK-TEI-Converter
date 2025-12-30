import flet as ft
from components.witness_table import WitnessTable
import sys
import traceback

class SettingsView(ft.View):
    def __init__(self, page, config):
        # Initialize View immediately
        super().__init__(route="/settings", scroll=ft.ScrollMode.AUTO)
        self.app_page = page
        self.config = config
        
        print("Initializing SettingsView...", file=sys.stderr)

        try:
            self.current_settings = config.load_global_settings()
            
            # Manual Header
            header = ft.Container(
                content=ft.Row([
                    ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda _: self.app_page.go("/")),
                    ft.Text("Global Settings", size=20, weight=ft.FontWeight.BOLD),
                ]),
                bgcolor=ft.Colors.BLUE_GREY_100,
                padding=10
            )

            self.theme_dropdown = ft.Dropdown(
                label="Theme",
                value=self.current_settings.get("theme", "light"),
                options=[
                    ft.dropdown.Option("light", "Light"),
                    ft.dropdown.Option("dark", "Dark"),
                ],
                on_change=self.mark_dirty
            )
            
            self.scholar_field = ft.TextField(
                label="Scholar Name",
                value=self.current_settings.get("scholar_name", ""),
                on_change=self.mark_dirty
            )
            
            self.path_field = ft.TextField(
                label="Projects Path",
                value=self.current_settings.get("projects_path", "projects"),
                read_only=True,
                expand=True
            )

            self.dir_picker = ft.FilePicker(on_result=self.on_dir_picked)
            self.app_page.overlay.append(self.dir_picker)

            # Witness Config
            # Safety check: Ensure keys are strings for sorting
            vol_keys = sorted([str(k) for k in self.current_settings.get('global_edition_ids', {}).keys()])
            
            self.vol_dropdown = ft.Dropdown(
                label="Configure Volume",
                options=[ft.dropdown.Option(k) for k in vol_keys],
                value="10", # Default
                on_change=self.load_witness_table
            )

            self.default_wit_field = ft.TextField(label="Default Witness ID (for Lemma)", value="")
            
            self.witness_container = ft.Column()
            
            # Build UI
            self.controls = [
                header,
                ft.Container(
                    content=ft.Column([
                        ft.Text("General", weight=ft.FontWeight.BOLD),
                        self.theme_dropdown,
                        self.scholar_field,
                        ft.Divider(),
                        ft.Text("Storage", weight=ft.FontWeight.BOLD),
                        ft.Row([
                            self.path_field,
                            ft.IconButton(ft.Icons.FOLDER_OPEN, on_click=lambda _: self.dir_picker.get_directory_path())
                        ]),
                        ft.Divider(),
                        ft.Text("Witness Defaults", weight=ft.FontWeight.BOLD),
                        self.vol_dropdown,
                        self.default_wit_field,
                        self.witness_container,
                        ft.Divider(),
                        ft.ElevatedButton("Save Settings", icon=ft.Icons.SAVE, on_click=self.save_settings)
                    ], scroll=ft.ScrollMode.AUTO),
                    padding=20,
                    expand=True
                )
            ]
            
            # Trigger initial load
            self.load_witness_table(None)
            print("SettingsView initialized successfully.", file=sys.stderr)

        except Exception as e:
            print(f"CRITICAL ERROR in SettingsView: {e}", file=sys.stderr)
            traceback.print_exc()
            self.controls = [ft.Text(f"Error loading settings: {e}", color=ft.Colors.RED)]

    def mark_dirty(self, e): pass
    
    def on_dir_picked(self, e):
        if e.path:
            self.path_field.value = e.path
            self.update()

    def load_witness_table(self, e):
        vol = self.vol_dropdown.value
        if not vol: return
        
        # Handle case where keys might be int or string in JSON
        global_map = self.current_settings['global_edition_ids'].get(vol) or self.current_settings['global_edition_ids'].get(int(vol), {})
        
        w_list = [{'shorthand': k, 'tei_id': f"#{v}"} for k, v in global_map.items()]
        self.active_table = WitnessTable(w_list)
        self.witness_container.controls = [self.active_table]

        defaults_map = self.current_settings.get('global_default_witnesses', {})
        current_default = defaults_map.get(vol, "DJAK03")
        self.default_wit_field.value = current_default
        
        if e is not None:
            self.update()

    def save_settings(self, e):
        # 1. Update primitive fields
        self.current_settings['theme'] = self.theme_dropdown.value
        self.current_settings['scholar_name'] = self.scholar_field.value
        self.current_settings['projects_path'] = self.path_field.value
        
        # 2. Update Witness Map for currently selected volume
        vol = self.vol_dropdown.value
        if vol:
            new_map = {}
            for row in self.active_table.witnesses:
                shorthand = row['shorthand']
                # Ensure we save clean IDs (no duplicate #)
                clean_id = row['tei_id']
                if clean_id.startswith("#"):
                    clean_id = clean_id[1:]
                    
                if shorthand and clean_id:
                    new_map[shorthand] = clean_id
            
            # Update the dictionary in memory
            self.current_settings['global_edition_ids'][vol] = new_map
        
        if 'global_default_witnesses' not in self.current_settings:
            self.current_settings['global_default_witnesses'] = {}

        self.current_settings['global_default_witnesses'][vol] = self.default_wit_field.value
        
        # 3. Pass the modified dictionary back to ConfigManager to save
        self.config.settings = self.current_settings # Update manager state
        self.config.save_global_settings() # Write to disk
        
        # 4. Apply Theme immediately
        self.app_page.theme_mode = ft.ThemeMode.DARK if self.current_settings['theme'] == 'dark' else ft.ThemeMode.LIGHT
        
        # 5. Feedback
        self.app_page.open(ft.SnackBar(ft.Text("Settings Saved!"), bgcolor=ft.Colors.GREEN))
        self.app_page.update()
        
        # Go back to home
        # self.app_page.go("/")