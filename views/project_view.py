import flet as ft
import os
from logic.converter_bridge import ConverterBridge

class ProjectView(ft.View):
    def __init__(self, page, config, project_manager, project_name):
        super().__init__(route=f"/project/{project_name}", scroll=ft.ScrollMode.AUTO)
        self.app_page = page
        self.global_config = config
        self.project_manager = project_manager
        self.project_name = project_name
        self.rename_icon = ft.IconButton(ft.Icons.SAVE, tooltip="Save Name", on_click=self.rename_project)
        
        # State for selection
        self.selected_files = set()

        self.title_field = ft.TextField(
            value=project_name, 
            text_style=ft.TextStyle(size=20, weight=ft.FontWeight.BOLD),
            border=ft.InputBorder.NONE,
            width=400,
            on_submit=self.rename_project
        )

        header = ft.Container(
            content=ft.Row([
                ft.IconButton(ft.Icons.HOME, tooltip="Home", on_click=lambda _: self.app_page.go("/")),
                self.title_field,
                ft.Container(expand=True),
                ft.IconButton(ft.Icons.EDIT, tooltip="Rename Project", on_click=lambda _: self.title_field.focus()),
                self.rename_icon,
                ft.IconButton(
                    ft.Icons.DELETE_FOREVER, 
                    icon_color=ft.Colors.RED, 
                    tooltip="Delete Project", 
                    on_click=self.confirm_delete_project
                ),
                ft.IconButton(ft.Icons.REFRESH, on_click=self.refresh_ui)
            ]),
            bgcolor=ft.Colors.BLUE_GREY_100,
            padding=10
        )
        
        self.input_file_list = ft.Column()
        self.output_tree = ft.Column()
        
        # Bulk Action Bar (Hidden by default)
        self.bulk_action_bar = ft.Container(
            content=ft.Row([
                ft.Text("Selected: 0"),
                ft.ElevatedButton(
                    "Convert Selected", 
                    icon=ft.Icons.PLAY_ARROW, 
                    bgcolor=ft.Colors.GREEN_600, 
                    color=ft.Colors.WHITE,
                    on_click=self.run_bulk_conversion
                )
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bgcolor=ft.Colors.BLUE_50,
            padding=10,
            border_radius=5,
            visible=False 
        )

        self.file_picker = ft.FilePicker()
        self.file_picker.on_result = self.on_file_pick
        self.app_page.overlay.append(self.file_picker)

        # ... (Tabs setup same as before) ...
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(
                    text="Input Files",
                    icon=ft.Icons.INPUT,
                    content=ft.Container(
                        content=ft.Column([
                            ft.Container(
                                content=ft.Row([
                                    ft.Icon(ft.Icons.UPLOAD_FILE),
                                    ft.Text("Upload ODT Files", weight=ft.FontWeight.BOLD),
                                ], alignment=ft.MainAxisAlignment.CENTER),
                                padding=20,
                                bgcolor=ft.Colors.BLUE_50,
                                border=ft.border.all(1, ft.Colors.BLUE_200),
                                border_radius=10,
                                on_click=lambda _: self.file_picker.pick_files(allow_multiple=True, allowed_extensions=["odt"])
                            ),
                            ft.Divider(),
                            self.bulk_action_bar, # Added Bar
                            self.input_file_list
                        ], scroll=ft.ScrollMode.AUTO),
                        padding=20
                    )
                ),
                ft.Tab(
                    text="Outputs",
                    icon=ft.Icons.OUTPUT,
                    content=ft.Container(
                        content=self.output_tree,
                        padding=20
                    )
                ),
            ],
            expand=1,
        )
        
        self.controls = [
            header,
            self.tabs
        ]

        self.load_inputs()
        self.load_outputs()

    def refresh_ui(self, e):
        self.load_inputs()
        self.load_outputs()
        self.update()

    def toggle_selection(self, filename, is_selected):
        if is_selected:
            self.selected_files.add(filename)
        else:
            self.selected_files.discard(filename)
        
        # Update UI
        count = len(self.selected_files)
        self.bulk_action_bar.visible = count > 0
        self.bulk_action_bar.content.controls[0].value = f"Selected: {count}"
        self.update()

    def load_inputs(self):
        files = self.project_manager.get_project_files(self.project_name)
        self.input_file_list.controls.clear()
        
        # Reset selection on reload (safer)
        self.selected_files.clear()
        self.bulk_action_bar.visible = False
        
        if not files:
            self.input_file_list.controls.append(ft.Text("No files yet.", italic=True))
        
        for f in files:
            self.input_file_list.controls.append(
                ft.Card(
                    content=ft.ListTile(
                        leading=ft.Checkbox(
                            on_change=lambda e, fname=f: self.toggle_selection(fname, e.control.value)
                        ),
                        title=ft.Text(f),
                        trailing=ft.Row([
                            ft.IconButton(
                                icon=ft.Icons.SETTINGS, 
                                tooltip="Configure",
                                on_click=lambda _, fname=f: self.go_to_job(fname)
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE, 
                                icon_color=ft.Colors.RED_400,
                                tooltip="Delete",
                                on_click=lambda _, fname=f: self.delete_file(fname)
                            )
                        ], alignment=ft.MainAxisAlignment.END, width=100),
                    )
                )
            )

    # ... (on_file_pick, delete_file, go_to_job same as before) ...
    def on_file_pick(self, e):
        if e.files:
            for f in e.files:
                self.project_manager.import_file(self.project_name, f.path)

            self.app_page.open(ft.SnackBar(ft.Text(f"Imported {len(e.files)} files"), bgcolor=ft.Colors.GREEN))
            self.app_page.update()
            self.refresh_ui(None)

    def delete_file(self, filename):
        self.project_manager.delete_file(self.project_name, filename)
        self.refresh_ui(None)

    def go_to_job(self, filename):
        self.app_page.go(f"/job/{self.project_name}/{filename}")

    # --- OUTPUT LOGIC ---
    def load_outputs(self):
        outputs = self.project_manager.get_output_files(self.project_name)
        self.output_tree.controls.clear()
        
        if not outputs:
            self.output_tree.controls.append(ft.Text("No conversions run yet."))
            return

        for folder_name, files in outputs.items():
            file_tiles = []

            log_content = "No logs available."

            for file in sorted(files):
                icon = ft.Icons.INSERT_DRIVE_FILE
                color = ft.Colors.BLACK
                
                if file.endswith(".xml"):
                    icon = ft.Icons.CODE
                    color = ft.Colors.GREEN
                elif "lost" in file or "problematic" in file:
                    icon = ft.Icons.WARNING
                    color = ft.Colors.ORANGE
                
                file_tiles.append(
                    ft.ListTile(
                        leading=ft.Icon(icon, color=color),
                        title=ft.Text(file),
                        dense=True,
                        on_click=lambda _, path=folder_name: self.open_output_folder(path)
                    )
                )

            self.output_tree.controls.append(
                ft.ExpansionTile(
                    title=ft.Text(folder_name, weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(f"{len(files)} files"),
                    controls=file_tiles,
                    initially_expanded=True
                )
            )

    def open_output_folder(self, subfolder):
        path = os.path.join(self.project_manager.root_path, self.project_name, "output", subfolder)
        if os.name == 'nt': os.startfile(path)
        else: 
            import subprocess
            subprocess.Popen(['xdg-open', path])

    def run_bulk_conversion(self, e):
        # Simply loop through selected files and run conversion for each
        # using their saved config (or defaults)
        if not self.selected_files: return

        self.app_page.open(ft.SnackBar(ft.Text(f"Starting Batch ({len(self.selected_files)} files)..."), bgcolor=ft.Colors.GREEN))
        self.app_page.update()
        
        bridge = ConverterBridge(project_root=os.path.join(self.project_manager.root_path, self.project_name))
        project_path = os.path.join(self.project_manager.root_path, self.project_name)
        output_base = os.path.join(project_path, "output")
        bridge.output_dir = output_base # Update output dir dynamically
        
        success_count = 0
        for filename in self.selected_files:
            try:
                # Load config
                cfg = self.global_config.load_file_config(project_path, filename)
                input_path = os.path.join(project_path, "input", filename)
                
                bridge.run_conversion(input_path, cfg)
                success_count += 1
            except Exception as ex:
                print(f"Failed {filename}: {ex}")

        self.app_page.open(ft.SnackBar(ft.Text(f"Batch Complete. Success: {success_count}/{len(self.selected_files)}"), bgcolor=ft.Colors.GREEN))
        self.app_page.update()
        
        # Switch to Output Tab
        self.load_outputs()
        self.tabs.selected_index = 1 # Switch to Output tab
        self.update()

    def rename_project(self, e):
        new_name = self.title_field.value
        if not new_name or new_name == self.project_name: return

        # Rename Folder
        old_path = os.path.join(self.project_manager.root_path, self.project_name)
        new_path = os.path.join(self.project_manager.root_path, new_name)
        
        try:
            os.rename(old_path, new_path)
            self.project_name = new_name
            self.route = f"/project/{new_name}" # Update route

            self.app_page.open(ft.SnackBar(ft.Text(f"Renamed to {new_name}"), bgcolor=ft.Colors.GREEN))
            self.app_page.update()
        except Exception as ex:
            self.app_page.open(ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor=ft.Colors.RED))
            self.app_page.update()

    def confirm_delete_project(self, e):
        def delete_confirmed(e):
            self.project_manager.delete_project(self.project_name)
            self.app_page.update()
            self.app_page.go("/")

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Delete Project?"),
            content=ft.Text("This will permanently delete all input and output files. This cannot be undone."),
            actions=[
                ft.TextButton("Cancel",  on_click=lambda e: self.app_page.close(dlg)),
                ft.TextButton("Delete", on_click=delete_confirmed, style=ft.ButtonStyle(color=ft.Colors.RED)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        self.app_page.open(dlg)
        self.app_page.update()