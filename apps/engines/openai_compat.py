"""Коннектор к любому OpenAI-совместимому API.

Настраивается тремя переменными окружения:
  OPENAI_API_KEY   — ключ
  OPENAI_BASE_URL  — endpoint (по умолчанию https://api.openai.com/v1)
  OPENAI_MODEL     — модель (по умолчанию gpt-4o-mini)

Благодаря стандартному формату /chat/completions этот же класс работает
с российскими провайдерами (агрегаторы с оплатой в рублях, YandexGPT
в OpenAI-совместимом режиме и т.п.) — меняется только base_url.
"""
import os
import re

import requests

from .base import BaseEngine, EngineResponse

URL_RE = re.compile(r"https?://[^\s)\]>\"']+")


class OpenAICompatEngine(BaseEngine):
    name = "openai_compat"
    label = "OpenAI-совместимый API"

    def ask(self, prompt: str) -> EngineResponse:
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        api_key = os.getenv("OPENAI_API_KEY", "")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if not api_key:
            raise RuntimeError("Не задан OPENAI_API_KEY. Укажите ключ в .env или используйте mock-движок.")

        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
            timeout=90,
        )
        response.raise_for_status()
        data = response.json()
        text = data["choices"][0]["message"]["content"]
        return EngineResponse(text=text, sources=URL_RE.findall(text))
