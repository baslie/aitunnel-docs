"""
Чистый перекрауль docs.aitunnel.ru с PruningContentFilter — без навигации, футеров,
сайдбаров. Перезаписывает output/.

Использует write_page из scrape_aitunnel.py.
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime, timezone
from pathlib import Path

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
)
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

import scrape_aitunnel as base

# Три страницы из sitemap, которые отдают 308 на версии без .html — сразу идём по
# каноничным адресам, но сохраняем под именем из sitemap.
REDIRECTS = {
    "https://docs.aitunnel.ru/api/messages": "https://docs.aitunnel.ru/api/messages.html",
    "https://docs.aitunnel.ru/api/responses/overview": "https://docs.aitunnel.ru/api/responses/overview.html",
    "https://docs.aitunnel.ru/api/openrouter": "https://docs.aitunnel.ru/api/openrouter.html",
}


def build_url_list() -> list[str]:
    sitemap_urls = base.fetch_sitemap_urls(base.SITEMAP_URL)
    cleaned: list[str] = []
    bad_html_to_canonical = {v: k for k, v in REDIRECTS.items()}
    for u in sitemap_urls:
        cleaned.append(bad_html_to_canonical.get(u, u))
    cleaned.extend(base.EXTRA_URLS)
    return list(dict.fromkeys(cleaned))


async def main() -> int:
    base.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if base.FAILED_FILE.exists():
        base.FAILED_FILE.unlink()

    print("[1/2] Sitemap → список URL...")
    urls = build_url_list()
    print(f"      Всего URL: {len(urls)}")

    prune = PruningContentFilter(
        threshold=0.45,
        threshold_type="dynamic",
        min_word_threshold=5,
    )
    md_gen = DefaultMarkdownGenerator(
        content_filter=prune,
        options={"ignore_links": False, "body_width": 0, "escape_html": False},
    )

    browser_cfg = BrowserConfig(headless=True, verbose=False, browser_type="chromium")
    run_cfg = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        stream=True,
        semaphore_count=5,
        page_timeout=90_000,
        wait_until="domcontentloaded",
        markdown_generator=md_gen,
        excluded_tags=["nav", "header", "footer", "aside", "script", "style"],
        word_count_threshold=10,
    )
    retry_cfg = run_cfg.clone(semaphore_count=2, page_timeout=180_000)

    written: list[tuple[str, Path]] = []
    failures: list[tuple[str, str]] = []

    async def one_pass(crawler, target: list[str], cfg, label: str) -> list[str]:
        local_failed: list[str] = []
        async for result in await crawler.arun_many(urls=target, config=cfg):
            ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
            url = result.url
            canonical = REDIRECTS.get(url, url)
            if result.success:
                try:
                    relpath, size = base.write_page(canonical, result, ts)
                    written.append((canonical, relpath))
                    print(f"    OK  [{label}] {canonical} -> {relpath.as_posix()} ({size} bytes)")
                except Exception as exc:
                    local_failed.append(url)
                    failures.append((canonical, f"write error: {exc!r}"))
                    print(f"    WRITE-FAIL [{label}] {canonical}: {exc!r}")
            else:
                err = (result.error_message or "unknown").splitlines()[0][:200]
                local_failed.append(url)
                print(f"    FAIL [{label}] {canonical}: {err}")
                if label != "main":
                    failures.append((canonical, err))
        return local_failed

    print("[2/2] arun_many с PruningContentFilter (timeout=90s, parallel=5)...")
    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        first_failed = await one_pass(crawler, urls, run_cfg, "main")
        if first_failed:
            print(f"\n[2b] Retry для {len(first_failed)} URL (timeout=180s, parallel=2)...")
            await one_pass(crawler, first_failed, retry_cfg, "retry")

    if failures:
        with base.FAILED_FILE.open("w", encoding="utf-8") as f:
            for u, e in failures:
                f.write(f"{u} :: {e}\n")
        print(f"[!] Провалов: {len(failures)} — см. {base.FAILED_FILE}")

    print(f"\nИтого: {len(written)} успешно, {len(failures)} провалов из {len(urls)} URL")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
