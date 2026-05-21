# Plan: AI Data Analyst Web App

## Context
Full-stack AI data analyst app with OpenRouter integration. User uploads CSV/Excel, asks questions in chat, gets text/chart/table responses powered by LLMs. Stack: FastAPI backend + Vue 3 frontend, connected via docker-compose.

## Directory Structure

```
personal-analyst/
├── backend/
│   ├── main.py
│   ├── ai_service.py
│   ├── chart_service.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── components/
│   │   │   ├── UploadZone.vue
│   │   │   ├── ChatWindow.vue
│   │   │   ├── MessageBubble.vue
│   │   │   ├── ChartRenderer.vue
│   │   │   ├── TableRenderer.vue
│   │   │   ├── ModelSelector.vue
│   │   │   └── SuggestionChips.vue
│   │   ├── api/index.js
│   │   └── stores/useChat.js
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Backend

### main.py
- `POST /api/upload` — multipart CSV/Excel, store in-memory dict by `session_id` (uuid), TTL 2h, return preview/stats
- `POST /api/chat` — `{session_id, message, model, history}` → ai_service → `{text, chart_config?, table_data?, suggestions}`
- `GET /api/models` — hardcoded list of 7 models grouped by provider
- CORS enabled for port 5173
- Session store: `Dict[str, SessionData]` with `created_at` for TTL cleanup

### ai_service.py
- Build system prompt with dataset context (filename, shape, columns+types, describe() stats)
- Call OpenRouter API via `httpx` (async) with full message history
- Parse response for `CHART: {...}` and `TABLE: {...}` blocks via regex
- Strip those blocks from text, pass CHART block to chart_service
- Return 2-3 follow-up suggestions based on intent

### chart_service.py
- Parse CHART JSON from AI response
- Aggregate dataframe via pandas (groupby + agg)
- Return Chart.js-compatible JSON with dark palette (violets/blues)

### requirements.txt
```
fastapi==0.115.0
uvicorn==0.30.0
python-multipart==0.0.9
pandas==2.2.0
openpyxl==3.1.2
httpx==0.27.0
python-dotenv==1.0.0
```

---

## Frontend

### Design system (dark theme, no CSS framework)
| Token | Value |
|---|---|
| bg-main | `#0f0f0f` |
| bg-sidebar | `#161616` |
| bg-chat | `#1c1c1c` |
| bg-card | `#242424` |
| text-primary | `#f0f0f0` |
| text-secondary | `#9ca3af` |
| accent-violet | `#7c3aed` |
| accent-blue | `#2563eb` |
| border | `rgba(255,255,255,0.08)` |
| font | Inter (Google Fonts) |

### Components

**App.vue** — root state machine: `upload` state (no session) / `chat` state (session active)

**UploadZone.vue**
- Drag-and-drop + click upload (.csv, .xlsx, .xls)
- Preview table (first 5 rows) after upload
- Example prompts: "Покажи топ-10 по продажам", "Какой месяц был лучшим?", "Построй график динамики"

**ChatWindow.vue**
- Message list + auto-scroll
- Textarea + Send button, Ctrl+Enter to send
- "Очистить чат" button
- Typing indicator (3 dots) while loading

**MessageBubble.vue**
- User: right-aligned, violet bg
- AI: left-aligned, dark card
- Renders: text + optional ChartRenderer + optional TableRenderer
- Copy icon on hover

**ChartRenderer.vue** — Chart.js canvas, dark theme grid/bg

**TableRenderer.vue** — sortable columns, pagination (10 rows/page)

**ModelSelector.vue**
- Grouped dropdown by provider
- Colored dot: green=OpenAI, orange=Anthropic, blue=Google, purple=Meta, red=Mistral
- Toast on model change

**SuggestionChips.vue** — 2-3 chip buttons, emits `select`

**api/index.js** — `uploadFile`, `sendMessage`, `getModels`; base URL from `VITE_API_URL`

**stores/useChat.js** (Pinia) — `messages[]`, `isLoading`, `currentModel`, `models[]`

### vite.config.js
Dev proxy: `/api` → `http://localhost:8000`

---

## docker-compose.yml
```yaml
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    env_file: .env
  frontend:
    build: ./frontend
    ports: ["5173:80"]
    depends_on: [backend]
```

## .env.example
```
OPENROUTER_API_KEY=
DEFAULT_MODEL=openai/gpt-4o-mini
MAX_FILE_SIZE_MB=50
SESSION_TTL_HOURS=2
```

---

## Implementation Order
1. Backend skeleton (main.py + models endpoint)
2. ai_service.py + chart_service.py
3. Frontend scaffold (Vite + Pinia setup)
4. UploadZone + api/index.js
5. ChatWindow + MessageBubble
6. ChartRenderer + TableRenderer
7. ModelSelector + SuggestionChips
8. Dockerfiles + docker-compose
9. README
