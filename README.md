# Rehearsal Room Booking Server

Серверное приложение для бронирования репетиционных комнат.

## Стек технологий
- Python 3.12, FastAPI, SQLAlchemy, SQLite
- Тестирование: pytest
- Линтер: ruff
- CI/CD: GitHub Actions, Docker, GitHub Container Registry (ghcr.io), GitHub Pages

## Запуск через Docker

```shell
docker run --rm -p 8000:8000 ghcr.io/nstshkr/booking-server:latest
```
Сервер будет доступен по адресу http://localhost:8000, интерактивная документация API — http://localhost:8000/docs.

Документация API (Swagger UI)
https://nstshkr.github.io/booking-server/

Запуск локально (разработка)
```shell
cd backend
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Тесты и проверки
```shell
cd backend
pytest -q
ruff check .
```
CI/CD
При Pull Request: .github/workflows/ci.yml (линтер + тесты)

При push в main:

 - .github/workflows/publish-image.yml — сборка и публикация образа в ghcr.io

 - .github/workflows/deploy-docs.yml — публикация Swagger UI на GitHub Pages
