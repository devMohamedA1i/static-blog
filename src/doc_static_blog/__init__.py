"""Minimal static blog generator."""

from .core import build_site, load_posts, render_markdown

__version__ = "0.1.0"
__all__ = ["build_site", "load_posts", "render_markdown"]
