# Personal Analyst

AI-аналитик данных: загружает CSV/Excel, держит датасет в памяти, отвечает на вопросы через OpenRouter и может возвращать текст, графики Chart.js и компактные таблицы.

## Возможности

- Загрузка `.csv`, `.xlsx`, `.xls`
- Preview первых 5 строк, типы колонок, размер датасета и `describe()`
- Чат по данным с историей диалога
- Выбор модели OpenRouter
- Рендер графиков и таблиц из `CHART:` / `TABLE:` блоков
- Подсказки следующих вопросов

## ASCII demo

```text
User: Загрузи sales.csv
App: 12 480 строк / 9 колонок

User: Покажи топ-10 по продажам
AI: Максимальные продажи сконцентрированы в ...
    [bar chart]
    [table: top 10 rows]

User: Какой месяц был лучшим?
AI: Лучший месяц: ноябрь, сумма продаж ...
```

## Быстрый старт

```bash
cp .env.example .env
# добавьте OPENROUTER_API_KEY в .env
docker compose up --build
```

Откройте `http://localhost:5173`.

Для локальной разработки без Docker:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

```bash
cd frontend
npm install
npm run dev
```

## Поддерживаемые модели

- OpenAI: GPT-4o Mini, GPT-4o
- Anthropic: Claude 3.5 Haiku, Claude Sonnet 4.5
- Google: Gemini Flash 1.5
- Meta: Llama 3.1 8B
- Mistral: Mistral 7B

## Примеры вопросов

- Покажи краткое резюме данных
- Построй график динамики
- Покажи топ-10 по продажам
- Какой месяц был лучшим?
- Какие строки выглядят необычно?
- Сравни сегменты между собой
