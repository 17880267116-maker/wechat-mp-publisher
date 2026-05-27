#!/usr/bin/env python3
"""Format Chinese copy into WeChat-friendly inline HTML."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path


TEMPLATES = {
    "clean": {
        "body": "font-size:16px;line-height:1.85;color:#1f2933;margin:0;padding:0;",
        "h1": "font-size:24px;font-weight:700;line-height:1.35;color:#111827;margin:0 0 18px;",
        "h2": "font-size:18px;font-weight:700;line-height:1.55;color:#111827;margin:28px 0 12px;border-left:4px solid #0f766e;padding-left:10px;",
        "p": "margin:0 0 16px;",
        "quote": "margin:22px 0;padding:14px 16px;background:#f6f8fa;border-left:4px solid #94a3b8;color:#334155;",
        "strong": "font-weight:700;color:#0f766e;",
        "hr": "border:0;border-top:1px solid #e5e7eb;margin:28px 0;",
        "ul": "margin:0 0 18px;padding-left:1.2em;",
        "li": "margin:0 0 8px;",
    },
    "warm": {
        "body": "font-size:16px;line-height:1.9;color:#2d2a26;margin:0;padding:0;",
        "h1": "font-size:24px;font-weight:700;line-height:1.35;color:#1f1a17;margin:0 0 18px;",
        "h2": "font-size:18px;font-weight:700;line-height:1.55;color:#1f1a17;margin:30px 0 12px;border-left:4px solid #b45309;padding-left:10px;",
        "p": "margin:0 0 17px;",
        "quote": "margin:22px 0;padding:14px 16px;background:#fff7ed;border-left:4px solid #fdba74;color:#4a3426;",
        "strong": "font-weight:700;color:#9a3412;",
        "hr": "border:0;border-top:1px solid #eadfd4;margin:28px 0;",
        "ul": "margin:0 0 18px;padding-left:1.2em;",
        "li": "margin:0 0 8px;",
    },
    "sharp": {
        "body": "font-size:16px;line-height:1.82;color:#18181b;margin:0;padding:0;",
        "h1": "font-size:25px;font-weight:800;line-height:1.3;color:#09090b;margin:0 0 18px;",
        "h2": "font-size:18px;font-weight:800;line-height:1.5;color:#09090b;margin:28px 0 12px;border-left:5px solid #dc2626;padding-left:10px;",
        "p": "margin:0 0 15px;",
        "quote": "margin:22px 0;padding:14px 16px;background:#f4f4f5;border-left:5px solid #71717a;color:#27272a;",
        "strong": "font-weight:800;color:#b91c1c;",
        "hr": "border:0;border-top:1px solid #d4d4d8;margin:28px 0;",
        "ul": "margin:0 0 18px;padding-left:1.2em;",
        "li": "margin:0 0 8px;",
    },
}


def split_blocks(text: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    return [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]


def inline_markup(text: str, styles: dict[str, str]) -> str:
    cleaned = re.sub(r"[ \t]+\n", "\n", text.strip())
    escaped = html.escape(cleaned)
    escaped = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="{styles["strong"]}">\1</strong>', escaped)
    return escaped.replace("\n", "<br>")


def infer_title(blocks: list[str], explicit_title: str | None) -> str:
    if explicit_title:
        return explicit_title.strip()
    if not blocks:
        return "未命名文章"
    first = blocks[0].strip()
    first = re.sub(r"^#{1,3}\s*", "", first)
    return first[:32] or "未命名文章"


def infer_digest(blocks: list[str], explicit_digest: str | None) -> str:
    if explicit_digest:
        return explicit_digest.strip()[:128]
    for block in blocks[1:] or blocks:
        plain = re.sub(r"^#{1,3}\s*", "", block)
        plain = re.sub(r"[*_`>#-]", "", plain)
        plain = re.sub(r"\s+", "", plain)
        if plain:
            return plain[:54]
    return ""


def render_blocks(blocks: list[str], styles: dict[str, str], title: str) -> str:
    rendered: list[str] = [f'<h1 style="{styles["h1"]}">{html.escape(title)}</h1>']
    skipped_first_title = False
    for block in blocks:
        normalized = block.strip()
        possible_title = re.sub(r"^#{1,3}\s*", "", normalized)
        if not skipped_first_title and possible_title == title:
            skipped_first_title = True
            continue

        if re.match(r"^---+$", normalized):
            rendered.append(f'<hr style="{styles["hr"]}">')
        elif normalized.startswith(("## ", "### ")):
            text = re.sub(r"^#{2,3}\s*", "", normalized)
            rendered.append(f'<h2 style="{styles["h2"]}">{inline_markup(text, styles)}</h2>')
        elif normalized.startswith(">"):
            text = re.sub(r"^>\s?", "", normalized, flags=re.MULTILINE)
            rendered.append(f'<blockquote style="{styles["quote"]}">{inline_markup(text, styles)}</blockquote>')
        elif all(line.lstrip().startswith(("- ", "* ")) for line in normalized.splitlines()):
            items = []
            for line in normalized.splitlines():
                item = re.sub(r"^\s*[-*]\s+", "", line)
                items.append(f'<li style="{styles["li"]}">{inline_markup(item, styles)}</li>')
            rendered.append(f'<ul style="{styles["ul"]}">{"".join(items)}</ul>')
        else:
            rendered.append(f'<p style="{styles["p"]}">{inline_markup(normalized, styles)}</p>')
    return f'<section style="{styles["body"]}">\n' + "\n".join(rendered) + "\n</section>\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Format copy into WeChat article HTML.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--title")
    parser.add_argument("--author", default="")
    parser.add_argument("--digest")
    parser.add_argument("--source-url", default="")
    parser.add_argument("--template", choices=sorted(TEMPLATES), default="clean")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--meta-out", type=Path, required=True)
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8")
    blocks = split_blocks(text)
    title = infer_title(blocks, args.title)
    digest = infer_digest(blocks, args.digest)
    styles = TEMPLATES[args.template]
    article_html = render_blocks(blocks, styles, title)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(article_html, encoding="utf-8")
    args.meta_out.write_text(
        json.dumps(
            {
                "title": title,
                "author": args.author,
                "digest": digest,
                "content_source_url": args.source_url,
                "template": args.template,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"HTML: {args.out}")
    print(f"Meta: {args.meta_out}")
    print(f"Title: {title}")
    print(f"Digest: {digest}")


if __name__ == "__main__":
    main()
