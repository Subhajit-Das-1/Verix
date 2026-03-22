# Verix

**Real-time risk intelligence for code-mixed Indian social media text.**

Verix analyzes Hinglish (Hindi-English) and Banglish (Bengali-English) messages to detect misinformation, fear signals, hate speech, political bias, and communal threats — in real-time.

---

## What It Does

Paste or stream messages into the dashboard and Verix returns:

| Output | Values |
|---|---|
| **Fear Signal** | Low · Medium · High |
| **Misinformation Risk** | Low · Medium · High |
| **Claim Type** | Opinion · Fact Claim · Unverified Claim · Threat · Call to Action |
| **Political Bias** | Pro-BJP · Pro-TMC · Anti-BJP · Neutral · Unclear |
| **Risk Score** | 0–100 composite score |
| **Explanations** | Why the message was flagged |
| **Corrective Info** | Verification hints for high-risk content |

---

## Architecture

```
┌─────────────────────────┐     WebSocket      ┌──────────────────────────┐
│   React Frontend        │◄──────────────────►│   FastAPI Backend         │
│   (Vite + TypeScript)   │                     │                          │
│                         │   POST /analyze     │   mock_model.py          │
│   Chat Feed ─► Analysis │◄──────────────────►│   (keyword-based NLP)    │
│   Panel with risk       │                     │                          │
│   breakdown             │                     │   model/ (XLM-RoBERTa)   │
│                         │                     │   hate_model/ (DistilBERT)│
└─────────────────────────┘                     └──────────────────────────┘
```

### Frontend
- **React 19** + **TypeScript** + **Vite**
- **Tailwind CSS v4** with dark/light theme toggle
- WebSocket client with auto-reconnect and demo mode fallback
- Split-view layout: live chat feed (left) + AI analysis panel (right)
- Stats bar with live-computed metrics

### Backend
- **FastAPI** with WebSocket and REST endpoints
- 2-event WebSocket pattern: raw message → enriched message with analysis
- Room-based connection manager for multi-user support
- CORS configured for frontend connection

### Models

| Model | Backbone | Status | Purpose |
|---|---|---|---|
| `mock_model.py` | Keyword-based | ✅ **Active** | Weighted keyword matching across 7 categories (Hindi abuse, Bengali abuse, communal triggers, threats, political, English toxicity). Deterministic, seeded per-message. |
| `model/` | XLM-RoBERTa (278M params) | 🔧 Code ready, no trained checkpoint | Multi-task model: shared encoder → 5 classification heads + 1 regression head. Single forward pass for all 6 outputs. |
| `hate_model/` | DistilBERT multilingual | 🔧 Code ready, no trained checkpoint | Binary hate speech classifier. Uses HuggingFace Trainer on `data.csv`. |

> The mock model is the current default. It uses weighted keyword scoring (abuse 40%, threats 35%, misinfo 15%, heuristics 10%) with additional signals from caps ratio, message length, and exclamation density. The XLM-RoBERTa and DistilBERT models are architecturally complete and ready for training with sufficient data and compute.

---

## Quick Start

**Prerequisites:** Python 3.10+, Node.js 18+

```bash
# 1. Backend
cd Backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 2. Frontend (new terminal)
cd Frontend
npm install
npm run dev
```

Open **http://localhost:5173** — the navbar shows **"Live"** when connected to the backend.

If the backend is unreachable, the frontend falls back to **Demo Mode** with pre-loaded mock messages.

---

## API

### REST

```
POST /analyze
Content-Type: application/json

{ "text": "Kal danga hoga Hindu areas mein" }
```

Returns: `{ fear_signal, misinformation_risk, claim_type, political_bias, risk_score, explanation[], corrective_info[] }`

### WebSocket

```
ws://localhost:8000/ws/chat/{room_id}/{user_id}
```

Send: `{ "text": "..." }`
Receive: Two events per message — raw (analysis: null) then enriched (analysis: {...})

---

## Project Structure

```
Verix/
├── Frontend/
│   └── src/
│       ├── App.tsx                  # Main layout + state + WebSocket
│       ├── services/api.ts          # WebSocket client + schema mapping
│       ├── context/ThemeContext.tsx  # Dark/light theme toggle
│       ├── types.ts                 # TypeScript interfaces
│       ├── data/mockData.ts         # Demo mode messages
│       └── components/
│           ├── Navbar.tsx           # Brand + connection status
│           ├── StatsBar.tsx         # Live metrics
│           ├── ChatStream.tsx       # Scrollable message feed
│           ├── ChatInputPanel.tsx   # Text + file upload input
│           ├── MessageBubble.tsx    # Risk-colored message card
│           ├── AnalysisPanel.tsx    # Full risk breakdown
│           ├── ExplanationBox.tsx   # Flagging reasons
│           ├── CorrectiveInfoPanel.tsx  # Verification hints
│           └── RiskBadge.tsx        # Colored risk indicator
│
├── Backend/
│   ├── main.py                # FastAPI server (REST + WebSocket)
│   ├── schemas.py             # Pydantic models
│   ├── websocket_manager.py   # Room-based WS connection manager
│   ├── mock_model.py          # Keyword-based analyzer (active)
│   ├── generate_data.py       # Training data generator
│   ├── data.csv               # Hate speech dataset (~7.5MB)
│   ├── model/                 # Multi-task XLM-RoBERTa (code ready)
│   ├── hate_model/            # Binary DistilBERT classifier (code ready)
│   └── small_model/           # Smaller variant of multi-task model
│
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS v4 |
| Backend | FastAPI, Uvicorn, Pydantic |
| ML (planned) | PyTorch, HuggingFace Transformers, XLM-RoBERTa, DistilBERT |
| Communication | WebSocket (real-time), REST (one-off) |
| Icons | Lucide React |

---

## License

MIT
