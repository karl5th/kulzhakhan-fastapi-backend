Техническое задание (ТЗ) на разработку Backend API для сайта художника

Версия ТЗ: 1.1  
Дата: 13 апреля 2026  

### 1. Цель проекта
Разработать backend API на FastAPI для управления работами художника с полным покрытием кода тестами 100% (branch coverage).  
API обеспечивает авторизацию администратора, CRUD операций над работами, хранение файлов в MinIO и метаданных в PostgreSQL.  
Весь проект запускается через Docker Compose.

### 2. Стек технологий
- Backend: FastAPI, Uvicorn, Python 3.12  
- ORM: SQLAlchemy 2.0 + Alembic  
- Валидация: Pydantic V2  
- База данных: PostgreSQL 16  
- Хранилище файлов: MinIO (S3-совместимое)  
- Аутентификация: JWT (OAuth2PasswordBearer + bcrypt)  
- Тестирование: pytest, pytest-cov, pytest-asyncio, httpx, TestClient  
- Контейнеризация: Docker + Docker Compose  
- Дополнительно: python-dotenv, boto3/minio client, structlog  

### 3. Функциональные требования

#### 3.1. Авторизация администратора
- Один администратор (логин/пароль).  
- Эндпоинты:  
  - POST /api/admin/login — получение JWT-токена.  
  - Защищённые эндпоинты требуют заголовок Authorization: Bearer <token>.  

#### 3.2. Сущность Artwork
Поля модели:  
- id (UUID или SERIAL PRIMARY KEY)  
- title_kz, title_ru, title_en (VARCHAR(255), NOT NULL)  
- year (INTEGER)  
- size (VARCHAR(100))  
- description_kz, description_ru, description_en (TEXT)  
- main_image_key (VARCHAR(512))  
- image_urls (JSONB) — массив URL изображений  
- created_at, updated_at (TIMESTAMPTZ)  

Публичные эндпоинты:  
- GET /api/artworks — список работ с пагинацией (?page=1&limit=20, сортировка по year DESC).  
- GET /api/artworks/{id} — детальная информация.  

Админские эндпоинты (требуют JWT):  
- GET /api/admin/artworks  
- GET /api/admin/artworks/{id}  
- POST /api/admin/artworks (multipart/form-data: текстовые поля + images[] — 1–5 файлов jpg/jpeg/png/webp ≤15МБ)  
- PUT /api/admin/artworks/{id}  
- DELETE /api/admin/artworks/{id} (удаление записи и файлов из MinIO)  

#### 3.3. Работа с MinIO
- Bucket: artworks (public-read).  
- Автоматическое создание bucket при старте.  
- Генерация уникальных ключей файлов.  
- Хранение ключей и публичных URL в БД.  
- Удаление файлов при удалении работы.  

### 4. Docker Compose
Проект содержит docker-compose.yml с сервисами:  
- app (FastAPI)  
- db (PostgreSQL)  
- minio (MinIO)  

Требования:  
- Все секреты в .env файле.  
- Volumes: postgres_data, minio_data.  
- Healthchecks для всех сервисов.  
- Зависимости: app зависит от db и minio.  
- Порты: API — 8000, MinIO API — 9000, консоль — 9001.  

### 5. Тестирование (обязательное требование — 100% покрытие)
- Полное покрытие кода тестами (statements, branches, functions) — 100%.  
- Использовать pytest + pytest-cov.  
- Тесты запускаются в изолированной тестовой среде (отдельная тестовая БД и MinIO).  
- Типы тестов:  
  - Unit-тесты (сервисы, утилиты).  
  - Integration-тесты (эндпоинты с TestClient).  
  - Тесты с реальной БД (fixtures для создания/очистки данных).  
  - Тесты загрузки/удаления файлов в MinIO.  
- Fixtures: тестовая БД, тестовая сессия SQLAlchemy, клиент MinIO, авторизованный admin-токен.  
- Переопределение зависимостей в тестах (override get_db, get_minio_client и т.д.).  
- Команда для запуска: pytest --cov=. --cov-report=term-missing --cov-report=html --cov-fail-under=100  
- Тесты должны покрывать все маршруты, обработчики ошибок, валидацию, авторизацию и edge-кейсы.  

### 6. Нефункциональные требования
- OpenAPI документация (/docs, /redoc).  
- Все ответы — JSON.  
- Валидация входных данных через Pydantic.  
- Кастомные HTTPException с детальными сообщениями.  
- Логирование действий администратора.  
- Миграции БД через Alembic.  
- Поддержка CORS.  
- Структура проекта:  
  
  backend/
  ├── app/
  │   ├── main.py
  │   ├── core/
  │   ├── models/
  │   ├── schemas/
  │   ├── routers/
  │   ├── services/
  │   ├── dependencies/
  │   └── utils/
  ├── alembic/
  ├── tests/
  ├── Dockerfile
  ├── docker-compose.yml
  ├── requirements.txt
  ├── .env.example
  └── pyproject.toml или pytest.ini
  ### 7. Требования к сдаче проекта
- Код полностью покрыт тестами (100% по coverage report).  
- При запуске docker compose up --build всё работает без ошибок.  
- Swagger UI полностью функционален.  
- Тесты проходят успешно в CI-подобной среде (docker exec).  

### 8. Дополнительно (опционально на этапе расширения)
- Фильтры и поиск по работам.  
- Поддержка Accept-Language для ответов.  

ТЗ утверждено для разработки с требованием 100% тестового покрытия.