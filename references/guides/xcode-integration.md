---
title: "Интеграция Xcode | AITUNNEL Docs"
source_url: "https://docs.aitunnel.ru/guides/xcode-integration.html"
crawled_at: "2026-05-09T15:40:20+00:00"
---

# Интеграция Xcode (Apple Intelligence)
[Apple Intelligence](https://developer.apple.com/apple-intelligence/) в Xcode 26 предоставляет встроенную AI-помощь для разработки кода. Подключив AITUNNEL, вы получаете доступ к сотням моделей прямо в среде разработки — далеко за пределами стандартной интеграции с ChatGPT.
Это позволяет использовать модели от Anthropic, Google, Meta, DeepSeek и других провайдеров, не покидая Xcode.
Бета-функция
Apple Intelligence в Xcode сейчас находится в статусе бета. Для работы требуется:
  * **macOS Tahoe 26.0 Beta** или новее
  * **[Xcode 26 Beta 4](https://developer.apple.com/download/applications/)** или новее

## Настройка
### Шаг 1: Откройте настройки Intelligence
Перейдите в **Настройки Xcode → Intelligence** и нажмите кнопку **Add a Chat Provider...** в разделе Chat.
![Настройки Intelligence в Xcode](https://docs.aitunnel.ru/assets/xcode-1.ColxJVmy.png)
### Шаг 2: Настройте AITUNNEL как провайдера
В диалоге «Добавить провайдера моделей» введите следующие данные:
| Поле  | Значение  |
| --- | --- |
| **URL**  | `https://api.aitunnel.ru`  |
| **API Key Header**  | `Authorization`  |
| **API Key**  | `Bearer sk-aitunnel-xxx`  |
| **Описание**  |  `AITUNNEL` (или любое удобное имя)  |
Важно про URL
Не добавляйте `/v1` в конец адреса — Apple Intelligence добавляет этот суффикс автоматически.
Замените `sk-aitunnel-xxx` на ваш реальный API-ключ из [личного кабинета](https://aitunnel.ru/panel). Нажмите **Add** , чтобы сохранить настройки.
![Диалог добавления провайдера AITUNNEL](https://docs.aitunnel.ru/assets/xcode-2.CIcRQ4rX.png)
### Шаг 3: Выберите модель
После добавления провайдера нажмите на **AITUNNEL** — откроется список доступных моделей. Добавьте нужные модели в закладки для быстрого доступа: они появятся вверху списка.
Доступны модели от ведущих провайдеров:
  * **Anthropic** — Claude 3.5, Claude 3.7, Claude 4
  * **Google** — Gemini 2.0, Gemini 2.5
  * **Meta** — Llama 3.x, Llama 4
  * **OpenAI** — GPT-4o, o3, o4-mini
  * **DeepSeek** — DeepSeek R2, DeepSeek V3

Актуальный список — на [странице моделей](../external/aitunnel-ru-models.md).
### Шаг 4: Начните работу
Вернитесь в интерфейс чата (иконка вверху) и начните общение с выбранной моделью прямо в Xcode.
## Возможности Apple Intelligence
После настройки в вашем распоряжении все функции Apple Intelligence:
  * **Дополнение кода** — интеллектуальные подсказки при написании
  * **Объяснение кода** — задавайте вопросы по любому участку кода
  * **Рефакторинг** — помощь в улучшении структуры
  * **Генерация документации** — комментарии и docstrings автоматически

## Полезные ссылки
  * [Создать API ключ](../guide/api-keys.md)
  * [Список моделей AITUNNEL](../external/aitunnel-ru-models.md)
  * [Документация Apple: Writing Code with Intelligence in Xcode](https://developer.apple.com/documentation/Xcode/writing-code-with-intelligence-in-xcode)
