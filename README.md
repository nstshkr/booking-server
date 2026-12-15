# Rehearsal Room Booking Server

Серверное приложение для бронирования репетиционных комнат.

## Стек
- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- Pytest, Ruff

## Документация (Swagger UI)
https://nstshkr.github.io/booking-server/

## Docker-образ
```bash
docker pull ghcr.io/nstshkr/booking-server:latest
docker run -p 8000:8000 ghcr.io/nstshkr/booking-server:latest