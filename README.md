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