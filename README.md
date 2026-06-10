# MarkItDown GUI

A simple dark-mode Tkinter app that batch-converts files in an input folder to Markdown using [MarkItDown](https://github.com/microsoft/markitdown).

## Features

- Pick **Input Folder** and **Output Folder**
- Click **Convert** to convert all files recursively
- Each converted result is shown in the log panel
- Output preserves folder structure and writes files as `original_name.ext.md`

## Requirements

- Python 3.10 - 3.13
- Poetry 1.8+

## Setup

```bash
poetry install
```

## Run

```bash
poetry run python app.py
```

## Notes

- The app attempts to convert every file under input folder.
- Files not supported by MarkItDown will show `FAIL` in the log.
- This project installs common format extras (pdf/docx/pptx/xlsx/xls/audio-transcription) instead of `markitdown[all]` to avoid Python 3.14+ dependency conflicts.
- The selected input/output paths are saved in `%LOCALAPPDATA%\\MarkItDownGUI\\config.json` and auto-loaded next time.
