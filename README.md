# Local File Organizer & Tagger

A modern, lightweight desktop application that scans directories, categorizes files by content type, supports custom tags, and automatically organizes files into neat subdirectories.

## Features

- **Modern Minimalist UI**: Clean desktop window built with `pywebview` and Tailwind CSS.
- **Automatic Organization**: Instantly move files into category sub-folders (e.g., Documents, Images, Media).
- **Categorization Engine**: Smart file type detection using extension mapping.
- **Conflict Resolution**: Handles name collisions by automatically adding unique suffixes during organization.
- **Background Operations**: All file operations run in background threads to keep the UI responsive.
- **Sidecar Tagging**: Add metadata to any file without modifying the original data.

## Tech Stack

- **Python 3.11+**: Core backend logic.
- **pywebview**: Native desktop window management.
- **HTML5 / Tailwind CSS**: Modern responsive frontend.
- **PyInstaller**: Standalone executable packaging.
- **pathlib & shutil**: Robust file system operations.

## Local Setup

```powershell
# Clone the repo
git clone https://github.com/abdullahrashidpfl/local-file-organizer.git

# Enter the project directory
cd local-file-organizer

# Create a virtual environment
python -m venv venv
./venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt
```

## Running the App

```powershell
# Run the application
python src/organizer.py
```

## Building Standalone Executable

To create a single-file executable for Windows:

```powershell
pip install PyInstaller
pyinstaller --noconfirm --onefile --windowed --add-data "ui/index.html;ui" src/organizer.py
```
The result will be in the `dist/` directory.

## License

MIT License
