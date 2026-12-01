# URL Shortener

Минимальный сервис коротких ссылок на Flask. `POST /shorten` с JSON `{"url": "https://..."}`
возвращает короткий код, `GET /<code>` делает редирект (302) на исходный адрес.
Ссылки хранятся в JSON-файле внутри тома `/data`, поэтому переживают перезапуск контейнера.
Эндпоинт `GET /health` возвращает 200, когда приложение готово принимать запросы
(проверяется, что хранилище читается и записывается).

## Как поднять

```bash
docker compose up -d --build
```

Сервис слушает порт 8080. Проверка:

```bash
curl http://localhost:8080/health
curl -X POST http://localhost:8080/shorten -H 'Content-Type: application/json' \
     -d '{"url": "https://example.com"}'
curl -i http://localhost:8080/<код из ответа>
```

## Как проверить локально без Docker

```bash
pip install -r requirements.txt -r requirements-dev.txt
ruff check .
pytest -q
```

CI (GitHub Actions) на каждый push прогоняет линт, тесты, собирает образ и делает
smoke-тест: поднимает контейнер и ждёт, пока `/health` ответит 200.
