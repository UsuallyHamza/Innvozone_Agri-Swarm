# Agri-Swarm: Hackathon Evaluation & Architecture Directives

## 1. Judging & Evaluation Criteria (MAXIMIZE THESE)
The AI Agent assisting with this codebase MUST cross-reference all structural decisions against this rubric:
* **Google Antigravity Integration (25%):** The solution must demonstrate heavy reliance on Antigravity's autonomous capabilities (File System edits, Terminal execution, Web Search). The AI should generate its own artifacts and fix its own terminal errors.
* **Agentic Reasoning & Workflow (20%):** The LLM agents must not be black boxes. They must output visible "Chain of Thought" reasoning before taking action.
* **Problem Understanding & Decision Quality (20%):** The logic must accurately translate a simulated weather anomaly into a calculated payload and deployment strategy.
* **Action Simulation & Outcome (15%):** The frontend must visually demonstrate the outcome of the AI's reasoning (animating drone movement along generated coordinates).
* **Technical Implementation (10%):** The code must be clean, use a FastAPI WebSocket backend, and a Next.js frontend without unnecessary middleware or cross-language RPCs.
* **Innovation, UX & Demo Clarity (10%):** The UI must clearly display the live agent logs alongside the visual map.

## 2. Project MVP Rules
* **Agent A (The Forecaster):** A LangChain agent evaluating a mock weather stream. Must output a JSON threat report when a 15-degree drop (frost warning) is triggered.
* **Agent B (The Fleet Commander):** A LangChain agent that receives the threat report, uses Chain of Thought to calculate payload (e.g., Antifreeze) and deploy 3 drones.
* **Agent C (The Navigator):** A pure Python heuristic script (NOT an LLM) that generates non-overlapping GPS coordinate arrays for the drones based on a target polygon.
* **The Pipeline:** Data flows entirely through local Python (FastAPI) and is streamed via WebSocket to the Next.js frontend where Leaflet.js animates the coordinate paths.