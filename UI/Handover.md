# Handover

## What changed in v2

The v2 improvements extend the accepted Tkinter v1 app with:

- Dark, Light, and System themes. System reads the Windows `AppsUseLightTheme` registry value and falls back to Dark. The selected theme persists in `settings.json`.
- Persistent scan history with file path, name, size, verdict, timestamp, a raw-output preview, and full raw output. History is newest-first and capped at 100 entries; existing v1 history is migrated when loaded. Selecting an entry restores its details and output. Individual and confirmed bulk removal are available.
- A remembered last-used folder in `settings.json`. The file picker starts there, falling back to `L:\LLM` or Documents if it no longer exists.

The original scan, sanitize, verdict colors, and spaced-path support are retained. The app calls `L:\gguf-radar\venv\Scripts\gguf-radar.exe` directly with `shell=False`; venv activation is not required.

The windowless `run.bat` starts `pythonw app.py` and checks Python/Tk availability first. If that check or launcher fails, it reports the issue and falls back to the visible console. `run-debug.bat` always launches with `py -3 app.py` and pauses for debugging. Button colors are applied by the shared `apply_theme()` method; Scan uses white text on a high-contrast dark green in both effective themes.

## Files

- `app.py` — UI, themes, persisted settings/history, and scan/sanitize execution.
- `settings.json` — default theme and last-folder settings.
- `history.json` — persisted scan entries; existing v1 entries are migrated on startup.
- `run.bat` — windowless launcher with a visible fallback.
- `run-debug.bat` — explicit console launcher for troubleshooting.
- `README.md` — requirements, usage, and v2 acceptance checks.
- `Handover.md` — this handover.

## Branch and scope

- Project directory: `L:\gguf-radar\ui`
- V2 branch: `feature/gguf-radar-ui-v2-improvements`
- Base branch: `feature/gguf-radar-ui`
- No files outside `ui/` were changed.

## Verification and acceptance

V1 was stable and accepted before this work. V1's no-ff merge commit is `51c144512403f40828f275b9c72bb7e271879bf9`.

HEAD
**v1 status: stable and accepted.**

The v1 no-ff merge commit on `main` is `51c144512403f40828f275b9c72bb7e271879bf9`. This hash was recorded on a follow-up documentation branch; no changes were committed directly to `main`.

`python -m py_compile app.py` passed. The six manual acceptance checks in the README have not been run as part of this commit; run them before treating the v2 UI as manually verified.
7a12ba9 (Add GGUF Radar UI v2 - theme, saved history, last folder, no-terminal, readable Scan button)
