"""Базовый интерфейс коннектора к нейросети.

Каждый движок реализует один метод ask(). Если платформа поменяет API —
правим один файл, остальной продукт не трогаем.
"""
from dataclasses import dataclass, field


@dataclass
class EngineResponse:
    text: str
    sources: list = field(default_factory=list)


class BaseEngine:
    name = "base"
    label = "Базовый движок"

    def __init__(self, config=None):
        # config приходит из проекта: имя бренда, домен, конкуренты
        self.config = config or {}

    def ask(self, prompt: str) -> EngineResponse:
        raise NotImplementedError
