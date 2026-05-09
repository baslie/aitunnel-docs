"""
Сбор всей документации с https://docs.aitunnel.ru/ через crawl4ai.

Источники URL:
  1. https://docs.aitunnel.ru/sitemap.xml  (48 страниц)
  2. https://aitunnel.ru/models             (упомянута в навигации docs)

Выход: ./output/<зеркало пути URL>.md  +  ./output/_all.md
"""

from __future__ import annotations

import asyncio
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
)

ROOT = Path(__file__).parent
# Куда писать .md. Переопределяется env-переменной AITUNNEL_DOCS_OUTPUT —
# скилл `aitunnel-docs` через update.ps1 направляет вывод прямо в references/.
OUTPUT_DIR = Path(os.environ.get("AITUNNEL_DOCS_OUTPUT") or (ROOT / "output"))
FAILED_FILE = OUTPUT_DIR / "_failed.txt"

SITEMAP_URL = "https://docs.aitunnel.ru/sitemap.xml"
EXTRA_URLS = ["https://aitunnel.ru/models"]
DOCS_HOST = "docs.aitunnel.ru"


def fetch_sitemap_urls(sitemap_url: str) -> list[str]:
    resp = httpx.get(sitemap_url, timeout=30.0, follow_redirects=True)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in root.findall(".//sm:loc", ns) if el.text]
    if not locs:
        locs = [el.text.strip() for el in root.iter() if el.tag.endswith("loc") and el.text]
    return locs


def url_to_relpath(url: str) -> Path:
    """https://docs.aitunnel.ru/api/authentication.html -> api/authentication.md
       https://docs.aitunnel.ru/                         -> index.md
       https://aitunnel.ru/models                        -> external/aitunnel-models.md
    """
    parsed = urlparse(url)
    if parsed.netloc != DOCS_HOST:
        slug = (parsed.path.strip("/") or "index").replace("/", "-")
        return Path("external") / f"{parsed.netloc.replace('.', '-')}-{slug}.md"

    path = parsed.path
    if path in ("", "/"):
        return Path("index.md")
    path = path.lstrip("/")
    if path.endswith(".html"):
        path = path[: -len(".html")]
    elif path.endswith("/"):
        path = path.rstrip("/") + "/index"
    return Path(path + ".md")


def extract_markdown(result) -> str:
    md = result.markdown
    if md is None:
        return ""
    if isinstance(md, str):
        return md
    fit = getattr(md, "fit_markdown", None)
    if fit:
        return fit
    raw = getattr(md, "raw_markdown", None)
    if raw:
        return raw
    return str(md)


def yaml_escape(value: str) -> str:
    if value is None:
        return ""
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").strip()


def write_page(url: str, result, ts_iso: str) -> tuple[Path, int]:
    relpath = url_to_relpath(url)
    target = OUTPUT_DIR / relpath
    target.parent.mkdir(parents=True, exist_ok=True)

    title = ""
    if result.metadata:
        title = result.metadata.get("title") or ""
    body = extract_markdown(result)

    frontmatter = (
        "---\n"
        f'title: "{yaml_escape(title)}"\n'
        f'source_url: "{url}"\n'
        f'crawled_at: "{ts_iso}"\n'
        "---\n\n"
    )
    content = frontmatter + body.strip() + "\n"
    target.write_text(content, encoding="utf-8")
    return relpath, len(content.encode("utf-8"))


async def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if FAILED_FILE.exists():
        FAILED_FILE.unlink()

    print(f"[1/3] Получаю sitemap: {SITEMAP_URL}")
    sitemap_urls = fetch_sitemap_urls(SITEMAP_URL)
    urls = list(dict.fromkeys(sitemap_urls + EXTRA_URLS))
    print(f"      Всего URL для crawl: {len(urls)} ({len(sitemap_urls)} из sitemap + {len(EXTRA_URLS)} extra)")

    browser_cfg = BrowserConfig(headless=True, verbose=False, browser_type="chromium")
    run_cfg = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        stream=True,
        semaphore_count=5,
        page_timeout=60_000,
        wait_until="domcontentloaded",
    )
    retry_cfg = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        stream=True,
        semaphore_count=2,
        page_timeout=180_000,
        wait_until="domcontentloaded",
    )

    written: list[tuple[str, Path]] = []
    failures: list[tuple[str, str]] = []

    async def crawl_pass(crawler, target_urls: list[str], cfg: CrawlerRunConfig, label: str) -> list[str]:
        local_failed: list[str] = []
        async for result in await crawler.arun_many(urls=target_urls, config=cfg):
            ts_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
            url = result.url
            if result.success:
                try:
                    relpath, size = write_page(url, result, ts_iso)
                    written.append((url, relpath))
                    print(f"    OK  [{label}] {url} -> {relpath.as_posix()} ({size} bytes)")
                except Exception as exc:
                    local_failed.append(url)
                    failures.append((url, f"write error: {exc!r}"))
                    print(f"    WRITE-FAIL [{label}] {url}: {exc!r}")
            else:
                err = result.error_message or "unknown error"
                local_failed.append(url)
                short_err = err.splitlines()[0][:200]
                print(f"    FAIL [{label}] {url}: {short_err}")
                if label != "main":
                    failures.append((url, err))
        return local_failed

    print("[2/2] Запускаю AsyncWebCrawler.arun_many (main pass, timeout=60s, parallel=5)...")
    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        first_failed = await crawl_pass(crawler, urls, run_cfg, "main")
        if first_failed:
            print(f"\n[2b] Retry для {len(first_failed)} URL (timeout=180s, parallel=2)...")
            await crawl_pass(crawler, first_failed, retry_cfg, "retry")

    if failures:
        with FAILED_FILE.open("w", encoding="utf-8") as f:
            for u, e in failures:
                f.write(f"{u} :: {e}\n")
        print(f"[!] {len(failures)} страниц провалилось — см. {FAILED_FILE}")

    print()
    print(f"Итого: {len(written)} успешно, {len(failures)} провалов из {len(urls)} URL")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
