# WeChat MP Publisher Skill

把中文文案整理成更有层次的公众号排版，并生成适合手动复制到微信公众号后台的 HTML。

默认工作方式很保守：只交付 **AI 封面图** 和 **一个可复制 HTML 文件**。不会默认生成草稿 payload、预览截图、接口调试文件，也不会自动发布。

## What It Does

- 将口播稿、观点文、商业反思、AI 落地案例整理成公众号阅读结构
- 自动做分层排版：开头钩子、3-5 个段落、引用块、列表、重点句加粗、分割线
- 生成一个 `copy-ready.html`，打开后可直接复制正文到公众号编辑器
- 支持可选的草稿箱/发布 API 脚本，但默认不使用

## Default Output

默认只需要两个最终产物：

1. AI 生成的封面图
2. 可复制到公众号后台的 HTML

中间文件默认不保留。`out/`、缓存、截图、payload 等都被 `.gitignore` 排除。

## Install

把本仓库放到你的 Codex skills 目录，例如：

```bash
git clone https://github.com/17880267116-maker/wechat-mp-publisher.git \
  ~/.agents/skills/wechat-mp-publisher
```

如果你的 Codex 使用的是其他 skills 目录，把仓库放到对应目录即可。

## Usage

在 Codex 里直接说：

```text
帮我把这篇文案生成公众号排版，只要封面和可复制 HTML。

标题：AI 提效，对普通人真的是一件好事么？
文案：
……
```

Skill 会优先走极简流程：

- 生成封面
- 编辑分段与公众号排版
- 生成一个 copy-ready HTML
- 最终只返回封面和 HTML 链接

## Local Script

如果已经有封面图，也可以本地生成 copy-ready HTML：

```bash
python3 scripts/make_copy_ready.py \
  --title "AI 提效，对普通人真的是一件好事么？" \
  --author "Jenny" \
  --digest "一次企业 AI 落地后，我突然发现：效率提升不一定会让普通人更轻松。" \
  --template warm \
  --cover /path/to/cover.png \
  --out /path/to/copy-ready.html < article.md
```

模板可选：

- `warm`：个人观察、故事、反思
- `clean`：知识文、分析文、偏专业表达
- `sharp`：观点文、商业判断、节奏更强的文章

## API Notes

个人公众号建议使用复制粘贴模式，不建议自动发布。

仓库里保留了 `scripts/wechat_publish.py` 和 `references/wechat_api.md`，用于已认证账号的草稿箱/发布接口调试。但默认流程不会使用它们。

使用 API 前请确认：

- 公众号账号类型和认证状态支持相关接口
- `WECHAT_APP_ID` 与 `WECHAT_APP_SECRET` 已正确配置
- 服务器或本机出口 IP 在公众号后台白名单中
- 发布行为由用户明确确认

## Repository Structure

```text
.
├── SKILL.md
├── agents/openai.yaml
├── assets/
├── references/wechat_api.md
└── scripts/
    ├── make_copy_ready.py
    ├── format_article.py
    ├── build_preview_pages.py
    └── wechat_publish.py
```

`make_copy_ready.py` 是默认推荐脚本。其他脚本主要用于调试、预览或 API 场景。
