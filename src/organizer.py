#!/usr/bin/env python3
"""Local File Organizer & Tagger - CLI tool to scan, tag, search, and organize files."""

import sys
import os
import shutil
from pathlib import Path
from collections import defaultdict


def detect_file_type(filepath: Path) -> str:
    """Detect file type using extension and content heuristics."""
    ext = filepath.suffix.lower()

    # Map extensions to categories
    extension_categories = {
        # Documents
        '.pdf': 'document',
        '.doc': 'document',
        '.docx': 'document',
        '.txt': 'document',
        '.rtf': 'document',
        '.odt': 'document',

        # Images
        '.jpg': 'image',
        '.jpeg': 'image',
        '.png': 'image',
        '.gif': 'image',
        '.bmp': 'image',
        '.tiff': 'image',
        '.svg': 'image',
        '.webp': 'image',

        # Archives
        '.zip': 'archive',
        '.rar': 'archive',
        '.tar': 'archive',
        '.gz': 'archive',
        '.bz2': 'archive',
        '.7z': 'archive',

        # Code
        '.py': 'code',
        '.js': 'code',
        '.ts': 'code',
        '.html': 'code',
        '.css': 'code',
        '.json': 'code',
        '.yaml': 'code',
        '.yml': 'code',
        '.sh': 'code',
        '.bat': 'code',

        # Media
        '.mp3': 'media',
        '.mp4': 'media',
        '.wav': 'media',
        '.avi': 'media',
        '.mov': 'media',
        '.mkv': 'media',

        # Others
    }

    if ext in extension_categories:
        return extension_categories[ext]

    # Default category for unknown extensions
    return 'other'


def scan_directory(directory: Path) -> dict:
    """Scan a directory and return file categorization."""
    if not directory.exists():
        print(f"Error: Directory '{directory}' does not exist.")
        return {}

    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory.")
        return {}

    categories = defaultdict(list)
    total_files = 0

    for item in sorted(directory.rglob('*')):
        if item.is_file():
            file_type = detect_file_type(item)
            categories[file_type].append(str(item))
            total_files += 1

    return {
        'total_files': total_files,
        'categories': {k: v for k, v in sorted(categories.items())}
    }


def tag_file(filepath: Path, tags: str) -> bool:
    """Tag a file with the given tags."""
    try:
        # Create or update a tag file alongside the original
        tag_path = filepath.parent / f".{filepath.name}.tags"

        # Read existing tags if present
        existing_tags = []
        if tag_path.exists():
            try:
                content = tag_path.read_text(encoding='utf-8').strip()
                existing_tags = [t.strip() for t in content.split(',') if t.strip()]
            except Exception:
                existing_tags = []

        # Add new tags (avoid duplicates)
        new_tags = [t.strip() for t in tags.split(',') if t.strip()]
        all_tags = list(set(existing_tags + new_tags))

        # Write tags file
        tag_path.write_text(','.join(all_tags), encoding='utf-8')
        print(f"Tagged {filepath.name} as: {','.join(all_tags)}")
        return True

    except Exception as e:
        print(f"Error tagging {filepath}: {e}")
        return False


def organize_directory(directory: Path) -> dict:
    """Organize files in directory into category sub-folders."""
    if not directory.exists():
        print(f"Error: Directory '{directory}' does not exist.")
        return {}

    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory.")
        return {}

    categories = defaultdict(list)
    moved = 0
    skipped = 0

    for item in sorted(directory.rglob('*')):
        if item.is_file():
            file_type = detect_file_type(item)
            category_dir = directory / file_type

            # Create category sub-folder if it doesn't exist
            try:
                category_dir.mkdir(exist_ok=True)
            except Exception as e:
                print(f"Error creating {category_dir}: {e}")
                skipped += 1
                continue

            # Move file into category folder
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
                categories[file_type].append(str(destination))
                moved += 1
                print(f"Moved: {item.name} to {file_type}/")
            except Exception as e:
                print(f"Error moving {item.name}: {e}")
                skipped += 1

    return {
        'total_files': moved + skipped,
        'moved': moved,
        'skipped': skipped,
        'categories': {k: v for k, v in sorted(categories.items())}
    }


def main():
    """Main entry point for the CLI."""
    if len(sys.argv) < 2:
        print("Usage: python organizer.py <command> [args]")
        print("\nCommands:")
        print("  scan <directory>   - Scan directory and index files")
        print("  organize <directory> - Organize files into category folders")
        print("  tag <file> <tags>   - Tag a file with comma-separated tags")
        print("  search <term>       - Search indexed files")
        print("  list                - List all indexed files")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == 'scan':
        if len(sys.argv) < 3:
            print("Error: Please specify a directory to scan.")
            sys.exit(1)
        directory = Path(sys.argv[2])
        result = scan_directory(directory)
        if result:
            print(f"Scanned {result['total_files']} files:")
            for file_type, files in result['categories'].items():
                print(f"  .{file_type}: {len(files)} files")
                for f in files[:5]:  # Show first 5 per type
                    print(f"    - {f}")
                if len(files) > 5:
                    print(f"    ... and {len(files) - 5} more")

    elif command == 'organize':
        if len(sys.argv) < 3:
            print("Error: Please specify a directory to organize.")
            print("Usage: python organizer.py organize <directory>")
            sys.exit(1)
        directory = Path(sys.argv[2])
        result = organize_directory(directory)
        if result:
            print(f"\nOrganized {result['moved']} files into category folders:")
            for file_type, files in result['categories'].items():
                print(f"  .{file_type}: {len(files)} files")
            if result['skipped'] > 0:
                print(f"\nSkipped {result['skipped']} files due to errors.")

    elif command == 'tag':
        if len(sys.argv) < 4:
            print("Error: Please specify a file and tags.")
            print("Usage: python organizer.py tag <filepath> <tags>")
            sys.exit(1)
        filepath = Path(sys.argv[2])
        tags = sys.argv[3]
        if filepath.exists():
            tag_file(filepath, tags)
        else:
            print(f"Error: File '{filepath}' does not exist.")

    elif command == 'search':
        if len(sys.argv) < 3:
            print("Error: Please specify a search term.")
            sys.exit(1)
        search_term = sys.argv[2]
        # For search, we'd need previously scanned data
        print(f"Search for '{search_term}' - scan a directory first using 'scan' command")

    elif command == 'list':
        print("Listing functionality - scan a directory first")

    else:
        print(f"Unknown command: {command}")
        print("Usage: python organizer.py <command> [args]")


if __name__ == '__main__':
    main()