"use client";

import dynamic from "next/dynamic";
import { useMemo, useState } from "react";
import { useSwarmWS } from "@/hooks/useSwarmWS";
import AgentLog from "@/components/AgentLog";
import {
  LogEntry,
  ThreatReport,
  DroneDeploymentPlan,
  NavigatorOutput,
} from "@/lib/types";

// Leaflet must be loaded client-side only (no SSR)
const AgriMap = dynamic(() => import("@/components/AgriMap"), { ssr: false });

const THREAT_BADGE: Record<string, string> = {
  NONE: "bg-slate-600 text-slate-200",
  LOW: "bg-blue-700 text-blue-100",
  MEDIUM: "bg-yellow-600 text-yellow-100",
  HIGH: "bg-orange-600 text-orange-100",
  CRITICAL: "bg-red-700 text-red-100",
};

export default function Dashboard() {
  const { connect, reset, isConnected, messages, error } = useSwarmWS();

  // Derived state parsed from WS messages
  type Derived = {
    logs: LogEntry[];
    threat: ThreatReport | null;
    plan: DroneDeploymentPlan | null;
    navOutput: NavigatorOutput | null;
  };
  const { logs, threat, plan, navOutput } = useMemo((): Derived => {
    let threat: ThreatReport | null = null;
    let plan: DroneDeploymentPlan | null = null;
    let navOutput: NavigatorOutput | null = null;
    const logs: LogEntry[] = [];

    messages.forEach((msg, idx) => {
      const ts = new Date().toLocaleTimeString();
      if (msg.type === "threat_report") {
        threat = msg.payload as unknown as ThreatReport;
        logs.push({
          id: idx,
          agent: msg.agent ?? "System",
          message: `Threat detected: ${(msg.payload as any).threat_level} — ${(msg.payload as any).recommendation}`,
          thought: msg.thought,
          timestamp: ts,
          type: msg.type,
        });
      } else if (msg.type === "deployment_plan") {
        plan = msg.payload as unknown as DroneDeploymentPlan;
        logs.push({
          id: idx,
          agent: msg.agent ?? "System",
          message: `Deploying ${(msg.payload as any).drone_count} drones with ${(msg.payload as any).payload}`,
          thought: msg.thought,
          timestamp: ts,
          type: msg.type,
        });
      } else if (msg.type === "drone_routes") {
        navOutput = msg.payload as unknown as NavigatorOutput;
        logs.push({
          id: idx,
          agent: msg.agent ?? "System",
          message: `GPS routes computed for ${(msg.payload as any).routes?.length} drones`,
          timestamp: ts,
          type: msg.type,
        });
      } else if (msg.type === "log") {
        logs.push({
          id: idx,
          agent: msg.agent ?? "System",
          message: (msg.payload as any).message ?? "",
          timestamp: ts,
          type: msg.type,
        });
      } else if (msg.type === "error") {
        logs.push({
          id: idx,
          agent: "System",
          message: `❌ Error: ${(msg.payload as any).error}`,
          timestamp: ts,
          type: msg.type,
        });
      }
    });

    return { logs, threat, plan, navOutput };
  }, [messages]);

  return (
    <main className="min-h-screen bg-slate-950 text-white flex flex-col">
      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <header className="border-b border-slate-800 px-6 py-4 flex items-center gap-4">
        <div className="flex items-center gap-3">
          <span className="text-3xl">🌾</span>
          <div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-emerald-400 to-cyan-400 bg-clip-text text-transparent">
              Agri-Swarm
            </h1>
            <p className="text-xs text-slate-400">Multi-Agent Drone Routing</p>
          </div>
        </div>

        <div className="ml-auto flex items-center gap-3">
          {/* Status dot */}
          <span
            className={`inline-flex items-center gap-1.5 text-xs px-2 py-1 rounded-full ${
              isConnected
                ? "bg-emerald-900/60 text-emerald-400"
                : "bg-slate-800 text-slate-400"
            }`}
          >
            <span
              className={`w-1.5 h-1.5 rounded-full ${isConnected ? "bg-emerald-400 animate-pulse" : "bg-slate-500"}`}
            />
            {isConnected ? "Live" : "Idle"}
          </span>

          <button
            id="btn-launch"
            onClick={connect}
            disabled={isConnected}
            className="px-4 py-2 text-sm font-semibold rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            🚀 Launch Pipeline
          </button>
          <button
            id="btn-reset"
            onClick={reset}
            className="px-4 py-2 text-sm font-semibold rounded-lg bg-slate-700 hover:bg-slate-600 transition-all"
          >
            ↺ Reset
          </button>
        </div>
      </header>

      {/* ── Body ───────────────────────────────────────────────────────────── */}
      <div className="flex flex-1 overflow-hidden">
        {/* Map */}
        <section className="flex-1 p-4 flex flex-col gap-4 overflow-hidden">
          {/* Status cards */}
          <div className="grid grid-cols-3 gap-3">
            {/* Threat level */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-3">
              <p className="text-xs text-slate-400 mb-1">Threat Level</p>
              {threat ? (
                <span
                  className={`text-sm font-bold px-2 py-0.5 rounded-full ${THREAT_BADGE[threat.threat_level]}`}
                >
                  {threat.threat_level}
                </span>
              ) : (
                <span className="text-slate-600 text-sm">—</span>
              )}
              {threat && (
                <p className="text-xs text-slate-400 mt-1">
                  Δ{threat.temperature_drop_c.toFixed(1)} °C drop
                </p>
              )}
            </div>

            {/* Payload */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-3">
              <p className="text-xs text-slate-400 mb-1">Payload</p>
              <p className="text-sm font-bold text-amber-400">
                {plan ? plan.payload : "—"}
              </p>
              {plan && (
                <p className="text-xs text-slate-400 mt-1">
                  {plan.drone_count} drones · {plan.coverage_radius_m.toFixed(0)} m radius
                </p>
              )}
            </div>

            {/* Drones */}
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-3">
              <p className="text-xs text-slate-400 mb-1">Drones Active</p>
              <p className="text-sm font-bold text-cyan-400">
                {navOutput ? `${navOutput.routes.length} / 3` : "0 / 3"}
              </p>
              {navOutput && (
                <p className="text-xs text-slate-400 mt-1">
                  {navOutput.routes[0]?.waypoints.length ?? 0} WPs each
                </p>
              )}
            </div>
          </div>

          {/* Leaflet Map */}
          <div className="flex-1 rounded-xl border border-slate-800 overflow-hidden">
            <AgriMap
              polygon={navOutput?.polygon ?? []}
              routes={navOutput?.routes ?? []}
            />
          </div>

          {error && (
            <p className="text-red-400 text-xs text-center">{error}</p>
          )}
        </section>

        {/* Agent Log sidebar */}
        <aside className="w-96 border-l border-slate-800 p-4 flex flex-col gap-3 overflow-hidden">
          <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-widest">
            Agent Logs
          </h2>
          <div className="flex-1 overflow-hidden">
            <AgentLog entries={logs} />
          </div>
        </aside>
      </div>
    </main>
  );
}
