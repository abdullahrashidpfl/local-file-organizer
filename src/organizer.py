#!/usr/bin/env python3
"""Local File Organizer & Tagger - Modern GUI Application with webview."""

import os
import sys
import threading
import json
from pathlib import Path
from collections import defaultdict
import shutil

import webview

# ── Core logic ──────────────────────────────────────────────────────────────


def detect_file_type(filepath: Path) -> str:
    """Detect file type using extension mapping."""
    ext = filepath.suffix.lower()

    extension_categories = {
        '.pdf': 'document',
        '.doc': 'document',
        '.docx': 'document',
        '.txt': 'document',
        '.jpg': 'image',
        '.jpeg': 'image',
        '.png': 'image',
        '.gif': 'image',
        '.zip': 'archive',
        '.rar': 'archive',
        '.py': 'code',
        '.js': 'code',
        '.html': 'code',
        '.css': 'code',
        '.mp3': 'media',
        '.mp4': 'media',
        '.avi': 'media',
        '.mov': 'media',
        '.wmv': 'media',
        '.flv': 'media',
        '.wav': 'audio',
        '.flac': 'audio',
        '.zip': 'archive',
        '.tar': 'archive',
        '.gz': 'archive',
    }

    if ext in extension_categories:
        return extension_categories[ext]
    return 'other'


# ── File operations ─────────────────────────────────────────────────────────


def scan_directory(directory: str):
    """Scan a directory and return categorized file info."""
    path = Path(directory)
    if not path.exists():
        return {'error': 'Directory does not exist'}

    categories = defaultdict(list)
    total_files = 0

    for item in sorted(path.rglob('*')):
        if item.is_file():
            file_type = detect_file_type(item)
            categories[file_type].append({
                'name': item.name,
                'path': str(item),
                'type': file_type,
            })
            total_files += 1

    return {
        'total_files': total_files,
        'categories': {k: v for k, v in sorted(categories.items())},
    }


def organize_directory(directory: str):
    """Organize files in a directory into category sub-folders."""
    path = Path(directory)
    if not path.exists():
        return {'error': 'Directory does not exist'}

    categories = defaultdict(list)
    moved = 0
    skipped = 0

    for item in sorted(path.rglob('*')):
        if item.is_file():
            file_type = detect_file_type(item)
            category_dir = path / file_type

            try:
                category_dir.mkdir(parents=True, exist_ok=True)
            except Exception:
                skipped += 1
                continue

            destination = category_dir / item.name

            # Handle name conflicts
            if destination.exists():
                base = item.stem
                ext = item.suffix
                counter = 1
                while destination.exists():
                    destination = category_dir / f"{base}_{counter}{ext}"
                    counter += 1

            try:
                shutil.move(str(item), str(destination))
                categories[file_type].append({
                    'name': item.name,
                    'destination': str(destination),
                    'type': file_type,
                })
                moved += 1
            except Exception as e:
                skipped += 1
                categories.setdefault('error', []).append({
                    'name': item.name,
                    'error': str(e),
                })

    return {
        'moved': moved,
        'skipped': skipped,
        'categories': {k: v for k, v in sorted(categories.items())},
    }


def tag_file(filepath: str, tags_input: str):
    """Add tags to a file via sidecar .filename.tags file."""
    path = Path(filepath)
    if not path.exists():
        return {'error': 'File does not exist'}

    tag_path = path.parent / f".{path.name}.tags"

    # Read existing tags
    existing_tags = []
    if tag_path.exists():
        try:
            content = tag_path.read_text(encoding='utf-8').strip()
            existing_tags = [t.strip() for t in content.split(',') if t.strip()]
        except Exception:
            existing_tags = []

    # Add new tags (avoid duplicates)
    new_tags = [t.strip() for t in tags_input.split(',') if t.strip()]
    all_tags = list(set(existing_tags + new_tags))

    tag_path.write_text(','.join(all_tags), encoding='utf-8')
    return {
        'success': True,
        'filepath': filepath,
        'tags': all_tags,
    }


# ── pywebview API bridge ──────────────────────────────────────────────────

# Default color mapping for file types
DEFAULT_COLORS = {
    'document': '#3B82CE',
    'image': '#5D8A82',
    'code': '#C9A848',
    'archive': '#878787',
    'media': '#B55A62',
    'audio': '#8B5CF6',
    'other': '#6B7080',
}


class JsApi:
    """Bridge between the HTML frontend and Python backend logic."""

    def scan_files(self, directory: str):
        """Scan directory and return results to JavaScript."""
        def callback(result):
            # Send result to JavaScript via window call
            window = webview.windows[0]
            if window:
                # Use postMessage or direct eval to call JS function
                window.eval(f"window.pywebviewApi.handleScanResult({json.dumps(result)})")

        thread = threading.Thread(target=self._scan_thread, args=(directory, callback))
        thread.daemon = True
        thread.start()

    def _scan_thread(self, directory: str, callback):
        """Scan directory in background thread."""
        try:
            result = scan_directory(directory)
            callback(result)
        except Exception as e:
            callback({'error': str(e)})

    def organize_files(self, directory: str):
        """Organize directory and return results to JavaScript."""
        def callback(result):
            # Send result to JavaScript via window call
            window = webview.windows[0]
            if window:
                window.eval(f"window.pywebviewApi.handleOrganizeResult({json.dumps(result)})")

        thread = threading.Thread(target=self._organize_thread, args=(directory, callback))
        thread.daemon = True
        thread.start()

    def _organize_thread(self, directory: str, callback):
        """Organize directory in background thread."""
        try:
            result = organize_directory(directory)
            callback(result)
        except Exception as e:
            callback({'error': str(e)})

    def tag_file(self, filepath: str, tags_input: str):
        """Tag a file and return result to JavaScript."""
        def callback(result):
            # Send result to JavaScript via window call
            window = webview.windows[0]
            if window:
                window.eval(f"window.pywebviewApi.handleTagResult({json.dumps(result)})")

        thread = threading.Thread(target=self._tag_thread, args=(filepath, tags_input, callback))
        thread.daemon = True
        thread.start()

    def _tag_thread(self, filepath: str, tags_input: str, callback):
        """Tag file in background thread."""
        try:
            result = tag_file(filepath, tags_input)
            callback(result)
        except Exception as e:
            callback({'error': str(e)})

    def browse_directory(self):
        """Open directory browser and return selected path."""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        directory = filedialog.askdirectory()
        root.destroy()
        return directory if directory else ""


# Initialize js_api instance
js_api = JsApi()


# ── Entry point ─────────────────────────────────────────────────────────────


def start_gui():
    """Start the pywebview GUI application."""
    window = webview.create_window(
        'Local File Organizer',
        'ui/index.html',
        js_api=js_api,
        width=900,
        height=600,
        resizable=True,
    )
    webview.start()


if __name__ == '__main__':
    start_gui()