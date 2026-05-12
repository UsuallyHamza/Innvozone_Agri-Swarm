"""
FastAPI WebSocket endpoint – /ws/swarm
======================================
Orchestrates the full agent pipeline and streams each step to the client
as JSON-encoded WSMessage objects.

Pipeline order:
  1. Generate mock weather stream
  2. Agent A (Forecaster)  → ThreatReport
  3. Agent B (Fleet Commander) → DroneDeploymentPlan
  4. Agent C (Navigator, heuristic) → NavigatorOutput
  5. Stream all results + CoT to the frontend
"""
from __future__ import annotations

import asyncio
import json
import os

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agents.forecaster import analyse_weather
from app.agents.fleet_commander import plan_deployment
from app.core.mock_weather import generate_mock_stream
from app.models.schemas import MessageType, WSMessage
from app.navigator.route_planner import generate_routes

router = APIRouter()


def _get_llm():
    """
    Returns a ChatGoogleGenerativeAI model.
    Reads GOOGLE_API_KEY from the environment.
    Override LLM_MODEL to use a different Gemini variant (e.g. gemini-1.5-pro).
    """
    return ChatGoogleGenerativeAI(
        model=os.getenv("LLM_MODEL", "gemini-2.0-flash"),
        temperature=0,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
    )


async def _send(ws: WebSocket, msg: WSMessage):
    await ws.send_text(msg.model_dump_json())


@router.websocket("/ws/swarm")
async def swarm_pipeline(websocket: WebSocket):
    await websocket.accept()
    try:
        llm = _get_llm()

        # ── Step 1: Weather stream ──────────────────────────────────────────
        await _send(
            websocket,
            WSMessage(
                type=MessageType.LOG,
                payload={"message": "🌡️ Generating mock weather stream..."},
                agent="System",
            ),
        )
        readings = generate_mock_stream()
        await _send(
            websocket,
            WSMessage(
                type=MessageType.WEATHER_UPDATE,
                payload={"readings": [r.model_dump() for r in readings]},
                agent="System",
            ),
        )
        await asyncio.sleep(0.3)

        # ── Step 2: Agent A – Forecaster ───────────────────────────────────
        await _send(
            websocket,
            WSMessage(
                type=MessageType.LOG,
                payload={"message": "🤖 Agent A (Forecaster) is analysing..."},
                agent="Forecaster",
            ),
        )
        threat = await asyncio.to_thread(analyse_weather, readings, llm)
        await _send(
            websocket,
            WSMessage(
                type=MessageType.THREAT_REPORT,
                payload=threat.model_dump(mode="json"),
                agent="Forecaster",
                thought=threat.reasoning,
            ),
        )
        await asyncio.sleep(0.3)

        # ── Step 3: Agent B – Fleet Commander ──────────────────────────────
        await _send(
            websocket,
            WSMessage(
                type=MessageType.LOG,
                payload={"message": "🚁 Agent B (Fleet Commander) is planning deployment..."},
                agent="FleetCommander",
            ),
        )
        plan = await asyncio.to_thread(plan_deployment, threat, llm)
        await _send(
            websocket,
            WSMessage(
                type=MessageType.DEPLOYMENT_PLAN,
                payload=plan.model_dump(mode="json"),
                agent="FleetCommander",
                thought=plan.reasoning,
            ),
        )
        await asyncio.sleep(0.3)

        # ── Step 4: Agent C – Navigator (heuristic) ────────────────────────
        await _send(
            websocket,
            WSMessage(
                type=MessageType.LOG,
                payload={"message": "🗺️ Agent C (Navigator) computing GPS routes..."},
                agent="Navigator",
            ),
        )
        nav_output = generate_routes(plan)
        await _send(
            websocket,
            WSMessage(
                type=MessageType.DRONE_ROUTES,
                payload=nav_output.model_dump(mode="json"),
                agent="Navigator",
            ),
        )

        await _send(
            websocket,
            WSMessage(
                type=MessageType.LOG,
                payload={"message": "✅ Pipeline complete. Drones deployed."},
                agent="System",
            ),
        )

    except WebSocketDisconnect:
        pass
    except Exception as exc:
        await _send(
            websocket,
            WSMessage(
                type=MessageType.ERROR,
                payload={"error": str(exc)},
                agent="System",
            ),
        )
