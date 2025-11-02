# ER-диаграмма ClientSync

## Схема базы данных

```mermaid
erDiagram
    Client ||--o{ Contract : "имеет"
    Contract ||--o{ ContractField : "содержит"

    Client {
        int id PK "Первичный ключ"
        string external_id UK "Уникальный ID из внешней системы"
        string name "Название клиента"
        string email "Email адрес"
        string phone "Телефон"
        string company "Компания"
        string source "Источник данных: crm|billing|support"
        boolean is_active "Активность клиента"
        datetime created_at "Дата создания"
        datetime updated_at "Дата обновления"
    }

    Contract {
        int id PK "Первичный ключ"
        int client_id FK "Ссылка на клиента"
        string contract_number UK "Номер контракта"
        string title "Название контракта"
        string description "Описание"
        decimal amount "Сумма контракта"
        string currency "Валюта (по умолчанию RUB)"
        date start_date "Дата начала"
        date end_date "Дата окончания"
        date signed_date "Дата подписания"
        string status "Статус: draft|active|completed|cancelled"
        boolean is_active "Активность контракта"
        datetime created_at "Дата создания"
        datetime updated_at "Дата обновления"
    }

    ContractField {
        int id PK "Первичный ключ"
        int contract_id FK "Ссылка на контракт"
        string key "Ключ поля"
        text value "Значение поля"
        string field_type "Тип: string|number|date|boolean"
        string description "Описание поля"
        boolean is_required "Обязательность поля"
        datetime created_at "Дата создания"
        datetime updated_at "Дата обновления"
    }
```

## Индексы для производительности

### Критичные индексы согласно архитектурным требованиям:

```sql
-- Индекс для дедупликации клиентов
CREATE INDEX idx_clients_external_id ON clients(external_id);

-- Составной индекс для временных запросов агрегации
CREATE INDEX idx_contracts_client_start ON contracts(client_id, start_date);

-- Индекс для быстрого поиска кастомных полей
CREATE INDEX idx_contract_fields_contract_key ON contract_fields(contract_id, key);

-- Дополнительные индексы для оптимизации
CREATE INDEX idx_clients_source ON clients(source);
CREATE INDEX idx_clients_active_source ON clients(is_active, source);
CREATE INDEX idx_contracts_status ON contracts(status);
CREATE INDEX idx_contracts_period ON contracts(start_date, end_date, status);
```

## Ограничения и валидация

### На уровне базы данных:

- `clients.external_id` — уникальный индекс
- `contracts.contract_number` — уникальный индекс
- `contract_fields(contract_id, key)` — уникальная пара

### На уровне приложения (Pydantic):

- Максимум 15 кастомных полей на контракт
- Валидация источников данных: `crm`, `billing`, `support`
- Валидация статусов контрактов: `draft`, `active`, `completed`, `cancelled`
- Проверка уникальности ключей кастомных полей

## EAV архитектура для кастомных полей

Модель `ContractField` реализует Entity-Attribute-Value паттерн:

- **Entity** — `contract_id` (ссылка на контракт)
- **Attribute** — `key` (название поля)
- **Value** — `value` (значение в текстовом формате)

Дополнительные метаданные:

- `field_type` — тип данных для валидации на уровне API
- `description` — описание поля
- `is_required` — обязательность поля
