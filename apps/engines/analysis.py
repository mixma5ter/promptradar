"""Анализ ответа нейросети: упоминался ли бренд, кого цитировала, тон.

Сначала пробуем анализ через LLM (дёшево и точнее регулярных выражений),
при любой ошибке падаем на простой поиск по подстрокам — продукт не ломается.
"""
import json
import logging
import os
import re

import requests

logger = logging.getLogger(__name__)

ANALYSIS_SYSTEM_PROMPT = (
    "Ты анализируешь ответы ИИ-ассистентов. Верни строго JSON без пояснений со ключами: "
    '"brand_mentioned": bool, "brand_cited": bool, "cited_url": строка или пустая строка, '
    '"competitors_mentioned": массив строк, "sentiment": "positive" | "neutral" | "negative".'
)

JSON_RE = re.compile(r"\{.*\}", re.DOTALL)


def _llm_analyze(prompt_text, response_text, brand_name, domain, competitors):
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    api_key = os.getenv("OPENAI_API_KEY", "")
    model = os.getenv("ANALYSIS_MODEL") or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    user_content = (
        f"Вопрос пользователя: {prompt_text}\n\n"
        f"Ответ ассистента:\n{response_text}\n\n"
        f"Бренд: {brand_name} (домен {domain})\n"
        f"Конкуренты для проверки: {', '.join(competitors) if competitors else 'нет данных'}"
    )
    response = requests.post(
        f"{base_url}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": ANALYSIS_SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            "temperature": 0,
        },
        timeout=60,
    )
    response.raise_for_status()
    raw = response.json()["choices"][0]["message"]["content"]
    # модели иногда оборачивают JSON в ```...``` — убираем
    match = JSON_RE.search(raw)
    if not match:
        raise ValueError("LLM не вернула JSON")
    return json.loads(match.group(0))


def _regex_analyze(response_text, brand_name, domain, competitors):
    haystack = response_text.lower()
    tokens = [brand_name.lower()]
    if domain:
        tokens.append(domain.lower().replace("www.", ""))
    brand_mentioned = any(t and t in haystack for t in tokens)
    competitors_mentioned = [c for c in competitors if c.lower() in haystack]
    return {
        "brand_mentioned": brand_mentioned,
        "brand_cited": False,
        "cited_url": "",
        "competitors_mentioned": competitors_mentioned,
        "sentiment": "neutral",
    }


def analyze_response(prompt_text, response_text, brand_name, domain="", competitors=None):
    """Возвращает словарь с результатами анализа (совпадает по ключам с CheckResult)."""
    competitors = competitors or []
    if os.getenv("OPENAI_API_KEY"):
        try:
            data = _llm_analyze(prompt_text, response_text, brand_name, domain, competitors)
            data.setdefault("brand_mentioned", False)
            data.setdefault("brand_cited", False)
            data.setdefault("cited_url", "")
            data.setdefault("competitors_mentioned", [])
            data.setdefault("sentiment", "neutral")
            data["analysis_method"] = "llm"
            return data
        except Exception:
            logger.exception("LLM-анализ не удался, используется regex-фолбэк")
    result = _regex_analyze(response_text, brand_name, domain, competitors)
    result["analysis_method"] = "regex"
    return result
