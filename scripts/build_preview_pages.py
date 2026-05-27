#!/usr/bin/env python3
"""Build phone preview and copy-ready pages for a formatted WeChat article."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import quote


def file_url(path: Path) -> str:
    return "file://" + quote(str(path.resolve()))


def remove_first_h1(article_html: str) -> str:
    return re.sub(r"<h1\b[^>]*>.*?</h1>\s*", "", article_html, count=1, flags=re.S)


def build_phone_preview(article_html: str, meta: dict, cover_url: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{meta['title']}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #eef1f5; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #18181b; }}
  .phone {{ width: min(430px, 100vw); margin: 0 auto; background: #fff; min-height: 100vh; }}
  .cover {{ width: 100%; aspect-ratio: 2.35 / 1; object-fit: cover; display: block; background: #111; }}
  .content {{ padding: 22px 22px 34px; }}
  .meta-title {{ font-size: 23px; line-height: 1.35; font-weight: 800; margin: 0 0 10px; color: #09090b; letter-spacing: 0; }}
  .byline {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; color: #737373; font-size: 14px; margin-bottom: 22px; }}
  .digest {{ margin: 0 0 22px; padding: 12px 14px; background: #f4f4f5; border-left: 4px solid #a16207; color: #3f3f46; font-size: 15px; line-height: 1.7; }}
  .article-body h1 {{ display: none; }}
</style>
</head>
<body>
  <main class="phone">
    <img class="cover" src="{cover_url}" alt="cover">
    <article class="content">
      <h1 class="meta-title">{meta['title']}</h1>
      <div class="byline"><span>{meta.get('author') or '作者'}</span><span>·</span><span>公众号预览</span></div>
      <p class="digest">{meta.get('digest') or ''}</p>
      <div class="article-body">{article_html}</div>
    </article>
  </main>
</body>
</html>
"""


def build_copy_ready(article_body: str, meta: dict, cover_url: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>公众号复制版 - {meta['title']}</title>
<style>
  body {{ margin: 0; background: #f3f4f6; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #111827; }}
  .wrap {{ width: min(760px, 100vw); margin: 0 auto; padding: 24px 18px 60px; }}
  .panel {{ background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 18px; margin-bottom: 16px; }}
  .label {{ font-size: 13px; color: #6b7280; margin: 0 0 8px; }}
  .value {{ font-size: 17px; line-height: 1.7; margin: 0; user-select: all; }}
  .cover {{ width: 100%; max-width: 640px; aspect-ratio: 2.35 / 1; object-fit: cover; display: block; border-radius: 6px; }}
  .article {{ background: white; border: 1px solid #e5e7eb; border-radius: 8px; padding: 24px 22px; }}
  .article:focus {{ outline: 2px solid #b45309; outline-offset: 3px; }}
</style>
</head>
<body>
  <main class="wrap">
    <section class="panel">
      <p class="label">标题</p>
      <p class="value">{meta['title']}</p>
    </section>
    <section class="panel">
      <p class="label">摘要</p>
      <p class="value">{meta.get('digest') or ''}</p>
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
    parser = argparse.ArgumentParser(description="Build WeChat preview and copy-ready pages.")
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--meta", type=Path, required=True)
    parser.add_argument("--cover", type=Path, required=True)
    parser.add_argument("--preview-out", type=Path, required=True)
    parser.add_argument("--copy-out", type=Path, required=True)
    args = parser.parse_args()

    article_html = args.html.read_text(encoding="utf-8")
    meta = json.loads(args.meta.read_text(encoding="utf-8"))
    article_body = remove_first_h1(article_html)
    cover_url = file_url(args.cover)

    args.preview_out.write_text(build_phone_preview(article_html, meta, cover_url), encoding="utf-8")
    args.copy_out.write_text(build_copy_ready(article_body, meta, cover_url), encoding="utf-8")
    print(f"Preview: {args.preview_out}")
    print(f"Copy-ready: {args.copy_out}")


if __name__ == "__main__":
    main()
