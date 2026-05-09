"""
Постобработка output/*.md:
  - убрать VitePress-мусор (Skip to content / Меню / Содержание страницы / Pager / footer)
  - убрать якорные пермалинки [​](...#anchor) после заголовков (zero-width-space-стрелка)
  - схлопнуть подряд идущие пустые строки
"""
from __future__ import annotations

import re

import scrape_aitunnel as base

# Один-в-один строки-мусор, удаляем целиком вместе с строкой.
JUNK_LINES = {
    "Меню",
    "Содержание страницы",
    "Pager",
    "AITUNNEL",
    "© 2024 – настоящее время",
    "Sidebar Navigation",
    "Main Navigation",
    "Оформление",
    "Поиск`K`",
}

# Регулярки.
RE_SKIP_TO_CONTENT = re.compile(r"^\[Skip to content\]\([^)]*\)\s*$", re.MULTILINE)
# Якорный пермалинк VitePress: [​](url#fragment) или [#](url) — ZWSP/sharp в тексте.
RE_PERMALINK_AFTER_HEADING = re.compile(
    r"\s*\[[​#​]?\]\(https?://[^)]+#[^)]+(?:\s+\"[^\"]*\")?\)",
)
# "Предыдущая страница..." / "Следующая страница..." (Pager-ссылки внизу).
RE_PAGER_LINK = re.compile(
    r"^\[(Предыдущая страница|Следующая страница)[^\]]*\]\([^)]+\)\s*$",
    re.MULTILINE,
)
# Логотип в начале: ![alt](logo) AITUNNEL Docs](url) — на чистых страницах не должно быть, но на всякий.
RE_LOGO_LINE = re.compile(r"^\[!\[\]\([^)]*logo[^)]*\)[^\]]*\]\([^)]+\)\s*$", re.MULTILINE)
# Ссылки на внешние не-docs хосты в шапке (если осталось): "В панель" / "Список моделей" с aitunnel.ru/panel|models — оставляем, они часть контента.

# Несколько пустых строк подряд → две.
RE_BLANK_RUN = re.compile(r"\n{3,}")

# Frontmatter — оставляем нетронутым (от --- до --- в начале файла).
RE_FRONTMATTER = re.compile(r"^(---\n.*?\n---\n)", re.DOTALL)


def clean_text(text: str) -> str:
    fm_match = RE_FRONTMATTER.match(text)
    if fm_match:
        frontmatter = fm_match.group(1)
        body = text[fm_match.end():]
    else:
        frontmatter = ""
        body = text

    body = RE_SKIP_TO_CONTENT.sub("", body)
    body = RE_LOGO_LINE.sub("", body)
    body = RE_PAGER_LINK.sub("", body)
    body = RE_PERMALINK_AFTER_HEADING.sub("", body)

    out_lines: list[str] = []
    for line in body.splitlines():
        if line.strip() in JUNK_LINES:
            continue
        out_lines.append(line.rstrip())
    body = "\n".join(out_lines)

    body = RE_BLANK_RUN.sub("\n\n", body).strip() + "\n"
    return frontmatter + "\n" + body if frontmatter else body


def main() -> int:
    changed = 0
    total = 0
    for md in sorted(base.OUTPUT_DIR.rglob("*.md")):
        if md.name.startswith("_"):
            continue
        total += 1
        original = md.read_text(encoding="utf-8")
        cleaned = clean_text(original)
        if cleaned != original:
            md.write_text(cleaned, encoding="utf-8")
            changed += 1
            saved = len(original) - len(cleaned)
            print(f"  cleaned {md.relative_to(base.OUTPUT_DIR).as_posix():<55} -{saved} bytes")

    print(f"\nОбработано: {total}, очищено: {changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
