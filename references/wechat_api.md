# WeChat Official Account API Reference

Use these notes when converting a formatted article into a WeChat draft or live publish request.

## Conservative Release Ladder

1. `dry-run`: no network calls. Generate HTML and JSON payload.
2. `draft`: call `POST https://api.weixin.qq.com/cgi-bin/draft/add?access_token=ACCESS_TOKEN`.
3. `publish`: call `POST https://api.weixin.qq.com/cgi-bin/freepublish/submit?access_token=ACCESS_TOKEN`.

## Required Account Setup

- Configure `WECHAT_APP_ID` and `WECHAT_APP_SECRET` in the environment.
- Ensure the caller IP is allowed in the WeChat Official Account backend.
- Confirm the account has the required draft/publish API permissions.
- Since July 2025, publish-related APIs are restricted for personal主体 accounts, unverified enterprise accounts, and accounts that cannot verify.

## Draft Add Fields

Request body shape:

```json
{
  "articles": [
    {
      "article_type": "news",
      "title": "TITLE",
      "author": "AUTHOR",
      "digest": "DIGEST",
      "content": "HTML_CONTENT",
      "content_source_url": "SOURCE_URL",
      "thumb_media_id": "PERMANENT_MEDIA_ID",
      "need_open_comment": 0,
      "only_fans_can_comment": 0
    }
  ]
}
```

For `article_type: news`, `title` and `content` are required, and `thumb_media_id` is required for real upload. Keep the title within WeChat's current length limits. Keep content under WeChat's current size/character limits.

## Publish Fields

Request body:

```json
{
  "media_id": "DRAFT_MEDIA_ID"
}
```

Successful submission returns `errcode: 0` and a `publish_id`. This means the publish task was accepted, not that the article is finally visible. Follow up with publish status or the callback event where available.

## Image Constraints

- Cover image: upload as permanent material first and use the returned `media_id` as `thumb_media_id`.
- Body images: upload through the WeChat article image upload endpoint and replace external URLs with WeChat-hosted URLs before draft upload.
- For dry-run, placeholders are acceptable, but clearly report they must be replaced before real upload.

## Common Failure Modes

- `48001`: API unauthorized; check account type, certification, and backend interface permissions.
- `53503`: draft did not pass publish checks; inspect title, cover, content, originality, and platform review constraints.
- `53504` or `53505`: WeChat requires manual handling in the public platform backend.
