---
name: wechat-mp-publisher
description: "Format Chinese copywriting into layered WeChat Official Account article layouts and generate a minimal copy-ready HTML file plus an AI cover image. Use when the user asks to \"发公众号\", \"公众号排版\", \"生成公众号 HTML\", \"微信公众号一键排版\", \"复制到公众号后台\", or wants copy turned into a WeChat-ready article. Default to minimal local delivery: only provide the generated cover image and one copy-ready HTML file. Do not generate draft payloads, previews, screenshots, or live publish files unless the user explicitly asks for debugging, preview, draft upload, or API publishing."
---

# WeChat MP Publisher

## Default Mode

Use **minimal delivery mode** by default.

Only produce and show the user:

1. The generated AI cover image.
2. One copy-ready HTML file that the user can open and copy into the WeChat Official Account editor.

Do not leave intermediate files in the skill output directory by default. Avoid persistent `input.md`, `meta.json`, `payload.json`, `preview.html`, screenshots, or standalone article HTML files unless the user explicitly asks for them.

If temporary processing is needed, use memory or a system temp directory and delete temporary files before finishing.

## Editorial Layout

Do not mechanically preserve every original paragraph break. First edit the copy into a WeChat-reading structure while preserving the user's meaning and voice.

For most personal commentary, business reflection, AI landing, and opinion essays:

1. Open with a short hook or core realization.
2. Split the article into 3-5 clear sections.
3. Add simple section markers such as `01`, `02`, `03`, `04`, or short content-rich headings when useful.
4. Turn dialogue and punchline moments into quote blocks.
5. Turn repeated logic, workflows, comparisons, or "归谁/为什么/怎么做" structures into lists.
6. Bold only the true thesis sentences or turning points.
7. Add dividers between major sections.
8. Keep paragraphs breathable, but avoid making every sentence a separate paragraph.

The result should feel like a lightly edited公众号 article, not raw口播 pasted into HTML.

## Safety

For personal Official Accounts, prefer copy-paste delivery and avoid API publishing.

Use API modes only when the user explicitly asks and account permissions are confirmed:

- `draft`: upload to WeChat draft box.
- `publish`: submit an existing draft for live publishing.

Never infer live publish from vague wording.

## Scripts

- `scripts/make_copy_ready.py`: Preferred default. Read article text from stdin or a file, format it in memory, and write only the final copy-ready HTML file.
- `scripts/format_article.py`: Lower-level formatter used for debugging or custom workflows.
- `scripts/build_preview_pages.py`: Optional preview/debug helper. Do not use by default.
- `scripts/wechat_publish.py`: Optional API helper for draft/publish. Do not use for personal accounts unless permissions are confirmed.

Default local command shape:

```bash
python3 scripts/make_copy_ready.py \
  --title "文章标题" \
  --author "作者" \
  --digest "摘要" \
  --template warm \
  --cover /path/to/cover.png \
  --out /path/to/copy-ready.html < /path/to/temp-or-stdin.txt
```

## Output To User

In the final response for the default workflow, provide only:

- The AI cover image rendered inline.
- A link to the copy-ready HTML file.

Mention title/digest only if they were changed or need approval. Do not list internal temp files or debug artifacts.

If the user explicitly asks for API draft upload or publishing, read `references/wechat_api.md` first and report only the final API result or blocker.
