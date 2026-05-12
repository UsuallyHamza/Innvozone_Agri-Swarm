"""
Agent A – The Forecaster
========================
Evaluates a simulated weather stream and emits a ThreatReport when a
15 °C temperature drop (frost warning) is detected.

Chain-of-Thought reasoning is built into the prompt and captured in
ThreatReport.reasoning so it can be streamed to the UI.
"""
from __future__ import annotations

import json
from typing import List

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI  # noqa: F401 – re-exported for callers

from app.models.schemas import ThreatReport, ThreatLevel, WeatherReading

SYSTEM_PROMPT = """\
You are the Agri-Swarm Forecaster Agent.
Your job is to analyse a stream of weather readings and detect frost events.

Rules:
1. A frost warning is triggered when the temperature drops ≥15 °C compared to
   the FIRST reading in the batch.
2. Output your reasoning step-by-step BEFORE the final verdict (Chain of Thought).
3. Return a single JSON object that strictly matches this schema:
   {
     "threat_level": "NONE|LOW|MEDIUM|HIGH|CRITICAL",
     "temperature_drop_c": <float>,
     "recommendation": "<short action sentence>",
     "reasoning": "<your full CoT here>"
   }
   
Threat scale:
  drop < 5 °C  → NONE
  5–10 °C      → LOW
  10–15 °C     → MEDIUM
  15–20 °C     → HIGH
  > 20 °C      → CRITICAL
"""


def analyse_weather(
    readings: List[WeatherReading],
    llm: BaseChatModel,
) -> ThreatReport:
    """Run Agent A against a list of WeatherReadings and return a ThreatReport."""

    reading_text = "\n".join(
        f"[{r.timestamp}] temp={r.temperature_c}°C  humidity={r.humidity_pct}%  "
        f"wind={r.wind_kph} kph"
        for r in readings
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=f"Analyse the following weather stream:\n\n{reading_text}"
        ),
    ]

    response = llm.invoke(messages)
    raw = response.content

    # Parse JSON – handle markdown fencing gracefully
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    data = json.loads(raw.strip())
    return ThreatReport(
        threat_level=ThreatLevel(data["threat_level"]),
        temperature_drop_c=data["temperature_drop_c"],
        recommendation=data["recommendation"],
        reasoning=data["reasoning"],
        raw_readings=readings,
    )
