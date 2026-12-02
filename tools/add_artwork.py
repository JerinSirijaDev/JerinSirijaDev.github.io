#!/usr/bin/env python3
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageOps

try:
    from PIL import ImageTk
except ImportError:
    ImageTk = None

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
        self.image_queue = []
        self.preview_photo = None

        root.title("Add Artwork")
        root.geometry("820x800")
        root.minsize(680, 660)

        style = ttk.Style(root)
        style.configure("TButton", padding=8)

        main = ttk.Frame(root, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Button(main, text="Choose artwork images", command=self.choose_images).grid(
            row=0, column=0, sticky="w"
        )
        self.image_label = ttk.Label(main, text="No images selected", foreground="#666")
        self.image_label.grid(row=0, column=1, sticky="ew", padx=(12, 0))
        self.queue_label = ttk.Label(main, text="", foreground="#666")
        self.queue_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

        preview_frame = ttk.Frame(main, width=170, height=130, relief="groove")
        preview_frame.grid(row=0, column=2, rowspan=2, sticky="ne", padx=(16, 0))
        preview_frame.grid_propagate(False)
        self.preview_label = ttk.Label(
            preview_frame,
            text="Image preview",
            anchor="center",
            wraplength=150,
        )
        self.preview_label.pack(fill="both", expand=True)

        fields = ttk.Frame(main)
        fields.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=(18, 0))
        fields.columnconfigure(1, weight=1)

        self.title_var = tk.StringVar()
        self.type_var = tk.StringVar()
        self.alt_var = tk.StringVar()
        self.tool_var = tk.StringVar()
        self.custom_tool_var = tk.StringVar()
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

        ttk.Label(fields, text="Software / medium").grid(row=5, column=0, sticky="w", pady=6)
        tool_menu = ttk.Combobox(
            fields,
            textvariable=self.tool_var,
            values=("Krita", "Photoshop", "ibis Paint", "Other"),
            state="readonly",
        )
        tool_menu.grid(row=5, column=1, sticky="ew", padx=(12, 0), pady=6)
        tool_menu.bind("<<ComboboxSelected>>", self.on_tool_selected)

        self.custom_tool_label = ttk.Label(fields, text="Software / medium name")
        self.custom_tool_entry = ttk.Entry(fields, textvariable=self.custom_tool_var)
        self.custom_tool_label.grid(row=6, column=0, sticky="w", pady=6)
        self.custom_tool_entry.grid(row=6, column=1, sticky="ew", padx=(12, 0), pady=6)
        self.custom_tool_label.grid_remove()
        self.custom_tool_entry.grid_remove()

        ttk.Checkbutton(fields, text="Draft (do not publish)", variable=self.draft_var).grid(
            row=7, column=0, columnspan=2, sticky="w", pady=6
        )

        ttk.Label(fields, text="Backside description").grid(row=8, column=0, sticky="nw", pady=(14, 6))
        self.description_text = tk.Text(fields, height=9, wrap="word")
        self.description_text.grid(row=8, column=1, sticky="nsew", padx=(12, 0), pady=(14, 6))
        fields.rowconfigure(8, weight=1)

        actions = ttk.Frame(main)
        actions.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(18, 0))
        actions.columnconfigure(1, weight=1)
        ttk.Button(
            actions,
            text="Rebuild gallery locally",
            command=self.rebuild_gallery,
        ).grid(row=0, column=0, sticky="w")
        ttk.Button(actions, text="Create artwork", command=self.create_artwork).grid(
            row=0, column=1, sticky="e"
        )

        main.rowconfigure(2, weight=1)
        main.columnconfigure(1, weight=1)

    @property
    def selected_image(self):
        return self.image_queue[0] if self.image_queue else None

    def rebuild_gallery(self):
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
                "Gallery rebuild failed",
                error.stderr or error.stdout or str(error),
            )
            return

        messagebox.showinfo(
            "Gallery rebuilt",
            result.stdout.strip() or "The local gallery was rebuilt successfully.",
        )

    def choose_images(self):
        filenames = filedialog.askopenfilenames(
            title="Choose artwork images",
            filetypes=(
                ("Images", "*.jpg *.jpeg *.png *.webp *.gif"),
                ("All files", "*.*"),
            ),
        )
        if not filenames:
            return

        had_images = bool(self.image_queue)
        existing = {path.resolve() for path in self.image_queue}
        for filename in filenames:
            path = Path(filename)
            if path.resolve() not in existing:
                self.image_queue.append(path)
                existing.add(path.resolve())

        if had_images:
            count = len(self.image_queue)
            self.queue_label.configure(
                text=f"{count} image{'s' if count != 1 else ''} in queue"
            )
        else:
            self.show_current_image()

    def show_current_image(self):
        path = self.selected_image
        if path is None:
            self.image_label.configure(text="No images selected")
            self.queue_label.configure(text="")
            self.preview_photo = None
            self.preview_label.configure(image="", text="Image preview")
            self.title_var.set("")
            self.alt_var.set("")
            return

        filename = path.name
        self.image_label.configure(text=filename)
        self.queue_label.configure(
            text=f"{len(self.image_queue)} image{'s' if len(self.image_queue) != 1 else ''} in queue"
        )
        if ImageTk is None:
            self.preview_photo = None
            self.preview_label.configure(image="", text="Preview unavailable")
            return

        try:
            with Image.open(path) as source:
                image = ImageOps.exif_transpose(source)
                if getattr(image, "is_animated", False):
                    image.seek(0)
                image.thumbnail((160, 120), Image.Resampling.LANCZOS)
                self.preview_photo = ImageTk.PhotoImage(image, master=self.root)
        except (OSError, ValueError, tk.TclError) as error:
            self.preview_photo = None
            self.preview_label.configure(image="", text="Preview unavailable")
            messagebox.showerror("Preview unavailable", f"Could not preview {filename}:\n{error}")
        else:
            self.preview_label.configure(image=self.preview_photo, text="")

        suggested_title = path.stem.replace("_", " ").replace("-", " ").strip()
        self.title_var.set(suggested_title)
        self.alt_var.set(suggested_title)

    def on_tool_selected(self, _event=None):
        if self.tool_var.get() == "Other":
            self.custom_tool_label.grid()
            self.custom_tool_entry.grid()
        else:
            self.custom_tool_label.grid_remove()
            self.custom_tool_entry.grid_remove()

    def create_artwork(self):
        if self.selected_image is None:
            messagebox.showerror("Missing image", "Choose an artwork image first.")
            return

        title = self.title_var.get().strip()
        art_type = self.type_var.get().strip()
        alt = self.alt_var.get().strip()
        selected_tool = self.tool_var.get().strip()
        custom_tool = self.custom_tool_var.get().strip()
        tool = custom_tool if selected_tool == "Other" else selected_tool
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
        if not selected_tool:
            messagebox.showerror("Missing software / medium", "Choose the software or medium.")
            return
        if selected_tool == "Other" and not custom_tool:
            messagebox.showerror(
                "Missing software / medium",
                "Enter the software name or traditional medium.",
            )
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
            f"tool: {yaml_string(tool)}\n"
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

        self.image_queue.pop(0)
        self.show_current_image()
        self.type_var.set("")
        self.tool_var.set("")
        self.custom_tool_var.set("")
        self.on_tool_selected()
        self.description_text.delete("1.0", "end")
        self.draft_var.set(False)
        self.order_var.set("0")
        if self.selected_image is None:
            self.queue_label.configure(
                text=f"Created {metadata_destination.name} · queue complete"
            )
            messagebox.showinfo("Artwork queue complete", "All selected artworks have been created.")
        else:
            self.queue_label.configure(
                text=f"Created {metadata_destination.name} · {len(self.image_queue)} remaining"
            )


def main():
    root = tk.Tk()
    ArtworkUploader(root)
    root.mainloop()


if __name__ == "__main__":
    main()
