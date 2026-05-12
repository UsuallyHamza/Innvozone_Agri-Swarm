"""
Agent B – The Fleet Commander
==============================
Receives a ThreatReport from Agent A and uses Chain-of-Thought reasoning
to decide on payload type, drone count, coverage radius, and deployment zones.
"""
from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI  # noqa: F401 – re-exported for callers

from app.models.schemas import ThreatReport, DroneDeploymentPlan, Payload

SYSTEM_PROMPT = """\
You are the Agri-Swarm Fleet Commander Agent.
You receive a threat report from the Forecaster and decide how to deploy a drone fleet.

Rules:
1. Think step-by-step (Chain of Thought) before deciding.
2. Payload selection logic:
   - CRITICAL / HIGH threat → Antifreeze
   - MEDIUM threat          → Fertiliser (boost plant resilience)
   - LOW / NONE             → Water (routine irrigation)
3. Always deploy exactly 3 drones.
4. Coverage radius = (temperature_drop_c * 15) metres, capped at 500 m.
5. Name the deployment zones: Zone-Alpha, Zone-Beta, Zone-Gamma.
6. Return a single JSON object:
   {
     "payload": "Antifreeze|Fertiliser|Water|None",
     "drone_count": 3,
     "coverage_radius_m": <float>,
     "deployment_zones": ["Zone-Alpha", "Zone-Beta", "Zone-Gamma"],
     "reasoning": "<full CoT here>"
   }
"""


def plan_deployment(
    threat: ThreatReport,
    llm: BaseChatModel,
) -> DroneDeploymentPlan:
    """Run Agent B and return a DroneDeploymentPlan."""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"Threat Level : {threat.threat_level.value}\n"
                f"Temp Drop    : {threat.temperature_drop_c} °C\n"
                f"Recommendation: {threat.recommendation}\n"
                f"Forecaster CoT:\n{threat.reasoning}"
            )
        ),
    ]

    response = llm.invoke(messages)
    raw = response.content

    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    data = json.loads(raw.strip())
    return DroneDeploymentPlan(
        payload=Payload(data["payload"]),
        drone_count=data.get("drone_count", 3),
        coverage_radius_m=float(data["coverage_radius_m"]),
        deployment_zones=data["deployment_zones"],
        reasoning=data["reasoning"],
    )
