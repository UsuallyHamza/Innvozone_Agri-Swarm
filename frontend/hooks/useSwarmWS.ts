import { useEffect, useRef, useCallback, useState } from "react";
import { WSMessage } from "@/lib/types";

const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000/ws/swarm";

export function useSwarmWS() {
  const wsRef = useRef<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [messages, setMessages] = useState<WSMessage[]>([]);
  const [error, setError] = useState<string | null>(null);

  const appendMessage = useCallback((msg: WSMessage) => {
    setMessages((prev) => [...prev, msg]);
  }, []);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => setIsConnected(true);
    ws.onclose = () => setIsConnected(false);
    ws.onerror = () => setError("WebSocket connection failed");
    ws.onmessage = (event) => {
      try {
        const msg: WSMessage = JSON.parse(event.data);
        appendMessage(msg);
      } catch {
        console.error("Failed to parse WS message", event.data);
      }
    };

    return () => ws.close();
  }, [appendMessage]);

  const reset = useCallback(() => {
    wsRef.current?.close();
    setMessages([]);
    setError(null);
    setIsConnected(false);
  }, []);

  useEffect(() => {
    return () => wsRef.current?.close();
  }, []);

  return { connect, reset, isConnected, messages, error };
}
