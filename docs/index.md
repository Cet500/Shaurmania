# Shaurmania — Шаурма для всех!

Django 6.1 проект для заказа шаурмы с доставкой.

**Backend:** SQLite3, Jinja2, aiogram 3.x Telegram-бот.  
**Поддержка:** админки, API, геоданных, системы безопасности.

## Ключевые возможности

* 🍽 Каталог шаурмы с категориями
* 🛒 Корзина покупок
* 📍 Локации доставки
* 🎁 Система промокодов со скидками
* 🏆 Достижения пользователей
* ⭐ Система отзывов
* 📸 Галерея изображений товаров
* 🎨 Адаптивные шаблоны
* 📊 Админ-панель Django

## Документация

### Начало работы

- [Структура документации](structure.md) — описание организации документации
- [Установка и настройка](installation.md) — пошаговая инструкция по установке проекта
- [Архитектура проекта](architecture.md) — обзор архитектуры и технологий

### Приложения

Документация по каждому приложению:

- **[main](applications/main/)** — основное приложение (пользователи, товары, отзывы)
- **[cart](applications/cart/)** — корзина и заказы
- **[geodata](applications/geodata/)** — геоданные и адреса
- **[security](applications/security/)** — безопасность и мониторинг
- **[api](applications/api/)** — REST API

### Разработка

Расширенное руководство для разработчиков:

- **[Начало работы](development/getting-started.md)** — настройка окружения
- **[Стиль кода](development/code-style.md)** — конвенции и стандарты
- **[Работа с моделями](development/models.md)** — создание и оптимизация моделей
- **[Работа с представлениями](development/views.md)** — views, формы, обработка ошибок
- **[Тестирование](development/testing.md)** — pytest, Factory Boy
- **[Оптимизация](development/optimization.md)** — оптимизация запросов, кэширование
- **[Отладка](development/debugging.md)** — инструменты отладки, логирование

### Справочники

- [Команды](reference/commands.md) — все команды управления проектом
- [Справка по URL](reference/urls.md) — полный список URL с описанием
- [Переменные окружения](reference/env-reference.md) — справочник по .env
- [Cookbook](reference/cookbook.md) — готовые примеры кода

### Дополнительно

- [О проекте](about.md) — общая информация о проекте

## Быстрый старт

```bash
# Клонирование репозитория
git clone https://github.com/Cet500/Shaurmania
cd Shaurmania

# Установка зависимостей в .venv
uv sync --locked
source .venv/bin/activate  # Linux/macOS
# или .\.venv\Scripts\Activate.ps1 в PowerShell

# Настройка .env файла
cp .env.example .env
# Отредактируйте .env файл

# Применение миграций
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Запуск сервера
python manage.py runserver
```

Подробнее см. [Установка и настройка](installation.md).

## Технологический стек

| Компонент                 | Технология                  |
|---------------------------|-----------------------------|
| **Backend**               | Django 6.1                  |
| **База данных**           | SQLite3                     |
| **Шаблоны**               | Jinja2 (через django-jinja) |
| **Обработка изображений** | django-imagekit             |
| **Сжатие статики**        | django-compressor           |
| **Тестирование**          | pytest, pytest-django       |
| **Боты**                  | aiogram 3.x (Telegram)      |

## Структура проекта

```
Shaurmania/
├── api/              # API приложение
├── bot/              # Telegram бот
├── cart/             # Корзина и заказы
├── geodata/          # Геоданные
├── main/             # Основное приложение
├── security/         # Безопасность
├── Shaurmania/       # Настройки проекта
├── static/           # Статические файлы
├── template/         # Jinja2 шаблоны
└── docs/             # Документация
```

Подробнее см. [Структура приложений](applications.md).

## Лицензия

См. файл [LICENSE](../LICENSE) в корне проекта.
