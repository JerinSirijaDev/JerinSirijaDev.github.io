#!/usr/bin/env python3
from pathlib import Path
import json
import re
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk

ROOT = Path(__file__).resolve().parent.parent
PROJECTS_DIR = ROOT / "projects" / "content"
BUILD_SCRIPT = ROOT / "tools" / "build_projects.py"


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def yaml_string(value):
    return json.dumps(value, ensure_ascii=False)


class ProjectCreator:
    def __init__(self, root):
        self.root = root
        root.title("Add or Remove Project")
        root.geometry("720x680")
        root.minsize(620, 560)

        style = ttk.Style(root)
        style.configure("TButton", padding=8)

        main = ttk.Frame(root, padding=18)
        main.pack(fill="both", expand=True)
        main.columnconfigure(1, weight=1)

        self.title_var = tk.StringVar()
        self.terminal_var = tk.StringVar()
        self.repo_url_var = tk.StringVar()
        self.order_var = tk.StringVar(value="0")
        self.draft_var = tk.BooleanVar(value=False)

        fields = (
            ("Title", self.title_var),
            ("Terminal title", self.terminal_var),
            ("GitHub URL (optional)", self.repo_url_var),
        )
        for row, (label, variable) in enumerate(fields):
            ttk.Label(main, text=label).grid(row=row, column=0, sticky="w", pady=6)
            ttk.Entry(main, textvariable=variable).grid(
                row=row, column=1, sticky="ew", padx=(12, 0), pady=6
            )

        ttk.Label(main, text="Buttons").grid(row=4, column=0, sticky="nw", pady=6)
        self.action_frame = ttk.Frame(main)
        self.action_frame.grid(row=4, column=1, sticky="ew", padx=(12, 0), pady=6)
        self.action_frame.columnconfigure(0, weight=1)
        self.action_frame.columnconfigure(1, weight=2)
        self.action_rows = []
        self.add_action_row("Play now", "")

        ttk.Button(main, text="Add another button", command=lambda: self.add_action_row("", "")).grid(
            row=5, column=1, sticky="w", padx=(12, 0), pady=(0, 6)
        )

        ttk.Label(main, text="Order").grid(row=6, column=0, sticky="w", pady=6)
        ttk.Spinbox(main, from_=0, to=9999, textvariable=self.order_var).grid(
            row=6, column=1, sticky="w", padx=(12, 0), pady=6
        )
        ttk.Checkbutton(
            main,
            text="Draft (do not publish)",
            variable=self.draft_var,
        ).grid(row=7, column=0, columnspan=2, sticky="w", pady=(12, 0))

        ttk.Label(main, text="Description").grid(row=8, column=0, sticky="nw", pady=(14, 6))
        self.description_text = tk.Text(main, height=8, wrap="word", undo=True)
        self.description_text.grid(row=8, column=1, sticky="nsew", padx=(12, 0), pady=(14, 6))
        main.rowconfigure(8, weight=1)

        delete_frame = ttk.LabelFrame(main, text="Delete existing project", padding=10)
        delete_frame.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        delete_frame.columnconfigure(0, weight=1)
        self.project_var = tk.StringVar()
        self.project_menu = ttk.Combobox(delete_frame, textvariable=self.project_var, state="readonly")
        self.project_menu.grid(row=0, column=0, sticky="ew")
        ttk.Button(delete_frame, text="Delete", command=self.delete_project).grid(
            row=0, column=1, padx=(10, 0)
        )

        actions = ttk.Frame(main)
        actions.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        actions.columnconfigure(1, weight=1)
        ttk.Button(actions, text="Rebuild projects locally", command=self.rebuild_projects).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(actions, text="Create project", command=self.create_project).grid(
            row=0, column=1, sticky="e"
        )

        self.refresh_project_menu()

    def add_action_row(self, label="", url=""):
        row = len(self.action_rows)
        label_var = tk.StringVar(value=label)
        url_var = tk.StringVar(value=url)
        label_entry = ttk.Entry(self.action_frame, textvariable=label_var)
        label_entry.grid(row=row, column=0, sticky="ew", padx=(0, 6), pady=3)
        url_entry = ttk.Entry(self.action_frame, textvariable=url_var)
        url_entry.grid(row=row, column=1, sticky="ew", pady=3)

        remove_button = ttk.Button(
            self.action_frame,
            text="Remove",
            width=8,
            command=lambda: self.remove_action_row(label_var, url_var),
        )
        remove_button.grid(row=row, column=2, padx=(6, 0), pady=3)
        self.action_rows.append((label_var, url_var, remove_button))

    def remove_action_row(self, label_var, url_var):
        saved_rows = []
        for current_label, current_url, _remove_button in self.action_rows:
            if current_label is label_var and current_url is url_var:
                continue
            saved_rows.append((current_label.get(), current_url.get()))

        for child in list(self.action_frame.winfo_children()):
            child.destroy()

        self.action_rows = []
        for label, url in saved_rows:
            self.add_action_row(label, url)

    def refresh_project_menu(self):
        PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
        files = sorted(PROJECTS_DIR.glob("*.md"), key=lambda path: path.stem)
        names = [path.stem for path in files]
        self.project_menu.configure(values=names)
        if names:
            self.project_var.set(names[0])
        else:
            self.project_var.set("")

    def rebuild_projects(self):
        try:
            result = subprocess.run(
                [sys.executable, str(BUILD_SCRIPT)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as error:
            messagebox.showerror("Project rebuild failed", error.stderr or error.stdout or str(error))
            return
        messagebox.showinfo("Projects rebuilt", result.stdout.strip() or "The projects page was rebuilt.")

    def create_project(self):
        title = self.title_var.get().strip()
        terminal = self.terminal_var.get().strip()
        repo_url = self.repo_url_var.get().strip()
        actions = []
        for label_var, url_var, _remove_button in self.action_rows:
            label = label_var.get().strip()
            url = url_var.get().strip()
            if label and url:
                actions.append({"label": label, "url": url})
            elif label or url:
                messagebox.showerror("Incomplete button", "Enter both a button name and URL for every button.")
                return
        description = self.description_text.get("1.0", "end").strip()

        if not title:
            messagebox.showerror("Missing title", "Enter a project title.")
            return
        if not terminal:
            messagebox.showerror("Missing terminal title", "Enter a terminal title.")
            return
        if not description:
            messagebox.showerror("Missing description", "Enter a project description.")
            return

        try:
            order = int(self.order_var.get().strip())
        except ValueError:
            messagebox.showerror("Invalid order", "Order must be a whole number.")
            return

        slug = slugify(title)
        if not slug:
            messagebox.showerror("Invalid title", "The title does not produce a usable filename.")
            return

        destination = PROJECTS_DIR / f"{slug}.md"
        if destination.exists():
            messagebox.showerror("Project already exists", f"A project already exists: {destination.name}")
            return

        metadata = (
            "---\n"
            f"title: {yaml_string(title)}\n"
            f"terminal: {yaml_string(terminal)}\n"
            f"description: {yaml_string(description)}\n"
            f"actions: {yaml_string(json.dumps(actions, ensure_ascii=False))}\n"
            f"repo_url: {yaml_string(repo_url)}\n"
            f"order: {order}\n"
            f"draft: {str(self.draft_var.get()).lower()}\n"
            "---\n"
        )

        PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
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
            messagebox.showerror(
                "Project build failed",
                f"The project file was saved, but projects.html could not be rebuilt.\n\n{error.stderr or error.stdout or str(error)}",
            )
            return

        messagebox.showinfo("Project created", f"Created projects/content/{destination.name}.\n\n{result.stdout.strip()}")
        self.title_var.set("")
        self.terminal_var.set("")
        self.repo_url_var.set("")
        for child in list(self.action_frame.winfo_children()):
            child.destroy()
        self.action_rows = []
        self.add_action_row("Play now", "")
        self.order_var.set("0")
        self.draft_var.set(False)
        self.description_text.delete("1.0", "end")
        self.refresh_project_menu()

    def delete_project(self):
        slug = self.project_var.get().strip()
        if not slug:
            messagebox.showerror("No project selected", "Select a project to delete.")
            return

        destination = PROJECTS_DIR / f"{slug}.md"
        if not destination.exists():
            messagebox.showerror("Project missing", f"Could not find {destination.name}.")
            return

        if not messagebox.askyesno("Delete project", f"Delete {destination.name}?\nThis cannot be undone."):
            return

        destination.unlink()
        self.rebuild_projects()
        self.refresh_project_menu()


def main():
    root = tk.Tk()
    ProjectCreator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
