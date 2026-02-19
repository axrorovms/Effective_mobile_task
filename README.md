# Effective Mobile Task - Пользовательская Система Аутентификации

Этот проект реализует пользовательскую систему аутентификации и авторизации с использованием Django и Django Rest Framework (DRF), поддерживаемую PostgreSQL (в Docker) или SQLite (локально).

## Особенности

- **Пользовательская модель пользователя**: Использует `AbstractBaseUser` с поддержкой мягкого удаления (`is_active`).
- **JWT Аутентификация**: Реализована с нуля с использованием `pyjwt` (без использования готовых оберток типа simplejwt).
- **Ролевая модель доступа (RBAC)**:
  - Динамические правила, определенные в базе данных (`AccessRoleRule`).
  - Управление правами через API администратора.
  - Гранулированный контроль: Чтение/Создание/Обновление/Удаление (Свои vs Все).
- **Макет бизнес-логики**:
  - Ресурсы `Orders` и `Products` для демонстрации RBAC.
- **Docker**: Полная среда с использованием `docker-compose`.
- **Документация API**: Встроенная поддержка Swagger и ReDoc.

## Установка и Запуск

### Предварительные требования

- Python 3.10+
- Docker и Docker Compose (рекомендуется для PostgreSQL)

### Локальная установка (SQLite)

1.  Создайте виртуальное окружение:
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```
2.  Установите зависимости:
    ```bash
    pip install -r requirements.txt
    ```
3.  Примените миграции:
    ```bash
    python manage.py migrate
    ```
4.  Инициализируйте данные (Роли, Ресурсы, Правила, Тестовые пользователи):
    ```bash
    python manage.py init_data
    ```
5.  Запустите сервер:
    ```bash
    python manage.py runserver
    ```

### Запуск в Docker

1.  Сборка и запуск:
    ```bash
    docker-compose up --build
    ```
2.  Инициализация данных (в отдельном терминале, когда контейнеры запущены):
    ```bash
    docker-compose exec web python manage.py migrate
    docker-compose exec web python manage.py init_data
    ```

## Тестирование

Запуск модульных тестов с отчетом о покрытии:

```bash
pytest
```

## API Эндпоинты

### Документация
- `GET /swagger/` - Swagger UI (интерактивная документация)
- `GET /redoc/` - ReDoc

### Аутентификация
- `POST /api/auth/register/` - Регистрация нового пользователя
- `POST /api/auth/login/` - Вход (возвращает JWT токены)
- `POST /api/auth/logout/` - Выход
- `GET/PUT /api/auth/profile/` - Профиль пользователя
- `DELETE /api/auth/delete/` - Мягкое удаление аккаунта

### Бизнес-ресурсы (Требуется авторизация)
- `GET /api/business/orders/` - Список заказов (фильтрация по RBAC)
- `GET /api/business/products/` - Список продуктов

### Администрирование (Только роль Admin)
- `GET/POST /api/auth/admin/roles/` - Управление ролями
- `GET/POST /api/auth/admin/resources/` - Управление ресурсами
- `GET/POST /api/auth/admin/rules/` - Управление правилами доступа

## Архитектура

- **Core App**: Обрабатывает пользователей, аутентификацию и логику RBAC.
  - `middleware.py`: Пользовательский JWT Middleware.
  - `permissions.py`: Движок `RoleBasedPermission`.
- **Business App**: Реализация макетов бизнес-ресурсов.

## Качество кода

Проект следует стандартам PEP 8 и использует инструменты для поддержания качества кода:

- **flake8**: Линтер для проверки стиля кода.
- **isort**: Утилита для сортировки импортов.
- **pre-commit**: Инструмент для автоматического запуска проверок перед коммитом.

### Настройка Pre-commit

Чтобы активировать автоматические проверки при каждом коммите:

1.  Установите pre-commit:
    ```bash
    pip install pre-commit
    ```
2.  Установите хуки:
    ```bash
    pre-commit install
    ```

Теперь при попытке коммита (`git commit`) будут автоматически запускаться проверки. Если найдена ошибка, коммит будет отклонен, и вам нужно будет исправить код (или добавить исправленные файлы, если pre-commit исправил их за вас).
