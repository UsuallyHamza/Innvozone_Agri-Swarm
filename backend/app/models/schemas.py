"""
Pydantic schemas shared across the Agri-Swarm pipeline.
"""
from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Weather / Forecaster types
# ---------------------------------------------------------------------------

class WeatherReading(BaseModel):
    timestamp: str
    temperature_c: float
    humidity_pct: float
    wind_kph: float
    location: str = "Field-Alpha"


class ThreatLevel(str, Enum):
    NONE = "NONE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ThreatReport(BaseModel):
    """Output of Agent A (The Forecaster)."""
    threat_level: ThreatLevel
    temperature_drop_c: float
    recommendation: str
    reasoning: str  # Chain-of-Thought trace
    raw_readings: List[WeatherReading] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Fleet Commander types
# ---------------------------------------------------------------------------

class Payload(str, Enum):
    ANTIFREEZE = "Antifreeze"
    FERTILISER = "Fertiliser"
    WATER = "Water"
    NONE = "None"


class DroneDeploymentPlan(BaseModel):
    """Output of Agent B (The Fleet Commander)."""
    payload: Payload
    drone_count: int = 3
    coverage_radius_m: float
    deployment_zones: List[str]
    reasoning: str  # Chain-of-Thought trace


# ---------------------------------------------------------------------------
# Navigator types
# ---------------------------------------------------------------------------

class Coordinate(BaseModel):
    lat: float
    lng: float


class DroneRoute(BaseModel):
    drone_id: str
    waypoints: List[Coordinate]


class NavigatorOutput(BaseModel):
    """Output of Agent C (The Navigator – pure heuristic)."""
    routes: List[DroneRoute]
    polygon: List[Coordinate]


# ---------------------------------------------------------------------------
# WebSocket message envelope
# ---------------------------------------------------------------------------

class MessageType(str, Enum):
    WEATHER_UPDATE = "weather_update"
    THREAT_REPORT = "threat_report"
    DEPLOYMENT_PLAN = "deployment_plan"
    DRONE_ROUTES = "drone_routes"
    LOG = "log"
    ERROR = "error"


class WSMessage(BaseModel):
    type: MessageType
    payload: dict
    agent: Optional[str] = None
    thought: Optional[str] = None  # CoT snippet surfaced to UI
