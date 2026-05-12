# 🌾 Agri-Swarm — Multi-Agent Drone Routing MVP

> **Hackathon project** demonstrating heavy use of autonomous AI tooling (Google Antigravity), LangChain Chain-of-Thought agents, FastAPI WebSockets, and a real-time Next.js / Leaflet.js map.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js 15, App Router)           │
│                                                                     │
│  ┌──────────────┐    ┌─────────────────────┐    ┌───────────────┐  │
│  │  AgriMap.tsx │    │    Dashboard page   │    │  AgentLog.tsx │  │
│  │  (Leaflet.js)│◄───│  (page.tsx)         │───►│  (CoT sidebar)│  │
│  │  Drone paths │    │  Status cards       │    │  Live logs    │  │
│  └──────────────┘    └────────┬────────────┘    └───────────────┘  │
│                               │ useSwarmWS hook                     │
│                               │ WebSocket (ws://localhost:8000)     │
└───────────────────────────────┼─────────────────────────────────────┘
                                │
                    ────────────▼────────────
                    WebSocket /ws/swarm
                    ────────────▲────────────
                                │
┌───────────────────────────────┼─────────────────────────────────────┐
│                    BACKEND (FastAPI + uv, Python 3.11)               │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    ws_handler.py  (Orchestrator)             │  │
│  └───┬──────────────────┬────────────────────┬─────────────────┘  │
│      │                  │                    │                      │
│  ┌───▼──────────┐  ┌────▼──────────────┐  ┌─▼─────────────────┐  │
│  │ Agent A      │  │ Agent B           │  │ Agent C           │  │
│  │ forecaster.py│  │ fleet_commander.py│  │ route_planner.py  │  │
│  │ (LangChain)  │  │ (LangChain)       │  │ (Pure Python)     │  │
│  │              │  │                   │  │                   │  │
│  │ Evaluates    │  │ Decides payload   │  │ Grid-partition    │  │
│  │ weather.     │  │ & drone zones.    │  │ lawnmower paths.  │  │
│  │ CoT → JSON   │  │ CoT → JSON        │  │ No LLM.           │  │
│  └──────────────┘  └───────────────────┘  └───────────────────┘  │
│                                                                     │
│  ┌────────────────────────────────────────┐                        │
│  │ Pydantic schemas   (models/schemas.py) │                        │
│  │ Mock weather stream (core/mock_weather)│                        │
│  └────────────────────────────────────────┘                        │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Agent Pipeline

### 🤖 Agent A — The Forecaster (`forecaster.py`)
- **Tech:** LangChain `ChatOpenAI` (or any compatible LLM)
- **Input:** List of `WeatherReading` objects (simulated stream)
- **Trigger:** Detects ≥ 15 °C temperature drop → frost warning
- **Output:** `ThreatReport` with `threat_level`, `recommendation`, and full **Chain-of-Thought** trace
- **CoT:** Embedded in the system prompt; reasoning string is surfaced to the frontend log

### 🚁 Agent B — The Fleet Commander (`fleet_commander.py`)
- **Tech:** LangChain `ChatOpenAI`
- **Input:** `ThreatReport` from Agent A
- **Logic:** Selects payload (`Antifreeze / Fertiliser / Water`), sets coverage radius, names deployment zones
- **Output:** `DroneDeploymentPlan` + CoT trace
- **CoT:** Full reasoning visible in the sidebar under "Chain of Thought ▸"

### 🗺️ Agent C — The Navigator (`route_planner.py`)
- **Tech:** Pure Python heuristic — **no LLM**
- **Input:** `DroneDeploymentPlan` + target polygon
- **Logic:** Bounding-box grid partition → lawnmower waypoints per drone strip
- **Output:** `NavigatorOutput` — list of `DroneRoute` objects with GPS `Coordinate` arrays
- **Guarantees:** Non-overlapping zones; deterministic; runs in milliseconds

### 📡 Orchestrator (`ws_handler.py`)
Streams each pipeline stage as a typed `WSMessage` over WebSocket:

| Message type        | Emitted by       | Frontend action               |
|---------------------|------------------|-------------------------------|
| `weather_update`    | System           | —                             |
| `threat_report`     | Agent A          | Update threat card + log      |
| `deployment_plan`   | Agent B          | Update payload card + log     |
| `drone_routes`      | Agent C          | Animate Leaflet paths + log   |
| `log`               | All agents       | Append to sidebar             |
| `error`             | System           | Show error banner             |

---

## Project Structure

```
Innvozone_Agri-Swarm/
├── backend/
│   ├── pyproject.toml          # uv-managed dependencies
│   ├── .env.example
│   └── app/
│       ├── main.py             # FastAPI entry point
│       ├── models/
│       │   └── schemas.py      # Pydantic models
│       ├── agents/
│       │   ├── forecaster.py   # Agent A
│       │   └── fleet_commander.py  # Agent B
│       ├── navigator/
│       │   └── route_planner.py    # Agent C (heuristic)
│       ├── core/
│       │   └── mock_weather.py
│       └── api/
│           └── ws_handler.py   # WebSocket orchestrator
│
├── frontend/
│   ├── package.json            # npm / Next.js 15
│   ├── .env.local
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx            # Dashboard
│   │   └── globals.css
│   ├── components/
│   │   ├── AgriMap.tsx         # Leaflet map
│   │   └── AgentLog.tsx        # CoT log sidebar
│   ├── hooks/
│   │   └── useSwarmWS.ts       # WebSocket hook
│   └── lib/
│       └── types.ts            # Shared TS types
│
├── docs/
│   └── rubric.md
└── README.md
```

---

## Tech Stack

| Layer        | Technology                                          |
|--------------|-----------------------------------------------------|
| Backend      | Python 3.11, FastAPI, `uvicorn[standard]`           |
| Deps mgmt    | [`uv`](https://github.com/astral-sh/uv)             |
| AI Agents    | LangChain, LangChain-Core, LangChain-Community      |
| Validation   | Pydantic v2                                         |
| Transport    | WebSocket (native FastAPI + `websockets`)           |
| Frontend     | Next.js 15 (App Router), TypeScript                 |
| Styling      | Tailwind CSS v4                                     |
| Map          | Leaflet.js + react-leaflet                          |

---

## Quick Start

### Backend
```bash
cd backend

# Copy and configure environment
cp .env.example .env
# Edit .env and set OPENAI_API_KEY

# Run with uv
uv run uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm run dev
# Open http://localhost:3000
```

Then click **🚀 Launch Pipeline** to trigger the full agent chain.

---

## Hackathon Rubric Alignment

| Criterion                        | Weight | Implementation                                                       |
|----------------------------------|--------|----------------------------------------------------------------------|
| Google Antigravity Integration   | 25%    | All files, commands, and error-fixing executed autonomously by AI    |
| Agentic Reasoning & Workflow     | 20%    | CoT embedded in Agent A & B prompts; streamed to UI sidebar          |
| Problem Understanding            | 20%    | 15 °C frost threshold → `ThreatLevel` → payload → GPS routes        |
| Action Simulation & Outcome      | 15%    | Leaflet animates drone paths from Navigator's GPS arrays             |
| Technical Implementation         | 10%    | FastAPI WebSocket + Next.js; no middleware; clean Pydantic schemas   |
| Innovation, UX & Demo Clarity    | 10%    | Dark-mode dashboard; live CoT logs; status cards; pulsing indicators |