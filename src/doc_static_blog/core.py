"""Minimal zero-dependency static blog generator (Markdown -> HTML + RSS)."""

from __future__ import annotations

import html
import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

PAGE_TEMPLATE = (
    '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
    "<title>{title} - {site}</title>\n</head>\n<body>\n"
    '<header><a href="index.html">{site}</a></header>\n'
    "<main>\n{content}\n</main>\n</body>\n</html>\n"
)


def split_frontmatter(text):
    lines = str(text).splitlines()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                import yaml

                meta = yaml.safe_load("\n".join(lines[1:i])) or {}
                return meta, "\n".join(lines[i + 1 :])
    return {}, str(text)


def _inline(text):
    out = html.escape(text)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", out)
    out = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', out)
    return out


def render_markdown(markdown):
    out = []
    in_fence = False
    list_open = False
    for line in str(markdown).splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_fence:
                out.append("</code></pre>")
                in_fence = False
            else:
                if list_open:
                    out.append("</ul>")
                    list_open = False
                out.append("<pre><code>")
                in_fence = True
            continue
        if in_fence:
            out.append(html.escape(line))
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            if list_open:
                out.append("</ul>")
                list_open = False
            level = len(heading.group(1))
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            continue
        if re.match(r"^[-*]\s+", stripped):
            if not list_open:
                out.append("<ul>")
                list_open = True
            item = re.sub(r"^[-*]\s+", "", stripped)
            out.append(f"<li>{_inline(item)}</li>")
            continue
        if list_open:
            out.append("</ul>")
            list_open = False
        if stripped:
            out.append(f"<p>{_inline(stripped)}</p>")
    if list_open:
        out.append("</ul>")
    if in_fence:
        out.append("</code></pre>")
    return "\n".join(out)


def load_posts(content_dir):
    posts = []
    for path in sorted(Path(content_dir).rglob("*.md")):
        meta, body = split_frontmatter(path.read_text(encoding="utf-8"))
        posts.append(
            {
                "slug": meta.get("slug", path.stem),
                "title": meta.get("title", path.stem),
                "date": str(meta.get("date", "")),
                "draft": bool(meta.get("draft", False)),
                "body": body,
                "source": str(path),
            }
        )
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


def build_rss(posts, site_title, site_url):
    items = []
    for post in posts:
        link = f"{site_url.rstrip('/')}/{post['slug']}.html"
        items.append(
            "    <item>"
            f"<title>{xml_escape(post['title'])}</title>"
            f"<link>{xml_escape(link)}</link>"
            f"<pubDate>{xml_escape(post['date'])}</pubDate>"
            "</item>"
        )
    body = "\n".join(items)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n  <channel>\n'
        f"    <title>{xml_escape(site_title)}</title>\n"
        f"    <link>{xml_escape(site_url)}</link>\n"
        f"{body}\n  </channel>\n</rss>\n"
    )


def build_site(content_dir, output_dir, site_title="My Blog", site_url="https://example.com"):
    source = Path(content_dir)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    posts = [p for p in load_posts(source) if not p["draft"]]
    for post in posts:
        page = PAGE_TEMPLATE.format(
            title=html.escape(post["title"]),
            site=html.escape(site_title),
            content=render_markdown(post["body"]),
        )
        (output / f"{post['slug']}.html").write_text(page, encoding="utf-8")
    items = "\n".join(
        f'<li><a href="{p["slug"]}.html">{html.escape(p["title"])}</a> '
        f"<time>{html.escape(p['date'])}</time></li>"
        for p in posts
    )
    index = PAGE_TEMPLATE.format(
        title="Home",
        site=html.escape(site_title),
        content=f"<h1>{html.escape(site_title)}</h1>\n<ul>\n{items}\n</ul>",
    )
    (output / "index.html").write_text(index, encoding="utf-8")
    (output / "rss.xml").write_text(build_rss(posts, site_title, site_url), encoding="utf-8")
    assets = source / "assets"
    if assets.is_dir():
        shutil.copytree(assets, output / "assets", dirs_exist_ok=True)
    return {"posts": len(posts), "output": str(output), "slugs": [p["slug"] for p in posts]}
