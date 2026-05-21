import json
from typing import Any

import pandas as pd


PALETTE = [
    "#7c3aed",
    "#2563eb",
    "#06b6d4",
    "#22c55e",
    "#f97316",
    "#ef4444",
    "#a855f7",
    "#14b8a6",
    "#eab308",
    "#ec4899",
]


def _json_safe(value: Any) -> Any:
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def _coerce_chart_request(chart_block: str | dict[str, Any]) -> dict[str, Any]:
    if isinstance(chart_block, dict):
        return chart_block
    return json.loads(chart_block)


def build_chart_config(df: pd.DataFrame, chart_block: str | dict[str, Any]) -> dict[str, Any] | None:
    request = _coerce_chart_request(chart_block)
    chart_type = request.get("type", "bar")
    x_col = request.get("x")
    y_col = request.get("y")
    title = request.get("title") or "График по данным"

    if not x_col or x_col not in df.columns:
        return None

    working = df.copy()
    if y_col and y_col in working.columns and pd.api.types.is_numeric_dtype(working[y_col]):
        grouped = (
            working.groupby(x_col, dropna=False)[y_col]
            .sum()
            .sort_values(ascending=False)
            .head(25)
            .reset_index()
        )
        label = y_col
        values = grouped[y_col].tolist()
    else:
        grouped = working.groupby(x_col, dropna=False).size().sort_values(ascending=False).head(25).reset_index(name="count")
        label = "Количество"
        values = grouped["count"].tolist()

    labels = [_json_safe(value) for value in grouped[x_col].astype(str).tolist()]
    values = [_json_safe(value) for value in values]
    colors = [PALETTE[index % len(PALETTE)] for index in range(len(labels))]

    dataset: dict[str, Any] = {
        "label": label,
        "data": values,
        "borderColor": "#7c3aed",
        "backgroundColor": colors if chart_type in {"bar", "pie", "doughnut"} else "rgba(124, 58, 237, 0.28)",
        "tension": 0.35,
        "fill": chart_type == "line",
    }

    return {
        "type": chart_type,
        "data": {
            "labels": labels,
            "datasets": [dataset],
        },
        "options": {
            "responsive": True,
            "maintainAspectRatio": False,
            "plugins": {
                "legend": {"labels": {"color": "#d1d5db"}},
                "title": {"display": True, "text": title, "color": "#f0f0f0"},
            },
            "scales": {
                "x": {"ticks": {"color": "#9ca3af"}, "grid": {"color": "rgba(255,255,255,0.08)"}},
                "y": {"ticks": {"color": "#9ca3af"}, "grid": {"color": "rgba(255,255,255,0.08)"}},
            },
        },
    }


def build_table_data(df: pd.DataFrame, table_block: str | dict[str, Any]) -> dict[str, Any] | None:
    request = json.loads(table_block) if isinstance(table_block, str) else table_block
    requested_columns = request.get("columns") or df.columns.tolist()
    columns = [column for column in requested_columns if column in df.columns]
    if not columns:
        columns = df.columns.tolist()

    table = df[columns].copy()
    sort_by = request.get("sort_by")
    ascending = bool(request.get("ascending", False))
    if sort_by in table.columns:
        table = table.sort_values(sort_by, ascending=ascending)

    top_n = int(request.get("top_n") or 10)
    table = table.head(max(1, min(top_n, 100)))

    return {
        "columns": columns,
        "rows": [
            {column: _json_safe(value) for column, value in row.items()}
            for row in table.to_dict(orient="records")
        ],
    }
