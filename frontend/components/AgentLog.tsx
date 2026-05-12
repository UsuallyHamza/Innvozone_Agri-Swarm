"use client";

import { LogEntry, MessageType } from "@/lib/types";
import { useRef, useEffect } from "react";

const agentColors: Record<string, string> = {
  System: "text-slate-400",
  Forecaster: "text-cyan-400",
  FleetCommander: "text-amber-400",
  Navigator: "text-emerald-400",
};

const typeIcon: Partial<Record<MessageType, string>> = {
  weather_update: "🌡️",
  threat_report: "⚠️",
  deployment_plan: "🚁",
  drone_routes: "🗺️",
  log: "💬",
  error: "❌",
};

interface AgentLogProps {
  entries: LogEntry[];
}

export default function AgentLog({ entries }: AgentLogProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [entries]);

  return (
    <div className="flex flex-col h-full overflow-y-auto font-mono text-xs space-y-2 pr-1">
      {entries.length === 0 && (
        <p className="text-slate-500 italic text-center mt-10">
          Waiting for pipeline to start…
        </p>
      )}
      {entries.map((entry) => (
        <div
          key={entry.id}
          className="p-2 rounded-lg bg-slate-800/60 border border-slate-700/50 animate-fade-in"
        >
          <div className="flex items-center gap-2 mb-1">
            <span>{typeIcon[entry.type] ?? "🔵"}</span>
            <span className={`font-semibold ${agentColors[entry.agent] ?? "text-white"}`}>
              {entry.agent}
            </span>
            <span className="ml-auto text-slate-500 text-[10px]">
              {entry.timestamp}
            </span>
          </div>
          <p className="text-slate-200 leading-relaxed">{entry.message}</p>
          {entry.thought && (
            <details className="mt-1">
              <summary className="text-slate-500 cursor-pointer hover:text-slate-300 transition-colors">
                Chain of Thought ▸
              </summary>
              <pre className="mt-1 text-slate-400 whitespace-pre-wrap break-words leading-snug text-[10px]">
                {entry.thought}
              </pre>
            </details>
          )}
        </div>
      ))}
      <div ref={bottomRef} />
    </div>
  );
}
