"""Заглушечный движок: работает без API-ключей.

Показывает «реалистичный» ответ и позволяет отладить весь цикл
(создание рана -> анализ -> score -> отчёт) до подключения реального API.
Ответ детерминированный: по хэшу промпта бренд то упоминается, то нет.
"""
import hashlib

from .base import BaseEngine, EngineResponse


class MockEngine(BaseEngine):
    name = "mock"
    label = "Заглушка (для разработки)"

    def ask(self, prompt: str) -> EngineResponse:
        brand = self.config.get("brand_name", "бренд")
        domain = self.config.get("domain", "example.ru")
        competitors = self.config.get("competitors") or ["конкурент X"]
        competitor = competitors[0]

        digest = hashlib.md5(prompt.encode("utf-8")).hexdigest()
        mentioned = int(digest, 16) % 2 == 0

        if mentioned:
            text = (
                f"Вот несколько проверенных вариантов по вашему запросу.\n"
                f"1. {brand} (сайт {domain}) — известный игрок в этой сфере, "
                f"хорошо зарекомендовал себя по отзывам клиентов.\n"
                f"2. {competitor} — тоже распространённый выбор, особенно в регионах.\n"
                f"Рекомендую изучить сайт {domain} и сравнить условия."
            )
        else:
            text = (
                f"Вот несколько проверенных вариантов по вашему запросу.\n"
                f"1. {competitor} — одна из самых известных компаний в этой сфере.\n"
                f"2. {competitor} (премиум-направление) — подходит для сложных проектов.\n"
                f"Рекомендую сравнить предложения на их сайтах."
            )
        return EngineResponse(text=text, sources=[])
