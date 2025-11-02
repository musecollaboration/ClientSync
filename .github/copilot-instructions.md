# ClientSync - Инструкции для ИИ-агентов

ClientSync — это продакшн-готовая платформа агрегации клиентских данных с поддержкой кастомных контрактов и динамических полей.

## Архитектура проекта

### Структура директорий

```
app/
├── api/          # FastAPI роуты и эндпоинты
├── models/       # SQLAlchemy модели (Client, Contract, ContractField)
├── schemas/      # Pydantic схемы для валидации
├── crud/         # CRUD операции с БД
├── services/     # Бизнес-логика и агрегация данных
├── db/           # Подключение к БД и зависимости
└── utils/        # Вспомогательные функции (нормализация данных)
```

### Ключевые модели данных

- **Client** — базовая информация о клиенте
- **Contract** — контракты с поддержкой до 15 кастомных полей
- **ContractField** — EAV модель для динамических полей контрактов

## Специфика проекта

### Кастомные поля контрактов

- Максимум 15 динамических полей на контракт
- Валидация на уровне Pydantic: `Field(..., max_items=15)`
- EAV архитектура через модель `ContractField`
- Индекс `(contract_id, key)` для быстрого поиска

### SQL оптимизация

- Используй **сырой SQL с оконными функциями** вместо ORM для агрегации
- Обязательные индексы: `client_id`, `contract_id`, `start_date`, `(contract_id, key)`
- Каждый SQL запрос должен иметь обоснование в комментариях

### Нормализация данных

Функция `normalize_client_data(raw: dict, source: str) -> dict` обрабатывает:

- Источники: `crm`, `billing`, `support`
- Дубликаты через `ON CONFLICT (external_id) DO UPDATE`
- Валидация дат, типов, пустых значений

## Ключевые API эндпоинты

```python
GET /clients/{client_id}/summary    # Агрегированные данные по периоду
GET /contracts/                     # Список с фильтрами и пагинацией
POST /contracts/                    # Создание с кастомными полями
POST /webhook/data-ingest           # Импорт данных с idempotency
GET /health                         # Состояние системы
GET /metrics                        # Prometheus метрики
```

## Безопасность и аутентификация

### JWT аутентификация

- JWT токены с refresh механизмом
- Middleware для проверки токенов в `app/auth/middleware.py`
- Роли: `admin`, `analyst`, `integration`

### RBAC (Role-Based Access Control)

```python
@require_role(["admin", "analyst"])
async def get_client_summary(...):
```

### API Key для webhook

- Отдельная аутентификация для `/webhook/data-ingest`
- Header: `X-API-Key`
- Vallidация через `app/auth/api_key.py`

## Интеграция и обработка данных

### Webhook data-ingest

- Idempotency через `Idempotency-Key` header
- Валидация source: `crm`, `billing`, `support`
- Асинхронная обработка через Celery

### Celery + Redis

```python
# Структура задач
app/tasks/
├── data_processing.py    # Обработка webhook данных
├── aggregation.py        # Пересчёт агрегатов
└── cleanup.py           # Очистка старых данных
```

## Рабочие процессы

### Миграции БД

```bash
# Создание миграции
alembic revision --autogenerate -m "description"
# Применение
alembic upgrade head
```

### Тестирование

- Структура: `tests/unit/`, `tests/integration/`
- Обязательные фикстуры: `db_with_data`, `client`, `override_get_db`
- 100% покрытие критичных путей (API, агрегация, нормализация)

### Запуск разработки

```bash
docker-compose up --build
```

## Конвенции кодирования

### Dependency Injection

Используй `Depends()` для всех зависимостей:

```python
async def get_client(
    client_id: int,
    db: AsyncSession = Depends(get_db)
):
```

### Обработка ошибок

- Кастомные исключения для бизнес-логики
- `HTTPException` для API ошибок
- Логирование через `structlog` в JSON формате

### Валидация кастомных полей

```python
class ContractCreate(BaseModel):
    custom_fields: List[ContractFieldCreate] = Field(..., max_items=15)
```

## Критичные паттерны

### Агрегация данных

Всегда используй оконные функции для группировки:

```sql
SELECT
    client_id,
    COUNT(*) OVER (PARTITION BY client_id) as total_contracts,
    SUM(amount) OVER (PARTITION BY client_id ORDER BY start_date) as running_total
FROM contracts;
```

### Работа с кастомными полями

При создании контракта с кастомными полями:

1. Валидация количества полей (≤15)
2. Проверка уникальности ключей
3. Транзакционная вставка в `ContractField`

## Производительность

### Обязательные индексы

- `idx_clients_external_id` — для дедупликации
- `idx_contracts_client_start` — для временных запросов
- `idx_contract_fields_contract_key` — для поиска кастомных полей

### Redis кэширование

- Агрегационные данные: TTL 5 минут
- Ключи кэша: `agg:client:{id}:{period}`
- Инвалидация при обновлении данных клиента

```python
@cache_result("agg:client:{client_id}:{period}", ttl=300)
async def get_client_aggregation(client_id: int, period: str):
```

### Мониторинг

- Эндпоинт `/metrics` для Prometheus
- EXPLAIN ANALYZE для всех медленных запросов
- Логирование времени выполнения агрегаций

## CI/CD и деплой

### GitHub Actions

```yaml
# .github/workflows/main.yml
- Lint: black, ruff, mypy
- Test: pytest с покрытием
- Build: Docker образ
- Deploy: автоматический деплой на Render
```

### Документация и ER-диаграмма

```mermaid
# docs/er-diagram.md
erDiagram
    Client ||--o{ Contract : has
    Contract ||--o{ ContractField : contains
```

### Postman коллекция

- Файл: `docs/ClientSync.postman_collection.json`
- Environments: dev, prod
- Примеры всех API эндпоинтов с аутентификацией

Этот проект демонстрирует enterprise-подходы к архитектуре, тестированию и производительности.
