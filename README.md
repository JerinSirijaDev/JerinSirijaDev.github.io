# JerinSirijaDev.github.io

Personal portfolio for illustration and software projects, built with static HTML, CSS, and JavaScript for GitHub Pages.

## Pages

- `index.html` is the landing page and links visitors to the art and technical work.
- `about.html` introduces Jerin and their background.
- `gallery.html` contains the artwork gallery.
- `journal.html` is for notes and writing.
- `projects.html` features software projects.

Each page has the same navigation, so visitors can move between sections directly.

## Adding artwork

Run the local uploader:

```bash
python3 tools/add_artwork.py
```

Choose the image, enter the title, art type, alt text, layout, publish order, and backside description, then select Create artwork. The tool copies the image into `assets/gallery/`, creates `gallery/content/<slug>.md`, and rebuilds `gallery.html`.

The generated Markdown format is:

```markdown
---
title: "Artwork title"
image: "assets/gallery/artwork-title.jpg"
type: "Digital painting"
alt: "A short description of the artwork"
layout: "landscape-wide"
draft: false
order: 10
---

The description shown on the back of the artwork card.
```

Push the image and Markdown file to `main`; GitHub Actions rebuilds the gallery. Use `draft: true` to keep an artwork unpublished.

## Writing journal entries

Add a Markdown file under `journal/content/` using this format:

```markdown
---
title: Entry title
date: 2026-12-01
summary: Short description used by the journal cards and RSS feed.
draft: false
---

Your article text goes here.
```

Use `draft: true` to hide an entry without deleting it. Push the Markdown file to `main`; GitHub Actions rebuilds the Journal page, creates an article page, and updates `feed.xml`.