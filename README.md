# taskflow
Учебный репозиторий по курсу Интернет-технологии

## Запуск API

В корне проекта выполните `docker compose up --build`. PostgreSQL 16 хранит данные в именованном томе. API применяет миграции и открывает [Swagger UI](http://localhost:8000/docs). Для остановки с сохранением данных используйте `docker compose down`.

Примеры в PowerShell:

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/v1/projects -Method Post -ContentType application/json -Body '{"name":"Course"}'
Invoke-RestMethod http://localhost:8000/v1/projects
```

Compose использует учебные значения по умолчанию. Настройки PostgreSQL, порт API и уровень логирования можно задать в локальном .env по образцу .env.example. Для запуска Python вне Docker задайте DATABASE_URL в окружении.

## Проверки

Установите инструменты командой `python -m pip install -r requirements-dev.txt`. Выполните `ruff format --check .` и `ruff check .`. Направьте DATABASE_URL на отдельную пустую тестовую базу PostgreSQL 16. На этой базе выполните:

```sh
alembic upgrade head
alembic downgrade base
alembic upgrade head
alembic upgrade head
alembic check
python -m pytest
```

## Демонстрация логирования

```sh
docker compose exec -e LOG_LEVEL=DEBUG api python -m app.logging_setup
docker compose logs api
```

Первая команда выводит пять учебных сообщений в отдельном процессе. Вторая показывает журнал работающего API. LOG_LEVEL задаёт минимальный уровень. StreamHandler пишет в stderr контейнера. Форматтер выводит уровень, имя логгера и сообщение. Для исключений сохраняются кадры стека и тип ошибки без текста ошибки драйвера. logger.error сообщает об ошибке, а logger.exception внутри except дополнительно захватывает текущее исключение и его стек. [Справочник Python 3.12 по logging](https://docs.python.org/3.12/library/logging.html#logger-objects).

Основой API и миграции послужил [учебный TaskFlow владельца образца](https://github.com/SchwartzMax/taskflow-api). Подготовка и проверка изменений выполнены с помощью Codex.
