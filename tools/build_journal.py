#!/usr/bin/env python3
from datetime import datetime
from email.utils import format_datetime
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import urljoin

from markdown import markdown

ROOT = Path(__file__).resolve().parent.parent
ENTRIES_DIR = ROOT / "journal" / "content"
GENERATED_ENTRIES_DIR = ROOT / "journal" / "entries"
JOURNAL_PATH = ROOT / "journal.html"
FEED_PATH = ROOT / "feed.xml"
SITE_URL = "https://jerinsirijadev.github.io"


def parse_frontmatter(text):
    if not text.startswith("---"):
        raise ValueError("Markdown entry must start with YAML-style frontmatter")

    _, raw, body = text.split("---", 2)
    metadata = {}
    for line in raw.strip().splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith('"') and value.endswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                value = value.strip('"')
        else:
            value = value.strip("'")
        metadata[key.strip()] = value

    required = ("title", "date", "summary")
    missing = [key for key in required if not metadata.get(key)]
    if missing:
        raise ValueError("Missing frontmatter fields: " + ", ".join(missing))

    return metadata, body.strip()


def slugify(text):
    slug = text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    return slug.strip("-")


def format_date(date_text):
    date = datetime.strptime(date_text, "%Y-%m-%d")
    return date.strftime("%B %-d, %Y")


def load_entries():
    entries = []
    if not ENTRIES_DIR.exists():
        return entries

    for path in sorted(ENTRIES_DIR.glob("*.md"), reverse=True):
        metadata, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        if metadata.get("draft", "false").lower() == "true":
            continue

        date = datetime.strptime(metadata["date"], "%Y-%m-%d")
        explicit_slug = metadata.get("slug")
        slug = explicit_slug or slugify(metadata["title"])
        entries.append({
            "title": metadata["title"],
            "date": metadata["date"],
            "date_object": date,
            "summary": metadata["summary"],
            "body": body,
            "slug": slug,
            "html_path": f"journal/entries/{slug}.html",
        })

    return sorted(entries, key=lambda entry: entry["date_object"], reverse=True)


def journal_card(entry):
    date_label = format_date(entry["date"])
    return (
        '<article class="entry">'
        f'<span class="date">{escape(date_label)}</span>'
        f'<h2><a href="{entry["html_path"]}">{escape(entry["title"])}</a></h2>'
        f'<p>{escape(entry["summary"])}</p>'
        '</article>'
    )


def full_page(title, description, main_html):
    template = JOURNAL_PATH.read_text(encoding="utf-8")
    template = re.sub(r"<title>.*?</title>", f"<title>{escape(title)}</title>", template, count=1)
    template = re.sub(
        r'<meta name="description" content=".*?">',
        f'<meta name="description" content="{escape(description)}">',
        template,
        count=1,
    )
    template = re.sub(
        r'<main class="page-main">.*?</main>',
        f'<main class="page-main">{main_html}</main>',
        template,
        count=1,
        flags=re.DOTALL,
    )
    return template


def build_journal(entries):
    template = JOURNAL_PATH.read_text(encoding="utf-8")
    cards = "\n    ".join(journal_card(entry) for entry in entries)
    if not cards:
        cards = '<article class="entry empty">No entries yet.</article>'

    journal = re.sub(
        r'<div class="journal-grid">.*?</div>\n</main>',
        f'<div class="journal-grid">\n    {cards}\n  </div>\n</main>',
        template,
        count=1,
        flags=re.DOTALL,
    )

    rss_link = '<link rel="alternate" type="application/rss+xml" title="Jerin Sirija Journal" href="feed.xml">'
    if "application/rss+xml" not in journal:
        journal = journal.replace("<link rel=\"stylesheet\" href=\"styles.css\">", f"<link rel=\"stylesheet\" href=\"styles.css\">\n{rss_link}")

    JOURNAL_PATH.write_text(journal, encoding="utf-8")


def build_article(entry):
    output = ROOT / entry["html_path"]
    output.parent.mkdir(parents=True, exist_ok=True)

    article_html = markdown(
        entry["body"],
        extensions=["extra", "sane_lists"],
        output_format="html5",
    )
    date_label = format_date(entry["date"])
    main_html = (
        '<article class="journal-article">'
        '<header class="article-header">'
        f'<span class="article-date">{escape(date_label)}</span>'
        f'<h1>{escape(entry["title"])}.</h1>'
        '</header>'
        f'<div class="entry-body">{article_html}</div>'
        '<aside class="article-tldr">'
        '<h2>TL;DR</h2>'
        f'<p>{escape(entry["summary"])}</p>'
        '</aside>'
        '</article>'
    )

    page = full_page(entry["title"] + " — Journal", entry["summary"], main_html)
    if "application/rss+xml" not in page:
        rss_link = '<link rel="alternate" type="application/rss+xml" title="Jerin Sirija Journal" href="../../feed.xml">'
        page = page.replace("<link rel=\"stylesheet\" href=\"styles.css\">", f"<link rel=\"stylesheet\" href=\"styles.css\">\n{rss_link}")
    page = page.replace('href="feed.xml"', 'href="../../feed.xml"')
    page = page.replace('href="index.html"', 'href="../../index.html"')
    page = page.replace('href="about.html"', 'href="../../about.html"')
    page = page.replace('href="gallery.html"', 'href="../../gallery.html"')
    page = page.replace('href="journal.html"', 'href="../../journal.html"')
    page = page.replace('href="projects.html"', 'href="../../projects.html"')
    page = page.replace('src="gallery/artworks/', 'src="../../gallery/artworks/')
    page = page.replace('href="styles.css"', 'href="../../styles.css"')
    page = page.replace('src="script.js"', 'src="../../script.js"')
    output.write_text(page, encoding="utf-8")


def preview_entry_markup(entries):
    items = []
    for entry in entries[:3]:
        date_label = entry["date_object"].strftime("%m.%d")
        items.append(
            "<li>"
            f'<span>{escape(entry["title"])}</span>'
            f'<span>{escape(date_label)}</span>'
            "</li>"
        )
    return '<ul class="preview-entry-list">' + "".join(items) + "</ul>"


def build_preview_lists(entries):
    pages = [ROOT / name for name in ("index.html", "about.html", "gallery.html", "journal.html", "projects.html")]
    pages.extend(GENERATED_ENTRIES_DIR.glob("*.html"))
    markup = preview_entry_markup(entries)

    for page in pages:
        if not page.exists():
            continue
        html = page.read_text(encoding="utf-8")
        html = re.sub(
            r'<ul class="preview-entry-list">.*?</ul>',
            markup,
            html,
            count=1,
            flags=re.DOTALL,
        )
        page.write_text(html, encoding="utf-8")


def build_feed(entries):
    items = []
    for entry in entries:
        url = f'{SITE_URL}/{entry["html_path"]}'
        pub_date = format_datetime(entry["date_object"].replace(hour=12))
        description = escape(entry["summary"])
        title = escape(entry["title"])
        feed_body = "\n".join(line.rstrip() for line in entry["body"].splitlines())
        content = markdown(
            feed_body,
            extensions=["extra", "sane_lists"],
            output_format="html5",
        )
        content_base_url = url

        def absolutize_media_url(match):
            attribute, quote, value = match.groups()
            decoded_value = unescape(value)
            if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", decoded_value, re.IGNORECASE):
                return match.group(0)
            absolute_url = urljoin(content_base_url, decoded_value)
            return f'{attribute}={quote}{escape(absolute_url, quote=True)}{quote}'

        content = re.sub(
            r"""(src|href)=(["'])(.*?)\2""",
            absolutize_media_url,
            content,
            flags=re.IGNORECASE,
        )
        items.append(
            "  <item>\n"
            f"    <title>{title}</title>\n"
            f"    <link>{escape(url)}</link>\n"
            f"    <guid isPermaLink=\"true\">{escape(url)}</guid>\n"
            f"    <pubDate>{pub_date}</pubDate>\n"
            f"    <description>{description}</description>\n"
            f"    <content:encoded>{escape(content)}</content:encoded>\n"
            "  </item>"
        )

    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">\n'
        '  <channel>\n'
        '    <title>Jerin Sirija Journal</title>\n'
        f'    <link>{SITE_URL}/journal.html</link>\n'
        '    <description>Notes, reviews, and loose thoughts by Jerin Sirija.</description>\n'
        '    <language>en-us</language>\n'
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n"
    )
    FEED_PATH.write_text(feed, encoding="utf-8")


def main():
    entries = load_entries()
    build_journal(entries)
    build_preview_lists(entries)

    expected_slugs = {entry["slug"] for entry in entries}
    GENERATED_ENTRIES_DIR.mkdir(parents=True, exist_ok=True)
    for old_article in GENERATED_ENTRIES_DIR.glob("*.html"):
        if old_article.stem not in expected_slugs:
            old_article.unlink()

    for entry in entries:
        build_article(entry)
    build_feed(entries)
    print(f"Built {len(entries)} journal entries")


if __name__ == "__main__":
    main()
