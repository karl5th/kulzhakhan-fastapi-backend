# Kulzhakhan Artist Backend API

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql)](https://www.postgresql.org/)
[![MinIO](https://img.shields.io/badge/MinIO-C72E49?style=flat&logo=minio)](https://min.io/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker)](https://www.docker.com/)
[![Coverage](https://img.shields.io/badge/Coverage-100%25-brightgreen.svg)](#testing)

Backend API для сайта художника, разработанный на FastAPI. Система обеспечивает управление портфолио работ с поддержкой мультиязычности и безопасным хранением медиа-файлов.

## 🚀 Основные возможности

- **Управление работами (Artwork CRUD):** Полная поддержка метаданных на трех языках (KZ, RU, EN).
- **Хранилище медиа:** Интеграция с MinIO (S3) для хранения изображений (валидация до 15МБ, 1-5 файлов на работу).
- **Безопасность:** JWT-аутентификация для администратора.
- **Инфраструктура:** Полная контейнеризация через Docker Compose.
- **Качество кода:** 100% покрытие кода тестами (branch coverage).

## 🛠 Стек технологий

- **Язык:** Python 3.12
- **Фреймворк:** FastAPI
- **ORM:** SQLAlchemy 2.0 (Async) + Alembic
- **База данных:** PostgreSQL 16
- **S3 Хранилище:** MinIO (boto3/aioboto3)
- **Валидация:** Pydantic V2
- **Тестирование:** Pytest + Pytest-cov + HTTPX

## 📋 Требования

- Docker и Docker Compose
- Git

## ⚙️ Установка и запуск

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/karl5th/kulzhakhan-fastapi-backend.git
   cd kulzhakhan-fastapi-backend
   ```

2. **Настройте переменные окружения:**
   Скопируйте пример конфига и отредактируйте его при необходимости:
   ```bash
   cp backend/.env.example backend/.env
   ```

3. **Запустите проект:**
   ```bash
   docker compose up --build
   ```

После запуска API будет доступно по адресу: `http://localhost:8000`

## 📖 Документация API

После запуска проекта интерактивная документация доступна по ссылкам:
- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

## 🧪 Тестирование

Проект требует 100% покрытия тестами. Для запуска тестов в изолированном окружении используйте:

```bash
docker compose -f docker-compose.test.yml up --build --exit-code-from tests
```

Эта команда:
1. Запустит временные контейнеры PostgreSQL и MinIO для тестов.
2. Проведет все тесты.
3. Сгенерирует отчет о покрытии.
4. Завершится с ошибкой, если покрытие будет ниже 100%.

## 🏗 Структура проекта

```text
backend/
├── app/
│   ├── core/          # Конфигурация, БД, S3, Безопасность
│   ├── models/        # SQLAlchemy модели
│   ├── schemas/       # Pydantic схемы
│   ├── routers/       # API Эндпоинты
│   ├── services/      # Бизнес-логика (Artwork, S3)
│   ├── dependencies/  # Инъекция зависимостей
│   └── main.py        # Точка входа
├── tests/             # Pytest тесты
├── alembic/           # Миграции базы данных
├── Dockerfile         # Образ приложения
└── pytest.ini         # Конфигурация тестов
```

---
*Разработано в рамках технического задания с требованием 100% надежности.*
