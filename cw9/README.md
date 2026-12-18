## Установка зависимостей

```bash
python -m pip install -r requirements.txt
```

## Запуск Flask-приложения

```bash
python -m flask --app app init-db
python -m flask --app app seed-db
python -m flask --app app run
```

## Тестирование

В проекте реализованы модульные и интеграционные тесты с использованием **pytest**:

* **Валидация данных:** проверка формата email, длины и корректности имени пользователя и пароля.
* **Авторизация и безопасность:** вход в систему с созданием сессии, защита форм от CSRF-атак и ограничение доступа для гостей.
* **Управление рецептами и БД:** просмотр рецептов (`200`, `404`), создание записей с ингредиентами и шагами приготовления (`302`, `400`), а также удаление с проверкой прав владельца (`403`).
* **Сервисный слой:** обработка бизнес-исключений (`ValidationError`, `ConflictError`, `NotFoundError`, `PermissionDeniedError`).

### Запуск тестов

```bash
python -m pytest tests/unit_tests.py -v
python -m pytest tests/endpoint_tests.py -v
python -m pytest tests/error_tests.py -v
```