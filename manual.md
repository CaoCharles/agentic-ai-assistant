# Agentic AI Assistant - 使用手冊

> 一個基於 ReAct (Reasoning + Acting) 模式的多 Agent AI 助手系統

---

## 目錄

1. [系統概述](#系統概述)
2. [快速開始](#快速開始)
3. [功能介紹](#功能介紹)
   - [聊天頁面](#聊天頁面)
   - [Agent 管理](#agent-管理)
   - [排程設定](#排程設定)
4. [內建 Agents](#內建-agents)
5. [API 文檔](#api-文檔)
6. [常見問題](#常見問題)

---

## 系統概述

Agentic AI Assistant 是一個功能完整的 AI 助手系統，整合了：

- **ReAct 推理模式** - AI 透過思考 (Thought)、行動 (Action)、觀察 (Observation) 的循環來解決問題
- **多 Agent 架構** - 內建天氣、計算、提醒、搜尋、檔案等專業 Agent
- **任務排程** - 支援定時、週期性自動執行 Agent
- **現代化 UI** - 深色主題、響應式設計

### 技術架構

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐           │
│  │   Chat    │  │  Agents   │  │ Scheduler │           │
│  └───────────┘  └───────────┘  └───────────┘           │
└─────────────────────────────────────────────────────────┘
                          │
                    REST API / WebSocket
                          │
┌─────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                      │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐           │
│  │   ReAct   │  │  Agents   │  │ Scheduler │           │
│  │   Engine  │  │  Registry │  │  (APScheduler)        │
│  └───────────┘  └───────────┘  └───────────┘           │
└─────────────────────────────────────────────────────────┘
```

---

## 快速開始

### 系統需求

- Python 3.12+
- Node.js 18+
- uv (Python 套件管理)

### 安裝與啟動

#### 1. 啟動後端服務

```bash
cd backend
uv pip install -r requirements.txt
uv run uvicorn app.main:app --reload --port 8000
```

#### 2. 啟動前端服務

```bash
cd frontend
npm install
npm run dev
```

#### 3. 開啟瀏覽器

前端: http://localhost:5173
API 文檔: http://localhost:8000/docs

---

## 功能介紹

### 聊天頁面

聊天頁面是與 AI 互動的主要介面。

![聊天頁面](docs/images/chat_page.png)

**功能特點：**

- **對話訊息列表** - 顯示使用者與 AI 的對話記錄
- **ReAct 思考過程** - AI 的思考步驟會以彩色標籤顯示：
  - 🧠 **Thought** (紫色) - AI 的思考過程
  - ⚡ **Action** (藍色) - 執行的動作
  - 👁️ **Observation** (綠色) - 觀察結果
  - ✅ **Final Answer** (粉紅色) - 最終答案
- **打字動畫** - AI 回應時顯示載入動畫
- **Markdown 支援** - 支援豐富的文字格式

**使用範例：**

```
使用者: 台北今天天氣如何？
AI 思考: 需要查詢台北的天氣資訊...
AI 行動: 呼叫 WeatherAgent
AI 觀察: 溫度 22°C, 多雲
AI 答覆: 台北今天多雲，氣溫約 22°C，建議攜帶薄外套。
```

---

### Agent 管理

管理內建與自訂 Agents。

![Agent 管理頁面](docs/images/agents_page.png)

**功能特點：**

- **Agent 卡片列表** - 每個 Agent 以卡片形式展示
- **漸層圖示** - 不同類型 Agent 有獨特的顏色識別
- **類型標籤** - 區分 `Built-in` (內建) 和 `Custom` (自訂)
- **快速操作** - 測試、編輯、刪除按鈕

**建立自訂 Agent：**

![建立 Agent 模態框](docs/images/create_agent_modal.png)

1. 點擊 **Create Agent** 按鈕
2. 輸入 Agent 名稱
3. 填寫描述
4. 設定 Prompt Template（使用 `{variable}` 作為輸入佔位符）
5. 點擊 **Create Agent** 完成

---

### 排程設定

設定 Agent 自動執行排程。

![排程設定頁面](docs/images/scheduler_page.png)

**功能特點：**

- **狀態標籤** - `Active` (綠色) 或 `Paused` (黃色)
- **資訊網格** - 顯示排程類型、配置、下次/上次執行時間
- **操作按鈕**：
  - ⏸️ **Pause** / ▶️ **Resume** - 暫停/恢復排程
  - 🔄 **Run Now** - 立即執行
  - 🗑️ **Delete** - 刪除排程

**排程類型：**

| 類型 | 說明 | 配置範例 |
|------|------|---------|
| Interval | 固定間隔執行 | `{"hours": 1}` |
| Cron | 類 Unix cron 排程 | `{"hour": 9, "minute": 0}` |
| Date | 單次定時執行 | `{"run_date": "2024-12-31T09:00:00"}` |

---

## 內建 Agents

### ☁️ WeatherAgent

查詢天氣資訊。

**功能：**
- `current` - 取得即時天氣
- `forecast` - 取得多日預報 (1-7 天)

**參數：**
```json
{
  "action": "current",
  "city": "Taipei",
  "units": "metric"  // metric (°C) 或 imperial (°F)
}
```

---

### 🔢 CalculatorAgent

數學計算與單位轉換。

**功能：**
- `calculate` - 計算數學表達式
- `convert` - 單位轉換
- `statistics` - 統計運算

**支援的單位轉換：**

| 類別 | 單位 |
|------|------|
| 長度 | m, km, cm, mm, mi, ft, in, yd |
| 重量 | kg, g, mg, lb, oz, ton |
| 時間 | s, min, h, day, week |
| 溫度 | celsius, fahrenheit, kelvin |
| 資料 | b, kb, mb, gb, tb |

**統計運算：** mean, median, mode, std, variance, sum, min, max, count

---

### ⏰ ReminderAgent

管理提醒與待辦事項。

**提醒功能：**
- `add_reminder` - 新增提醒
- `list_reminders` - 列出提醒
- `delete_reminder` - 刪除提醒

**待辦功能：**
- `add_todo` - 新增待辦
- `list_todos` - 列出待辦
- `complete_todo` - 完成待辦
- `delete_todo` - 刪除待辦

**重複選項：** none, daily, weekly, monthly

---

### 🔍 SearchAgent

網路搜尋與資訊查詢。

**功能：**
- `web` - DuckDuckGo 網頁搜尋
- `wikipedia` - 維基百科查詢

**維基百科語言支援：** en, zh, ja, ko, fr, de, es 等

---

### 📁 FileAgent

檔案操作 (具安全限制)。

**功能：**
- `read` - 讀取檔案
- `write` - 寫入檔案
- `list` - 列出目錄
- `info` - 檔案資訊
- `delete` - 刪除檔案

**安全限制：**
- ⚠️ 只能操作 `data/`, `uploads/`, `temp/`, `output/` 目錄
- ⚠️ 禁止 `.exe`, `.py`, `.env`, `.key` 等敏感副檔名
- ⚠️ 檔案大小上限 5MB

---

## API 文檔

後端提供 RESTful API，支援 Swagger UI 互動式文檔。

![Swagger UI](docs/images/swagger_ui.png)

### API 端點

| 端點 | 方法 | 說明 |
|------|------|------|
| `/api/chat/` | POST | 發送聊天訊息 |
| `/api/agents/` | GET | 列出所有 Agents |
| `/api/agents/` | POST | 建立自訂 Agent |
| `/api/agents/{id}` | DELETE | 刪除 Agent |
| `/api/agents/{id}/test` | POST | 測試 Agent |
| `/api/scheduler/` | GET | 列出所有排程 |
| `/api/scheduler/` | POST | 建立排程 |
| `/api/scheduler/{id}/toggle` | POST | 切換排程狀態 |
| `/api/scheduler/{id}/run` | POST | 立即執行排程 |
| `/health` | GET | 健康檢查 |

### 聊天 API 範例

**請求：**
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "計算 2 + 2 * 3"}'
```

**回應：**
```json
{
  "answer": "計算結果是 8。",
  "steps": [
    {"step_type": "thought", "content": "需要計算數學表達式..."},
    {"step_type": "action", "action_name": "calculator", "content": "..."},
    {"step_type": "observation", "content": "結果: 8"},
    {"step_type": "final_answer", "content": "計算結果是 8。"}
  ]
}
```

---

## 常見問題

### Q1: 後端啟動失敗？

確認已安裝依賴：
```bash
cd backend
uv pip install -r requirements.txt
```

### Q2: 前端連接 API 失敗？

1. 確認後端已啟動於 `http://localhost:8000`
2. 檢查 CORS 設定是否包含前端 URL

### Q3: Agent 執行出錯？

1. 檢查環境變數設定 (如 API Keys)
2. 確認網路連接正常

### Q4: 如何新增自訂 Agent？

1. 在 Agents 頁面點擊 **Create Agent**
2. 填寫名稱、描述、Prompt Template
3. 使用 `{input}` 作為輸入佔位符

---

## 版本資訊

- **版本**: 0.1.0
- **最後更新**: 2024-12

---

<p align="center">
  <strong>Powered by Claude AI 🤖</strong>
</p>
