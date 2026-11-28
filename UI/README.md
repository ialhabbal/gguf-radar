# GGUF Radar UI

A small Windows desktop interface for the existing `gguf-radar` command-line tool. It uses Python's built-in Tkinter library and does not require a separate virtual environment or package installation.

## Requirements

- Windows
- Python 3 with Tkinter available (`py -3`)
- `gguf-radar.exe` at `L:\gguf-radar\venv\Scripts\gguf-radar.exe`

## Run

Double-click `run.bat` to start the UI with windowless `pythonw`, so a terminal does not remain behind the app. If `pythonw` is unavailable or its startup check fails, the launcher displays an error and falls back to the console.

For troubleshooting, double-click `run-debug.bat` to run `py -3 app.py` with a visible terminal, or run `py -3 app.py` from this folder.

## Use

1. Select a `.gguf` file (or choose any file through the all-files filter).
2. Click **Scan file** to scan it, or **Make clean copy (Sanitize)** and choose where to save the sanitized copy.
3. Use the **Dark**, **Light**, or **System** buttons to choose a theme. System follows the Windows app theme when its registry setting is available; otherwise it uses Dark.
4. Check the verdict, complete command output, and scan history in the main window. Select a history row to show that scan's saved details and output.
5. Click **Clear** to clear the selected file and current result.

Scans and sanitization run in a background thread. File paths are passed to `gguf-radar` as individual subprocess arguments with `shell=False`, including paths that contain spaces. Scan history is stored in `history.json` beside `app.py`; it retains up to 100 newest scans. **Remove selected** deletes one row, and **Clear History** asks for confirmation before deleting all rows.

The selected theme and most recently selected file folder are saved in `settings.json`. The file picker reopens in that folder; if it is unavailable, the app tries `L:\LLM`, then Documents.

## Manual acceptance checks

1. Double-click `run.bat`; confirm only the UI opens and no terminal remains behind it. Close the UI and confirm no terminal remains.
2. Click **Light**; confirm the Scan button is legible with white text on dark green and the other buttons have readable contrast.
3. Click **Dark**; confirm the Scan button is legible with white text on green.
4. Click **System**; confirm it follows the Windows app theme and buttons remain readable.
5. Double-click `run-debug.bat`; confirm the terminal is visible and the app works.
6. Scan a file to confirm scanning still works, including a path containing spaces.
