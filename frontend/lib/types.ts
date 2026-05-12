/**
 * Shared TypeScript types for the Agri-Swarm WebSocket protocol.
 * Must stay in sync with backend/app/models/schemas.py
 */

export type MessageType =
  | "weather_update"
  | "threat_report"
  | "deployment_plan"
  | "drone_routes"
  | "log"
  | "error";

export interface WSMessage {
  type: MessageType;
  payload: Record<string, unknown>;
  agent?: string;
  thought?: string;
}

// ── Weather ──────────────────────────────────────────────────────────────────
export interface WeatherReading {
  timestamp: string;
  temperature_c: number;
  humidity_pct: number;
  wind_kph: number;
  location: string;
}

// ── Threat Report ────────────────────────────────────────────────────────────
export type ThreatLevel = "NONE" | "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";

export interface ThreatReport {
  threat_level: ThreatLevel;
  temperature_drop_c: number;
  recommendation: string;
  reasoning: string;
  raw_readings: WeatherReading[];
}

// ── Deployment Plan ──────────────────────────────────────────────────────────
export type Payload = "Antifreeze" | "Fertiliser" | "Water" | "None";

export interface DroneDeploymentPlan {
  payload: Payload;
  drone_count: number;
  coverage_radius_m: number;
  deployment_zones: string[];
  reasoning: string;
}

// ── Navigator ────────────────────────────────────────────────────────────────
export interface Coordinate {
  lat: number;
  lng: number;
}

export interface DroneRoute {
  drone_id: string;
  waypoints: Coordinate[];
}

export interface NavigatorOutput {
  routes: DroneRoute[];
  polygon: Coordinate[];
}

// ── Log entry (for the sidebar) ──────────────────────────────────────────────
export interface LogEntry {
  id: number;
  agent: string;
  message: string;
  thought?: string;
  timestamp: string;
  type: MessageType;
}
