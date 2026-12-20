# Local File Organizer & Tagger

A lightweight Python CLI tool that scans directories, categorizes files by content type, supports custom tags, and provides a searchable index.

## What it does

Scans a target directory, infers file types using magic bytes/heuristics, suggests categories, lets users tag/move files, and provides search/filter capabilities across the indexed files.

## Tech Stack

- Python 3.11+
- `mimetypes` for content type detection
- `magic` (libmagic) for file type detection from binary signatures
- `pathlib` for path manipulation
- `collections` for data structures
- Standard library only — no external runtime dependencies

## Local Setup

```bash
# Clone the repo
git clone <repo-url>

# Enter the project directory
cd local-file-organizer

# Install dependencies (if any are added later)
pip install -r requirements.txt
```

## Usage

```bash
# Scan a directory and index files
python src/organizer.py scan /path/to/downloads

# Tag a specific file
python src/organizer.py tag /path/to/file.pdf "docs,important"

# Search indexed files
python src/organizer.py search "pdf"

# List all indexed files
python src/organizer.py list
```

## Real Output

```bash
$ python src/organizer.py scan ~/Downloads
Scanning /home/user/Downloads...
Found 42 files.
  .pdf  : 8 files
  .jpg  : 12 files
  .zip  : 3 files
  ... (and 19 more)

$ python src/organizer.py tag ~/Downloads/report.pdf "docs,work"
Tagged /home/user/Downloads/report.pdf as: docs, work

$ python src/organizer.py search "type:pdf"
Matching files:
  ~/Downloads/report.pdf
  ~/Downloads/notes.pdf
  ~/Downloads/project proposal.pdf
```

## License

MIT