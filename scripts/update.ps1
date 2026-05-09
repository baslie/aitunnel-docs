<#
Обновляет локальную копию документации Aitunnel в references/ скилла.

Запуск:
    pwsh -File C:\Users\Roman\.claude\skills\aitunnel-docs\scripts\update.ps1

Цепочка:
    1. scrape_aitunnel.py — sitemap (~48 URL) + aitunnel.ru/models через crawl4ai.
    2. postprocess.py     — чистка VitePress-мусора (Skip to content, Pager, якоря).
    3. link_rewrite.py    — абсолютные docs.aitunnel.ru-ссылки → относительные пути,
                            регенерация references/_index.md.

PYTHONUTF8=1 обязателен на Windows: без него crawl4ai/rich падают на cp1251.
AITUNNEL_DOCS_OUTPUT перенаправляет вывод скриптов прямо в references/ скилла.
#>

$ErrorActionPreference = "Stop"

$scriptDir   = $PSScriptRoot
$referencesDir = (Resolve-Path (Join-Path $scriptDir "..\references")).Path

$env:PYTHONUTF8 = "1"
$env:AITUNNEL_DOCS_OUTPUT = $referencesDir

Write-Host "[update.ps1] OUTPUT  -> $referencesDir"
Write-Host "[update.ps1] PYTHONUTF8=1, начинаю scrape..."
Write-Host ""

python (Join-Path $scriptDir "scrape_aitunnel.py")
if ($LASTEXITCODE -ne 0) { Write-Warning "scrape_aitunnel.py завершился с кодом $LASTEXITCODE — продолжаю" }

Write-Host ""
Write-Host "[update.ps1] postprocess..."
python (Join-Path $scriptDir "postprocess.py")
if ($LASTEXITCODE -ne 0) { throw "postprocess.py упал" }

Write-Host ""
Write-Host "[update.ps1] link_rewrite + _index.md..."
python (Join-Path $scriptDir "link_rewrite.py")
if ($LASTEXITCODE -ne 0) { throw "link_rewrite.py упал" }

$count = (Get-ChildItem -Path $referencesDir -Recurse -Filter *.md | Measure-Object).Count
Write-Host ""
Write-Host "[update.ps1] Готово. Файлов в references/: $count"
