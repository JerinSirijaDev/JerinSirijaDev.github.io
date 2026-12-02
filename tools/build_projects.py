#!/usr/bin/env python3
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "projects" / "content"
PROJECTS_PATH = ROOT / "projects.html"


def parse_frontmatter(text, path):
    if not text.startswith("---"):
        raise ValueError(f"{path.name}: project metadata must start with frontmatter")

    parts = text.split("---", 2)
    if len(parts) != 3:
        raise ValueError(f"{path.name}: frontmatter is missing closing delimiter")

    metadata = {}
    for line in parts[1].strip().splitlines():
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

        key = key.strip()
        if key == "actions":
            try:
                metadata[key] = json.loads(value)
                continue
            except json.JSONDecodeError as error:
                raise ValueError(f"{path.name}: actions must be a JSON list") from error

        metadata[key] = value

    required = ("title", "terminal", "description")
    missing = [key for key in required if not metadata.get(key)]
    if missing:
        raise ValueError(f"{path.name}: missing fields: {', '.join(missing)}")

    try:
        metadata["order"] = int(metadata.get("order", "0"))
    except ValueError as error:
        raise ValueError(f"{path.name}: order must be a whole number") from error

    return metadata


def load_projects():
    projects = []
    if not CONTENT_DIR.exists():
        return projects

    for path in sorted(CONTENT_DIR.glob("*.md")):
        metadata = parse_frontmatter(path.read_text(encoding="utf-8"), path)
        if str(metadata.get("draft", "false")).lower() == "true":
            continue
        metadata["file"] = path.name
        projects.append(metadata)

    return sorted(projects, key=lambda project: (project["order"], project["title"].lower()))


def github_icon():
    return (
        '<svg class="github-icon" aria-hidden="true" viewBox="0 0 24 24">'
        '<path fill="currentColor" d="M12 2C6.477 2 2 6.582 2 12.229c0 4.521 2.865 8.354 6.839 9.709.5.096.682-.221.682-.49 0-.242-.009-.883-.013-1.734-2.782.617-3.369-1.371-3.369-1.371-.454-1.178-1.11-1.491-1.11-1.491-.908-.636.069-.623.069-.623 1.003.072 1.531 1.052 1.531 1.052.892 1.56 2.341 1.109 2.91.848.091-.659.35-1.109.636-1.364-2.221-.258-4.556-1.14-4.556-5.074 0-1.121.39-2.036 1.03-2.754-.103-.258-.447-1.302.098-2.714 0 0 .84-.276 2.75 1.052A9.28 9.28 0 0 1 12 6.538c.85.004 1.705.116 2.504.34 1.909-1.328 2.747-1.052 2.747-1.052.547 1.412.203 2.456.1 2.714.641.718 1.028 1.633 1.028 2.754 0 3.944-2.339 4.812-4.566 5.066.359.316.678.94.678 1.895 0 1.368-.012 2.471-.012 2.807 0 .272.18.592.688.49A10.222 10.222 0 0 0 22 12.229C22 6.582 17.523 2 12 2Z"/>'
        '</svg>'
    )


def project_card(project):
    title = escape(project["title"])
    terminal = escape(project["terminal"])
    description = escape(project["description"])
    actions = []

    custom_actions = project.get("actions")
    if isinstance(custom_actions, list):
        for action in custom_actions:
            if not isinstance(action, dict):
                continue
            label = str(action.get("label", "")).strip()
            url = str(action.get("url", "")).strip()
            if label and url:
                if label.lower() == "play now":
                    actions.append(
                        '<a class="game-play-button" href="' + escape(url, quote=True)
                        + '" target="_blank" rel="noopener noreferrer">'
                        '<span class="game-play-icon" aria-hidden="true"></span>'
                        f'<span>{escape(label)}</span></a>'
                    )
                else:
                    actions.append(
                        '<a class="project-repo-button" href="' + escape(url, quote=True)
                        + '" target="_blank" rel="noopener noreferrer">'
                        f'<span>{escape(label)}</span></a>'
                    )
    else:
        play_url = project.get("play_url", "").strip()
        if play_url:
            actions.append(
                '<a class="game-play-button" href="' + escape(play_url, quote=True)
                + '" target="_blank" rel="noopener noreferrer">'
                '<span class="game-play-icon" aria-hidden="true"></span><span>Play now</span></a>'
            )

    repo_url = project.get("repo_url", "").strip()
    if repo_url:
        actions.append(
            '<a class="project-repo-button" href="' + escape(repo_url, quote=True)
            + '" target="_blank" rel="noopener noreferrer">'
            + github_icon() + '<span>View GitHub repository</span></a>'
        )

    action_html = '<div class="project-actions">' + "".join(actions) + "</div>" if actions else ""
    return (
        '<article class="workbench">'
        '<div class="terminal-window-bar"><span class="terminal-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
        f'<span class="terminal-window-title">{terminal}</span></div>'
        f'<div class="workbench-head"><h2>{title}</h2></div>'
        f'<p class="project-note">{description}</p>'
        f'{action_html}</article>'
    )


def build_projects(projects):
    cards = '\n  '.join(project_card(project) for project in projects)
    if not cards:
        cards = '<p class="projects-more">More projects are in progress.</p>'
    else:
        cards += '\n  <p class="projects-more">More projects are in progress.</p>'

    html = PROJECTS_PATH.read_text(encoding="utf-8")
    html, replacements = re.subn(
        r'<article class="workbench">.*?</article>\n  <p class="projects-more">.*?</p>',
        cards,
        html,
        count=1,
        flags=re.DOTALL,
    )
    if replacements != 1:
        raise RuntimeError("Could not locate the project entry block in projects.html")

    PROJECTS_PATH.write_text(html, encoding="utf-8")


def main():
    projects = load_projects()
    build_projects(projects)
    print(f"Built {len(projects)} projects")


if __name__ == "__main__":
    main()
