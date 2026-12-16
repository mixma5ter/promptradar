"""Описание тарифов. Единственный источник правды по лимитам."""

PLANS = {
    "free": {
        "label": "Free",
        "max_projects": 1,
        "max_prompts": 5,
        "runs_per_day": 3,
        "engines": ["openai_compat"],
        "check_interval_days": 30,
        "price_month": 0,
    },
    "pro": {
        "label": "Pro",
        "max_projects": 1,
        "max_prompts": 50,
        "runs_per_day": 20,
        "engines": ["openai_compat"],
        "check_interval_days": 7,
        "price_month": 19,
    },
    "business": {
        "label": "Business",
        "max_projects": 3,
        "max_prompts": 150,
        "runs_per_day": 60,
        "engines": ["openai_compat"],
        "check_interval_days": 7,
        "price_month": 49,
    },
}
