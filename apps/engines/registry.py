"""Реестр движков. Чтобы добавить новый — напишите класс и добавьте строку сюда."""
from apps.engines.mock import MockEngine
from apps.engines.openai_compat import OpenAICompatEngine

ENGINES = {
    MockEngine.name: MockEngine,
    OpenAICompatEngine.name: OpenAICompatEngine,
}


def get_engine(name):
    try:
        return ENGINES[name]()
    except KeyError:
        raise KeyError(f"Неизвестный движок: {name}")


def engine_label(name):
    return ENGINES[name].label if name in ENGINES else name
