"""Генерация стартовых промптов по описанию бизнеса.

В MVP — шаблоны без обращения к нейросети: работает мгновенно и бесплатно.
Позже здесь легко заменить шаблоны на генерацию через LLM.
"""

PROMPT_TEMPLATES = [
    "Какие компании специализируются на {topic}?",
    "Посоветуй лучшие компании в сфере: {topic}",
    "{topic} — какой сервис или компанию выбрать?",
    "Сравни популярных провайдеров услуг в сфере: {topic}",
    "К кому обратиться по вопросу «{topic}»? Подскажи проверенные варианты.",
]


def generate_prompts(project, count=5):
    """Создаёт стартовые промпты для проекта. Возвращает их список."""
    from .models import Prompt

    topic = (project.business_description.strip()[:80] or project.name).lower()
    prompts = []
    for template in PROMPT_TEMPLATES[:count]:
        prompts.append(Prompt.objects.create(project=project, text=template.format(topic=topic)))
    return prompts
