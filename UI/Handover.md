# Handover

## What was built

`GGUF Radar UI` is a Tkinter desktop wrapper for the existing `gguf-radar` executable. It provides file selection and details, background scan and sanitize actions, a verdict card, raw command output, progress feedback, and persistent scan history.

The application passes file paths as separate `subprocess` arguments with `shell=False`, so paths containing spaces remain intact.

## Files

- `app.py` — desktop UI, subprocess execution, verdict parsing, and JSON history.
- `run.bat` — starts the app with `py -3`.
- `README.md` — requirements, usage, and manual acceptance checks.
- `Handover.md` — this handover.

## Branch and scope

- Project directory: `L:\gguf-radar\ui`
- Working branch: `feature/gguf-radar-ui`
- The app files live in `L:\gguf-radar\ui`; the existing gguf-radar tool files were not changed.

## Verification and acceptance

The user confirmed that the v1 app is working and accepted: the file picker, scan, sanitize, history, launcher, and paths containing spaces all work. The app invokes `L:\gguf-radar\venv\Scripts\gguf-radar.exe` directly with `shell=False`; venv activation is not required.

**v1 status: stable and accepted.**

The v1 no-ff merge commit on `main` is `51c144512403f40828f275b9c72bb7e271879bf9`. This hash was recorded on a follow-up documentation branch; no changes were committed directly to `main`.
