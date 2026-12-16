# doc-static-blog

Minimal zero-dependency static site generator turning Markdown posts (YAML frontmatter) into HTML pages, an index, and RSS. Written in Python for document parsing, diffing, and publishing, it runs locally and its test suite is fully testable offline.

## Problem

Static blogs should not need a framework. This generator renders a small Markdown subset, skips drafts, sorts by date, and emits RSS — all stdlib plus PyYAML for frontmatter.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Build a site:

```bash
doc-static-blog content/ --output dist/ --title "My Blog" --url https://example.com
```

3. Or from the default content/ dir:

```bash
doc-static-blog --json
```

## Architecture

Posts are `*.md` with optional frontmatter (`title`, `date`, `slug`, `draft`). Rendering covers headings, lists, fenced code, and inline emphasis/links/code. A static `assets/` folder copies through verbatim.

## Usage

```python
from doc_static_blog import build_site

result = build_site("content/", "dist/", site_title="My Blog")
print(result["posts"])
```

CLI flags: positional `content`, `--output/-o`, `--title`, `--url`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
