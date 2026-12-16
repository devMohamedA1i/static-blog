"""CLI for doc-static-blog."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import build_site


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-static-blog", description="Build a static blog from Markdown posts."
    )
    p.add_argument("content", nargs="?", default="content")
    p.add_argument("--output", "-o", default="dist")
    p.add_argument("--title", default="My Blog")
    p.add_argument("--url", default="https://example.com")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        result = build_site(args.content, args.output, site_title=args.title, site_url=args.url)
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"posts={result['posts']} output={result['output']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
