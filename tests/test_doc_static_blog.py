import json

from doc_static_blog import build_site, render_markdown
from doc_static_blog.cli import main


def make_content(root):
    root.mkdir(parents=True, exist_ok=True)
    (root / "hello.md").write_text(
        "---\ntitle: Hello World\ndate: 2026-01-02\n---\n# Hello\n\nFirst post.\n"
    )
    (root / "second.md").write_text("---\ntitle: Second\ndate: 2026-01-01\n---\nAnother.\n")
    (root / "draft.md").write_text(
        "---\ntitle: Draft\ndate: 2026-01-03\ndraft: true\n---\nHidden.\n"
    )
    return root


def test_build_site(tmp_path):
    content = make_content(tmp_path / "content")
    output = tmp_path / "dist"
    result = build_site(content, output, site_title="Test Blog")
    assert result["posts"] == 2
    assert (output / "hello.html").exists()
    assert not (output / "draft.html").exists()
    index = (output / "index.html").read_text(encoding="utf-8")
    assert "Hello World" in index
    assert index.index("Hello World") < index.index("Second")
    assert "<rss" in (output / "rss.xml").read_text(encoding="utf-8")


def test_markdown_render():
    html_text = render_markdown("# Title\n\n- one\n- two\n\n```\ncode\n```\n")
    assert "<h1>Title</h1>" in html_text
    assert "<li>one</li>" in html_text
    assert "<pre><code>" in html_text


def test_cli(tmp_path, capsys):
    content = make_content(tmp_path / "content")
    out = tmp_path / "dist"
    assert main([str(content), "-o", str(out), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["posts"] == 2
