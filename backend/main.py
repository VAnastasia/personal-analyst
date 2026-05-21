import os
import time
import uuid
from io import BytesIO
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai_service import DatasetContext, ask_openrouter


load_dotenv()

app = FastAPI(title="Personal Analyst API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SESSION_TTL_SECONDS = int(float(os.getenv("SESSION_TTL_HOURS", "2")) * 3600)
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE_MB", "50")) * 1024 * 1024
SESSIONS: dict[str, dict[str, Any]] = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str
    model: str | None = None
    history: list[dict[str, str]] = Field(default_factory=list)


def cleanup_sessions() -> None:
    now = time.time()
    expired = [session_id for session_id, value in SESSIONS.items() if now - value["created_at"] > SESSION_TTL_SECONDS]
    for session_id in expired:
        SESSIONS.pop(session_id, None)


def json_safe(value: Any) -> Any:
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def dataframe_payload(df: pd.DataFrame, filename: str) -> dict[str, Any]:
    preview = [
        {column: json_safe(value) for column, value in row.items()}
        for row in df.head(5).to_dict(orient="records")
    ]
    raw_stats = df.describe(include="all").fillna("").to_dict()
    stats = {
        column: {metric: json_safe(value) for metric, value in values.items()}
        for column, values in raw_stats.items()
    }
    return {
        "filename": filename,
        "preview": preview,
        "columns": df.columns.tolist(),
        "dtypes": {column: str(dtype) for column, dtype in df.dtypes.items()},
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "basic_stats": stats,
    }


async def read_dataframe(file: UploadFile) -> pd.DataFrame:
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Файл слишком большой")

    filename = file.filename or ""
    suffix = filename.lower().rsplit(".", 1)[-1]
    buffer = BytesIO(content)

    try:
        if suffix == "csv":
            return pd.read_csv(buffer)
        if suffix in {"xlsx", "xls"}:
            return pd.read_excel(buffer)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Не удалось прочитать файл: {exc}") from exc

    raise HTTPException(status_code=400, detail="Поддерживаются только CSV, XLSX и XLS")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/models")
async def get_models() -> list[dict[str, str]]:
    return [
        {"id": "openai/gpt-4o-mini", "name": "GPT-4o Mini", "provider": "OpenAI"},
        {"id": "openai/gpt-4o", "name": "GPT-4o", "provider": "OpenAI"},
        {"id": "anthropic/claude-3-5-haiku", "name": "Claude 3.5 Haiku", "provider": "Anthropic"},
        {"id": "anthropic/claude-sonnet-4-5", "name": "Claude Sonnet 4.5", "provider": "Anthropic"},
        {"id": "google/gemini-flash-1.5", "name": "Gemini Flash 1.5", "provider": "Google"},
        {"id": "meta-llama/llama-3.1-8b-instruct", "name": "Llama 3.1 8B", "provider": "Meta"},
        {"id": "mistralai/mistral-7b-instruct", "name": "Mistral 7B", "provider": "Mistral"},
    ]


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)) -> dict[str, Any]:
    cleanup_sessions()
    df = await read_dataframe(file)
    if df.empty:
        raise HTTPException(status_code=400, detail="Файл не содержит строк")

    session_id = str(uuid.uuid4())
    payload = dataframe_payload(df, file.filename or "dataset")
    SESSIONS[session_id] = {"created_at": time.time(), "dataframe": df, **payload}
    return {"session_id": session_id, **payload}


@app.post("/api/chat")
async def chat(request: ChatRequest) -> dict[str, Any]:
    cleanup_sessions()
    session = SESSIONS.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена или истекла")

    context = DatasetContext(
        filename=session["filename"],
        dataframe=session["dataframe"],
        shape=(session["shape"]["rows"], session["shape"]["columns"]),
        columns=session["columns"],
        dtypes=session["dtypes"],
        basic_stats=session["basic_stats"],
    )

    try:
        return await ask_openrouter(context, request.message, request.model or "", request.history)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ошибка OpenRouter: {exc}") from exc
