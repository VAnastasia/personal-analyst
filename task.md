Создай веб-приложение AI-аналитик данных с поддержкой OpenRouter.

## Архитектура
Два сервиса через docker-compose:
1. Backend: Python + FastAPI (порт 8000)
2. Frontend: Vue 3 + Vite (порт 5173)

## Backend (FastAPI)

### API эндпоинты

`POST /api/upload`
- Принимает CSV или Excel (xlsx, xls)
- Возвращает: session_id, preview (первые 5 строк как JSON), columns, dtypes, shape, basic_stats (describe())
- Файл хранится в памяти сессии (dict по session_id, TTL 2 часа)

`POST /api/chat`
- Body: `{ session_id, message, model, history: [...] }`
- Логика:
  1. Формирует системный промпт с описанием датасета (колонки, типы, размер, stats)
  2. Определяет intent: вопрос / агрегация / визуализация / сравнение
  3. Если нужна визуализация — генерирует через chart_service
  4. Отправляет в OpenRouter с историей диалога
  5. Возвращает: `{ text, chart_config?, table_data?, suggestions }`

`GET /api/models`
- Возвращает список моделей, сгруппированных по провайдеру
- Дефолтный список (не требует запроса к OpenRouter):
  ```json
  [
    {"id": "openai/gpt-4o-mini", "name": "GPT-4o Mini", "provider": "OpenAI"},
    {"id": "openai/gpt-4o", "name": "GPT-4o", "provider": "OpenAI"},
    {"id": "anthropic/claude-3-5-haiku", "name": "Claude 3.5 Haiku", "provider": "Anthropic"},
    {"id": "anthropic/claude-sonnet-4-5", "name": "Claude Sonnet 4.5", "provider": "Anthropic"},
    {"id": "google/gemini-flash-1.5", "name": "Gemini Flash 1.5", "provider": "Google"},
    {"id": "meta-llama/llama-3.1-8b-instruct", "name": "Llama 3.1 8B", "provider": "Meta"},
    {"id": "mistralai/mistral-7b-instruct", "name": "Mistral 7B", "provider": "Mistral"}
  ]

### Системный промпт (ai_service.py)
Ты — аналитик данных. У тебя есть датасет:
- Название: {filename}
- Размер: {rows} строк, {cols} колонок
- Колонки: {columns_with_types}
- Статистика: {basic_stats}

Отвечай на вопросы пользователя по данным.
Если нужна визуализация, добавь в ответ блок:
CHART: {"type": "bar|line|pie|scatter", "x": "column_name", "y": "column_name", "title": "..."}
Если нужна таблица, добавь:
TABLE: {"columns": [...], "top_n": 10, "sort_by": "column", "ascending": false}
Отвечай кратко и по делу. Используй конкретные цифры из данных.

chart_service.py
Парсит CHART-блок из ответа ИИ, выполняет агрегацию через Pandas, возвращает Chart.js-совместимый JSON:
{
  "type": "bar",
  "data": {
    "labels": [...],
    "datasets": [{"label": "...", "data": [...], "backgroundColor": [...]}]
  },
  "options": {"responsive": true, "plugins": {"title": {"display": true, "text": "..."}}}
}

.env.example
OPENROUTER_API_KEY=
DEFAULT_MODEL=openai/gpt-4o-mini
MAX_FILE_SIZE_MB=50
SESSION_TTL_HOURS=2

## Frontend (Vue 3 + Vite)
Структура
frontend/
  src/
    App.vue
    components/
      UploadZone.vue      # загрузка файла + превью таблицы
      ChatWindow.vue      # история сообщений
      MessageBubble.vue   # одно сообщение (текст / таблица / график)
      ChartRenderer.vue   # Chart.js рендер по config
      TableRenderer.vue   # таблица с сортировкой
      ModelSelector.vue   # дропдаун выбора модели
      SuggestionChips.vue # быстрые вопросы-подсказки
    api/index.js
    stores/useChat.js     # Pinia
  vite.config.js

## Логика интерфейса
Состояние 1 — нет файла: Центральная зона загрузки. Под ней — примеры что можно спросить: "Покажи топ-10 по продажам", "Какой месяц был лучшим?", "Построй график динамики".
Состояние 2 — файл загружен: Левая панель (280px): инфо о файле (название, размер, строк/столбцов), превью первых 5 строк, кнопка "Сменить файл", ModelSelector. Правая панель: чат.
ChatWindow: Сообщения пользователя — справа, ИИ — слева. В сообщении ИИ может быть:
Просто текст
Текст + график (Chart.js, встроенный в пузырь)
Текст + таблица (компактная, с пагинацией)
Текст + график + таблица Под каждым ответом ИИ — SuggestionChips с 2–3 следующими вопросами.
ModelSelector: Красивый дропдаун с группировкой по провайдеру. Рядом — маленькая иконка провайдера (цветной кружок: зелёный OpenAI, оранжевый Anthropic, синий Google и т.д.). Текущая модель видна в свёрнутом состоянии. При смене модели — тост "Модель изменена: GPT-4o Mini".
UX детали:
Стриминг ответа (typing effect через SSE или поллинг)
Индикатор загрузки в пузыре ИИ (три точки)
Кнопка "Очистить чат"
Ctrl+Enter для отправки
Автоскролл вниз при новом сообщении
Копирование текста ответа кликом на иконку

## Дизайн
Тёмная тема, такой же стиль что и MeetingLens. Фон чата чуть светлее основного фона. Графики — в тёмной палитре Chart.js (фиолетовые/синие акценты).
docker-compose.yml
Два сервиса: frontend, backend. Нет БД — данные в памяти.

## README.md
Описание и возможности
GIF или ASCII демо диалога
Быстрый старт
Список поддерживаемых моделей
Примеры вопросов к данным

