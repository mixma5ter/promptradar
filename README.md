# PromptRadar — скелет проекта на Django

![PromptRadar](docs/index.png)

Сервис еженедельного мониторинга видимости бизнеса в ответах нейросетей
(ChatGPT, Perplexity, Gemini и др.). Каждый активный промпт прогоняется через
движки, результат анализируется (упомянут ли бренд, кто конкуренты, тон),
считается Visibility Score и раз в неделю уходит отчёт на почту.

Текущая стадия — рабочий MVP-скелет:
- регистрация и вход;
- проекты с доменом, описанием бизнеса и конкурентами;
- автогенерация 5 стартовых промптов по описанию бизнеса;
- коннекторы к нейросетям: **mock** (работает без ключей) и **openai_compat**
  (любой OpenAI-совместимый API, включая российских провайдеров с оплатой в рублях);
- анализ ответов (LLM с фолбэком на регулярки), Visibility Score;
- еженедельные email-отчёты;
- лимиты тарифов (Free / Pro / Business) — биллинг пока не подключён.

## Требования

- Python 3.11+
- Git

## Установка и первый запуск

1. Распакуйте архив и перейдите в папку проекта:

   cd promptradar

2. Создайте и активируйте виртуальное окружение:

   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate

3. Установите зависимости:

   pip install -r requirements.txt

4. Скопируйте шаблон окружения и при необходимости поправьте:

   cp .env.example .env      # Windows: copy .env.example .env

   Пока можно ничего не менять: SECRET_KEY по умолчанию небезопасный, но для
   локальной разработки сойдёт (перед выкладкой на сервер замените его!).

5. Примените миграции и создайте суперпользователя:

   python manage.py migrate
   python manage.py createsuperuser

6. Запустите сервер:

   python manage.py runserver

7. Откройте http://127.0.0.1:8000 :
   - зарегистрируйтесь;
   - создайте проект: домен, описание бизнеса, конкуренты (опционально);
   - на странице проекта нажмите «Запустить проверку сейчас» — mock-движок
     выполнит все промпты и на дашборде появится Visibility Score.

Админка: http://127.0.0.1:8000/admin/ — там же можно смотреть все раны и результаты.

## Как это работает без API-ключей

Mock-движок выдаёт детерминированный «ответ нейросети»: по хэшу промпта бренд
то упоминается, то нет. Анализ ответов в mock-режиме идёт регулярками
(без второго LLM-вызова), поэтому весь цикл — раны, score, отчёт — полностью
работает локально и бесплатно.

## Подключение реальной нейросети

Заполните в .env:

    OPENAI_API_KEY=sk-...
    OPENAI_BASE_URL=https://api.openai.com/v1
    OPENAI_MODEL=gpt-4o-mini

Класс `OpenAICompatEngine` работает с любым API формата `/chat/completions`.
Для российского рынка это удобно: достаточно указать base_url провайдера
с оплатой в рублях (агрегаторы LLM-доступа, либо YandexGPT в OpenAI-совместимом
режиме). Код коннектора менять не нужно.

Отдельная дешёвая модель для анализа ответов задаётся через `ANALYSIS_MODEL`
(если пусто — используется OPENAI_MODEL).

После появления ключа в Pro/Business-тарифах к mock-движку добавится
`openai_compat` — списки движков тарифов задаются в `apps/billing/plans.py`.

## Задачи по расписанию (Celery)

В режиме DEBUG=True все задачи выполняются синхронно внутри runserver
(`CELERY_TASK_ALWAYS_EAGER`) — Redis не нужен, кнопка «Запустить проверку»
работает сразу.

Для боевого режима:

1. Установите Redis и укажите в .env:
       CELERY_BROKER_URL=redis://localhost:6379/0
   и поставьте DEBUG=0.
2. Запустите три процесса:
       python manage.py runserver
       celery -A config worker -l info
       celery -A config beat -l info

Beat выполняет по расписанию (время серверное):
- понедельник 07:00 — schedule_weekly_checks (прогоны всех проектов);
- понедельник 09:00 — send_weekly_reports_task (рассылка отчётов).

## Альтернатива Celery: cron без Redis

Если Redis ставить не хочется, задачи можно вызывать по cron:

    # crontab -e
    0 7 * * 1  /полный/путь/к/.venv/bin/python /путь/к/проекту/manage.py run_checks
    0 9 * * 1  /полный/путь/к/.venv/bin/python /путь/к/проекту/manage.py send_reports

Команда `run_checks` сама учитывает частоту проверок по тарифу
(free — раз в 30 дней, pro/business — раз в 7 дней), так что вызов по cron
ежедневно не создаст лишней нагрузки.

## Переезд на PostgreSQL (когда будете деплоить)

1. Добавьте в requirements.txt: `psycopg[binary]>=3.2`
2. Заполните в .env:

       POSTGRES_DB=promptradar
       POSTGRES_USER=promptradar
       POSTGRES_PASSWORD=пароль
       POSTGRES_HOST=127.0.0.1
       POSTGRES_PORT=5432

3. `python manage.py migrate` — схема создастся заново, данные из SQLite
   при необходимости перенесите через dumpdata/loaddata.

## Публикация на GitHub

.gitignore уже настроен (`.env`, `db.sqlite3`, `.venv` не попадут в репозиторий).

    git init
    git add .
    git commit -m "PromptRadar: начальный скелет"
    git branch -M main
    git remote add origin git@github.com:ВАШ_ЛОГИН/promptradar.git
    git push -u origin main

## Структура проекта

    config/                  настройки, urls, celery
    apps/
      accounts/              профиль пользователя, тариф
      projects/              проекты, промпты, автогенерация промптов
      engines/               коннекторы (base/mock/openai_compat), анализ ответов
      checks/                раны, результаты, score, Celery-задачи, run_checks
      reports/               еженедельные email-отчёты
      billing/               тарифы и лимиты (YandexKassa/ЮKassa — следующий шаг)

## Дорожная карта (что добавлять дальше)

1. Биллинг: ЮKassa, привязка карты, изменение тарифа в профиле.
2. Алерты: письмо при падении Visibility Score ниже порога.
3. Генератор llms.txt и аудит robots.txt на блокировку AI-краулеров.
4. Автогенерация промптов через LLM вместо шаблонов.
5. Сравнение с конкурентами (share of voice) на Pro-тарифе.
