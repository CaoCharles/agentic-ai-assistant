# ReAct AI Assistant

一個基於 ReAct (Reasoning + Acting) 思考模式的個人 AI 助理系統。

## 功能特色

### 核心功能
- **ReAct 引擎**: 實現 Thought → Action → Observation 循環推理
- **多 Agent 系統**: 支援多個專業 Agent（天氣、計算、提醒、搜尋等）
- **動態 Agent**: 用戶可在網頁上新增自訂 Agent
- **自動排程**: 支援 cron、interval、一次性等排程執行 Agent 任務
- **即時通訊**: WebSocket 支援即時串流 ReAct 步驟

### 內建 Agents
| Agent | 功能 | 範例輸入 |
|-------|------|----------|
| `weather` | 查詢天氣資訊 | `{"location": "Taipei"}` |
| `calculator` | 數學計算 | `{"expression": "sqrt(16) + 2^3"}` |
| `reminder` | 提醒管理 | `{"action": "create", "title": "Meeting", "time": "tomorrow"}` |
| `search` | 網路搜尋 | `{"query": "Python programming"}` |

## 技術架構

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                        │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │  Chat   │  │ Agents  │  │Scheduler│  │  Store  │        │
│  │  Page   │  │  Page   │  │  Page   │  │(Zustand)│        │
│  └────┬────┘  └────┬────┘  └────┬────┘  └─────────┘        │
│       │            │            │                           │
│       └────────────┼────────────┘                           │
│                    │ REST API / WebSocket                   │
└────────────────────┼────────────────────────────────────────┘
                     │
┌────────────────────┼────────────────────────────────────────┐
│                    │       Backend (FastAPI)                 │
│  ┌─────────────────▼─────────────────┐                      │
│  │           API Routers              │                      │
│  │  /chat  /agents  /scheduler        │                      │
│  └─────────────────┬─────────────────┘                      │
│                    │                                         │
│  ┌─────────────────▼─────────────────┐                      │
│  │          ReAct Engine              │                      │
│  │   Thought → Action → Observation   │                      │
│  └─────────────────┬─────────────────┘                      │
│                    │                                         │
│  ┌────────┬────────┼────────┬────────┐                      │
│  │Weather │Calcul- │Reminder│ Search │  ← Agents            │
│  │ Agent  │ ator   │ Agent  │ Agent  │                      │
│  └────────┴────────┴────────┴────────┘                      │
│                    │                                         │
│  ┌─────────────────▼─────────────────┐                      │
│  │         APScheduler                │                      │
│  │   Cron / Interval / Date Jobs      │                      │
│  └───────────────────────────────────┘                      │
└─────────────────────────────────────────────────────────────┘
```

## 快速開始

### 環境需求
- Python 3.11+
- Node.js 18+
- npm 或 yarn

### 後端設置

```bash
# 進入 backend 目錄
cd backend

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安裝依賴
pip install -r requirements.txt

# 複製環境變數檔案
cp .env.example .env

# 編輯 .env 檔案，設定 ANTHROPIC_API_KEY
# ANTHROPIC_API_KEY=your_api_key_here

# 啟動後端服務
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端設置

```bash
# 進入 frontend 目錄
cd frontend

# 安裝依賴
npm install

# 啟動開發伺服器
npm run dev
```

### 訪問應用
- 前端: http://localhost:5173
- 後端 API: http://localhost:8000
- API 文件: http://localhost:8000/docs

## API 端點

### Chat
- `POST /api/chat/` - 發送訊息並獲取 ReAct 回應
- `WS /api/chat/ws/{client_id}` - WebSocket 即時聊天

### Agents
- `GET /api/agents/` - 列出所有 Agents
- `POST /api/agents/` - 建立自訂 Agent
- `PUT /api/agents/{id}` - 更新 Agent
- `DELETE /api/agents/{id}` - 刪除 Agent
- `POST /api/agents/{id}/test` - 測試 Agent

### Scheduler
- `GET /api/scheduler/` - 列出所有排程
- `POST /api/scheduler/` - 建立排程
- `DELETE /api/scheduler/{id}` - 刪除排程
- `POST /api/scheduler/{id}/toggle` - 啟用/停用排程
- `POST /api/scheduler/{id}/run` - 立即執行排程

## ReAct 推理範例

```
User: 台北現在天氣如何？

Thought: 用戶想知道台北的天氣狀況，我應該使用 weather agent 來查詢。
Action: weather
Action Input: {"location": "Taipei"}
Observation: {"location": "Taipei, Taiwan", "temperature": "25°C", "weather": "Partly cloudy", "humidity": "70%"}
Thought: 我已經獲得了台北的天氣資訊，現在可以回答用戶了。
Final Answer: 台北目前的天氣是多雲，氣溫 25°C，濕度 70%。
```

## 建立自訂 Agent

透過 API 或網頁界面建立自訂 Agent：

```json
{
  "name": "translator",
  "description": "翻譯文字到指定語言",
  "prompt_template": "Please translate the following text to {target_language}: {text}"
}
```

## 排程設定範例

### Interval (間隔執行)
```json
{
  "name": "每小時天氣更新",
  "agent_id": "weather",
  "schedule_type": "interval",
  "schedule_config": {"hours": 1},
  "input_data": {"location": "Taipei"}
}
```

### Cron (定時執行)
```json
{
  "name": "每天早上 9 點提醒",
  "agent_id": "reminder",
  "schedule_type": "cron",
  "schedule_config": {"hour": 9, "minute": 0},
  "input_data": {"action": "list"}
}
```

## 專案結構

```
react-ai-assistant/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 應用程式入口
│   │   ├── config.py            # 配置管理
│   │   ├── core/
│   │   │   └── react_engine.py  # ReAct 推理引擎
│   │   ├── agents/
│   │   │   ├── base.py          # Agent 基礎類別
│   │   │   ├── weather.py       # 天氣 Agent
│   │   │   ├── calculator.py    # 計算 Agent
│   │   │   ├── reminder.py      # 提醒 Agent
│   │   │   └── search.py        # 搜尋 Agent
│   │   ├── scheduler/
│   │   │   └── scheduler.py     # APScheduler 排程管理
│   │   ├── websocket/
│   │   │   └── manager.py       # WebSocket 連線管理
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic 資料模型
│   │   └── routers/
│   │       ├── chat.py          # 聊天 API
│   │       ├── agents.py        # Agents API
│   │       └── scheduler.py     # 排程 API
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── Layout.jsx       # 主版面配置
│   │   ├── pages/
│   │   │   ├── ChatPage.jsx     # 聊天頁面
│   │   │   ├── AgentsPage.jsx   # Agents 管理頁面
│   │   │   └── SchedulerPage.jsx# 排程管理頁面
│   │   ├── hooks/
│   │   │   └── useWebSocket.js  # WebSocket Hook
│   │   ├── services/
│   │   │   └── api.js           # API 服務
│   │   ├── stores/
│   │   │   └── chatStore.js     # Zustand 狀態管理
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```

## 開發指南

### 新增 Agent

1. 在 `backend/app/agents/` 建立新的 Agent 檔案
2. 繼承 `BaseAgent` 類別並實作 `execute` 方法
3. 在 `backend/app/routers/chat.py` 中註冊新 Agent

```python
from app.agents.base import BaseAgent

class MyAgent(BaseAgent):
    name = "my_agent"
    description = "Description of what this agent does"

    async def execute(self, input_data: dict) -> dict:
        # 實作 Agent 邏輯
        result = input_data.get("query", "")
        return {"result": result}
```

## 授權

MIT License