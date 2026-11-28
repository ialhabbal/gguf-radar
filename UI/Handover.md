# Handover

## What changed in v2

The v2 improvements extend the accepted Tkinter v1 app with:

- Dark, Light, and System themes. System reads the Windows `AppsUseLightTheme` registry value and falls back to Dark. The selected theme persists in `settings.json`.
- Persistent scan history with file path, name, size, verdict, timestamp, a raw-output preview, and full raw output. History is newest-first and capped at 100 entries; existing v1 history is migrated when loaded. Selecting an entry restores its details and output. Individual and confirmed bulk removal are available.
- A remembered last-used folder in `settings.json`. The file picker starts there, falling back to `L:\LLM` or Documents if it no longer exists.

The original scan, sanitize, verdict colors, and spaced-path support are retained. In development, the app calls `L:\gguf-radar\venv\Scripts\gguf-radar.exe` directly with `shell=False`; the packaged app invokes `gguf_radar.cli.main` in-process.

The windowless `run.bat` starts `pythonw app.py` and checks Python/Tk availability first. If that check or launcher fails, it reports the issue and falls back to the visible console. `run-debug.bat` always launches with `py -3 app.py` and pauses for debugging. Button colors are applied by the shared `apply_theme()` method; Scan uses white text on a high-contrast dark green in both effective themes.

## Files

- `app.py` — UI, themes, persisted settings/history, and scan/sanitize execution.
- `settings.json` — default theme and last-folder settings.
- `history.json` — persisted scan entries; existing v1 entries are migrated on startup.
- `run.bat` — windowless launcher with a visible fallback.
- `run-debug.bat` — explicit console launcher for troubleshooting.
- `assets/logo.png` — app header and window icon image.
- `build-exe.bat` and `gguf-radar-ui.spec` — standalone executable build.
- `README.md` — requirements, usage, and v2 acceptance checks.
- `Handover.md` — this handover.

## Branch and scope

- Project directory: `L:\gguf-radar\ui`
- V2 branch: `feature/gguf-radar-ui-v2-improvements`
- Base branch: `feature/gguf-radar-ui`
- Exe branch: `feature/gguf-radar-ui-exe` (based on `main`; awaiting integration).
- No files outside `ui/` were changed.

## Verification and acceptance

V1 was stable and accepted before this work. V1's no-ff merge commit is `51c144512403f40828f275b9c72bb7e271879bf9`.

**v1 status: stable and accepted.**

The v1 no-ff merge commit on `main` is `51c144512403f40828f275b9c72bb7e271879bf9`. This hash was recorded on a follow-up documentation branch; no changes were committed directly to `main`.

`python -m py_compile app.py` passed. The six manual acceptance checks in the README have not been run as part of this commit; run them before treating the v2 UI as manually verified.
7a12ba9 (Add GGUF Radar UI v2 - theme, saved history, last folder, no-terminal, readable Scan button)
**V2 status: committed and merged.**

- V2 feature commit: `7a12ba90f5836aa117b0eaa117b8125d55c17b61`
- V2 no-ff integration merge on `main`: `a108d2d123794c9835ac2af1a1db65bc2d02b941`

These v2 hashes are recorded on the follow-up documentation branch `docs/record-gguf-radar-ui-v2-merge`; no changes were committed directly to `main`.

`python -m py_compile app.py` passed before the v2 commit. The README's v2 manual checks are separate from the EXE acceptance checks below.

## Standalone executable (Option B)

- Build command: run `build-exe.bat`; PyInstaller 6.22.3 builds a single-file, windowed EXE using the venv and bundles `gguf_radar`, the rules, assets, and Tcl/Tk runtime DLLs.
- Executable: `GGUF-Radar-UI.exe`; output path: `UI/dist/GGUF-Radar-UI.exe` (`L:\gguf-radar\ui\dist\GGUF-Radar-UI.exe`); size: 25,935,984 bytes (24.73 MiB).
- Bundled scanner adapter: `RadarApp._run_bundled_command` calls `gguf_radar.cli.main`; adapter tests returned `CLEAN` for both requested GGUF paths, including the path containing spaces.
- User-reported manual acceptance on 2026-11-28: all six tests passed:
  1. The EXE opened from `C:\Temp\Test-GGUF-UI-Final` with only the UI visible and no terminal; the logo appeared.
  2. Light theme worked and the Scan button remained readable.
  3. Dark theme worked.
  4. File selection and Scan worked through the GUI.
  5. The gemma GGUF scan showed `CLEAN` in the UI.
  6. `settings.json` and `history.json` were created beside the EXE, not in `_MEIPASS`.
- The logo is shown in both the header and title bar.
- Persistence paths were also verified in a frozen-mode test: assets resolve under `_MEIPASS`, while settings and history are written beside the executable.
- Missing-logo fallback: verified that a missing logo returns to text-only title rendering without crashing.
- System-theme switching was not part of the six user-reported manual checks.
