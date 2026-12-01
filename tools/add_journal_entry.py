#!/usr/bin/env python3
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parent.parent
ENTRIES_DIR = ROOT / "journal" / "content"
BUILD_SCRIPT = ROOT / "tools" / "build_journal.py"


def slugify(text):
    slug = text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def yaml_string(value):
    return json.dumps(value, ensure_ascii=False)


class JournalEntryCreator:
    def __init__(self, root):
        self.root = root
        root.title("Add Journal Entry")
        root.geometry("760x800")
        root.minsize(620, 640)

        style = ttk.Style(root)
        style.configure("TButton", padding=8)

        main = ttk.Frame(root, padding=18)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(3, weight=1)

        self.title_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.summary_var = tk.StringVar()
        self.draft_var = tk.BooleanVar(value=False)

        fields = ttk.Frame(main)
        fields.grid(row=0, column=0, sticky="nsew")
        fields.columnconfigure(1, weight=1)

        for row, (label, variable) in enumerate(
            (
                ("Title", self.title_var),
                ("Date (YYYY-MM-DD)", self.date_var),
                ("Summary", self.summary_var),
            )
        ):
            ttk.Label(fields, text=label).grid(row=row, column=0, sticky="w", pady=6)
            ttk.Entry(fields, textvariable=variable).grid(
                row=row, column=1, sticky="ew", padx=(12, 0), pady=6
            )

        ttk.Label(main, text="Journal entry (Markdown)").grid(
            row=1, column=0, sticky="w", pady=(16, 6)
        )
        ttk.Label(
            main,
            text="Markdown works here: paragraphs, headings, links, images, lists, and code.",
            foreground="#666",
        ).grid(row=2, column=0, sticky="w", pady=(0, 8))

        self.body_text = tk.Text(main, height=18, wrap="word", undo=True)
        self.body_text.grid(row=3, column=0, sticky="nsew")

        ttk.Checkbutton(
            main,
            text="Draft (do not publish yet)",
            variable=self.draft_var,
        ).grid(row=4, column=0, sticky="w", pady=(12, 0))

        actions = ttk.Frame(main)
        actions.grid(row=5, column=0, sticky="ew", pady=(16, 0))
        actions.columnconfigure(1, weight=1)
        ttk.Button(
            actions,
            text="Rebuild journal locally",
            command=self.rebuild_journal,
        ).grid(row=0, column=0, sticky="w")
        ttk.Button(actions, text="Create journal entry", command=self.create_entry).grid(
            row=0, column=1, sticky="e"
        )

    def rebuild_journal(self):
        try:
            result = subprocess.run(
                [sys.executable, str(BUILD_SCRIPT)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as error:
            details = error.stderr or error.stdout or str(error)
            messagebox.showerror("Journal rebuild failed", details)
            return

        messagebox.showinfo(
            "Journal rebuilt",
            result.stdout.strip() or "The local journal pages and RSS feed were rebuilt.",
        )

    def create_entry(self):
        title = self.title_var.get().strip()
        date_text = self.date_var.get().strip()
        summary = self.summary_var.get().strip()
        body = self.body_text.get("1.0", "end").strip()

        if not title:
            messagebox.showerror("Missing title", "Enter a title.")
            return
        if not summary:
            messagebox.showerror("Missing summary", "Enter a short summary.")
            return
        if not body:
            messagebox.showerror("Missing entry", "Write the journal entry.")
            return
        try:
            date.fromisoformat(date_text)
        except ValueError:
            messagebox.showerror("Invalid date", "Enter a valid date in YYYY-MM-DD format.")
            return

        slug = slugify(title)
        if not slug:
            messagebox.showerror("Invalid title", "The title does not produce a usable filename.")
            return

        destination = ENTRIES_DIR / f"{date_text}-{slug}.md"
        if destination.exists():
            messagebox.showerror(
                "Entry already exists",
                f"An entry with this date and title already exists:\n{destination.name}",
            )
            return

        metadata = (
            "---\n"
            f"title: {yaml_string(title)}\n"
            f"date: {date_text}\n"
            f"summary: {yaml_string(summary)}\n"
            f"draft: {str(self.draft_var.get()).lower()}\n"
            f"slug: {yaml_string(slug)}\n"
            "---\n\n"
            f"{body}\n"
        )
        ENTRIES_DIR.mkdir(parents=True, exist_ok=True)
        destination.write_text(metadata, encoding="utf-8")

        try:
            result = subprocess.run(
                [sys.executable, str(BUILD_SCRIPT)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as error:
            details = error.stderr or error.stdout or str(error)
            messagebox.showerror(
                "Journal build failed",
                f"The Markdown file was saved, but the journal could not be rebuilt.\n\n{details}",
            )
            return

        messagebox.showinfo(
            "Journal entry created",
            f"Created {destination.relative_to(ROOT).as_posix()}.\n\n"
            f"{result.stdout.strip() or 'Journal and RSS feed rebuilt.'}",
        )
        self.title_var.set("")
        self.summary_var.set("")
        self.body_text.delete("1.0", "end")
        self.date_var.set(date.today().isoformat())
        self.draft_var.set(False)
        self.body_text.focus_set()


def main():
    root = tk.Tk()
    JournalEntryCreator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
