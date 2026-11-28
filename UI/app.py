import json
import os
import queue
import re
import subprocess
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk


APP_TITLE = "GGUF Radar UI"
RADAR_EXE = r"L:\gguf-radar\venv\Scripts\gguf-radar.exe"
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")

BACKGROUND = "#171b22"
PANEL = "#222832"
TEXT = "#f1f3f5"
MUTED = "#aab2bf"
ACCENT = "#4c8bf5"
VERDICT_COLORS = {
    "CLEAN": "#2e9d62",
    "SUSPICIOUS": "#c28b22",
    "MALICIOUS": "#c74646",
    "ERROR": "#626b78",
    "SANITIZE COMPLETE": "#2e9d62",
    "READY": "#626b78",
}


class RadarApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("900x600")
        self.root.minsize(760, 500)
        self.root.configure(bg=BACKGROUND)

        self.selected_file = None
        self.busy = False
        self.result_queue = queue.Queue()
        self.history = self._load_history()

        self._configure_styles()
        self._build_ui()
        self._refresh_history()

    def _configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Radar.Horizontal.TProgressbar",
            troughcolor=PANEL,
            background=ACCENT,
            bordercolor=PANEL,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
        )

    def _build_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(4, weight=1)

        file_panel = tk.Frame(self.root, bg=PANEL, padx=14, pady=12)
        file_panel.grid(row=0, column=0, sticky="ew", padx=14, pady=(14, 8))
        file_panel.columnconfigure(1, weight=1)

        self.select_button = tk.Button(
            file_panel,
            text="Select GGUF file...",
            command=self._select_file,
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT,
            fg="white",
            activebackground="#3976d5",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=8,
        )
        self.select_button.grid(row=0, column=0, rowspan=2, sticky="ns", padx=(0, 14))

        self.file_name_label = tk.Label(
            file_panel,
            text="No file selected",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        )
        self.file_name_label.grid(row=0, column=1, sticky="ew")
        self.file_details_label = tk.Label(
            file_panel,
            text="Choose a GGUF file to scan.",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 10),
            anchor="w",
            justify="left",
            wraplength=680,
        )
        self.file_details_label.grid(row=1, column=1, sticky="ew", pady=(3, 0))

        actions = tk.Frame(self.root, bg=BACKGROUND)
        actions.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))
        self.scan_button = tk.Button(
            actions,
            text="Scan file",
            command=self._scan_file,
            font=("Segoe UI", 12, "bold"),
            bg="#2e9d62",
            fg="white",
            activebackground="#25804f",
            activeforeground="white",
            relief="flat",
            padx=22,
            pady=9,
            state="disabled",
        )
        self.scan_button.pack(side="left")
        self.sanitize_button = tk.Button(
            actions,
            text="Make clean copy (Sanitize)",
            command=self._sanitize_file,
            font=("Segoe UI", 11, "bold"),
            bg="#384252",
            fg=TEXT,
            activebackground="#465367",
            activeforeground=TEXT,
            relief="flat",
            padx=16,
            pady=9,
            state="disabled",
        )
        self.sanitize_button.pack(side="left", padx=(8, 0))
        self.clear_button = tk.Button(
            actions,
            text="Clear",
            command=self._clear,
            font=("Segoe UI", 11),
            bg="#384252",
            fg=TEXT,
            activebackground="#465367",
            activeforeground=TEXT,
            relief="flat",
            padx=16,
            pady=9,
        )
        self.clear_button.pack(side="right")

        status_row = tk.Frame(self.root, bg=BACKGROUND)
        status_row.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 7))
        status_row.columnconfigure(1, weight=1)
        self.status_label = tk.Label(
            status_row, text="Ready", bg=BACKGROUND, fg=MUTED, font=("Segoe UI", 10)
        )
        self.status_label.grid(row=0, column=0, sticky="w")
        self.progress = ttk.Progressbar(
            status_row,
            mode="indeterminate",
            style="Radar.Horizontal.TProgressbar",
            length=220,
        )
        self.progress.grid(row=0, column=2, sticky="e")

        self.result_card = tk.Label(
            self.root,
            text="READY",
            bg=VERDICT_COLORS["READY"],
            fg="white",
            font=("Segoe UI", 17, "bold"),
            padx=14,
            pady=8,
            anchor="w",
        )
        self.result_card.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 8))

        content = tk.PanedWindow(
            self.root,
            orient=tk.HORIZONTAL,
            sashwidth=5,
            bg=BACKGROUND,
            bd=0,
            relief="flat",
        )
        content.grid(row=4, column=0, sticky="nsew", padx=14, pady=(0, 14))

        output_panel = tk.Frame(content, bg=PANEL)
        output_panel.rowconfigure(1, weight=1)
        output_panel.columnconfigure(0, weight=1)
        tk.Label(
            output_panel,
            text="Raw output",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=10,
            pady=7,
        ).grid(row=0, column=0, sticky="ew")
        output_body = tk.Frame(output_panel, bg=PANEL)
        output_body.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        output_body.rowconfigure(0, weight=1)
        output_body.columnconfigure(0, weight=1)
        self.output_text = tk.Text(
            output_body,
            wrap="word",
            state="disabled",
            bg="#11151b",
            fg=TEXT,
            insertbackground=TEXT,
            selectbackground="#365d93",
            relief="flat",
            font=("Consolas", 10),
            padx=8,
            pady=8,
        )
        self.output_text.grid(row=0, column=0, sticky="nsew")
        output_scrollbar = ttk.Scrollbar(
            output_body, orient="vertical", command=self.output_text.yview
        )
        output_scrollbar.grid(row=0, column=1, sticky="ns")
        self.output_text.configure(yscrollcommand=output_scrollbar.set)
        content.add(output_panel, minsize=400, stretch="always")

        history_panel = tk.Frame(content, bg=PANEL, width=260)
        history_panel.rowconfigure(1, weight=1)
        history_panel.columnconfigure(0, weight=1)
        tk.Label(
            history_panel,
            text="Scan history",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=10,
            pady=7,
        ).grid(row=0, column=0, sticky="ew")
        history_body = tk.Frame(history_panel, bg=PANEL)
        history_body.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        history_body.rowconfigure(0, weight=1)
        history_body.columnconfigure(0, weight=1)
        self.history_list = tk.Listbox(
            history_body,
            bg="#11151b",
            fg=TEXT,
            selectbackground="#365d93",
            relief="flat",
            font=("Segoe UI", 9),
            activestyle="none",
        )
        self.history_list.grid(row=0, column=0, sticky="nsew")
        history_scrollbar = ttk.Scrollbar(
            history_body, orient="vertical", command=self.history_list.yview
        )
        history_scrollbar.grid(row=0, column=1, sticky="ns")
        self.history_list.configure(yscrollcommand=history_scrollbar.set)
        content.add(history_panel, minsize=200, width=260)

    def _select_file(self):
        selected = filedialog.askopenfilename(
            parent=self.root,
            title="Select GGUF file",
            filetypes=[("GGUF files", "*.gguf"), ("All files", "*.*")],
        )
        if not selected:
            return

        self.selected_file = selected
        name = os.path.basename(selected)
        try:
            size_gb = os.path.getsize(selected) / (1024 ** 3)
            details = "{}\n{:.2f} GB".format(selected, size_gb)
        except OSError as exc:
            details = "{}\nUnable to read file size: {}".format(selected, exc)
        self.file_name_label.configure(text=name)
        self.file_details_label.configure(text=details)
        self.scan_button.configure(state="normal")
        self.sanitize_button.configure(state="normal")
        self._set_output("")
        self._set_result("READY")
        self.status_label.configure(text="Ready")

    def _scan_file(self):
        if not self.selected_file:
            return
        self._start_command("scan", [RADAR_EXE, "scan", self.selected_file])

    def _sanitize_file(self):
        if not self.selected_file:
            return
        original_name = os.path.basename(self.selected_file)
        stem, extension = os.path.splitext(original_name)
        default_name = stem + "-clean" + (extension or ".gguf")
        output_file = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save sanitized GGUF file",
            initialfile=default_name,
            defaultextension=".gguf",
            filetypes=[("GGUF files", "*.gguf"), ("All files", "*.*")],
        )
        if not output_file:
            return
        self._start_command(
            "sanitize",
            [RADAR_EXE, "sanitize", self.selected_file, "-o", output_file],
        )

    def _start_command(self, operation, command):
        if self.busy:
            return
        self.busy = True
        self._set_controls_enabled(False)
        self.status_label.configure(text="Scanning... please wait")
        self._set_result("READY")
        self.progress.start(12)

        worker = threading.Thread(
            target=self._run_command, args=(operation, command), daemon=True
        )
        worker.start()
        self.root.after(100, self._check_command_result)

    def _run_command(self, operation, command):
        try:
            completed = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                shell=False,
                check=False,
            )
            output = completed.stdout
            if completed.stderr:
                if output and not output.endswith("\n"):
                    output += "\n"
                output += completed.stderr
            self.result_queue.put((operation, completed.returncode, output, None))
        except FileNotFoundError:
            error = "gguf-radar not found at {}".format(RADAR_EXE)
            self.result_queue.put((operation, None, error, error))
        except OSError as exc:
            error = "Unable to run gguf-radar: {}".format(exc)
            self.result_queue.put((operation, None, error, error))

    def _check_command_result(self):
        try:
            operation, returncode, output, error = self.result_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self._check_command_result)
            return

        self.progress.stop()
        self.busy = False
        self._set_controls_enabled(True)
        self._set_output(output)
        if error or returncode != 0:
            verdict = "ERROR"
        elif operation == "sanitize":
            verdict = self._parse_verdict(output) or "SANITIZE COMPLETE"
        else:
            verdict = self._parse_verdict(output) or "ERROR"
        self._set_result(verdict)
        self.status_label.configure(text="Done")

        if operation == "scan":
            self._add_history(verdict)

    @staticmethod
    def _parse_verdict(output):
        match = re.search(r"\[(CLEAN|SUSPICIOUS|MALICIOUS|ERROR)\]", output, re.IGNORECASE)
        return match.group(1).upper() if match else None

    def _set_controls_enabled(self, enabled):
        if enabled:
            self.select_button.configure(state="normal")
            self.clear_button.configure(state="normal")
            file_state = "normal" if self.selected_file else "disabled"
            self.scan_button.configure(state=file_state)
            self.sanitize_button.configure(state=file_state)
        else:
            self.select_button.configure(state="disabled")
            self.scan_button.configure(state="disabled")
            self.sanitize_button.configure(state="disabled")
            self.clear_button.configure(state="disabled")

    def _set_result(self, verdict):
        self.result_card.configure(
            text=verdict,
            bg=VERDICT_COLORS.get(verdict, VERDICT_COLORS["ERROR"]),
        )

    def _set_output(self, output):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        if output:
            self.output_text.insert("1.0", output)
        self.output_text.configure(state="disabled")

    def _clear(self):
        if self.busy:
            return
        self.selected_file = None
        self.file_name_label.configure(text="No file selected")
        self.file_details_label.configure(text="Choose a GGUF file to scan.")
        self.scan_button.configure(state="disabled")
        self.sanitize_button.configure(state="disabled")
        self._set_result("READY")
        self._set_output("")
        self.status_label.configure(text="Ready")

    def _load_history(self):
        if not os.path.exists(HISTORY_FILE):
            return []
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as history_file:
                data = json.load(history_file)
        except (OSError, json.JSONDecodeError) as exc:
            messagebox.showerror(
                "History could not be loaded",
                "Unable to read {}:\n{}".format(HISTORY_FILE, exc),
            )
            return []
        if not isinstance(data, list):
            messagebox.showerror(
                "History could not be loaded",
                "The history file does not contain a valid list.",
            )
            return []
        return [
            item
            for item in data
            if isinstance(item, dict)
            and all(key in item for key in ("file", "verdict", "time"))
        ]

    def _add_history(self, verdict):
        self.history.insert(
            0,
            {
                "file": os.path.basename(self.selected_file),
                "verdict": verdict,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            },
        )
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as history_file:
                json.dump(self.history, history_file, indent=2, ensure_ascii=False)
                history_file.write("\n")
        except OSError as exc:
            messagebox.showerror(
                "History could not be saved",
                "Unable to write {}:\n{}".format(HISTORY_FILE, exc),
            )
        self._refresh_history()

    def _refresh_history(self):
        self.history_list.delete(0, "end")
        for item in self.history:
            self.history_list.insert(
                "end",
                "{} | {} | {}".format(item["file"], item["verdict"], item["time"]),
            )


def main():
    root = tk.Tk()
    RadarApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
