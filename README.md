# Stayfinder — бронирование номеров в отелях

Веб-сервис для поиска и бронирования гостиничных номеров. Пользователь выбирает
город, даты и количество гостей, затем может создать бронирование и открыть его
подтверждение по коду.

## Запуск

```powershell
python -m pip install -r requirements.txt
python -m stayfinder
```

Откройте http://127.0.0.1:5000. SQLite-база создаётся в `instance/`.

## Структура v2

- `stayfinder/domain.py` — неизменяемые модели данных.
- `stayfinder/service.py` — поиск, валидация, расчёт стоимости и бронирование.
- `stayfinder/repository.py` — хранение и проверка доступности в SQLite.
- `stayfinder/templates/` и `stayfinder/static/` — интерфейс.
- `stayfinder/__main__.py` — точка запуска приложения.

История начинается с монолитной, но рабочей v1 в первом коммите; последующие
коммиты показывают переход к v2.

## Установка для разработки и проверки

```powershell
python -m pip install -e ".[dev]"
python -m playwright install chromium
python -m ruff check .
python -m ruff format --check .
python -m pytest
```

Для локальной блокировки коммита при ошибках линтера, форматирования или тестов:

```powershell
python scripts/install_pre_commit.py
```

CI выполняет те же проверки для Pull Request и push в `main`.

## Метрики рефакторинга

Значения Ruff — количество замечаний для правил `E,F,I,UP,B,SIM,C90`. Сложность —
наибольшее значение Radon CC для прикладных Python-модулей.

| Метрика | Было (v1) | Стало (v2) |
|---|---:|---:|
| Замечания Ruff | 53 | 0 |
| Максимальная цикломатическая сложность (Radon) | 24 | 9 |
| Модули приложения | 1 | 7 |

## Этапы и Git-флоу

| Этап | Локальная ветка | Изменение |
|---|---|---|
| v1 | `main` (первый коммит) | Рабочая монолитная версия |
| Архитектурный рефакторинг | `feature/booking-architecture` | Модели, сервис, SQLite-репозиторий и интерфейс |
| Тесты | `feature/booking-tests` | Unit- и Playwright E2E-покрытие |
| Quality Gate | `feature/quality-gate` | Ruff, CI, метрики и pre-commit |

В текущей локальной папке нет GitHub remote, поэтому GitHub Issues и Pull Request
нужно создать после подключения репозитория. Соответствующие три задачи и ветки
сохранены в локальной истории; фиктивные ссылки на PR не создаются.
