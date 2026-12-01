#!/usr/bin/env python3
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "gallery" / "art-metadata"
GALLERY_PATH = ROOT / "gallery.html"

LAYOUTS = {
    "landscape-wide",
    "landscape-extra",
    "landscape",
    "portrait-tall",
    "portrait",
    "square-portrait",
    "portrait-three-four",
}


def parse_frontmatter(text, path):
    if not text.startswith("---"):
        raise ValueError(f"{path.name}: artwork metadata must start with YAML-style frontmatter")

    parts = text.split("---", 2)
    if len(parts) != 3:
        raise ValueError(f"{path.name}: frontmatter is missing closing delimiter")

    metadata = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip("'\"")

    required = ("title", "image", "type", "alt", "layout")
    missing = [key for key in required if not metadata.get(key)]
    if missing:
        raise ValueError(f"{path.name}: missing fields: {', '.join(missing)}")

    description = parts[2].strip()
    if not description:
        raise ValueError(f"{path.name}: missing backside description")

    return metadata, description


def slugify(text):
    slug = text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def load_artworks():
    artworks = []
    if not CONTENT_DIR.exists():
        return artworks

    for path in sorted(CONTENT_DIR.glob("*.md")):
        metadata, description = parse_frontmatter(path.read_text(encoding="utf-8"), path)
        if metadata.get("draft", "false").lower() == "true":
            continue

        layout = metadata["layout"]
        if layout not in LAYOUTS:
            raise ValueError(f"{path.name}: layout must be one of: {', '.join(sorted(LAYOUTS))}")

        image_path = ROOT / metadata["image"]
        if not image_path.is_file():
            raise ValueError(f"{path.name}: image not found: {metadata['image']}")

        try:
            order = int(metadata.get("order", "0"))
        except ValueError as error:
            raise ValueError(f"{path.name}: order must be a whole number") from error

        artworks.append({
            "title": metadata["title"],
            "image": metadata["image"].replace("\\", "/"),
            "type": metadata["type"],
            "tool": metadata.get("tool", "").strip(),
            "alt": metadata["alt"],
            "layout": layout,
            "description": description,
            "order": order,
        })

    return sorted(artworks, key=lambda artwork: (artwork["order"], artwork["title"].lower()))


def artwork_card(artwork):
    title = escape(artwork["title"])
    art_type = escape(artwork["type"])
    alt = escape(artwork["alt"], quote=True)
    description = escape(artwork["description"], quote=True)
    tool = escape(artwork["tool"], quote=True)
    image = escape(artwork["image"], quote=True)

    return (
        f'<figure class="piece piece-{artwork["layout"]}">'
        f'<button class="piece-open" type="button" data-full="{image}" data-title="{title}" '
        f'data-alt="{alt}" data-description="{description}" data-tool="{tool}">'
        '<span class="tape" aria-hidden="true"></span>'
        f'<span class="frame"><img src="{image}" alt="{alt}" loading="lazy"></span>'
        '</button>'
        f'<figcaption><div class="title">{title}</div><span class="meta">{art_type}</span></figcaption>'
        '</figure>'
    )


def build_gallery(artworks):
    cards = "\n    ".join(artwork_card(artwork) for artwork in artworks)
    if not cards:
        cards = '<p class="gallery-empty">No artworks published yet.</p>'

    html = GALLERY_PATH.read_text(encoding="utf-8")
    html, replacements = re.subn(
        r'<div class="gallery" aria-label="Artwork gallery">.*?</div>\n</main>',
        f'<div class="gallery" aria-label="Artwork gallery">\n    {cards}\n  </div>\n</main>',
        html,
        count=1,
        flags=re.DOTALL,
    )
    if replacements != 1:
        raise RuntimeError("Could not locate the gallery container in gallery.html")

    GALLERY_PATH.write_text(html, encoding="utf-8")


def main():
    artworks = load_artworks()
    build_gallery(artworks)
    print(f"Built {len(artworks)} gallery artworks")


if __name__ == "__main__":
    main()
