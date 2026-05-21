import json
import os
import re
from dataclasses import dataclass
from typing import Any

import httpx
import pandas as pd

from chart_service import build_chart_config, build_table_data


CHART_RE = re.compile(r"CHART:\s*(\{.*?\})(?=\s*(?:TABLE:|$))", re.DOTALL)
TABLE_RE = re.compile(r"TABLE:\s*(\{.*?\})(?=\s*(?:CHART:|$))", re.DOTALL)


@dataclass
class DatasetContext:
    filename: str
    dataframe: pd.DataFrame
    shape: tuple[int, int]
    columns: list[str]
    dtypes: dict[str, str]
    basic_stats: dict[str, Any]


def _compact_stats(stats: dict[str, Any], max_columns: int = 20) -> dict[str, Any]:
    compact: dict[str, Any] = {}
    for index, (column, values) in enumerate(stats.items()):
        if index >= max_columns:
            break
        compact[column] = values
    return compact


def build_system_prompt(context: DatasetContext) -> str:
    columns_with_types = ", ".join(f"{column} ({dtype})" for column, dtype in context.dtypes.items())
    stats = json.dumps(_compact_stats(context.basic_stats), ensure_ascii=False, default=str)
    return f"""Ты — аналитик данных. У тебя есть датасет:
- Название: {context.filename}
- Размер: {context.shape[0]} строк, {context.shape[1]} колонок
- Колонки: {columns_with_types}
- Статистика: {stats}

Отвечай на вопросы пользователя по данным. Используй конкретные цифры, если они есть в статистике.
Если нужна визуализация, добавь в ответ отдельный блок:
CHART: {{"type": "bar|line|pie|scatter", "x": "column_name", "y": "column_name", "title": "..."}}
Если нужна таблица, добавь:
TABLE: {{"columns": ["..."], "top_n": 10, "sort_by": "column", "ascending": false}}
Отвечай кратко и по делу на русском языке."""


def detect_intent(message: str) -> str:
    text = message.lower()
    if any(word in text for word in ["граф", "chart", "визуал", "динамик", "построй", "plot"]):
        return "визуализация"
    if any(word in text for word in ["топ", "top", "сорт", "таблиц", "список"]):
        return "таблица"
    if any(word in text for word in ["сравни", "compare", "лучше", "хуже"]):
        return "сравнение"
    if any(word in text for word in ["сумм", "средн", "максим", "миним", "агрег"]):
        return "агрегация"
    return "вопрос"


def make_suggestions(intent: str, columns: list[str]) -> list[str]:
    numeric_hint = columns[1] if len(columns) > 1 else columns[0]
    first = columns[0]
    suggestions_by_intent = {
        "визуализация": [f"Покажи распределение по {first}", f"Построй топ-10 по {numeric_hint}", "Какие есть заметные пики?"],
        "таблица": [f"Отсортируй по {numeric_hint}", "Покажи первые 10 строк", "Какие строки выглядят необычно?"],
        "сравнение": [f"Сравни значения по {first}", "Где максимальная разница?", "Что изменилось сильнее всего?"],
        "агрегация": [f"Посчитай сумму по {first}", f"Найди среднее по {numeric_hint}", "Покажи ключевые метрики"],
        "вопрос": ["Покажи краткое резюме данных", "Какие колонки самые важные?", "Построй график динамики"],
    }
    return suggestions_by_intent.get(intent, suggestions_by_intent["вопрос"])[:3]


def parse_ai_response(content: str, dataframe: pd.DataFrame) -> dict[str, Any]:
    chart_config = None
    table_data = None

    chart_match = CHART_RE.search(content)
    if chart_match:
        try:
            chart_config = build_chart_config(dataframe, chart_match.group(1))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            chart_config = None

    table_match = TABLE_RE.search(content)
    if table_match:
        try:
            table_data = build_table_data(dataframe, table_match.group(1))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            table_data = None

    text = CHART_RE.sub("", content)
    text = TABLE_RE.sub("", text).strip()
    return {"text": text, "chart_config": chart_config, "table_data": table_data}


async def ask_openrouter(context: DatasetContext, message: str, model: str, history: list[dict[str, str]]) -> dict[str, Any]:
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    intent = detect_intent(message)
    suggestions = make_suggestions(intent, context.columns)

    if not api_key:
        return {
            "text": "OpenRouter API ключ не настроен. Добавьте OPENROUTER_API_KEY в .env и перезапустите backend.",
            "chart_config": None,
            "table_data": None,
            "suggestions": suggestions,
        }

    messages = [{"role": "system", "content": build_system_prompt(context)}]
    for item in history[-12:]:
        role = item.get("role")
        content = item.get("content")
        if role in {"user", "assistant"} and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": f"Intent: {intent}\nВопрос: {message}"})

    headers = {
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": os.getenv("OPENROUTER_REFERER", "http://localhost:5173"),
        "X-Title": os.getenv("OPENROUTER_APP_NAME", "Personal Analyst"),
    }
    payload = {"model": model or os.getenv("DEFAULT_MODEL", "openai/gpt-4o-mini"), "messages": messages, "temperature": 0.2}

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"]
    parsed = parse_ai_response(content, context.dataframe)
    parsed["suggestions"] = suggestions
    return parsed
