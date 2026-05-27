#!/usr/bin/env python3
"""Prepare or submit WeChat Official Account draft/publish requests."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path


API_BASE = "https://api.weixin.qq.com"


def post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def post_multipart_file(url: str, field_name: str, file_path: Path) -> dict:
    boundary = f"----wechat-mp-publisher-{uuid.uuid4().hex}"
    mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    file_bytes = file_path.read_bytes()
    parts = [
        f"--{boundary}\r\n".encode("utf-8"),
        (
            f'Content-Disposition: form-data; name="{field_name}"; '
            f'filename="{file_path.name}"\r\n'
        ).encode("utf-8"),
        f"Content-Type: {mime_type}\r\n\r\n".encode("utf-8"),
        file_bytes,
        f"\r\n--{boundary}--\r\n".encode("utf-8"),
    ]
    data = b"".join(parts)
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def get_access_token() -> str:
    app_id = os.environ.get("WECHAT_APP_ID")
    app_secret = os.environ.get("WECHAT_APP_SECRET")
    if not app_id or not app_secret:
        raise SystemExit("Missing WECHAT_APP_ID or WECHAT_APP_SECRET.")
    query = urllib.parse.urlencode(
        {"grant_type": "client_credential", "appid": app_id, "secret": app_secret}
    )
    with urllib.request.urlopen(f"{API_BASE}/cgi-bin/token?{query}", timeout=30) as response:
        body = json.loads(response.read().decode("utf-8"))
    if "access_token" not in body:
        raise SystemExit(f"Could not get access_token: {body}")
    return body["access_token"]


def upload_cover_image(access_token: str, cover_image: Path) -> dict:
    if not cover_image.exists():
        raise SystemExit(f"Cover image not found: {cover_image}")
    url = (
        f"{API_BASE}/cgi-bin/material/add_material?"
        f"access_token={urllib.parse.quote(access_token)}&type=image"
    )
    result = post_multipart_file(url, "media", cover_image)
    if "media_id" not in result:
        raise SystemExit(f"Could not upload cover image: {result}")
    return result


def load_meta(path: Path) -> dict:
    meta = json.loads(path.read_text(encoding="utf-8"))
    if not meta.get("title"):
        raise SystemExit("Missing title in meta JSON.")
    return meta


def build_draft_payload(html_path: Path, meta_path: Path, thumb_media_id: str | None) -> dict:
    content = html_path.read_text(encoding="utf-8")
    meta = load_meta(meta_path)
    article = {
        "article_type": "news",
        "title": meta["title"],
        "author": meta.get("author", ""),
        "digest": meta.get("digest", ""),
        "content": content,
        "content_source_url": meta.get("content_source_url", ""),
        "need_open_comment": 0,
        "only_fans_can_comment": 0,
    }
    if thumb_media_id:
        article["thumb_media_id"] = thumb_media_id
    else:
        article["thumb_media_id"] = "DRY_RUN_REPLACE_WITH_PERMANENT_MEDIA_ID"
    return {"articles": [article]}


def dry_run_warnings(payload: dict) -> list[str]:
    article = payload["articles"][0]
    warnings = []
    if len(article.get("title", "")) > 32:
        warnings.append(
            f"Title is {len(article['title'])} characters; WeChat draft upload may require 32 or fewer."
        )
    if article.get("thumb_media_id") == "DRY_RUN_REPLACE_WITH_PERMANENT_MEDIA_ID":
        warnings.append("Missing real thumb_media_id; required before actual draft upload.")
    if len(article.get("content", "")) > 20000:
        warnings.append("Content is over 20000 characters; shorten before draft upload.")
    return warnings


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dry-run, draft, or publish WeChat articles.")
    parser.add_argument("--mode", choices=["dry-run", "draft", "publish"], default="dry-run")
    parser.add_argument("--html", type=Path, help="Formatted HTML path for dry-run/draft.")
    parser.add_argument("--meta", type=Path, help="Metadata JSON path for dry-run/draft.")
    parser.add_argument("--thumb-media-id", help="Permanent media_id for article cover.")
    parser.add_argument("--cover-image", type=Path, help="Local cover image to upload as permanent material.")
    parser.add_argument("--media-id", help="Draft media_id for publish mode.")
    parser.add_argument("--out", type=Path, default=Path("wechat_payload.json"))
    args = parser.parse_args()

    if args.mode in {"dry-run", "draft"}:
        if not args.html or not args.meta:
            raise SystemExit("--html and --meta are required for dry-run/draft.")
        if args.mode == "dry-run":
            payload = build_draft_payload(args.html, args.meta, args.thumb_media_id)
            write_json(args.out, payload)
            print(f"Dry-run payload: {args.out}")
            for warning in dry_run_warnings(payload):
                print(f"Warning: {warning}")
            return
        token = get_access_token()
        cover_result = None
        thumb_media_id = args.thumb_media_id
        if not thumb_media_id and args.cover_image:
            cover_result = upload_cover_image(token, args.cover_image)
            thumb_media_id = cover_result["media_id"]
        if not thumb_media_id:
            raise SystemExit("--thumb-media-id or --cover-image is required for real draft upload.")
        payload = build_draft_payload(args.html, args.meta, thumb_media_id)
        url = f"{API_BASE}/cgi-bin/draft/add?access_token={urllib.parse.quote(token)}"
        result = post_json(url, payload)
        write_json(
            args.out,
            {
                "cover_upload": cover_result,
                "request": payload,
                "response": result,
                "created_at": int(time.time()),
            },
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if not args.media_id:
        raise SystemExit("--media-id is required for publish mode.")
    token = get_access_token()
    payload = {"media_id": args.media_id}
    url = f"{API_BASE}/cgi-bin/freepublish/submit?access_token={urllib.parse.quote(token)}"
    result = post_json(url, payload)
    write_json(args.out, {"request": payload, "response": result, "created_at": int(time.time())})
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
