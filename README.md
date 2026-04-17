# Task Tracker — проект под ЛР1–ЛР4

Готовый учебный проект на **Python**, который закрывает все требования:
- **ЛР1** — приложение работает с БД через **ORM**, есть **CRUD** и минимальный GUI.
- **ЛР2** — приложение и БД вынесены в отдельные контейнеры, используется **multi-stage build**, переменные передаются через Docker environment, есть `depends_on` и `healthcheck`.
- **ЛР3** — настроен **GitHub Actions CI/CD**: переменные вынесены в GitHub Variables/Secrets, есть функциональный тест.
- **ЛР4** — отдельный стенд с **Nginx load balancing (round robin)** и тремя нодами: при обновлении страницы показывается `Нода 1`, `Нода 2`, `Нода 3`.

## Тема проекта
**Трекер задач**.

Поля у сущности `Task`:
- `id`
- `title`
- `description`
- `is_done`
- `created_at`

## Стек
- **Backend:** FastAPI
- **ORM:** SQLAlchemy
- **GUI:** Jinja2 + HTML/CSS
- **DB:** PostgreSQL (в Docker) / SQLite (локально без Docker)
- **Контейнеризация:** Docker, Docker Compose
- **CI/CD:** GitHub Actions
- **Балансировка:** Nginx

---

## ЛР1 — запуск локально без Docker
Приложение умеет стартовать даже без PostgreSQL: по умолчанию используется SQLite.

### Команды
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Открыть в браузере:
```text
http://127.0.0.1:8000
```

Что показать на защите:
1. Создание задачи.
2. Просмотр списка задач.
3. Редактирование задачи.
4. Удаление задачи.
5. Пояснить, что доступ к БД идет через SQLAlchemy ORM (`app/models.py`, `app/database.py`).

---

## ЛР2 — Docker + PostgreSQL

### Подготовка
Скопируй шаблон переменных:
```bash
cp .env.example .env
```

### Запуск
```bash
docker compose up --build
```

Открыть:
```text
http://127.0.0.1:8000
```

### Что здесь выполняет требования ЛР2
- **Multi-stage build** — файл `Dockerfile`
- **Приложение отдельно, БД отдельно** — сервисы `web` и `db` в `docker-compose.yml`
- **Переменные передаются через Docker environment** — `.env` и секции `environment`
- **depends_on** — `web` зависит от `db`
- **healthcheck** — есть и у `db`, и у основного приложения `web`

---

## ЛР3 — GitHub Actions CI/CD
Файл пайплайна:
```text
.github/workflows/ci-cd.yml
```

### Что нужно создать в GitHub
**Repository Variables:**
- `DB_NAME`
- `DB_PORT`

**Repository Secrets:**
- `DB_USER`
- `DB_PASSWORD`

### Что делает пайплайн
1. Поднимает PostgreSQL как service container.
2. Устанавливает зависимости.
3. Запускает **функциональный тест** `tests/test_tasks.py`.
4. На ветке `main` собирает Docker image и пушит его в **GHCR**.

### Какой тест встроен
Тест:
- отправляет POST-запрос на создание задачи,
- затем проверяет, что задача появилась на главной странице.

Это полноценный функциональный тест, а не просто проверка импорта.

---

## ЛР4 — Nginx + round robin
Все файлы для ЛР4 лежат в папке:
```text
lr4/
```

### Запуск ЛР4
```bash
docker compose -f lr4/docker-compose.yml up --build
```

Открыть:
```text
http://127.0.0.1:8081
```

Обновляй одну и ту же страницу — будешь видеть:
- `Нода 1`
- `Нода 2`
- `Нода 3`

### Где настраивается балансировка
Файл:
```text
lr4/nginx/default.conf
```

В `upstream` прописаны три backend-ноды. В Nginx **round robin используется по умолчанию**, поэтому запросы будут идти по очереди.

---

## Структура проекта
```text
python_orm_crud_labs/
├── app/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── static/styles.css
│   └── templates/
├── tests/test_tasks.py
├── .github/workflows/ci-cd.yml
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── lr4/
```

---

## Что говорить при защите
- Для ЛР1: *«Я сделал веб-приложение Task Tracker на FastAPI. Для работы с БД использую SQLAlchemy ORM. На главной странице реализован полный CRUD над сущностью Task.»*
- Для ЛР2: *«Приложение и PostgreSQL вынесены в разные контейнеры. Конфигурация идет через переменные окружения. Сборка многоступенчатая. Для контейнеров настроены healthcheck и depends_on.»*
- Для ЛР3: *«CI/CD реализован через GitHub Actions. Переменные вынесены в Variables/Secrets. В пайплайне есть функциональный тест и публикация Docker image.»*
- Для ЛР4: *«Подняты три одинаковые ноды приложения и Nginx как балансировщик. При обновлении страницы видно, что запросы ходят по round robin.»*

---

## Быстрая проверка
### Проверка тестов
```bash
pytest -v
```

### Проверка health endpoint
```text
http://127.0.0.1:8000/health
```

Если нужен вариант под **GitLab CI/CD** вместо GitHub Actions, его легко сделать на основе этой же структуры.
