#!/usr/bin/env python3
"""Create one copy-ready WeChat HTML file without persistent intermediates."""

from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote


def load_formatter():
    script_path = Path(__file__).with_name("format_article.py")
    spec = importlib.util.spec_from_file_location("format_article", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load formatter from {script_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def file_url(path: Path) -> str:
    return "file://" + quote(str(path.resolve()))


def remove_first_h1(article_html: str) -> str:
    return re.sub(r"<h1\b[^>]*>.*?</h1>\s*", "", article_html, count=1, flags=re.S)


def build_copy_ready(article_body: str, meta: dict, cover_url: str, accent: str) -> str:
    title = html.escape(meta["title"])
    digest = html.escape(meta.get("digest") or "")
    author = html.escape(meta.get("author") or "")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>公众号复制版 - {title}</title>
<style>
  body {{ margin: 0; background: #f3f4f6; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #111827; }}
  .wrap {{ width: min(760px, 100vw); margin: 0 auto; padding: 24px 18px 60px; }}
  .panel {{ background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 18px; margin-bottom: 16px; }}
  .label {{ font-size: 13px; color: #6b7280; margin: 0 0 8px; }}
  .value {{ font-size: 17px; line-height: 1.7; margin: 0; user-select: all; }}
  .cover {{ width: 100%; max-width: 640px; aspect-ratio: 2.35 / 1; object-fit: cover; display: block; border-radius: 6px; }}
  .article {{ background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 24px 22px; }}
  .article:focus {{ outline: 2px solid {accent}; outline-offset: 3px; }}
</style>
</head>
<body>
  <main class="wrap">
    <section class="panel">
      <p class="label">标题</p>
      <p class="value">{title}</p>
    </section>
    <section class="panel">
      <p class="label">摘要</p>
      <p class="value">{digest}</p>
    </section>
    <section class="panel">
      <p class="label">作者</p>
      <p class="value">{author}</p>
    </section>
    <section class="panel">
      <p class="label">封面</p>
      <img class="cover" src="{cover_url}" alt="cover">
    </section>
    <section class="article" contenteditable="true">
{article_body}
    </section>
  </main>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a single WeChat copy-ready HTML file.")
    parser.add_argument("--input", type=Path, help="Optional article text file. Defaults to stdin.")
    parser.add_argument("--title", required=True)
    parser.add_argument("--author", default="")
    parser.add_argument("--digest")
    parser.add_argument("--template", choices=["clean", "warm", "sharp"], default="warm")
    parser.add_argument("--cover", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8") if args.input else sys.stdin.read()
    formatter = load_formatter()
    blocks = formatter.split_blocks(text)
    title = formatter.infer_title(blocks, args.title)
    digest = formatter.infer_digest(blocks, args.digest)
    styles = formatter.TEMPLATES[args.template]
    article_html = formatter.render_blocks(blocks, styles, title)
    article_body = remove_first_h1(article_html)
    accent = "#b45309" if args.template == "warm" else "#0f766e" if args.template == "clean" else "#dc2626"

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        build_copy_ready(
            article_body,
            {
                "title": title,
                "digest": digest,
                "author": args.author,
            },
            file_url(args.cover),
            accent,
        ),
        encoding="utf-8",
    )
    print(json.dumps({"copy_ready": str(args.out), "title": title, "digest": digest}, ensure_ascii=False))


if __name__ == "__main__":
    main()
