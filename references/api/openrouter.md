---
title: "Как использовать OpenRouter в России | AITUNNEL Docs"
source_url: "https://docs.aitunnel.ru/api/openrouter.html"
crawled_at: "2026-05-09T15:40:03+00:00"
---

### Начать использовать
Зарегистрируйтесь и получите доступ к API за 5 минут
[Начать бесплатно](https://aitunnel.ru/panel/auth?utm_source=docs&utm_medium=referral&utm_campaign=openrouter&utm_content=start_block)
Пополнение от 299₽
# OpenRouter с AITunnel
> Отправляйте запросы напрямую в OpenRouter через AITUNNEL, используя формат моделей OpenRouter.
Вы можете отправлять запросы напрямую в OpenRouter через AITUNNEL. Работает из России без VPN, оплата в рублях. Для этого просто используйте формат модели OpenRouter в поле `model` вашего запроса, например `openai/gpt-5` или `anthropic/claude-3.5-sonnet`.
Ваш запрос будет отправлен напрямую в OpenRouter, поэтому вы можете использовать дополнительные параметры, которые существуют в OpenRouter: [OpenRouter API Reference](https://openrouter.ai/docs/api/reference/overview). Стоимость запроса в рублях будет доступна в ответе в поле `usage`.
## Примеры использования
PythonJavaScriptCURL
python
```
from openai import OpenAI

client = OpenAI(
    api_key="sk-aitunnel-xxx",  # Ваш API ключ AITUNNEL
    base_url="https://api.aitunnel.ru/v1/",
)

# Используйте формат модели OpenRouter
response = client.chat.completions.create(
    model="openai/gpt-5",  # Формат OpenRouter
    messages=[
        {"role": "user", "content": "Привет! Расскажи о себе."}
    ],
    max_tokens=1000,
)

print(response.choices[0].message.content)
```

javascript
```
const OpenAI = require("openai");

const client = new OpenAI({
  apiKey: "sk-aitunnel-xxx", // Ваш API ключ AITUNNEL
  baseURL: "https://api.aitunnel.ru/v1/",
});

// Используйте формат модели OpenRouter
const response = await client.chat.completions.create({
  model: "openai/gpt-5", // Формат OpenRouter
  messages: [{ role: "user", content: "Привет! Расскажи о себе." }],
  max_tokens: 1000,
});

console.log(response.choices[0].message.content);
```

bash
```
curl https://api.aitunnel.ru/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-aitunnel-xxx" \
  -d '{
    "model": "openai/gpt-5",
    "messages": [
      {
        "role": "user",
        "content": "Привет! Расскажи о себе."
      }
    ],
    "max_tokens": 1000
  }'
```

## Примеры моделей OpenRouter
Вы можете использовать любой формат модели OpenRouter. Вот несколько актуальных примеров:
  * `openai/gpt-5` — GPT-5 от OpenAI
  * `openai/gpt-5.2` — GPT-5.2 от OpenAI
  * `openai/gpt-4o` — GPT-4o от OpenAI
  * `anthropic/claude-sonnet-4` — Claude Sonnet 4 от Anthropic
  * `anthropic/claude-3.5-sonnet` — Claude 3.5 Sonnet от Anthropic
  * `google/gemini-2.5-flash` — Gemini 2.5 Flash от Google
  * `google/gemini-2.5-pro` — Gemini 2.5 Pro от Google
  * `deepseek/deepseek-v3.2` — DeepSeek V3.2
  * `meta-llama/llama-4-maverick` — Llama 4 Maverick от Meta

Актуальный каталог
Актуальный список моделей и цены в рублях — в [каталоге моделей AITUNNEL](../external/aitunnel-ru-models.md). Полный перечень форматов OpenRouter — на [openrouter.ai/models](https://openrouter.ai/models).
### Доступ к этому провайдеру через
Все модели провайдера доступны через единый API. Работает из России без VPN, оплата в рублях.
Единый APIОплата картой РФБез VPN
[Начать работу →](https://aitunnel.ru/panel/auth?utm_source=docs&utm_medium=referral&utm_campaign=openrouter&utm_content=cta_block)
Регистрация за 1 минуту
