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

1. Put the image in `assets/`.
2. Add a `<figure class="piece">` to the gallery in `gallery.html`, following an existing artwork entry.
3. Use the same image path in the thumbnail `src` and the button's `data-full`, then update `data-title`, `data-alt`, and the caption.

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