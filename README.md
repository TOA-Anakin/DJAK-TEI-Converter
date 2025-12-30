# DJAK TEI Converter

A desktop application for converting scholar-annotated ODT documents into TEI P5 XML format for the J. A. Comenius Opera Omnia project.

## Features
- Drag & Drop ODT processing
- Configurable "Witness" definitions (removes need for code editing)
- Bulk conversion support
- Logs for missing comments/apparatus

## Developer Setup (Linux/Mac)

1. **Install System Dependencies (Ubuntu 24.04+):**
```sh
sudo apt install python3-venv libmpv2 libmpv-dev

# Fix for Flet 0.28 on newer Ubuntu:
sudo ln -s /usr/lib/x86_64-linux-gnu/libmpv.so.2 /usr/lib/x86_64-linux-gnu/libmpv.so.1
```

2. **Setup Python Environment:**
```sh
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Run App:**
```sh
flet run main.py
```

## Building for Distribution

To create a standalone executable:

1. `pip install pyinstaller`
2. `flet pack main.py --name "DJAK TEI Converter" --icon assets/icon.png --add-data "assets:assets"`