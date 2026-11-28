# GGUF Radar UI

A small Windows desktop interface for the existing `gguf-radar` command-line tool. It uses Python's built-in Tkinter library and does not require a separate virtual environment or package installation.

## Requirements

- Windows
- Python 3 with Tkinter available (`py -3`)
- `gguf-radar.exe` at `L:\gguf-radar\venv\Scripts\gguf-radar.exe`

## Run

Double-click `run.bat`, or run `py -3 app.py` from this folder. If the Python Launcher is missing, `run.bat` displays an error message.

## Use

1. Select a `.gguf` file (or choose any file through the all-files filter).
2. Click **Scan file** to scan it, or **Make clean copy (Sanitize)** and choose where to save the sanitized copy.
3. Check the verdict, complete command output, and scan history in the main window.
4. Click **Clear** to clear the selected file and current result.

Scans and sanitization run in a background thread. File paths are passed to `gguf-radar` as individual subprocess arguments, including paths that contain spaces. Scan history is stored in `history.json` beside `app.py`.

## Manual acceptance checks

1. Double-click `run.bat`; confirm the app opens.
2. Select `L:\LLM\gemma-4-26B-A4B-it-heretic-ara-v2-GGUF\gemma-4-26B-A4B-it-heretic-ara-v2-Q5_K_M.gguf`; confirm the file details appear and a scan reports **CLEAN**.
3. Select `H:\Work Area\LLMs\0bserverx\Muse-Glimmer-30B-Heretic-Uncensored-GGUF\Muse-Glimmer-30B-Heretic-Q4_K_M.gguf`; confirm it scans without truncating the path at `H:\Work`.
4. Sanitize a small test file; confirm the chosen clean copy is created.
5. Confirm `history.json` is created and lists scan verdicts with timestamps.
