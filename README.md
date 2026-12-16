# PromptRadar — видимость вашего бренда в ответах нейросетей

![PromptRadar](docs/index.PNG)

Ваши клиенты всё чаще спрашивают о товарах и услугах не у поисковика, а у ChatGPT,
Perplexity или Яндекс AI. Нейросеть отвечает и называет чьи-то компании — вопрос
один: назовёт она вас или конкурента. PromptRadar отвечает на этот вопрос
автоматически: прогоняет вопросы клиентов через нейросети, находит упоминания
бренда, конкурентов и ссылок, считает Visibility Score и раз в неделю присылает
отчёт на почту.

**Сервис запущен и работает в продакшене

## Что уже реализовано

- регистрация с подтверждением email (письма через SMTP);
- проекты: домен, описание бизнеса, конкуренты;
- автогенерация 5 стартовых промптов по описанию бизнеса;
- коннекторы к нейросетям: **mock** (работает без ключей — идеален для быстрого
  старта и тестов) и **openai_compat** (любой OpenAI-совместимый API, включая
  российских провайдеров с оплатой в рублях);
- анализ ответов: LLM с фолбэком на регулярки — определяет упоминание бренда,
  конкурентов, цитирование сайта и тон;
- **Visibility Score** — процент проверок, в которых бренд упомянут;
- еженедельные email-отчёты с полными ответами нейросетей;
- лимиты тарифов (Free / Pro / Business), биллинг на подходе;
- продакшен-инфраструктура: Nginx + Gunicorn + systemd, деплой через git.

## Стек

Python 3.11, Django, Celery + Redis, PostgreSQL (готовность к переезду), Nginx,
Gunicorn, systemd. Интеграции: OpenAI-совместимые API, SMTP.

## Требования

- Python 3.11+
- Git

## Установка и первый запуск

1. Клонируйте проект и перейдите в папку:

       git clone https://github.com/ВАШ_ЛОГИН/promptradar.git
       cd promptradar

2. Создайте и активируйте виртуальное окружение:

       python -m venv .venv
       # Windows:
       .venv\Scripts\activate
       # macOS/Linux:
       source .venv/bin/activate

3. Установите зависимости:

       pip install -r requirements.txt

4. Скопируйте шаблон окружения:

       cp .env.example .env      # Windows: copy .env.example .env

   Для локальной разработки можно ничего не менять: SECRET_KEY по умолчанию
   небезопасный, но для разработки сойдёт (перед выкладкой на сервер замените!).

5. Примените миграции и создайте суперпользователя:

       python manage.py migrate
       python manage.py createsuperuser

6. Запустите сервер:

       python manage.py runserver

7. Откройте http://127.0.0.1:8000 :
   - зарегистрируйтесь и подтвердите email;
   - создайте проект: домен, описание бизнеса, конкуренты (опционально);
   - нажмите «Запустить проверку сейчас» — mock-движок выполнит все промпты,
     и на дашборде появится Visibility Score.

Админка: http://127.0.0.1:8000/admin/ — там же можно смотреть все прогоны
и результаты.

## Как это работает без API-ключей

Mock-движок выдаёт детерминированный «ответ нейросети»: по хэшу промпта бренд
то упоминается, то нет. Анализ ответов в mock-режиме идёт регулярками
(без второго LLM-вызова), поэтому весь цикл — прогоны, score, отчёт — полностью
работает локально и бесплатно. Удобно, чтобы понять продукт до покупки ключей.

## Подключение реальной нейросети

Заполните в .env:

    OPENAI_API_KEY=sk-...
    OPENAI_BASE_URL=https://api.openai.com/v1
    OPENAI_MODEL=gpt-4o-mini

Класс `OpenAICompatEngine` работает с любым API формата `/chat/completions`.
Для российского рынка это удобно: достаточно указать base_url провайдера
с оплатой в рублях (агрегаторы LLM-доступа либо YandexGPT в OpenAI-совместимом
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
(free — раз в 30 дней, pro/business — раз в 7 дней), так что ежедневный вызов
по cron не создаёт лишней нагрузки.

## Продакшен-деплой

Проект развёрнут на VPS: Nginx раздаёт статику и проксирует на Gunicorn,
приложение работает как systemd-сервис (`promptradar`), статические файлы
собираются через `collectstatic` (`STATICFILES_DIRS` → `staticfiles/`).
Настроены: firewall, отправка писем через SMTP (Яндекс) с таймаутом,
SSL-сертификат, favicon и PWA-иконки.

Краткий порядок обновления на сервере:

    git pull
    pip install -r requirements.txt   # если менялись зависимости
    python manage.py migrate          # если есть новые миграции
    python manage.py collectstatic --noinput
    sudo systemctl restart promptradar

## Переезд на PostgreSQL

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

.gitignore настроен: `.env`, `db.sqlite3`, `.venv` и `staticfiles/` не попадают
в репозиторий, при этом исходники статики (`static/`) коммитятся — включая
иконки.

    git init
    git add .
    git commit -m "PromptRadar: запуск MVP"
    git branch -M main
    git remote add origin git@github.com:ВАШ_ЛОГИН/promptradar.git
    git push -u origin main

## Структура проекта

    config/                  настройки, urls, celery
    apps/
      accounts/              профиль пользователя, тариф, регистрация с email
      projects/              проекты, промпты, автогенерация промптов
      engines/               коннекторы (base/mock/openai_compat), анализ ответов
      checks/                прогоны, результаты, score, Celery-задачи, run_checks
      reports/               еженедельные email-отчёты
      billing/               тарифы и лимиты (ЮKassa — следующий шаг)
    static/                  иконки и статика сайта
    templates/               шаблоны

## Дорожная карта

1. Биллинг: ЮKassa, привязка карты, смена тарифа в профиле.
2. Алерты: письмо при падении Visibility Score ниже порога.
3. Генератор llms.txt и аудит robots.txt на блокировку AI-краулеров.
4. Автогенерация промптов через LLM вместо шаблонов.
5. Сравнение с конкурентами (share of voice) на Pro-тарифе.
