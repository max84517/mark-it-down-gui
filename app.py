import json
import queue
import threading
from pathlib import Path
from tkinter import END, BOTH, DISABLED, NORMAL, RIGHT, Y
import tkinter as tk
from tkinter import filedialog, messagebox

from markitdown import MarkItDown


class MarkItDownGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MarkItDown Batch Converter")
        self.root.geometry("900x580")
        self.root.minsize(760, 480)

        self.bg = "#1b1f2a"
        self.card = "#252b3a"
        self.input_bg = "#2f3750"
        self.text_bg = "#111521"
        self.fg = "#e8ecf5"
        self.muted = "#a8b0c2"
        self.accent = "#4cc9f0"
        self.success = "#66d17a"
        self.error = "#ff6b6b"

        self.root.configure(bg=self.bg)

        self.config_path = self._get_config_path()
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.log_queue: queue.Queue[tuple[str, str]] = queue.Queue()

        self._load_config()
        self._build_ui()
        self._poll_log_queue()

    def _get_config_path(self) -> Path:
        appdata = Path.home() / "AppData" / "Local" / "MarkItDownGUI"
        appdata.mkdir(parents=True, exist_ok=True)
        return appdata / "config.json"

    def _load_config(self) -> None:
        if not self.config_path.exists():
            return

        try:
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return

        self.input_var.set(data.get("input_path", ""))
        self.output_var.set(data.get("output_path", ""))

    def _save_config(self) -> None:
        data = {
            "input_path": self.input_var.get().strip(),
            "output_path": self.output_var.get().strip(),
        }
        try:
            self.config_path.write_text(
                json.dumps(data, ensure_ascii=True, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            self._append_log(f"Config save failed: {exc}", "error")

    def _build_ui(self) -> None:
        wrapper = tk.Frame(self.root, bg=self.bg)
        wrapper.pack(fill=BOTH, expand=True, padx=20, pady=20)

        title = tk.Label(
            wrapper,
            text="MarkItDown Batch Converter",
            bg=self.bg,
            fg=self.fg,
            font=("Segoe UI", 20, "bold"),
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            wrapper,
            text="Select input/output folders and convert all files under input to Markdown.",
            bg=self.bg,
            fg=self.muted,
            font=("Segoe UI", 10),
        )
        subtitle.pack(anchor="w", pady=(4, 16))

        control_card = tk.Frame(wrapper, bg=self.card, bd=0, highlightthickness=0)
        control_card.pack(fill="x", pady=(0, 14))

        self._path_selector(
            parent=control_card,
            label_text="Input Folder",
            variable=self.input_var,
            browse_command=self._browse_input,
        )
        self._path_selector(
            parent=control_card,
            label_text="Output Folder",
            variable=self.output_var,
            browse_command=self._browse_output,
        )

        self.convert_button = tk.Button(
            control_card,
            text="Convert",
            command=self.start_convert,
            bg=self.accent,
            fg="#06101a",
            activebackground="#8ae0ff",
            activeforeground="#06101a",
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.convert_button.pack(padx=16, pady=(8, 16))

        log_title = tk.Label(
            wrapper,
            text="Conversion Log",
            bg=self.bg,
            fg=self.fg,
            font=("Segoe UI", 11, "bold"),
        )
        log_title.pack(anchor="w", pady=(2, 8))

        log_frame = tk.Frame(wrapper, bg=self.card)
        log_frame.pack(fill=BOTH, expand=True)

        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side=RIGHT, fill=Y)

        self.log_text = tk.Text(
            log_frame,
            bg=self.text_bg,
            fg=self.fg,
            insertbackground=self.fg,
            wrap="word",
            yscrollcommand=scrollbar.set,
            bd=0,
            padx=10,
            pady=10,
            font=("Consolas", 10),
        )
        self.log_text.pack(fill=BOTH, expand=True, padx=10, pady=10)
        scrollbar.config(command=self.log_text.yview)

        self._append_log("Ready. Please choose your folders.", "info")

    def _path_selector(
        self,
        parent: tk.Widget,
        label_text: str,
        variable: tk.StringVar,
        browse_command,
    ) -> None:
        row = tk.Frame(parent, bg=self.card)
        row.pack(fill="x", padx=16, pady=(16, 0))

        label = tk.Label(
            row,
            text=label_text,
            bg=self.card,
            fg=self.fg,
            font=("Segoe UI", 10, "bold"),
            width=12,
            anchor="w",
        )
        label.pack(side="left")

        entry = tk.Entry(
            row,
            textvariable=variable,
            bg=self.input_bg,
            fg=self.fg,
            insertbackground=self.fg,
            relief="flat",
            bd=0,
            font=("Segoe UI", 10),
        )
        entry.pack(side="left", fill="x", expand=True, padx=(10, 10), ipady=6)

        browse_btn = tk.Button(
            row,
            text="Browse",
            command=browse_command,
            bg="#3a4360",
            fg=self.fg,
            activebackground="#4b567a",
            activeforeground=self.fg,
            relief="flat",
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
        )
        browse_btn.pack(side="left")

    def _browse_input(self) -> None:
        folder = filedialog.askdirectory(title="Choose Input Folder")
        if folder:
            self.input_var.set(folder)
            self._save_config()

    def _browse_output(self) -> None:
        folder = filedialog.askdirectory(title="Choose Output Folder")
        if folder:
            self.output_var.set(folder)
            self._save_config()

    def _append_log(self, message: str, level: str = "info") -> None:
        color = self.fg
        if level == "success":
            color = self.success
        elif level == "error":
            color = self.error

        self.log_text.configure(state=NORMAL)
        start = self.log_text.index(END)
        self.log_text.insert(END, message + "\n")
        end = self.log_text.index(END)
        self.log_text.tag_add(level, start, end)
        self.log_text.tag_config(level, foreground=color)
        self.log_text.see(END)
        self.log_text.configure(state=DISABLED)

    def _poll_log_queue(self) -> None:
        while not self.log_queue.empty():
            message, level = self.log_queue.get()
            self._append_log(message, level)
            if message == "__DONE__":
                self.convert_button.configure(state=NORMAL)
                self._append_log("All done.", "success")
        self.root.after(100, self._poll_log_queue)

    def start_convert(self) -> None:
        input_dir = Path(self.input_var.get().strip())
        output_dir = Path(self.output_var.get().strip())

        if not input_dir.exists() or not input_dir.is_dir():
            messagebox.showerror("Invalid Input", "Please select a valid input folder.")
            return

        if not output_dir.exists() or not output_dir.is_dir():
            messagebox.showerror("Invalid Output", "Please select a valid output folder.")
            return

        if (
            output_dir == input_dir
            or output_dir in input_dir.parents
            or input_dir in output_dir.parents
        ):
            messagebox.showerror(
                "Invalid Path",
                "Output folder cannot be the same as, a parent of, or inside input folder.",
            )
            return

        self._save_config()
        self.convert_button.configure(state=DISABLED)
        self._append_log("Starting conversion...", "info")

        worker = threading.Thread(
            target=self._convert_all_files,
            args=(input_dir, output_dir),
            daemon=True,
        )
        worker.start()

    def _convert_all_files(self, input_dir: Path, output_dir: Path) -> None:
        md = MarkItDown(enable_plugins=False)
        files = [p for p in input_dir.rglob("*") if p.is_file()]

        if not files:
            self.log_queue.put(("No files found in input folder.", "error"))
            self.log_queue.put(("__DONE__", "info"))
            return

        converted = 0
        failed = 0

        self.log_queue.put((f"Found {len(files)} files.", "info"))

        for path in files:
            rel_path = path.relative_to(input_dir)
            out_path = output_dir / rel_path.with_name(rel_path.name + ".md")
            out_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                result = md.convert_local(str(path))
                markdown = getattr(result, "text_content", None)
                if markdown is None:
                    markdown = getattr(result, "markdown", "")
                out_path.write_text(markdown or "", encoding="utf-8")
                if path.exists() and path.is_file() and input_dir in path.parents:
                    path.unlink()
                converted += 1
                self.log_queue.put(
                    (
                        f"OK   {rel_path} -> {out_path.relative_to(output_dir)} (source removed)",
                        "success",
                    )
                )
            except Exception as exc:
                failed += 1
                self.log_queue.put((f"FAIL {rel_path} ({exc})", "error"))

        summary = f"Completed. Success: {converted}, Failed: {failed}, Total: {len(files)}"
        self.log_queue.put((summary, "info"))
        self.log_queue.put(("__DONE__", "info"))


def main() -> None:
    root = tk.Tk()
    app = MarkItDownGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
