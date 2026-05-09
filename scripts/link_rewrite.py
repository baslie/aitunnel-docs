"""
Превращает абсолютные docs/aitunnel-ссылки в относительные пути к локальным .md.
Также генерирует output/_index.md — иерархическое оглавление.

Запускать после postprocess.py. Идемпотентно.
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import urlparse

import scrape_aitunnel as base

OUTPUT = base.OUTPUT_DIR
INDEX_FILE = OUTPUT / "_index.md"

# Регулярка markdown-ссылок: [text](url) или [text](url "title").
# url не содержит пробелов и закрывающих скобок.
LINK_RE = re.compile(r"\[([^\]]*)\]\((\S+?)(?:\s+\"([^\"]*)\")?\)")


def normalize_url(url: str) -> str:
    """Приводим URL к канонической форме для сравнения с картой страниц."""
    parsed = urlparse(url)
    path = parsed.path
    if path.endswith(".html"):
        path = path[:-5]
    path = path.rstrip("/")
    return f"{parsed.scheme}://{parsed.netloc}{path}"


def parse_frontmatter_source(text: str) -> str | None:
    m = re.search(r'^source_url:\s*"(.*)"', text, re.MULTILINE)
    return m.group(1) if m else None


def parse_frontmatter_title(text: str) -> str | None:
    m = re.search(r'^title:\s*"(.*)"', text, re.MULTILINE)
    return m.group(1) if m else None


def build_url_map() -> dict[str, Path]:
    """canonical_url → relpath (внутри OUTPUT)."""
    mapping: dict[str, Path] = {}
    for md in OUTPUT.rglob("*.md"):
        if md.name.startswith("_") or md.name == "_index.md":
            continue
        text = md.read_text(encoding="utf-8")
        src = parse_frontmatter_source(text)
        if not src:
            continue
        relpath = md.relative_to(OUTPUT)
        mapping[normalize_url(src)] = relpath
        # Дополнительный алиас без trailing-fragment учитывается normalize_url.
    return mapping


def to_posix_relative(target_rel: Path, base_dir: Path) -> str:
    """target_rel — Path относительно OUTPUT, base_dir — абсолютный путь."""
    target_abs = (OUTPUT / target_rel).resolve()
    rel = os.path.relpath(target_abs, base_dir.resolve())
    return rel.replace("\\", "/")


def rewrite_file(md: Path, url_map: dict[str, Path]) -> tuple[int, int]:
    """Возвращает (rewritten, total_links_seen)."""
    text = md.read_text(encoding="utf-8")
    rewritten = 0
    total = 0

    def repl(m: re.Match) -> str:
        nonlocal rewritten, total
        link_text, url, title = m.group(1), m.group(2), m.group(3)
        # Игнорируем ссылки в код-блоках/inline-коде проще не получится без полного парсера —
        # но markdown-ссылки внутри ``` блоков встречаются редко, оставим как есть.
        if not url.startswith(("http://", "https://")):
            return m.group(0)
        total += 1
        parsed = urlparse(url)
        # Только домены, для которых у нас есть локальные страницы.
        if parsed.netloc not in ("docs.aitunnel.ru", "aitunnel.ru"):
            return m.group(0)
        norm = normalize_url(url)
        target = url_map.get(norm)
        if not target:
            return m.group(0)  # ссылка на aitunnel-страницу, которой нет в нашем корпусе
        rel = to_posix_relative(target, md.parent)
        if parsed.fragment:
            rel += f"#{parsed.fragment}"
        rewritten += 1
        if title:
            return f'[{link_text}]({rel} "{title}")'
        return f"[{link_text}]({rel})"

    new_text = LINK_RE.sub(repl, text)
    if new_text != text:
        md.write_text(new_text, encoding="utf-8")
    return rewritten, total


# --------- _index.md ---------

# Иерархия из боковой навигации сайта (порядок и группировка).
SECTIONS: list[tuple[str, list[str]]] = [
    ("Начало работы", [
        "index.md",
        "guide/api-keys.md",
        "guide/payments.md",
        "faq.md",
    ]),
    ("Возможности", [
        "features/prompt-caching.md",
        "features/structured-outputs.md",
        "features/tool-calling.md",
        "features/images-and-pdfs.md",
        "features/videos.md",
        "features/image-generation.md",
        "features/image-editing.md",
        "features/video-generation.md",
        "features/text-to-speech.md",
        "features/audio.md",
        "features/web-search.md",
        "features/message-transforms.md",
        "features/pii-redaction.md",
    ]),
    ("Руководства", [
        "guides/python-openai-sdk.md",
        "guides/cursor-integration.md",
        "guides/claude-code-integration.md",
        "guides/codex-cli-integration.md",
        "guides/qwen-code-integration.md",
        "guides/opencode-integration.md",
        "guides/openclaw-integration.md",
        "guides/langchain-integration.md",
        "guides/xcode-integration.md",
    ]),
    ("API", [
        "api/reference.md",
        "api/parameters.md",
        "api/authentication.md",
        "api/streaming.md",
        "api/limits.md",
        "api/errors.md",
        "api/aitunnel-methods.md",
        "api/openrouter.md",
        "api/messages.md",
        "api/embeddings.md",
        "api/rerank.md",
        "api/reasoning.md",
        "api/moderation.md",
    ]),
    ("Responses API", [
        "api/responses/overview.md",
        "api/responses/basic-usage.md",
        "api/responses/reasoning.md",
        "api/responses/tool-calling.md",
        "api/responses/web-search.md",
    ]),
    ("Внешние страницы", [
        "external/aitunnel-ru-models.md",
    ]),
]


def humanize_title(raw: str) -> str:
    """'Аутентификация | AITUNNEL Docs' → 'Аутентификация'"""
    if not raw:
        return ""
    return raw.split("|")[0].strip()


def build_index() -> int:
    """Создаёт _index.md. Возвращает (число страниц, попавших в индекс)."""
    titles: dict[str, str] = {}
    sources: dict[str, str] = {}
    for md in OUTPUT.rglob("*.md"):
        if md.name.startswith("_") or md.name == "_index.md":
            continue
        rel = md.relative_to(OUTPUT).as_posix()
        text = md.read_text(encoding="utf-8")
        titles[rel] = humanize_title(parse_frontmatter_title(text) or rel)
        sources[rel] = parse_frontmatter_source(text) or ""

    listed: set[str] = set()
    lines: list[str] = [
        "# AITunnel Docs — оглавление",
        "",
        "Локальная копия документации [docs.aitunnel.ru](https://docs.aitunnel.ru/),",
        f"собранная через crawl4ai. Всего страниц: **{len(titles)}**.",
        "",
    ]
    for section, files in SECTIONS:
        lines.append(f"## {section}")
        lines.append("")
        for relpath in files:
            if relpath in titles:
                lines.append(f"- [{titles[relpath]}]({relpath}) <sub>· [источник]({sources[relpath]})</sub>")
                listed.add(relpath)
            else:
                lines.append(f"- *(отсутствует: `{relpath}`)*")
        lines.append("")

    extras = sorted(set(titles) - listed)
    if extras:
        lines.append("## Прочее")
        lines.append("")
        for relpath in extras:
            lines.append(f"- [{titles[relpath]}]({relpath})")
        lines.append("")

    INDEX_FILE.write_text("\n".join(lines), encoding="utf-8")
    return len(titles)


def main() -> int:
    print("[1/3] Строю карту URL → файл...")
    url_map = build_url_map()
    print(f"      В карте: {len(url_map)} страниц")

    print("[2/3] Переписываю ссылки в .md...")
    total_rewritten = 0
    files_changed = 0
    for md in sorted(OUTPUT.rglob("*.md")):
        if md.name.startswith("_") or md.name == "_index.md":
            continue
        rewritten, _ = rewrite_file(md, url_map)
        if rewritten:
            files_changed += 1
            total_rewritten += rewritten
            print(f"  {md.relative_to(OUTPUT).as_posix():<55} {rewritten} ссылок")
    print(f"  Итого: переписано {total_rewritten} ссылок в {files_changed} файлах")

    print("[3/3] Генерирую _index.md...")
    n = build_index()
    print(f"      _index.md: {n} страниц в оглавлении")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
