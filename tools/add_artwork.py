#!/usr/bin/env python3
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

ROOT = Path(__file__).resolve().parent.parent
GALLERY_METADATA_DIR = ROOT / "gallery" / "art-metadata"
GALLERY_ASSET_DIR = ROOT / "gallery" / "artworks"
BUILD_SCRIPT = ROOT / "tools" / "build_gallery.py"

LAYOUTS = (
    "landscape-wide",
    "landscape-extra",
    "landscape",
    "portrait-tall",
    "portrait",
    "square-portrait",
    "portrait-three-four",
)


def slugify(text):
    slug = text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def yaml_string(value):
    return json.dumps(value, ensure_ascii=False)


class ArtworkUploader:
    def __init__(self, root):
        self.root = root
        self.selected_image = None

        root.title("Add Artwork")
        root.geometry("720x760")
        root.minsize(620, 620)

        style = ttk.Style(root)
        style.configure("TButton", padding=8)

        main = ttk.Frame(root, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Button(main, text="Choose artwork image", command=self.choose_image).grid(
            row=0, column=0, sticky="w"
        )
        self.image_label = ttk.Label(main, text="No image selected", foreground="#666")
        self.image_label.grid(row=0, column=1, sticky="w", padx=(12, 0))

        fields = ttk.Frame(main)
        fields.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(18, 0))
        fields.columnconfigure(1, weight=1)

        self.title_var = tk.StringVar()
        self.type_var = tk.StringVar()
        self.alt_var = tk.StringVar()
        self.layout_var = tk.StringVar(value="landscape")
        self.order_var = tk.StringVar(value="0")
        self.draft_var = tk.BooleanVar(value=False)

        labels = (
            ("Title", self.title_var),
            ("Art type", self.type_var),
            ("Alt text", self.alt_var),
        )
        for row, (label, variable) in enumerate(labels, start=0):
            ttk.Label(fields, text=label).grid(row=row, column=0, sticky="w", pady=6)
            ttk.Entry(fields, textvariable=variable).grid(
                row=row, column=1, sticky="ew", padx=(12, 0), pady=6
            )

        ttk.Label(fields, text="Layout").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Combobox(fields, textvariable=self.layout_var, values=LAYOUTS, state="readonly").grid(
            row=3, column=1, sticky="ew", padx=(12, 0), pady=6
        )

        ttk.Label(fields, text="Order").grid(row=4, column=0, sticky="w", pady=6)
        ttk.Spinbox(fields, from_=0, to=9999, textvariable=self.order_var).grid(
            row=4, column=1, sticky="w", padx=(12, 0), pady=6
        )

        ttk.Checkbutton(fields, text="Draft (do not publish)", variable=self.draft_var).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=6
        )

        ttk.Label(fields, text="Backside description").grid(row=6, column=0, sticky="nw", pady=(14, 6))
        self.description_text = tk.Text(fields, height=9, wrap="word")
        self.description_text.grid(row=6, column=1, sticky="nsew", padx=(12, 0), pady=(14, 6))
        fields.rowconfigure(6, weight=1)

        actions = ttk.Frame(main)
        actions.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        actions.columnconfigure(0, weight=1)
        ttk.Button(actions, text="Create artwork", command=self.create_artwork).grid(
            row=0, column=0, sticky="e"
        )

        main.rowconfigure(1, weight=1)
        main.columnconfigure(1, weight=1)

    def choose_image(self):
        filename = filedialog.askopenfilename(
            title="Choose artwork image",
            filetypes=(
                ("Images", "*.jpg *.jpeg *.png *.webp *.gif"),
                ("All files", "*.*"),
            ),
        )
        if not filename:
            return

        path = Path(filename)
        self.selected_image = path
        self.image_label.configure(text=path.name)

        if not self.title_var.get().strip():
            self.title_var.set(path.stem.replace("_", " ").replace("-", " ").strip())
        if not self.alt_var.get().strip():
            self.alt_var.set(path.stem.replace("_", " ").replace("-", " ").strip())

    def create_artwork(self):
        if self.selected_image is None:
            messagebox.showerror("Missing image", "Choose an artwork image first.")
            return

        title = self.title_var.get().strip()
        art_type = self.type_var.get().strip()
        alt = self.alt_var.get().strip()
        description = self.description_text.get("1.0", "end").strip()
        layout = self.layout_var.get()

        if not title:
            messagebox.showerror("Missing title", "Enter a title.")
            return
        if not art_type:
            messagebox.showerror("Missing art type", "Enter an art type.")
            return
        if not alt:
            messagebox.showerror("Missing alt text", "Enter alt text.")
            return
        if not description:
            messagebox.showerror("Missing description", "Enter the backside description.")
            return

        try:
            order = int(self.order_var.get())
        except ValueError:
            messagebox.showerror("Invalid order", "Order must be a whole number.")
            return

        slug = slugify(title)
        if not slug:
            messagebox.showerror("Invalid title", "The title does not produce a usable filename.")
            return

        GALLERY_METADATA_DIR.mkdir(parents=True, exist_ok=True)
        GALLERY_ASSET_DIR.mkdir(parents=True, exist_ok=True)

        extension = self.selected_image.suffix.lower()
        if extension not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
            messagebox.showerror("Unsupported image", "Choose a JPG, PNG, WebP, or GIF image.")
            return

        image_destination = GALLERY_ASSET_DIR / f"{slug}{extension}"
        metadata_destination = GALLERY_METADATA_DIR / f"{slug}.md"

        if image_destination.exists():
            messagebox.showerror("Duplicate artwork", f"Image already exists: {image_destination.name}")
            return
        if metadata_destination.exists():
            messagebox.showerror("Duplicate artwork", f"Metadata already exists: {metadata_destination.name}")
            return

        shutil.copy2(self.selected_image, image_destination)

        image_relative = image_destination.relative_to(ROOT).as_posix()
        metadata = (
            "---\n"
            f"title: {yaml_string(title)}\n"
            f"image: {yaml_string(image_relative)}\n"
            f"type: {yaml_string(art_type)}\n"
            f"alt: {yaml_string(alt)}\n"
            f"layout: {yaml_string(layout)}\n"
            f"draft: {str(self.draft_var.get()).lower()}\n"
            f"order: {order}\n"
            "---\n\n"
            f"{description}\n"
        )
        metadata_destination.write_text(metadata, encoding="utf-8")

        try:
            subprocess.run(
                [sys.executable, str(BUILD_SCRIPT)],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as error:
            messagebox.showerror("Gallery rebuild failed", error.stderr or error.stdout)
            return

        messagebox.showinfo(
            "Artwork created",
            f"Created {metadata_destination.relative_to(ROOT).as_posix()}\n"
            f"and {image_relative}",
        )

        self.selected_image = None
        self.image_label.configure(text="No image selected")
        self.title_var.set("")
        self.type_var.set("")
        self.alt_var.set("")
        self.description_text.delete("1.0", "end")
        self.draft_var.set(False)
        self.order_var.set("0")


def main():
    root = tk.Tk()
    ArtworkUploader(root)
    root.mainloop()


if __name__ == "__main__":
    main()
