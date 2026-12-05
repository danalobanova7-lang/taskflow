# TaskFlow API

HTTP-запрос проходит через Pydantic-схему и роутер ресурса. Роутер получает отдельную синхронную сессию SQLAlchemy и возвращает модель ответа. PostgreSQL обеспечивает ограничения и каскады.

| Модуль | Вход | Результат и проверка |
|---|---|---|
| app/routers, app/schemas | HTTP под /v1 | JSON пяти ресурсов, проверяется тестами API |
| app/database, app/models | DATABASE_URL, операции роутеров | транзакции PostgreSQL, проверяются конфликтами и удалением |
| alembic | текущая версия схемы | пять таблиц и связи, проверяются циклом миграций |
| app/main, app/logging_setup | HTTP, LOG_LEVEL | /health, /docs и журнал контейнера |
| Docker Compose, GitHub Actions | исходники | запуск приложения и проверки style, analysis, tests |
